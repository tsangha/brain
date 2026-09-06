# Writing a scenario

## What this is

The site is a 3D brain atlas. Its owner wants a second way in: not "here is the thalamus", but
"here is what your brain does when you reach for a cup / hear your name / touch a hot pan / fall
asleep", worked backwards from the experience to the anatomy. A scenario is a lesson that walks an
undergraduate neuroscience student through one such moment, step by step, while the 3D brain lights
up the structures and pathways under discussion.

The student has the atlas at hand: every structure and pathway you name is one click away, with its
own full write-up (function, lesions, connections, references). Your job is the *story of the
moment* — the sequence, the causation, the timing, the "why it has to be this way" — not a reference
entry. Depth is expected: every step must be fully worked, not a caption. Assume a bright student
who has done an introductory course and wants to actually understand, not memorise.

## Pedagogy: Feynman

Explain the way Feynman explained: start from the concrete moment and the plain physical facts,
build every idea from the one before it, define each term the first time it is used, prefer a
mechanism to a name, give numbers where they build intuition (milliseconds, millimetres, spikes per
second, how many neurons), use an analogy and then say exactly where it breaks, and say plainly what
is not known or is contested. If a step cannot be explained simply, that is a sign the explanation is
not yet understood — rework it, do not hide behind vocabulary. No jargon in the UI copy; jargon in the
lesson only when it is being taught.

There is no template. Organise each scenario the way that teaches *that* scenario best: the number
of steps, their grain, whether a step is a paragraph, a numbered chain, a table of timings, a
diagram, a thought experiment, a "what would go wrong if…" — all yours. The only requirements are
that the lesson is true, complete, sequential, and that each step maps onto things the atlas can show.

## Technical constraints (the only rigid part)

Each scenario lives in its own folder: `models/scenarios/<id>/` where `<id>` is lowercase with hyphens
(e.g. `reach-for-a-cup`). It contains:

1. `scenario.json`
```json
{
  "id": "reach-for-a-cup",
  "title": "Reach for a cup",
  "group": "Moving",                       // one of: Sensing, Moving, Feeling, Thinking, States of mind
  "premise": "One line: what this moment is and what it will teach.",
  "steps": [
    {
      "title": "The cup lands on the retina",
      "html": "01.html",
      "structures": ["Pericalcarine cortex|left", "Lateral geniculate body|left"],
      "pathways": ["Visual pathway|left"]
    }
  ]
}
```
   - `structures`: exact names from `docs/structure-names.tsv` (column 1), optionally suffixed
     `|left`, `|right` (default: both sides). Group names (e.g. `Thalamus`, `Cerebellum`) are allowed
     and light everything inside them. These are lit in 3D while the step is shown; keep the set
     meaningful (what is *doing the work* in this step), typically 1–6 items.
   - `pathways`: exact names from `docs/pathway-names.tsv` (column 1), optionally `|left`/`|right`.
     Drawn as a tube through the brain for the step. Usually 0–2.
   - Any number of steps. The student moves with ← → keys; there is no playback.
2. One HTML fragment per step (`01.html`, `02.html`, …): the lesson text for that step.
3. Optionally `sources.html`: the references for the whole scenario (see below), and any SVG files
   you reference from the HTML.

### The HTML fragments

They are injected into a 410 px-wide, dark, scrollable pane (background `#0d0d0f`, text `#c9c9cf`,
headings `#e4e4e6`, muted `#6b6b72`, accent `#8ab4f8`, 13.5 px system sans-serif, monospace for small
labels). Write plain semantic HTML: `<p>`, `<h3>` (never h1/h2 — the pane supplies the title),
`<ul>/<ol>`, `<table>`, `<figure>` with inline `<svg>`, `<blockquote>`, `<details><summary>` for
asides, `<em>/<strong>`, `<code>`. No scripts, no external CSS, no iframes, no external images.
Diagrams: inline SVG you draw yourself (≤ 360 px wide, use `currentColor`/the palette above, thin
strokes, no fills of saturated colour). No copyrighted images.

Two special links make the lesson interactive — use them generously, they are how the student jumps
from the story to the anatomy and back:
- `<a data-node="Putamen">the putamen</a>` — selects that structure (exact tree name; add
  `data-side="left"` to pick a side). The brain lights it and the *Structure* view shows its write-up.
- `<a data-path="Corticospinal (pyramidal) tract">the corticospinal tract</a>` — draws that pathway. Add
  `data-side="right"` to draw the right-sided route; without it, the link uses the side the current
  step draws that pathway on (or left).

Available CSS classes you may use: `sec` (small uppercase section label), `lead` (larger opening
paragraph), `dim` (muted text), `b` on a `<ul>` (bulleted list with spacing), `kbd` (key cap).

Length: as long as the step needs. A typical fully-worked step is 250–600 words plus a diagram
where a diagram teaches better than words. Do not pad; do not truncate.

### Truth and sources

Original prose only — no copying or close paraphrase from textbooks, Wikipedia or papers. Consensus
neuroscience; flag controversy and ignorance plainly ("nobody knows why…", "two accounts compete…").
No pop-neuroscience myths. Every substantive claim that a student might be examined on should be
traceable: end the scenario with `sources.html` — a short list of the key papers and reviews
(author, year, title, PMID as a link `https://pubmed.ncbi.nlm.nih.gov/<pmid>`), each verified to
exist via Europe PMC:
`curl -s 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=<title words>&format=json&pageSize=3'`.
Inside a step you may cite inline as `(Author, year)`. Where the atlas lacks a structure on the true
route (spinal cord, cochlear nucleus, VTA, solitary nucleus, retina…), say so in the text and light
the nearest thing that exists, or nothing.

### Validation

From `/Users/t/dev/brain`, run `python3 build.py`. It rebuilds `models/scenarios/index.json` and
fails loudly on unknown structure or pathway names, missing step files, or invalid JSON. Fix until
clean. Then open `http://localhost:8000/#sc=<id>` and step through with → to see your scenario in
place; a Playwright chromium is available for screenshots
(`import { chromium } from '/Users/t/.npm/_npx/bbb8a2c4738e2b0c/node_modules/playwright/index.mjs'`;
allow ~12 s for the page to load). Look at every step at least once: does the lit anatomy match what
the text is talking about? Is the diagram legible on dark? Do the links resolve?
