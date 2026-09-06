"""manifest.json -> models/tree.json (hierarchy derived from TA2 ancestor sets) and validates pathways.json."""
import json, os, sys
from collections import defaultdict

nodes = json.load(open('models/manifest.json'))['nodes']
nodes = [n for n in nodes if n['category'] not in ('cortex', 'white_matter') or n['label'] in ('Hippocampus', 'Corpus callosum', 'Fornix', 'Anterior commissure', 'Hippocampal commissure', 'Stria terminalis')]  # legacy cortex/WM shell replaced by the fsaverage cortex
atlas = json.load(open('models/atlas/manifest.json')) if os.path.exists('models/atlas/manifest.json') else []   # build_meshes.py output: MNI-native meshes
replaced = {r for a in atlas for r in a.get('replaces', [])} | ({a['name'] for a in atlas} & {n['label'] for n in nodes})
renames = {}                                    # legacy label -> the atlas name that superseded it (first wins if several)
for a in atlas:
    for r in a.get('replaces', []): renames.setdefault(r, a['name'])
nodes = [n for n in nodes if n['label'] not in replaced]
rename = lambda s: (lambda name, sep, side: renames.get(name, name) + sep + side)(*s.partition('|'))
DROP = {'Bonus collection', 'Scene Collection', 'Regions of human body', 'Main divisions', 'Head', 'Neck', 'Trunk',
        'Left cerebral hemisphere', 'Right cerebal hemisphere', 'Right cerebral hemisphere'}
CAT_ROOT = {'tracts': 'White-matter tracts', 'arteries': 'Arteries', 'veins_sinuses': 'Dural venous sinuses',
            'meninges_dura': 'Meninges', 'ventricles': 'Ventricular system'}

def ancestors(n):
    a = [t for t in n['ta2'] if t not in DROP and t != n['label']]
    if n['category'] == 'tracts':   # registration artefact: tracts are filed under corpus callosum
        a = [t for t in a if t not in ('Commissural fibres of telencephalon', 'Corpus callosum', 'White matter of telencephalon')]
    if n['category'] in CAT_ROOT: a.append(CAT_ROOT[n['category']])
    if n.get('parent'): a.append(n['parent'])
    return set(a)

members = defaultdict(set)              # term -> set of mesh ids
for n in nodes:
    for t in ancestors(n): members[t].add(n['id'])
# merge terms with identical member sets, keep the shortest name
by_set = {}
for t, s in sorted(members.items(), key=lambda kv: (len(kv[0]), kv[0])):
    by_set.setdefault(frozenset(s), t)
alias = {t: by_set[frozenset(s)] for t, s in members.items()}
members = {t: set(s) for s, t in by_set.items()}

def parent_of(t):
    s = members[t]
    sup = [u for u in members if u != t and s < members[u]]
    return min(sup, key=lambda u: len(members[u])) if sup else None

children = defaultdict(list)
for t in members: children[parent_of(t)].append(t)

leaves = defaultdict(list)              # label -> mesh nodes
for n in nodes: leaves[n['label']].append(n)

def leaf_parent(ns):
    a = set.intersection(*[{alias[t] for t in ancestors(n)} for n in ns])
    return min(a, key=lambda u: len(members[u])) if a else None

def build(t):
    kids = [build(c) for c in sorted(children[t])]
    for label, ns in leaves.items():
        if leaf_parent(ns) == t:
            kids.append({'name': label, 'ids': sorted(n['id'] for n in ns), 'cat': ns[0]['category'],
                         'sides': {n['side']: n['id'] for n in ns}})
    kids.sort(key=lambda k: ('ids' in k, k['name']))
    return {'name': t, 'children': kids}

roots = [build(t) for t in sorted(children[None])]
tree = {'name': 'All', 'children': roots} if len(roots) > 1 else roots[0]

# graft the fsaverage cortex (build_cortex.py) under Telencephalon; cross-cutting maps as a top-level root
cx = json.load(open('models/cortex/tree.json'))
def find(n, name):
    if n['name'] == name: return n
    for c in n.get('children', []):
        r = find(c, name)
        if r: return r
tel = find(tree, 'Telencephalon')
for lobe in cx['cortex']['children']:
    old = find(tel, lobe['name'])
    if old: old['children'] = lobe['children'] + [c for c in old['children'] if c.get('ids')]
    else: tel['children'].append(lobe)
