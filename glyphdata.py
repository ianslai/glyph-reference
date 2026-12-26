"""The glyph database: every glyph, and how glyphs relate to each other.

The shapes themselves (which points each glyph connects) are drawn client-side
and live in public/js/shapes.js.
"""

from typing import TypedDict

# A glyph is identified by its lowercase name, such as "live-again".
Glyph = str


class Category(TypedDict):
    """A named group of glyphs, shown as one section of a listing page."""
    desc: str                  # heading, such as "Bowtie" or "4 segments"
    glyphs: list[list[Glyph]]  # each inner list is shown as one line


GLYPHS: list[Glyph] = """
    abandon
    accept
    adapt
    advance
    after
    again
    all
    answer
    attack
    avoid
    balance
    barrier
    before
    begin
    body
    breathe
    capture
    change
    chaos
    civilization
    clear
    clear-all
    collective
    complex
    conflict
    consequence
    contemplate
    contract
    courage
    create
    creativity
    danger
    data
    death
    defend
    destination
    destiny
    destroy
    deteriorate
    die
    difficult
    discover
    distance
    easy
    end
    enlightened
    enlightenment
    equal
    escape
    evolution
    failure
    fear
    field
    follow
    forget
    future
    gain
    grow
    harm
    harmony
    have
    help
    hide
    human
    i
    idea
    ignore
    imperfect
    improve
    impure
    individual
    inside
    intelligence
    interrupt
    journey
    key
    knowledge
    lead
    legacy
    less
    liberate
    lie
    link
    live
    live-again
    lose
    love
    me
    message
    mind
    more
    mystery
    nature
    nemesis
    new
    not
    nourish
    now
    nzeer
    old
    open
    open-all
    osiris
    outside
    past
    path
    peace
    perfection
    perspective
    portal
    potential
    presence
    present
    progress
    pure
    pursue
    question
    react
    rebel
    recharge
    reduce
    refresh
    repair
    repeat
    resistance
    restraint
    retreat
    safety
    save
    search
    see
    seek
    self
    separate
    shapers
    share
    shield
    simple
    soul
    speed
    stability
    star
    stay
    strong
    struggle
    success
    sustain
    technology
    them
    thought
    toast
    toasty
    together
    truth
    unbounded
    us
    use
    victory
    want
    war
    we
    weak
    worth
    xm
    you
    your
""".split()

# Glyphs that have the same shape
HOMOGRAPHS: list[list[Glyph]] = [
    ["accept", "open"],
    ["balance", "perfection"],
    ["breathe", "live"],
    ["collective", "shapers"],
    ["enlightened", "enlightenment"],
    ["die", "death"],
    ["evolution", "progress", "success"],
    ["harmony", "peace"],
    ["i", "me"],
    ["not", "inside"],
    ["now", "present"],
    ["outside", "distance"],
    ["reduce", "contract"],
    ["repair", "recharge"],
    ["repeat", "again"],
    ["thought", "idea", "creativity"],
    ["toast", "toasty"],
    ["seek", "search"],
    ["self", "individual"],
    ["stability", "stay"],
    ["struggle", "resistance"],
    ["us", "we"],
    ["war", "attack"],
    ["you", "your"],
]

# Glyphs with opposite meanings. Either side can be one glyph or a list.
ANTONYMS: list[list[Glyph | list[Glyph]]] = [
    ["abandon", "restraint"],
    ["begin", "end"],
    ["before", "after"],
    ["peace", "war"],
    ["attack", "defend"],
    ["advance", "retreat"],
    ["question", "answer"],
    ["path", "barrier"],
    ["live", "die"],
    ["capture", "liberate"],
    ["collective", "self"],
    ["complex", "simple"],
    ["courage", "fear"],
    ["create", "destroy"],
    [["i", "me"], "you"],
    ["improve", "deteriorate"],
    ["interrupt", "sustain"],
    ["easy", "difficult"],
    ["grow", ["contract", "reduce"]],
    ["outside", "inside"],
    [["enlightened", "enlightenment"], "resistance"],
    ["success", "failure"],
    ["lead", "follow"],
    ["past", "future"],
    ["gain", "lose"],
    ["pure", "impure"],
    ["mind", "soul"],
    ["less", "more"],
    ["civilization", "nature"],
    ["old", "new"],
    ["them", ["us", "we"]],
    ["truth", "lie"],
    ["weak", "strong"],
]

