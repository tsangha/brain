"""manifest.json -> models/tree.json (hierarchy derived from TA2 ancestor sets) and validates pathways.json."""
import json, os, sys
from collections import defaultdict

nodes = json.load(open('models/manifest.json'))['nodes']
nodes = [n for n in nodes if n['category'] not in ('cortex', 'white_matter') or n['label'] in ('Hippocampus', 'Corpus callosum', 'Fornix', 'Anterior commissure', 'Hippocampal commissure', 'Stria terminalis')]  # legacy cortex/WM shell replaced by the fsaverage cortex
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
json.dump(tree, open('models/tree.json', 'w'), indent=0)

# merge pathway parts (models/pathways/part*.json, curated by agents) -> models/pathways.json, then validate
import glob
parts = sorted(glob.glob('models/pathways/part*.json'))
if parts:
    merged, seen = [], set()
    for f in parts + ['models/pathways_source.json']:      # parts first; the hand-written source fills any gap until every part lands
        for p in json.load(open(f)):
            if p['name'] not in seen: merged.append(p); seen.add(p['name'])
    json.dump(merged, open('models/pathways.json', 'w'), indent=0, ensure_ascii=False)
labels = set(leaves) | set(members) | cortex_names | {'Cerebral cortex'}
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
os.makedirs('models/content', exist_ok=True)
json.dump(content, open('models/content/index.json', 'w'))
print('content entries', len(content))
