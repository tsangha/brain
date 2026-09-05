# Brain

Interactive 3D brain. Click any structure to learn about it.

    python3 -m http.server

Model: [brainproject](https://github.com/itayinbarr/brainproject) (Z-Anatomy / BodyParts3D, CC BY-SA 4.0). Descriptions: Wikipedia.

Hierarchy (`models/tree.json`) is derived from the manifest's anatomical ancestor sets; pathways are curated in `models/pathways.json`. Regenerate/validate with `python3 build.py`. Research comes live from Europe PMC.

Textbook cross-reference: `python3 build_book.py /path/to/Principles-of-Neural-Science.pdf` indexes which chapters and pages mention each structure (page numbers only, no text) into `models/book.json` and symlinks the PDF as `book.pdf` (gitignored) so page links open your own copy.
