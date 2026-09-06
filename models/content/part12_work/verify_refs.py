"""Verify candidate references against Europe PMC. Usage: python3 verify_refs.py candidates.tsv -> verified.json
candidates.tsv: key<TAB>title
"""
import json, sys, urllib.parse, urllib.request, re, time, os

def norm(s): return re.sub(r'[^a-z0-9 ]', '', s.lower()).strip()

def search(title):
    q = urllib.parse.quote(f'TITLE:"{title}"')
    url = f'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&pageSize=5&resultType=lite'
    try:
        with urllib.request.urlopen(url, timeout=30) as r: return json.load(r).get('resultList', {}).get('result', [])
    except Exception as e:
        return []

cands = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
out_path = sys.argv[2] if len(sys.argv) > 2 else 'verified.json'
out = json.load(open(out_path)) if os.path.exists(out_path) else {}
for key, title in cands:
    if key in out: continue
    res = search(title)
    if not res:   # fall back to loose search on the words
        q = urllib.parse.quote(title)
        url = f'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&pageSize=5&resultType=lite'
        try:
            with urllib.request.urlopen(url, timeout=30) as r: res = json.load(r).get('resultList', {}).get('result', [])
        except Exception: res = []
    hit = None
    for r in res:
        t = norm(r.get('title', ''))
        if norm(title)[:40] in t or t[:40] in norm(title):
            hit = r; break
    if hit and hit.get('pmid'):
        au = hit.get('authorString', '').split(',')[0].strip()
        au = re.sub(r'\.$', '', au)
        multi = ',' in hit.get('authorString', '')
        out[key] = {'title': hit['title'].rstrip('.') + '.', 'authors': au + (' et al.' if multi else ''), 'year': int(hit.get('pubYear', 0)), 'pmid': hit['pmid']}
        print('OK ', key, out[key]['pmid'], out[key]['year'], out[key]['title'][:70])
    else:
        print('MISS', key, '|', title[:80], '|', [r.get('title', '')[:60] for r in res[:3]])
    time.sleep(0.3)
json.dump(out, open(out_path, 'w'), indent=1, ensure_ascii=False)
