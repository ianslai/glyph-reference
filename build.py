#!/usr/bin/env python3
"""Generate the static Glyph Reference site into build/.

Usage:
    pip install -r requirements.txt
    python build.py

To preview the result, serve it and open http://localhost:8000:
    python -m http.server -d build

Glyphs live in glyphdata.py and data/, page layouts in templates/, and
everything in public/ is copied as is.
"""

import re
import shutil
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any, TypedDict

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from glyphdata import (
    ANTONYMS,
    DISPLAY_NAMES,
    GLYPHS,
    HOMOGRAPHS,
    SEGMENTS,
    SHAPE_TYPES,
    SINGLETONS,
    UNSEEN,
    Category,
    Glyph,
)

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"

# In the data files, "#id" or "#id#Title" starts a section...
SECTION = re.compile(r"#([^#]+)#?(.+)?")
# ...and ":name" refers to a glyph.
GLYPH_TOKEN = re.compile(r":([a-z-]+)")

# A known sequence of glyphs, such as ["abandon", "fear"]
Phrase = list[Glyph]

# Everything needed to write one page: its URL path ("glyphs/truth"), the name of
# its template ("glyph.html"), and the variables that the template uses
Page = tuple[str, str, dict[str, Any]]


class Section(TypedDict):
    """One "#id#Title" section of a data file."""
    title: str | None  # desc.txt sections have only an id
    text: str          # HTML in which ":name" still stands for a glyph link


# --- Loading the data ---

def flatten(items: Iterable[Any]) -> Iterator[Glyph]:
    """Flatten a list whose items are glyphs or (nested) lists of glyphs."""
    for item in items:
        if isinstance(item, str):
            yield item
        else:
            yield from flatten(item)


def load_phrases() -> list[Phrase]:
    """Read the known phrases, each as a list of glyphs, in sorted order."""
    text = (ROOT / "data" / "phrases.txt").read_text(encoding="utf-8")
    lines = (re.sub(r"[^a-z\- ]", "", line.lower()) for line in text.splitlines())
    return sorted(line.split() for line in lines if line.strip())


def load_sections(filename: str) -> dict[str, Section]:
    """Read a data file into its sections, by id."""
    sections: dict[str, tuple[str | None, list[str]]] = {}
    lines: list[str] = []  # anything before the first section is ignored
    for line in (ROOT / "data" / filename).read_text(encoding="utf-8").splitlines():
        match = SECTION.search(line)
        if match:
            lines = []
            sections[match[1]] = (match[2], lines)
        else:
            lines.append(line)
    return {
        id: {"title": title, "text": "\n".join(lines)}
        for id, (title, lines) in sections.items()
    }


def segment_categories() -> dict[str, Category]:
    """Build the number-of-segments listing, in the same form as SHAPE_TYPES."""
    categories: dict[str, Category] = {}
    for count, glyphs in sorted(SEGMENTS.items()):
        with_homographs = {g for glyph in glyphs for g in [glyph, *homographs(glyph)]}
        categories[f"segments{count}"] = {
            "desc": f"{count} segment{'s' if count > 1 else ''}",
            "glyphs": [sorted(with_homographs)],
        }
        if count == 4:
            categories["segments4sortof"] = {
                "desc": "4 segments (sort of)",
                "glyphs": [["imperfect"]],
            }
    return categories


def check_names(
    phrases: list[Phrase],
    descriptions: dict[str, Section],
    semantic: dict[str, Section],
) -> None:
    """Stop the build if anything refers to a glyph that doesn't exist."""
    def mentions(sections: dict[str, Section]) -> list[Glyph]:
        return [g for s in sections.values() for g in GLYPH_TOKEN.findall(s["text"])]

    sources: dict[str, Iterable[Any]] = {
        "HOMOGRAPHS": HOMOGRAPHS,
        "ANTONYMS": ANTONYMS,
        "SHAPE_TYPES": [shape["glyphs"] for shape in SHAPE_TYPES.values()],
        "SEGMENTS": SEGMENTS.values(),
        "SINGLETONS": SINGLETONS,
        "UNSEEN": UNSEEN,
        "DISPLAY_NAMES": DISPLAY_NAMES,
        "data/phrases.txt": phrases,
        "data/desc.txt": [list(descriptions), mentions(descriptions)],
        "data/semantic.txt": mentions(semantic),
    }
    errors = [
        f"{source}: unknown glyph '{name}'"
        for source, names in sources.items()
        for name in sorted(set(flatten(names)) - set(GLYPHS))
    ]
    if errors:
        sys.exit("\n".join(errors))


def check_categories(segments: dict[str, Category]) -> None:
    """Stop the build if any glyph is missing from the shapes or segments listing."""
    errors = [
        f"{table}: missing glyph '{glyph}'"
        for table, categories in [("SHAPE_TYPES", SHAPE_TYPES), ("SEGMENTS", segments)]
        for glyph in GLYPHS
        if not find_categories(glyph, categories)
    ]
    if errors:
        sys.exit("\n".join(errors))


# --- Looking up glyphs ---

def display_name(glyph: Glyph) -> str:
    return DISPLAY_NAMES.get(glyph, glyph).lower()


