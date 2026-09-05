"""Concordance: which chapters/pages of Principles of Neural Science (6e, local PDF) mention each structure.
usage: python3 build_book.py "/path/to/book.pdf"   -> models/book.json + ./book.pdf symlink (gitignored)"""
import json, os, re, subprocess, sys
from collections import Counter, defaultdict

pdf = sys.argv[1]
txt = subprocess.run(['pdftotext', pdf, '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout
pages = txt.split('\f')

ALIAS = {
  'Lateral geniculate body': ['lateral geniculate nucleus', 'lateral geniculate'], 'Medial geniculate body': ['medial geniculate nucleus', 'medial geniculate'],
  'Mamillary body': ['mammillary body', 'mammillary bodies'], 'Amygdaloid body': ['amygdala'], 'Corpus striatum': ['striatum'],
  'Precentral gyrus': ['precentral gyrus', 'primary motor cortex'], 'Postcentral gyrus': ['postcentral gyrus', 'primary somatosensory cortex'],
  'Transverse temporal gyri': ["heschl's gyrus", 'primary auditory cortex'], 'Calcarine sulcus': ['calcarine', 'primary visual cortex'],
  'Nucleus accumbens': ['nucleus accumbens', 'accumbens'], 'Substantia nigra': ['substantia nigra'], 'Red nucleus': ['red nucleus'],
  'Globus pallidus internal': ['internal segment of the globus pallidus', 'globus pallidus internal', 'gpi'], 'Globus pallidus external': ['external segment of the globus pallidus', 'gpe'],
  'Ventral lateroventral nucleus': ['ventrolateral nucleus', 'ventral lateral nucleus'], 'Ventral laterodorsal nucleus': ['ventrolateral nucleus', 'ventral lateral nucleus'],
  'Mediodorsal nucleus': ['mediodorsal nucleus', 'mediodorsal thalamus'], 'Anterior nuclei of thalamus': ['anterior thalamic nuclei', 'anterior nucleus of the thalamus'],
  'Ventral anterior nucleus': ['ventral anterior nucleus'], 'Intralaminar and lateral posterior nuclei': ['intralaminar nuclei'],
  'Adenohypophysis': ['anterior pituitary', 'adenohypophysis'], 'Neurohypophysis': ['posterior pituitary', 'neurohypophysis'],
  'Vestibular nuclei': ['vestibular nuclei', 'vestibular nucleus'], 'Olive': ['inferior olive', 'inferior olivary'],
  'Pyramid of medulla oblongata': ['medullary pyramid', 'pyramidal decussation'], 'Medulla oblongata': ['medulla'],
  'Superior temporal gyrus (Lateral part)': ['superior temporal gyrus', "wernicke's area"], 'Opercular part of inferior frontal gyrus': ["broca's area", 'pars opercularis'],
  'Triangular part of inferior frontal gyrus': ["broca's area", 'pars triangularis'], 'Medial occipitotemporal gyrus (Parahippocampal)': ['parahippocampal'],
  'Lateral occipitotemporal gyrus': ['fusiform gyrus', 'fusiform'], 'Straight gyrus (Gyrus rectus)': ['gyrus rectus'], 'Orbital gyri': ['orbitofrontal cortex', 'orbital gyr'],
  'Insula (Subcentral gyrus and ant. and post. sulci)': ['insula', 'insular cortex'], 'Cingulate gyrus and sulcus (Middle anterior part)': ['anterior cingulate'],
  'Cingulate gyrus and sulcus (Middle posterior part)': ['cingulate gyrus', 'cingulate cortex'], 'Cingulate gyrus and sulcus (Posterior dorsal part)': ['posterior cingulate'],
  'Cingulate gyrus (Posteroventral part)': ['posterior cingulate', 'retrosplenial'], 'Superior parietal lobule': ['superior parietal'],
  'Corticospinal tract': ['corticospinal'], 'Corticobulbar tract': ['corticobulbar'], 'Medial lemniscus': ['medial lemniscus', 'dorsal column'],
  'Optic radiation': ['optic radiation'], 'Acoustic radiation': ['auditory radiation', 'acoustic radiation'], 'Dentatorubrothalamic tract': ['dentate nucleus'],
  'Superior cerebellar peduncle': ['superior cerebellar peduncle'], 'Middle cerebellar peduncle': ['middle cerebellar peduncle'], 'Inferior cerebellar peduncle': ['inferior cerebellar peduncle'],
  'Flocculus': ['flocculus', 'flocculonodular'], 'Nodule of vermis': ['nodulus', 'flocculonodular'], 'Aqueduct of midbrain': ['cerebral aqueduct'],
  'Lateral ventricle': ['lateral ventricle'], 'Choroid plexus': ['choroid plexus'], 'Septal nuclei': ['septal nuclei', 'septum'],
  'Neo-cortex': ['neocortex'], 'Cerebral hemisphere': ['cerebral hemisphere'], 'Interpeduncular fossa': ['interpeduncular nucleus'],
  'Accessory nucleus of oculomotor nerve': ['edinger-westphal'], 'Cerebral peduncle': ['cerebral peduncle'], 'Tectum of midbrain': ['tectum'],
  'Basolateral complex': ['basolateral amygdala', 'basolateral nucleus', 'basolateral complex'], 'Central nucleus': ['central nucleus of the amygdala', 'central amygdala'],
  'Lateral nucleus': ['lateral nucleus of the amygdala', 'lateral amygdala'], 'Corticomedial group': ['corticomedial'],
  'Superior colliculus': ['superior colliculus'], 'Inferior colliculus': ['inferior colliculus'], 'Pineal gland': ['pineal'],
  'Anterior hypothalamus': ['anterior hypothalamus', 'suprachiasmatic', 'paraventricular'], 'Lateral hypothalamus': ['lateral hypothalamus', 'lateral hypothalamic'],
  'Tuberal hypothalamus': ['arcuate nucleus', 'ventromedial hypothalam', 'tuberal'], 'Preoptic hypothalamus': ['preoptic'], 'Posterior hypothalamus': ['posterior hypothalamus', 'tuberomammillary'],
}
GENERIC = {'Brain', 'Nervous system', 'Central nervous system', 'Nerves', 'All', 'Cerebrum', 'Head', 'Pons', 'Midbrain'}

def terms(name):
    if name in ALIAS: return ALIAS[name]
    base = re.sub(r'\s*\(.*?\)\s*', ' ', name).strip()
    paren = re.findall(r'\((.*?)\)', name)
    out = [base] + [p for p in paren if len(p) > 5 and not re.search(r'part|segment|sulc', p, re.I)]
    return [re.sub(r' \((I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII)\)', '', t).lower() for t in out]

# page -> (chapter number, book page); chapter number -> title
chap_of, book_page, titles = {}, {}, {}
for i, p in enumerate(pages):
    m = re.search(r'Kandel-Ch(\d+)_\d+-\d+\.indd (\d+)', p)
    if m: chap_of[i] = int(m.group(1)); book_page[i] = int(m.group(2))
    m = re.search(r'Chapter (\d+) / (.+?)\u2003', p)
    if m: titles.setdefault(int(m.group(1)), m.group(2).strip())
flat = [re.sub(r'-\n', '', p).replace('\n', ' ').lower() for p in pages]

def walk(n):
    yield n['name']
    for c in n.get('children', []): yield from walk(c)
names = set(walk(json.load(open('models/tree.json'))))

out = {}
for name in names:
    if name in GENERIC: continue
    pat = re.compile(r'\b(' + '|'.join(re.escape(t) for t in terms(name)) + r')')
    hits = {i: len(pat.findall(flat[i])) for i in chap_of if pat.search(flat[i])}
    if not hits: continue
    chaps = Counter()
    for i, k in hits.items(): chaps[chap_of[i]] += k
    out[name] = {'n': sum(hits.values()),
                 'chapters': [{'ch': c, 'title': titles.get(c, ''), 'n': k,
                               'pages': [[i + 1, book_page[i]] for i, _ in sorted(((i, k2) for i, k2 in hits.items() if chap_of[i] == c), key=lambda x: -x[1])[:5]]}
                              for c, k in chaps.most_common(6)]}
json.dump(out, open('models/book.json', 'w'))
if not os.path.exists('book.pdf'): os.symlink(pdf, 'book.pdf')
print(len(out), 'structures indexed;', len(titles), 'chapters;', 'missing:', sorted(names - set(out) - GENERIC)[:40])