tel['children'].sort(key=lambda k: ('ids' in k, k['name']))
tree['children'].append(cx['views'])
def collect(n):
    for c in n.get('children', []): yield from collect(c)
    if 'sides' in n: yield n['name']
cortex_names = set(collect(cx['cortex'])) | set(collect(cx['views']))
# graft atlas meshes (build_meshes.py) under their declared parent chains, creating group nodes as needed
def find_child(n, name):
    for c in n.get('children', []):
        if c['name'] == name: return c
def ensure_path(chain):
    n = tree
    for name in chain:
        if name == 'All': continue
        c = find_child(n, name) or find(n, name) or find(tree, name)
        if c is None: c = {'name': name, 'children': []}; n.setdefault('children', []).append(c)
        n = c
    return n
by_key = defaultdict(list)
for a in atlas: by_key[(a['name'], tuple(a['parents']))].append(a)
for (name, chain), entries in by_key.items():
    parent_node = ensure_path(chain)
    existing = find_child(parent_node, name)
    leaf = existing if existing and existing.get('sides') is None else None
    node = leaf or {'name': name, 'children': []}
    node['ids'] = sorted(e['id'] for e in entries); node['cat'] = entries[0]['cat']
    node['sides'] = {e['side']: e['id'] for e in entries}
    if entries[0].get('schematic'): node['schematic'] = True
    if node is not leaf and not existing: parent_node.setdefault('children', []).append(node)
    elif existing and existing is not node: existing.update(node)
for n in [tree]: pass
def resort(n):
    if n.get('children'): n['children'].sort(key=lambda k: ('ids' in k and not k.get('children'), k['name'])); [resort(c) for c in n['children']]
resort(tree)

# names must be unique: they are the keys for links, content and deep links.
#  - a group that contains a same-named mesh absorbs it (selecting 'Pons' = the pons mesh plus everything inside it)
#  - the same parcel name in two parcellations keeps the coarser one and qualifies the finer one
SCHEME_TAG = {'destrieux': 'Destrieux', 'hcp': 'HCP area', 'ba': 'Brodmann', 'yeo17': 'Yeo 17', 'dk': 'DK'}
aliases = {}
parent = {}
def walk(n, p=None):
    parent[id(n)] = p
    yield n
    for c in n.get('children', []): yield from walk(c, n)
by_name = defaultdict(list)
for n in walk(tree): by_name[n['name']].append(n)
for name, ns in by_name.items():
    if len(ns) < 2: continue
    groups = [n for n in ns if not n.get('sides')]
    leaves_ = [n for n in ns if n.get('sides')]
    if groups and leaves_ and (not leaves_[0].get('scheme') or groups[0].get('children') == [leaves_[0]]):   # group absorbs the same-named structure below it
        g, l = groups[0], leaves_[0]
        for k in ('sides', 'cat', 'ids', 'scheme', 'code', 'color'):
            if k in l: g[k] = l[k]
        if l.get('children'): g['children'] = [c for c in g.get('children', []) if c is not l] + l['children']
        else: parent[id(l)]['children'].remove(l)
        ns = [n for n in ns if n is not l]
    base_kept = next((n for n in ns if not n.get('scheme')), ns[0])
    for n in ns:
        if n is base_kept: continue
        n['name'] = f"{name} ({SCHEME_TAG.get(n.get('scheme'), n.get('scheme') or 'group')})"; aliases[n['name']] = name
# a superseded legacy label is renamed only if nothing of that name survives in the hierarchy (broad region groups such as Pons keep their name)
_names = set()
def _collect(n):
    _names.add(n['name']); [_collect(c) for c in n.get('children', [])]
_collect(tree)
renames = {k: v for k, v in renames.items() if k not in _names}
json.dump(tree, open('models/tree.json', 'w'), indent=0)

# merge pathway parts (models/pathways/part*.json, curated by agents) -> models/pathways.json, then validate
import glob
parts = sorted(glob.glob('models/pathways/part*.json'))
if parts:
    merged, seen = [], set()
    for f in parts + ['models/pathways_source.json']:      # parts first; the hand-written source fills any gap until every part lands
        for p in json.load(open(f)):
            if p['name'] in seen: continue
            p['stations'] = [rename(s) for s in p['stations']]; p['cross'] = [renames.get(c, c) for c in p.get('cross', [])]
            merged.append(p); seen.add(p['name'])
    json.dump(merged, open('models/pathways.json', 'w'), indent=0, ensure_ascii=False)