def homographs(glyph: Glyph) -> list[Glyph]:
    """Other glyphs with the same shape."""
    for group in HOMOGRAPHS:
        if glyph in group:
            return sorted(g for g in group if g != glyph)
    return []


def antonyms(glyph: Glyph) -> list[Glyph]:
    """Glyphs on the opposite side of each pair that includes this one."""
    found: list[Glyph] = []
    for pair in ANTONYMS:
        left, right = (list(flatten([side])) for side in pair)
        if glyph in left:
            found += right
        elif glyph in right:
            found += left
    return sorted(found)


def find_categories(
    glyph: Glyph, categories: dict[str, Category]
) -> list[tuple[str, str]]:
    """The (id, description) of every category that lists the glyph."""
    return [
        (id, category["desc"])
        for id, category in categories.items()
        if glyph in flatten(category["glyphs"])
    ]


# --- Generating HTML ---

def glyph_link(glyph: Glyph) -> str:
    return (
        f'<a href="/glyphs/{glyph}" class="glyph-link">'
        f'<span class="mini-glyph" data-name="{glyph}"></span>&nbsp;'
        f'<span class="glyph-name">{display_name(glyph)}</span></a>'
    )


def insert_links(text: str) -> str:
    """Replace each :glyph in the text with a link to it."""
    return GLYPH_TOKEN.sub(lambda match: f" {glyph_link(match[1])} ", text)


def see_also_links(glyph: Glyph, semantic: dict[str, Section]) -> list[str]:
    links = [
        f'<a href="/semantic#{id}">Semantic associations ({section["title"]})</a>'
        for id, section in semantic.items()
        if glyph in GLYPH_TOKEN.findall(section["text"])
    ]
    if glyph in SINGLETONS:
        links.append('<a href="/singletons">Singletons</a>')
    if glyph in UNSEEN:
        links.append('<a href="/unseen">Unseen</a>')
    return links


def pages() -> Iterator[Page]:
    """Yield every page of the site."""
    phrases = load_phrases()
    descriptions = load_sections("desc.txt")
    semantic = load_sections("semantic.txt")
    check_names(phrases, descriptions, semantic)
    segments = segment_categories()
    check_categories(segments)

    yield "", "home.html", {}

    yield "glyphs", "large.html", {
        "title": "Alphabetical listing",
        "header": "Alphabetical listing of glyphs",
        "glyphs": sorted(GLYPHS),
    }

    for glyph in GLYPHS:
        yield f"glyphs/{glyph}", "glyph.html", {
            "glyph": glyph,
            "desc": descriptions[glyph]["text"] if glyph in descriptions else None,
            "homographs": homographs(glyph),
            "antonyms": antonyms(glyph),
            "shapes": find_categories(glyph, SHAPE_TYPES),
            "segments": find_categories(glyph, segments),
            "see_alsos": see_also_links(glyph, semantic),
            "phrases": [phrase for phrase in phrases if glyph in phrase],
        }

    yield "shapes", "category.html", {
        "title": "Glyphs Sorted by Shape",
        "categories": SHAPE_TYPES,
    }

    yield "segments", "category.html", {
        "title": "Number of Segments",
        "desc": "Each line between two points on the grid counts as a segment. "
                "For instance, the glyph for &ldquo;create&rdquo; is a line between "
                "5 points, so it contains 4 segments.",
        "categories": segments,
    }

    yield "semantic", "semantic.html", {"sections": semantic}

    yield "singletons", "large.html", {
        "title": "Singletons",
        "header": "Singletons",
        "desc": "These glyphs have only been seen in the wild as singletons, i.e. "
                "alone as a single-glyph phrase.",
        "glyphs": sorted(SINGLETONS),
    }

    yield "unseen", "large.html", {
        "title": "Unseen glyphs",
        "header": "Unseen glyphs",
        "desc": "Although these glyphs appear on the official reference that came out "
                "on the Ingress Google+ account, I have not seen these glyphs in the "
                "wild, or have seen the shapes only under other names.  If you have, "
                "please let me (somerian) know.",
        "glyphs": sorted(UNSEEN),
    }

    by_length: dict[int, list[Phrase]] = {}
    for phrase in phrases:
        by_length.setdefault(len(phrase), []).append(phrase)
    yield "phrases", "phrases.html", {"phrases": dict(sorted(by_length.items()))}

    # One quiz entry per shape, so homographs share an entry
    yield "quiz", "quiz.html", {
        "shapes": sorted({tuple(sorted([g, *homographs(g)])) for g in GLYPHS}),
    }


def main() -> None:
    # The data files contain HTML, so autoescaping stays off.
    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters.update(
        display_name=display_name, glyph_link=glyph_link, insert_links=insert_links
    )
    # Render everything first, so that an error leaves the previous build alone.
    rendered = {
        path: env.get_template(template).render(variables)
        for path, template, variables in pages()
    }

    if BUILD.exists():
        shutil.rmtree(BUILD)
    shutil.copytree(ROOT / "public", BUILD)
    for path, html in rendered.items():
        # /path/index.html lets the site use URLs without a .html extension
        directory = BUILD / path
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "index.html").write_text(html, encoding="utf-8")
    print(f"Wrote {len(rendered)} pages to {BUILD}")


if __name__ == "__main__":
    main()