# Glyphs sorted by shape
SHAPE_TYPES: dict[str, Category] = {
    "line": {
        "desc": "Linear",
        "glyphs": [
            ["clear", "advance", "retreat", "create", "destroy", "link"],
            ["simple", "see", "gain", "lose", "forget", "ignore"],
        ],
    },

    "polygonal": {
        "desc": "Polygonal",
        "glyphs": [
            ["accept", "after", "before", "open", "nourish", "repair", "recharge", "field"],
            ["i", "me", "you", "your"],
            ["mind", "body", "soul", "end"],
            ["strong", "victory", "knowledge", "human", "xm", "all", "shield", "toast", "toasty", "love"],
        ],
    },

    "horseshoe": {
        "desc": "Horseshoe",
        "glyphs": [
            ["past", "present", "now", "equal", "future"],
            ["safety", "stability", "stay"],
            ["discover", "potential", "have", "begin", "share"],
            ["legacy"],
        ],
    },

    "hook": {
        "desc": "Hook",
        "glyphs": [
            ["adapt", "save", "weak", "answer", "fear", "courage"],
            ["danger", "question", "escape", "help", "intelligence"],
            ["capture", "liberate", "lead", "live-again"],
            ["speed"],
        ],
    },

    "em": {
        "desc": "M-shaped",
        "glyphs": [
            ["again", "repeat", "avoid", "worth"],
        ],
    },

    "en": {
        "desc": "N-shaped",
        "glyphs": [
            ["data", "message", "rebel"],
            ["change", "complex", "pursue", "want"],
            ["evolution", "progress", "success", "failure", "follow"],
        ],
    },

    "vee": {
        "desc": "V-shaped",
        "glyphs": [
            ["attack", "war", "defend"],
            ["live", "breathe", "die", "death", "self", "individual"],
            ["more", "less", "old", "new", "inside", "not"],
            ["grow", "reduce", "contract"],
            ["distance", "outside", "path", "barrier", "destination", "easy"],
            ["deteriorate", "improve", "react", "use"],
            ["abandon", "restraint", "them", "us", "we"],
        ],
    },

    "wand": {
        "desc": "Wand",
        "glyphs": [
            ["balance", "perfection", "harm"],
            ["impure", "pure", "imperfect", "together"],
            ["key", "nzeer"],
        ],
    },

    "spiral": {
        "desc": "Spiral",
        "glyphs": [
            ["search", "seek", "contemplate", "enlightened", "enlightenment", "unbounded"],
        ],
    },

    "bowtie": {
        "desc": "Bowtie",
        "glyphs": [
            ["truth", "lie", "peace", "harmony"],
            ["portal", "creativity", "idea", "thought"],
            ["nemesis", "refresh"],
        ],
    },

    "complex": {
        "desc": "Complex",
        "glyphs": [
            ["chaos", "journey", "hide", "legacy"],
            ["shapers", "collective", "civilization", "nature", "conflict"],
            ["interrupt", "mystery", "sustain"],
            ["consequence", "difficult", "intelligence", "technology"],
            ["nzeer", "perspective", "presence"],
            ["separate", "destiny", "resistance", "struggle"],
            ["star", "osiris"],
        ],
    },

    "compound": {
        "desc": "Compound",
        "glyphs": [["clear-all", "open-all", "interrupt", "live-again"]],
    },
}

# Glyphs by number of segments. Only one glyph from each set of homographs needs
# to be listed; the others are filled in automatically.
SEGMENTS: dict[int, list[Glyph]] = {
    1: ["forget", "gain", "ignore", "link", "lose", "see", "simple"],
    2: [
        "advance", "clear", "distance", "outside", "destination", "grow", "inside",
        "less", "more", "new", "old", "reduce", "retreat", "self", "them", "us",
        "use",
    ],
    3: [
        "adapt", "answer", "barrier", "begin", "body", "change", "complex", "courage",
        "danger", "deteriorate", "discover", "easy", "equal", "failure", "fear",
        "follow", "future", "have", "i", "improve", "open", "past", "path", "present",
        "pursue", "question", "safety", "save", "stay", "success", "want", "weak",
        "you",
    ],
    4: [
        "attack", "avoid", "consequence", "create", "data", "defend", "destroy", "die",
        "difficult", "escape", "help", "hide", "impure", "knowledge", "lead", "live",
        "message", "mind", "nourish", "potential", "pure", "react", "repair", "search",
        "seek", "share", "soul", "strong", "victory", "worth",
    ],
    5: [
        "abandon", "after", "again", "before", "capture", "civilization", "conflict",
        "destiny", "end", "field", "human", "intelligence", "liberate", "lie",
        "live-again", "mystery", "nature", "rebel", "resistance", "restraint",
        "together", "xm",
    ],
    6: [
        "all", "collective", "harm", "journey", "nzeer", "separate", "shapers",
        "shield", "speed", "toast", "toasty", "truth",
    ],
    7: [
        "chaos", "contemplate", "enlightened", "enlightenment", "interrupt", "key",
        "perfection", "presence", "sustain", "technology",
    ],
    8: [
        "clear-all", "idea", "legacy", "love", "osiris", "peace", "perspective",
        "portal",
    ],
    9: ["open-all"],
    10: ["nemesis", "refresh", "star", "unbounded"],
}

# Glyphs only seen alone, as a single-glyph phrase
SINGLETONS: list[Glyph] = [
    "contract",
    "i",
    "me",
    "individual",
    "reduce",
]

# Glyphs never seen in the wild
UNSEEN: list[Glyph] = [
    "i",
    "me",
]

# Names that can't be derived from the glyph's identifier
DISPLAY_NAMES: dict[Glyph, str] = {
    "nzeer": "N'Zeer",
}