labels = set(leaves) | set(members) | cortex_names | {'Cerebral cortex'} | {a['name'] for a in atlas} | {p for a in atlas for p in a['parents']}
bad = [(p['name'], s) for p in json.load(open('models/pathways.json')) for s in p['stations'] if s.split('|')[0] not in labels]
if bad: print('unknown stations:', bad); sys.exit(1)
def count(n): return 1 + sum(count(c) for c in n.get('children', []))
print('tree nodes', count(tree), '| roots', [r['name'] for r in roots])

# merge precomputed content parts -> models/content/index.json
import glob
content = {}
for f in sorted(glob.glob('models/content/part*.json')):
    try: content.update(json.load(open(f)))
    except Exception as e: print('skip', f, e)
for new, base in aliases.items():
    if base in content and new not in content: content[new] = content[base]
for legacy, new in renames.items():
    if legacy in content and new not in content: content[new] = content[legacy]
for e in content.values():
    e['related'] = [renames.get(r, r) for r in e.get('related', [])]
os.makedirs('models/content', exist_ok=True)
json.dump(content, open('models/content/index.json', 'w'))
print('content entries', len(content))

# scenarios: models/scenarios/<id>/scenario.json + step HTML fragments -> models/scenarios/index.json (validated)
tree_nodes = {}
def _walk(n):
    tree_nodes[n['name']] = n
    for c in n.get('children', []): _walk(c)
_walk(tree)
pathway_names = {p['name'] for p in json.load(open('models/pathways.json'))}
GROUPS = ['Sensing', 'Moving', 'Feeling', 'Thinking', 'States of mind']
errors, scenarios = [], []
for f in sorted(glob.glob('models/scenarios/*/scenario.json')):
    folder = os.path.dirname(f); sid = os.path.basename(folder); n_err = len(errors)
    try: sc = json.load(open(f))
    except Exception as e: errors.append(f'{f}: invalid JSON ({e})'); continue
    if sc.get('id') != sid: errors.append(f'{f}: id {sc.get("id")!r} must equal folder name {sid!r}')
    if sc.get('group') not in GROUPS: errors.append(f'{f}: group must be one of {GROUPS}')
    for k in ('title', 'premise'):
        if not sc.get(k): errors.append(f'{f}: missing {k}')
    if not sc.get('steps'): errors.append(f'{f}: no steps')
    for i, st in enumerate(sc.get('steps', []), 1):
        st['structures'] = [rename(s) for s in st.get('structures', [])]
        if not st.get('title'): errors.append(f'{f}: step {i} missing title')
        if not st.get('html') or not os.path.exists(os.path.join(folder, st.get('html', ''))): errors.append(f'{f}: step {i} html file missing ({st.get("html")})')
        for s in st.get('structures', []):
            name, _, side = s.partition('|')
            n = tree_nodes.get(name)
            if not n: errors.append(f'{f}: step {i} unknown structure {name!r}')
            elif side and side not in ('left', 'right') and side not in (n.get('sides') or {}): errors.append(f'{f}: step {i} bad side {side!r} for {name!r}')
        for p in st.get('pathways', []):
            if p.partition('|')[0] not in pathway_names: errors.append(f'{f}: step {i} unknown pathway {p.partition("|")[0]!r}')
    if sc.get('sources') and not os.path.exists(os.path.join(folder, sc['sources'])): errors.append(f'{f}: sources file missing')
    elif not sc.get('sources') and os.path.exists(os.path.join(folder, 'sources.html')): sc['sources'] = 'sources.html'
    if len(errors) == n_err: scenarios.append(sc)          # only complete, valid scenarios are published
scenarios.sort(key=lambda s: (GROUPS.index(s['group']) if s.get('group') in GROUPS else 9, s.get('title', '')))
json.dump(scenarios, open('models/scenarios/index.json', 'w'), ensure_ascii=False)
print('scenarios', len(scenarios))
if errors:
    print('SCENARIO ERRORS:'); [print(' ', e) for e in errors]; sys.exit(1)
