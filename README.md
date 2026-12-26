# Glyph Reference

A reference for the glyphs in the game [Ingress](https://ingress.com/), published at
<https://glyph.somerian.net/>. It lists each glyph's shape, homographs, antonyms and
known phrases, and has a quiz mode for practice.

The site is entirely static. A Python script generates the pages, and JavaScript draws
the glyphs in the browser.

## Building

You need Python 3.10 or newer.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build.py
```

This writes the site to `build/`. To preview it at <http://localhost:8000>:

```bash
.venv/bin/python -m http.server -d build
```

Run `build.py` again after each change.

## Where things are

| Path | Contents |
|---|---|
| `build.py` | Loads the data and generates every page |
| `glyphdata.py` | The list of glyphs, and their homographs, antonyms, shapes and segment counts |
| `data/phrases.txt` | Known glyph sequences, one per line |
| `data/desc.txt` | Descriptions shown on individual glyph pages |
| `data/semantic.txt` | The semantic associations page |
| `templates/` | Page layouts, in [Jinja2](https://jinja.palletsprojects.com/) |
| `public/` | CSS, JavaScript and libraries, copied to the site as is |
| `public/js/shapes.js` | The points that each glyph's lines connect |

## Adding a phrase

Add a line to `data/phrases.txt`. Order, capitalization and punctuation don't matter,
except that hyphens are part of a name, as in `live-again`.

## Adding a glyph

1. In `glyphdata.py`, add the name to `GLYPHS`, `SHAPE_TYPES` and `SEGMENTS`. When
   counting segments, a line that passes through a grid point counts as two.
2. In `public/js/shapes.js`, add the points it connects to `pointMap`, numbered like
   this:

   ```
           0
     1           5
        6     9
          10
        7     8
     2           4
           3
   ```

3. Optionally, add it to `ANTONYMS`, and to `SINGLETONS` or `UNSEEN`.

If the glyph has the same shape as an existing one, add it to `HOMOGRAPHS` and
`SHAPE_TYPES`, but skip `SEGMENTS`. In `shapes.js`, add it to `synonyms` instead of
`pointMap`.

The build fails if a name is misspelled, or if a glyph has no shape or segment count. It
doesn't check `shapes.js`: a glyph missing from there shows up blank.

## Writing descriptions

`data/desc.txt` and `data/semantic.txt` contain HTML, with two additions:

- `:name` becomes a link to that glyph, as in `:live-again`.
- A line starting with `#` begins a new section: `#glyph` in `desc.txt`, or
  `#id#Section title` in `semantic.txt`. Avoid `#` anywhere else, including in links and
  codes like `&#35;`, because any line containing one is treated as a new section.

## Publishing

Pushing to `master` builds the site and deploys it to GitHub Pages, using the workflow in
`.github/workflows/build.yml`. Pull requests are built but not deployed.
