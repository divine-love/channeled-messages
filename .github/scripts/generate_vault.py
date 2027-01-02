#!/usr/bin/env python3
"""
generate_vault.py - build a derived Obsidian vault from the archive.

The repository stays canonical; this emits a disposable, regenerable vault
in ./obsidian-vault/ (add that folder to .gitignore). Never edit the vault
by hand - rerun this script after commits instead.

What it builds:
  Messages/<year>/<month>/<YYYY-MM-DD Message Title>.md   one note per
      message, mirroring the repository's year/month folders and FILENAMED
      DATE-FIRST so the file explorer sorts chronologically. The human
      title lives in the `title` property; install the community plugin
      "Front Matter Title" with ONLY its Graph feature enabled and the
      graph displays titles while the explorer keeps dated names.
      Wikilinks already display titles via aliases. (The message_id is
      preserved as a property and in the note body):
      - STRUCTURED PROPERTIES mirroring the archive schema: the original
        field names and values (message_id, date, spirit, medium, location,
        message_type, primary_subject, secondary_subjects, keywords,
        collections, essential_teachings, chains, mentions), with wikilinks
        inside properties wherever a hub page exists - so the metadata is
        searchable per-field ( ["primary_subject":Mind] ), browsable, and
        feeds the graph, without collapsing anything into tags
      - title property and alias so wikilinks display the human title
      - excerpt as an epigraph above the text (the spirit's own words as
        the threshold; the door stays on browse surfaces, not here), then
        the message's own note, when it has one (any message_id in it becomes
        a link shown by that message's title), then the full message text,
        then the description as an afterword, related-message wikilinks,
        chain wikilinks, and "Questions this
        message answers" (full-text searchable)
  Find Your Way/                    the index pages, gathered in one folder
      so the site menu shows them as one group: Browse, Subjects Index,
      Threads Index, Essential Teachings Index, Spirits Index, Mediums
      Index, Gatherings Index and Prayers
  Find Your Way/Subjects Index.md   the full subjects.yml hierarchy as a
      linked tree - the taxonomy browser, replacing the old nested tags
  Threads/<Display Title>.md        one hub per minted thread (the site
      calls the chains "threads"): theme, argument, a
      structural-health line (member count, missing Foundation/anchor),
      then members grouped in role-section
      order (Foundation first), chronological within each section, anchors
      marked (anchor). Each member carries the curator's EVIDENCE PROSE from
      the chains log - the facet claimed, the quoted passage, the fence - plus
      the log line number to edit at the source. Witness- and sighting-level
      NOTEs are listed at the foot rather than discarded.
  Home.md and the curator's other pages   Home is built from
      .github/assets/home.md. Every .md file in .github/assets/pages/ becomes
      a page of its own at the top level of the vault, named for its first
      heading (Begin Here, How This Archive Is Organized). In all of them,
      @spirit[...], @medium[...] and @collection[...] become links to the
      matching hub, @message[message_id] becomes a link shown by the
      message's title, @door[message_id] becomes that message's door, and
      {messages}, {subjects}, {chains} and {questions} become the current
      counts.
  Threads (working)/<Display Title>.md   the curator's mirror of each hub,
      NOT published. It adds the curatorial asides and the log file and line
      of every record. Under each record, on both the published hub and the
      mirror, an "In context" fold-out shows the paragraph each quoted
      passage comes from, with the quoted words highlighted. On the published
      hub the fold-out is closed until the reader opens it, and it ends with
      an invitation to read the whole message. Every link still goes to a
      whole message, never to a passage (the unit of linking is the whole
      message), and nothing is added to the message notes for this.
  Find Your Way/Threads Index.md    the minted threads in the groups set by
      CHAIN_GROUPS, each with the argument it traces; holding-pen
      candidates are left off until they are minted
  Gatherings/<Name>.md              one page per gathering, listing its
      messages by date, with a description from GATHERING_DESCRIPTIONS
  Find Your Way/Spirits Index.md, Mediums Index.md, Gatherings Index.md
      one alphabetical list each, linking every spirit, medium and gathering
  Find Your Way/Prayers.md          the Prayer for Divine Love pages, then
      every spirit-given prayer in content/practices, by date, each linked
      to its own page
  Subjects/<Name>.md, Spirits/<Display Name>.md, Collections/<Name>.md
      category hub pages, FILENAMED BY DISPLAY NAME so the explorer,
      graph, and quick switcher read in human language (no plugin needed
      for hubs; spirit and chain hubs carry their id/slug as an alias).
      Each lists its member messages (filter these out of the graph
      with  -path:"Subjects"  etc. if the hubs dominate)
  Ask the Archive.md                every question in the archive, grouped
      by top-level subject category, each linking to its answering message
  Books/, Practices/, Talks/        carried verbatim from content/, each as
      its own top-level folder, internal structure preserved (see
      CONTENT_MIRROR)
  Browse.md                         the browse page, carried to the top
      level of the vault as a standalone note (see CONTENT_PAGES)
  Home.md                           dashboard with counts and entry points

Run from the repo root:
    python .github/scripts/generate_vault.py
Then open ./obsidian-vault/ as a vault in Obsidian.

Search behaviour: Obsidian's search matches question text inside notes, so
a seeker typing words from a real question ("responsible for people who
reject") lands on the message that answers it. The Ask the Archive index
gives the same corpus as a browsable list; it is still built, but the curator
has hidden it from the site's navigation and the home page no longer links
to it, since a list of every question is too long to be useful.
"""

import re
import sys
import shutil
import yaml
from pathlib import Path
from collections import defaultdict

# ---------------------------------------------------------------------------
# Home page prose
#
# The published front page. Edit freely: this is plain Markdown, and the only
# machinery is {messages}, {subjects}, {chains} and {questions}, which are
# filled in at build time so no count on the page can go stale. Because
# str.format() is used, a literal brace in the prose must be doubled ({{ }}).
# ---------------------------------------------------------------------------

HOME_INTRO = """# The Divine Love Messages Archive

Within the human soul is a longing that nothing in this world satisfies. It
stirs in silence and stillness, a poignant reminder that there is more to life
than what the material world gives us. If that longing has brought you here,
you are in good company. Seekers in every age have felt it, and many
understood that the desire of the soul was never meant to be answered by the
world at all.

A longing sincerely felt is already a prayer, and the soul's sincere longing
for God's Love is always answered. His response is the path that opens before
you. It leads inward first, into a territory we forgot to explore, into the
beauty and glory of the soul. The road becomes a journey of discovery, rich in
miracles and wonders, in truths given as the soul is ready to receive them,
and in the love of God. We come to know God, not as a theory the mind works
out, but as a living, loving Presence, and in that same light we come to know
our true selves, perhaps for the very first time. Step by step, the road leads
home, to at-onement with our Heavenly Father.

The messages gathered here are an invitation to begin. They come from spirits
who once walked this earth. They speak of God, of the soul, of prayer and
healing, of truth and error, of faith and service, and of love. This archive
holds {messages} messages, each catalogued so that it may be found by the
seeker, the teacher, the minister, the historian, the translator, and anyone
whose soul is searching for something more. They are best read slowly, the
way one reads a letter from someone who loves you.

Most of these messages have come through @medium[Al Fike], a spiritual
teacher, author, and ordained minister with the Foundation Church of Divine
Truth, and co-founder of the Divine Love Sanctuary Foundation. Al has given
his life to this work. Others have received messages as well, and that circle
continues to widen. You can learn more at
[divinelovesanctuary.com](https://divinelovesanctuary.com/).
"""

ET_INDEX_INTRO = """
Some messages state the central teaching so plainly that they carry the whole
of it. These are those messages, gathered under the teaching each one carries.
If you are new here and want the heart of the archive without working up to
it, this is the page to read.
"""

HOME_SECTIONS = [
    ("What Is Divine Love", """
Divine Love is the Essence of God Himself. It is not an idea to be grasped or
a feeling to be summoned, but a living gift, and God longs to give it to every
soul.

It differs from the natural, human love we are born with. Natural love is
beautiful and real, a gift of God to every soul, yet it can reach only as far
as the soul's own capacity allows. Divine Love is infinitely more: God's own
nature, flowing into the soul in answer to sincere prayer and honest longing,
finding lodgment there, and changing the soul from within.

This is what @spirit[Jesus] came to teach. Not doctrines or religion, but how
to cultivate a living relationship with God through asking for and receiving
the inflowing of God's Love into the depths of the soul. The messages gathered
here carry that teaching forward, given by Jesus and many Celestial spirits
who walk with him.

God answers according to the depth of our desire, so the more truly we call to
Him from the soul, rather than from the mind or out of habit, the more deeply
His Love comes.

As His Love enters, a transformation begins that the messages call the New
Birth. The soul awakens. Little by little it is made new, drawing nearer to
at-onement with God, its Creator and its eternal Source. Old wounds begin to
heal, burdens long carried grow lighter, and gifts we never knew were within
us begin to open.
"""),

    ("Where to start", """
There is no wrong way in. But if you are standing at the threshold, wondering
which way to turn, here are three paths to begin your journey.

If you would rather feel your way through the archive than study your way
through it, open [[Browse|Browse All Messages]]. It is a wide table and reads
best on a larger screen. Every message is listed there beside its "door," a
single line that points toward where that message leads. The word is
@spirit[Augustine]'s: hidden within each lesson, he said, is a great door to
growing your souls and making yourselves a clearer channel of Love in the
world. Seeking out that door in each message, and setting it down in a single
line, is how the browse index came to be. Read through the list slowly and
prayerfully, and when something stirs your soul, follow it. That pull is worth
trusting. It is often the soul recognizing a truth long before the mind has
caught up.

If you arrived carrying a question, begin typing it in the search bar, in the
words you would use if you were asking a trusted friend sitting quietly beside
you. Every message carries the questions it answers, so the search will lead
you to them.

And if you long for the heart of the archive, turn to the
[[Essential Teachings Index|Essential Teachings]]. These are the messages I
would place in your hands if you had only an hour and wished to understand
what this is all about. If you read nothing else here, read those.
"""),

    ("What you will find here", """
**Messages** are the archive itself, {messages} of them, each carefully
catalogued with its date, the spirit who gave it, the medium who received it,
the place where it was given, and the subjects it touches.

**Spirits** holds a page for each spirit who has spoken here, gathering what
is known of their lives in their own words. Everything on those pages is drawn
from the messages themselves, not from history books, so where the record is
silent, the page keeps that silence too.

**Mediums** does the same for those who have received the messages, beginning
with @medium[Al Fike].

**Subjects** allows a single theme to be traced across the years and through
many voices. There are {subjects} of them, arranged in categories; begin at
[[Subjects Index]].

**Collections** gathers messages that belong together: @collection[Jesus Speaks],
@collection[The Saints & Apostles Speak|The Saints & Apostles Speak],
@collection[Two Paths], @collection[Healing Path], @collection[Mind & Soul],
@collection[Service & Mission], @collection[Letters from History],
@collection[Awakening Humanity], and @collection[Prism of the Soul].

**Chains** is the newest layer, and is still being built. A chain follows a
single teaching through the archive, from message to message and spirit to
spirit, showing how it is laid down, deepened, questioned, seen anew, and at
last brought to rest. Many of these teachings depart from what religious and
spiritual traditions have long held, and the chains allow the messages to make
their case in their own words, often across many years and through many
different voices.
"""),

    ("Who speaks here", """
They introduce themselves by name, and the names are not small ones.
@spirit[Jesus] is here, along with many who walked beside him in his earthly
life: Mary his mother, John the Beloved, Andrew, Peter, James, Matthew, Luke,
and Mark.

Others come from far beyond that circle. @spirit[Augustine] returns again and
again to teach. Confucius. Francis of Assisi. Moses, Isaiah, and Solomon.
Yogananda, Martin Luther, and Gandhi, along with others who were known in
their own centuries and have since found their way to this path.

And then there are those whose names the world never knew. Goldie, who arrives
when a room has grown too solemn and reminds everyone to laugh. Faith Nyquist.
Alec Gaunt. Seretta Kem. Keea Atta Kem. Some of the most moving messages in
this archive come from them, and I would not trade a single one for a more
famous name.

One thing is worth knowing before you read far. These spirits do not always
agree with the traditions built around their names, and several return
expressly to set the record straight. @spirit[Solomon] comes to say that the
wisdom he was celebrated for was mistaken. @spirit[Martin Luther] comes to say
he has since released much of what he spent his life fighting for. If you hope
these messages will confirm what you were raised to believe, they may surprise
you. They surprised me.
"""),

    ("Praying together", """
The Divine Love prayer circles are the living, beating heart of all this.
Souls gather in prayer, asking for the inflowing of God's Love, and that is
very nearly the whole of it. The circles are open to anyone, and nothing need
be prepared beforehand except the longing itself, which you almost certainly
carry already, or you would not have read this far.

Come and pray with us: [divinelovesanctuary.com](https://divinelovesanctuary.com/).
"""),
]

ROOT = Path(".")
CONTENT_DIR = ROOT / "content"
MESSAGES_DIR = CONTENT_DIR / "messages"

# Content folders carried into the vault verbatim, as their own top-level
# folders: {source directory under content/: vault folder name}. Messages,
# collections and essential teachings are deliberately absent, since the
# script builds richer notes for those; templates are scaffolding, not
# archive content. Add a pair here to carry a new folder across.
CONTENT_MIRROR = {
    "books": "Books",
    "practices": "Practices",
    "talks": "Talks",
}

# A short description shown at the top of a gathering's page, keyed by the
# gathering name exactly as it is written in the message files. A gathering
# with no entry here still gets its page, with just its list of messages.
GATHERING_DESCRIPTIONS = {
    "Direct Voice": (
        "Messages received while the Direct Voice circle sits together, "
        "praying for the physical manifestation of celestial spirits in the "
        "world."
    ),
}

# The public site calls the chains "threads", and gathers its index pages in
# one folder that shows in the site menu as a single group. The repository's
# own names (chains-log.md, chains-threads.md, the validator) are unchanged.
THREADS_DIR = "Threads"
THREADS_WORK_DIR = "Threads (working)"
FIND_DIR = "Find Your Way"
# Pages and folders earlier versions of this script wrote, removed on every
# run so a renamed or moved page does not linger in the vault or on the site.
RETIRED_FILES = ["Subjects Index.md", "Chains Index.md",
                 "Essential Teachings Index.md", "Spirits Index.md",
                 "Mediums Index.md", "Gatherings Index.md", "Prayers.md",
                 "Browse.md"]
RETIRED_DIRS = ["Chains", "Chains (working)"]

# The groups on the Threads Index page, in the order they are shown, each with
# the minted threads it holds (by slug). A minted thread not listed here is
# shown under "Other chains" at the end, so a new thread is never left out.
CHAIN_GROUPS = [
    ("The Divine Love and the two paths", [
        "two-paths", "divine-love-without-knowing", "pentecost",
        "redemption-universal", "the-fall", "comfort-dulls-longing",
        "short-life-long-road",
        "reincarnation-progression", "death-transition",
        "your-soul-brought-you-here", "god-longs-for-you"]),
    ("Prayer", [
        "prayer-soul-longing", "prayer-changes-world-conditions",
        "earth-conditions-and-prayer", "a-circle-teaches-spirits-too",
        "lattice-of-light", "go-to-god-yourself"]),
    ("The soul's transformation", [
        "soul-expiation", "mind-vs-soul", "soul-faculties",
        "knowing-your-own-soul", "self-love-foundation", "judgment-to-love",
        "incremental-journey", "challenges-as-blessings",
        "fear-of-full-immersion", "sensitive-souls-redemptive",
        "armour-of-the-world", "simplicity-of-the-path",
        "affect-as-soul-marker", "love-the-greatest-influence",
        "a-broken-heart-can-open", "love-ends-loneliness",
        "welcoming-change", "soul-at-work-in-sleep",
        "gratitude-opens-the-soul", "laughter-opens-the-soul",
        "the-journey-never-ends"]),
    ("Free will and God's plan", [
        "free-will-and-self-responsibility", "free-will-and-gods-plan",
        "guidance-as-seed", "provision-for-service", "soul-purpose-emergence",
        "you-chose-this-before-birth",
        "desire-shapes-a-life", "letting-go-of-control",
        "angels-walk-with-you"]),
    ("Serving in the world", [
        "bell-toll-instrumentality", "healing-channel", "divine-love-healing",
        "speaking-the-truth", "vanguards-of-change", "preparation-to-be-a-rock",
        "divine-love-mediumship", "the-gift-and-the-channel",
        "opposition-to-the-light-worker",
        "spiritual-fellowship", "portals", "prayer-makes-a-place-holy",
        "a-time-apart",
        "in-the-world-not-of-it", "god-uses-you-unseen",
        "giving-fills-the-giver", "love-in-everyday-work",
        "humility-is-strength", "one-soul-at-a-time",
        "small-efforts-great-blessings", "learning-to-be-an-angel"]),
    ("Truth, tradition and the world's future", [
        "who-jesus-was", "religious-error", "conduit-not-scripture",
        "conditions-of-a-people", "earth-changes", "world-in-harmony-with-gods-laws",
        "change-begins-with-children", "love-embraces-differences",
        "humanity-is-waking"]),
]

# Standalone pages copied to the top level of the vault, rather than into a
# folder: {source path under content/: vault filename}. content/browse.md is
# written by generate_browse.py, so run that first if the browse page is
# stale.
CONTENT_PAGES = {
    "browse.md": f"{FIND_DIR}/Browse.md",
}

# Files copied verbatim to the vault root: {source path in the repo: vault
# filename}. Obsidian Publish loads publish.css and publish.js from the vault
# root, but obsidian-vault/ is gitignored, so the real copy lives in the
# repository and is placed on every run.
# The Home page prose. Edit this file, not the fallback constants below: a new
# version of this script will overwrite the constants but never the file.
HOME_SOURCE = ".github/assets/home.md"

# Other standalone pages written by the curator, such as "Begin Here". Every
# .md file in this folder becomes a page at the top level of the vault, named
# for its first heading ("# Begin Here" becomes Begin Here.md). The prose may
# use the same markers as the Home page, plus @message[...] and @door[...].
# To add a page, add a file; to remove one, delete the file.
PAGES_SOURCE = ".github/assets/pages"
# The vault remembers which pages it wrote last time, so a page whose source
# file has been deleted is cleared away on the next run.
PAGES_MANIFEST = ".generated-pages"

VAULT_ROOT_FILES = {
    ".github/assets/publish.css": "publish.css",
}
SUBJECTS_PATH = ROOT / "metadata" / "subjects.yml"
SPIRITS_DIR = ROOT / "spirits"
MEDIUMS_DIR = ROOT / "mediums"
GEN_COLLECTIONS = ROOT / ".github" / "scripts" / "generate_collections.py"
GEN_ET = ROOT / ".github" / "scripts" / "generate_essential_teachings.py"
# The chains layer is kept in split files (the log by year, the rosters by
# thread) and read through chains_io.py, which sits beside this script.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chains_io  # noqa: E402
CHAINS_LOG = chains_io.LOG_DOOR          # the log's rules; entries are in
                                         # metadata/chains-log/, by year
CHAINS_THREADS = chains_io.THREADS_DOOR  # holds the registry table
VAULT = ROOT / "obsidian-vault"

ROLE_ORDER = ["Foundation", "Elaboration", "Objection-removed", "Reframe",
              "Testimony", "Chrysalis", "Capstone"]


def slug(text):
    """Tag-safe slug: lowercase, & -> and, spaces -> hyphens."""
    t = text.lower().replace("&", "and")
    t = re.sub(r"[^a-z0-9]+", "-", t)
    return t.strip("-")


def filename(title):
    """
    Filesystem-safe note name from a message title, preserving human
    readability. Strips characters illegal in filenames on Windows and macOS
    (asterisk, quote, backslash, slash, angle brackets, colon, pipe, question
    mark), drops the curator asterisk, and collapses whitespace.
    """
    name = title.strip().rstrip("*").strip()
    name = name.replace("/", "-").replace("\\", "-").replace(":", " -")
    name = re.sub(r'[*"<>|?]', "", name)
    name = re.sub(r"\s+", " ", name).strip(" .")
    return name or "Untitled"


def load_front_matter(path):
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        return None, None
    end = raw.find("\n---", 3)
    if end == -1:
        return None, None
    fm = yaml.safe_load(raw[3:end])
    body = raw[end + 4:].lstrip("\n")
    return fm, body


def load_profiles(directory):
    """spirits/*.yml or mediums/*.yml -> {file_stem: {display, aliases,
    description, notes}}. Field names vary slightly across files, so read
    the likely keys defensively."""
    profiles = {}
    if not directory.exists():
        return profiles
    for p in sorted(directory.glob("*.yml")):
        try:
            d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        display = d.get("name") or d.get("spirit_name") or d.get("medium_name") \
            or d.get("display_name") or p.stem.replace("-", " ").title()
        desc = d.get("description") or d.get("spirit_description") \
            or d.get("medium_description") or d.get("bio") or ""
        aliases = d.get("aliases") or d.get("spirit_aliases") \
            or d.get("medium_aliases") or []
        notes = d.get("notes") or d.get("spirit_notes") \
            or d.get("medium_notes") or ""
        profiles[p.stem] = {"display": display, "aliases": aliases,
                            "description": str(desc).strip(),
                            "notes": str(notes).strip()}
    return profiles


def load_definitions_from_generator(script_path):
    """
    The collection / essential-teaching definitions are the single source of
    truth inside the generator scripts (generate_collections.py,
    generate_essential_teachings.py) as a module-level DESCRIPTIONS dict.
    Import the script in isolation and read that dict, so the vault always
    matches exactly what the site's own browse pages use. Returns {name: text}.
    """
    if not script_path.exists():
        return {}
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location(
            f"_gen_{script_path.stem}", script_path)
        mod = importlib.util.module_from_spec(spec)
        # These scripts guard execution behind __main__, so importing is safe.
        spec.loader.exec_module(mod)
        desc = getattr(mod, "DESCRIPTIONS", {}) or {}
        return {k: " ".join(str(v).split()) for k, v in desc.items()}
    except Exception as e:
        print(f"  (could not read definitions from {script_path.name}: {e})")
        return {}


def load_subject_definitions():
    """{name: definition} plus {parent: [children]} from subjects.yml."""
    data = yaml.safe_load(SUBJECTS_PATH.read_text(encoding="utf-8"))
    defs, children = {}, {}
    for cat in data.get("main_categories", []):
        defs[cat["name"]] = str(cat.get("definition") or "").strip()
        kids = [s["name"] for s in cat.get("subcategories", []) or []]
        children[cat["name"]] = kids
        for sub in cat.get("subcategories", []) or []:
            defs[sub["name"]] = str(sub.get("definition") or "").strip()
    return defs, children


def load_subject_hierarchy():
    """Return {subject_name: parent_name_or_None}."""
    data = yaml.safe_load(SUBJECTS_PATH.read_text(encoding="utf-8"))
    parents = {}
    for cat in data.get("main_categories", []):
        parents[cat["name"]] = None
        for sub in cat.get("subcategories", []) or []:
            parents[sub["name"]] = cat["name"]
    return parents


def parse_chain_registry():
    """From chains-threads.md registry table: {slug: (theme, argument)}."""
    reg = {}
    if not CHAINS_THREADS.exists():
        return reg
    for line in CHAINS_THREADS.read_text(encoding="utf-8").splitlines():
        if line.startswith("| `"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 3:
                reg[cells[0].strip("`")] = (cells[1], cells[2])
    return reg


def parse_holding_pen_slugs():
    """From chains-threads.md: the slugs of the holding-pen candidates."""
    slugs = set()
    if not CHAINS_THREADS.exists():
        return slugs
    in_pen = False
    for line in CHAINS_THREADS.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            in_pen = line.startswith("# Holding pen")
            continue
        m = re.match(r"- `([a-z0-9-]+)`", line)
        if in_pen and m:
            slugs.add(m.group(1))
    return slugs


def _clean_evidence(text):
    """
    Tidy the prose that follows a member line's **[Role]** marker so it reads
    as a sentence in the hub: drop the leading separator colon, collapse the
    hard-wrapped continuation whitespace, and trim.
    """
    t = re.sub(r"^\s*:\s*", "", text or "")
    return re.sub(r"\s+", " ", t).strip()


PRIVATE_MARKER = " -- "


def split_evidence(text):
    """
    Split a log entry's prose into (public, private) at the ' -- ' marker.

    Everything before the marker is reader-facing and appears on the
    published chain hubs. Everything after it is curatorial: demote-if
    conditions, judgment calls addressed to the curator, notes about what an
    earlier pass missed. That half is parsed and kept, but written only to
    the working mirror, which is excluded from Obsidian Publish.

    An entry with no marker is entirely public, so the convention costs
    nothing on entries that do not need it.
    """
    if not text:
        return "", ""
    head, sep, tail = text.partition(PRIVATE_MARKER)
    return head.strip(), tail.strip() if sep else ""


def open_capital(text):
    """
    Capitalize the opening letter of an entry's public prose.

    Log entries are often written as continuations of the role marker
    ("maps the two paths onto the two minds..."), which reads fine in the
    log but looks like a fragment once the prose stands on its own in a
    published hub. Left alone when the entry opens with a code span (a
    slug) or with quoted words from a message, since altering either would
    misrepresent it.
    """
    if not text:
        return text
    first = text[0]
    if first in "`\"'\u201c\u2018[(" or not first.isalpha():
        return text
    return first.upper() + text[1:]


def unwrap_paragraphs(text):
    """
    Join soft-wrapped lines so each paragraph is a single line.

    The Home prose is hard-wrapped in this file to keep it editable, but
    Obsidian renders a single newline as a visible line break, so wrapped
    prose arrives on the page ragged, and worst where a line happens to
    begin with a wikilink. Blank lines (paragraph breaks), headings, list
    items, block quotes and horizontal rules are left alone.
    """
    out, buf = [], []

    def flush():
        if buf:
            out.append(" ".join(buf))
            buf.clear()

    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            flush()
            out.append("")
        elif stripped[0] in "#->|" or stripped[:2] in ("- ", "* ") or \
                re.match(r"\d+\. ", stripped):
            flush()
            out.append(line)
        else:
            buf.append(stripped)
    flush()
    return "\n".join(out)


HOME_LINK_RE = re.compile(r"@(spirit|medium|collection|message|door)\[([^\]]+)\]")

# Filled in main(): message_id -> wikilink showing the message's title, and
# message_id -> the message's door. They let the curator's pages point at a
# message by its id, so a title or a door changed in the message file is
# picked up on the next build without touching the page.
MESSAGE_LINKS = {}
MESSAGE_DOORS = {}
PAGE_COUNT_RE = re.compile(r"\{(messages|subjects|chains|questions)\}")


def resolve_home_links(text, resolve):
    """
    Turn @spirit[...], @medium[...] and @collection[...] markers in the Home
    prose into wikilinks. @message[message_id] becomes a link to that message
    shown by its title, and @door[message_id] becomes that message's door.

    The prose names people by whatever form reads best in a sentence ("Mary
    his mother", "Keea Atta Kem"), while the hub notes are named from the
    profile files. Rather than hardcoding note names into the prose, each
    marker is resolved at build time against the same name and alias maps
    used elsewhere. A name with no hub behind it falls back to plain text,
    so the page never carries a dead link and never has to be kept in sync
    by hand.
    """
    def repl(m):
        kind, label = m.group(1), m.group(2)
        if kind == "message":
            mid = label.strip()
            if mid not in MESSAGE_LINKS:
                print(f"NOTE: @message[{mid}] names a message that is not in "
                      f"the archive; left as plain text.")
            return MESSAGE_LINKS.get(mid, mid)
        if kind == "door":
            mid = label.strip()
            if not MESSAGE_DOORS.get(mid):
                print(f"NOTE: @door[{mid}] has no door to show; left blank.")
            return MESSAGE_DOORS.get(mid, "")
        # An explicit "Label|Lookup" gives the sentence one form and the
        # resolver another, e.g. @spirit[Mary his mother|Mary].
        display, _, lookup = label.partition("|")
        note = resolve(kind, (lookup or display).strip())
        return f"[[{note}|{display.strip()}]]" if note else display.strip()
    return HOME_LINK_RE.sub(repl, text)


def parse_chain_memberships():
    """
    From the chains log (metadata/chains-log/, read in year order through
    chains_io): two products, both keyed by message_id.

      members[mid]  -> [(slug, role, is_anchor, evidence, log_line)]
      notes[mid]    -> [(slug, tier, evidence, log_line)]

    Member lines are the bold ones (- `slug` **[Role...]**) and are the only
    thing that feeds the graph and the role sections, unchanged from before.
    The record "- Read in full; joins no thread." marks a message that was
    read for chains and joins no thread; it matches neither shape below and
    is passed over, so it shows on no hub.

    NOTE lines (- NOTE (tier, `slug`): ...) are now captured too, so the
    witnesses and sightings that were previously discarded can be listed at
    the foot of each chain hub instead of being findable only by grepping
    the log.

    `evidence` is the curator's prose for that line: the facet claimed, the
    quoted passage, the fence, the demote-if condition. `log_line` is where
    the record lives, as (file name, 1-based line number) - for example
    ("2018.md", 142) - so a hub can point at the exact spot to edit when a
    correction is needed. log_ref() writes it out as 2018.md:142.

    Continuation lines (hard-wrapped, two-space indented) are folded into
    the entry they belong to, so the parser is indifferent to whether an
    entry was written on one line or wrapped across many.
    """
    members = defaultdict(list)
    notes = defaultdict(list)
    if not CHAINS_LOG.exists():
        return members, notes

    current_id = None
    pending = None          # ("member"|"note", target_list, index) to append to

    def flush_continuation(raw):
        """Append a wrapped continuation line to whatever entry is open."""
        if pending is None:
            return False
        kind, bucket, idx = pending
        row = list(bucket[idx])
        row[-2] = _clean_evidence(row[-2] + " " + raw)
        bucket[idx] = tuple(row)
        return True

    log = chains_io.load_log()
    for index, line in enumerate(log.lines):
        lineno = log.ref(index)
        # Heading format per schema.md: "### id | Title | date". re.match
        # ignores anything after the date as an unanchored suffix.
        # The log was migrated to pipes on 2026-07-19; legacy separator
        # support has been retired.
        h = re.match(r"### (\S+) \| .+ \| \d{4}-\d{2}-\d{2}", line)
        if h:
            current_id = h.group(1)
            pending = None
            continue

        m = re.match(r"- `([a-z0-9-]+)` \*\*\[([^\]]+)\]\*\*(.*)", line)
        if m and current_id:
            chain_slug = m.group(1)
            role = m.group(2).split()[0].split(";")[0].split(",")[0]
            role = role.replace("\u2014", "").strip() or "Elaboration"
            tail = m.group(2) + m.group(3)
            anchor = "presumptive anchor" in tail.lower() \
                     or "presumptive section anchor" in tail.lower() \
                     or "anchor upgraded" in tail.lower()
            members[current_id].append(
                (chain_slug, role, anchor, _clean_evidence(m.group(3)), lineno))
            pending = ("member", members[current_id], len(members[current_id]) - 1)
            continue

        # NOTE lines, three shapes seen in the log:
        #   - NOTE (witness, `slug`): prose      current convention
        #   - NOTE: prose mentioning `slug`      earlier entries
        #   - (holding, candidate `slug` ...)    parenthetical observations
        # The tier is read from the parenthetical when present; the slug is
        # taken from the parenthetical first, then from the prose. A note
        # with no slug anywhere is kept under "(general)" and reported by
        # the lint pass rather than silently dropped.
        n = re.match(r"- NOTE\s*\(([^)]*)\)\s*:?\s*(.*)", line) \
            or re.match(r"- NOTE\s*:\s*()(.*)", line) \
            or re.match(r"- \(([^)]*)\)\s*:?\s*(.*)", line)
        if n and current_id:
            inside, prose = n.group(1), n.group(2)
            s = re.search(r"`([a-z0-9-]+)`", inside) or \
                re.search(r"`([a-z0-9-]+)`", prose)
            note_slug = s.group(1) if s else "(general)"
            tier = (inside.split(",")[0].strip() if inside else "") or "note"
            notes[current_id].append(
                (note_slug, tier, _clean_evidence(prose or inside), lineno))
            pending = ("note", notes[current_id], len(notes[current_id]) - 1)
            continue

        if line.startswith("  ") and line.strip():
            flush_continuation(line.strip())
            continue

        if not line.strip():
            pending = None

    return members, notes


def log_ref(log_line):
    """('2018.md', 142) -> '2018.md:142', the pointer shown in the working mirror."""
    return f"{log_line[0]}:{log_line[1]}"


def wiki(msg_id, titles, notenames):
    """Link by note filename; display the human title."""
    name = notenames.get(msg_id, msg_id)
    title = titles.get(msg_id, msg_id)
    return f"[[{name}|{title}]]" if name != title else f"[[{name}]]"


MSGID_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2}-[a-z]{2}-[a-z][a-z0-9-]*)\b")

# Thread slugs written as code spans in chains log prose (`healing-channel`).
# Filled in main() with {slug: (hub note name, display title)} for every
# thread that has a hub, so linkify_ids can turn those spans into links.
CHAIN_LINKS = {}
SLUG_SPAN_RE = re.compile(r"`([a-z0-9]+(?:-[a-z0-9]+)*)`")


# ── Quotes in context ───────────────────────────────────────────────────────
# Under each record, a fold-out shows the paragraph each quoted passage comes
# from, with the quoted words highlighted, so a reader can see a quote in its
# setting and the curator can check that it says what the record claims. It
# is worked out fresh from the message text on every build, and nothing is
# added to the message notes. The published hub and the working mirror both
# carry it. On the published hub it is closed until opened and ends with an
# invitation to read the whole message, since the unit of linking is still
# the whole message: every link goes to a whole message, never to a passage.
# Quoted words that cannot be found are listed only in the working mirror.

QUOTED_RE = re.compile(r'"([^"]+)"')
ANY_QUOTE_MARK = "'\"\u2018\u2019\u201c\u201d"
ANY_DASH = "-\u2013\u2014"
_PARAGRAPHS = {}

# Names the log sets in quotation marks that are not quotations: subject,
# collection and essential-teaching names, and message titles. Filled in
# main(); quote_context leaves them alone.
KNOWN_NAMES = set()


def message_paragraphs(mid, messages):
    """A message's paragraphs, each on one line, in order."""
    if mid not in _PARAGRAPHS:
        body = messages[mid][1] if mid in messages else ""
        paras = [re.sub(r"\s+", " ", para).strip()
                 for para in re.split(r"\n\s*\n", body or "")]
        _PARAGRAPHS[mid] = [para for para in paras if para]
    return _PARAGRAPHS[mid]


def quoted_passages(evidence):
    """
    The quoted passages in a record's prose. A quote with an ellipsis is
    several passages; closing punctuation is dropped, since the log's
    sentence may end where the message's does not.
    """
    out = []
    for quote in QUOTED_RE.findall(evidence or ""):
        if quote.strip().strip(",.;:?!").strip() in KNOWN_NAMES:
            continue            # a name in quotation marks, not a quotation
        for part in re.split(r"\.\.\.|\u2026", quote):
            part = part.strip().strip(",.;:?!").strip()
            if len(part) >= 4:
                out.append(part)
    return out


def _passage_pattern(passage):
    """
    A pattern that finds a quoted passage in a message's text. Any run of
    white space matches any other, so a passage may cross a paragraph break.
    Any quotation mark matches any other, or none: the log writes a
    message's own inner double quotes as single ones, some messages use
    curly marks, and the log closes an inner quote where its own sentence
    ends even when the message's quotation runs on. Any dash matches any
    other, since the log writes a hyphen where a message has an en dash.
    The first letter matches in either case, since a log sentence may open
    a quote mid-sentence with a capital.
    """
    def piece(ch):
        if ch in ANY_QUOTE_MARK:
            return f"[{ANY_QUOTE_MARK}]?"
        if ch in ANY_DASH:
            return f"[{ANY_DASH}]"
        return re.escape(ch)

    words = []
    for word in passage.split():
        words.append("".join(piece(ch) for ch in word))
    pattern = r"\s+".join(words)
    first = passage[0]
    if first.isalpha():
        pattern = f"[{first.lower()}{first.upper()}]" + pattern[1:]
    return re.compile(pattern)


def find_passage(passage, paragraphs):
    """
    Where a passage first occurs: [(paragraph index, start, end)], one item
    for each paragraph it touches, or [] when it is not in the text.
    """
    found = _passage_pattern(passage).search("\n".join(paragraphs))
    if not found:
        return []
    hits, start = [], 0
    for index, para in enumerate(paragraphs):
        end = start + len(para)
        a, b = max(found.start(), start), min(found.end(), end)
        if a < b:
            hits.append((index, a - start, b - start))
        start = end + 1
    return hits


def highlight(para, spans):
    """The paragraph with each quoted span marked ==like this==."""
    merged = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    out, last = [], 0
    for a, b in merged:
        out += [para[last:a], "==", para[a:b], "=="]
        last = b
    return "".join(out) + para[last:]


def number_list(numbers):
    """[7] -> 'paragraph 7'; [3, 7, 9] -> 'paragraphs 3, 7 and 9'."""
    words = [str(n) for n in numbers]
    if len(words) == 1:
        return f"paragraph {words[0]}"
    return "paragraphs " + ", ".join(words[:-1]) + " and " + words[-1]


def quote_context(evidence, mid, messages, titles, notenames, public=False):
    """
    The "In context" fold-out for one record: (lines, located, not located).

    With public=True it is written for the published hub: nothing is shown
    when no quoted words were found, the list of words not located is left
    out, and the fold-out ends with a link inviting the reader to read the
    whole message.

    Each quoted passage is looked for in the record's own message first, and
    then in any other message the record names, since a record sometimes
    quotes the message it is being compared with. A passage found nowhere is
    listed at the foot of the fold-out, so a quote that has drifted from the
    message text shows up here.
    """
    passages = quoted_passages(evidence)
    if not passages:
        return [], 0, 0
    others = [other for other in dict.fromkeys(MSGID_RE.findall(evidence))
              if other != mid and other in messages]
    found, missing = {}, []
    for passage in passages:
        for source in [mid] + others:
            hits = find_passage(passage, message_paragraphs(source, messages))
            if hits:
                for index, a, b in hits:
                    found.setdefault(source, {}).setdefault(index, []).append((a, b))
                break
        else:
            missing.append(passage)

    own = sorted(found.get(mid, {}))
    if own:
        total = len(message_paragraphs(mid, messages))
        title = f"In context: {number_list([i + 1 for i in own])} of {total}"
    elif found:
        title = "In context: quoted from another message"
    elif public:
        return [], 0, len(missing)
    else:
        title = "In context: quoted words not located"
    lines = [f"> [!quote]- {title}"]
    for source in [mid] + others:
        spans = found.get(source)
        if not spans:
            continue
        paras = message_paragraphs(source, messages)
        if source != mid:
            lines += [f"> From {wiki(source, titles, notenames)}:", ">"]
        for index in sorted(spans):
            lines += [f"> **{index + 1}.** {highlight(paras[index], spans[index])}", ">"]
    if missing and not public:
        lines += ["> *Not located in the message text:* "
                  + "; ".join(f'"{passage}"' for passage in missing), ">"]
    if public:
        name = notenames.get(mid, mid)
        lines += [f"> [[{name}|Read the whole message →]]", ">"]
    lines[-1] = ""          # the trailing ">" becomes the blank line after
    return lines, len(passages) - len(missing), len(missing)


def reader_note(text, titles, notenames):
    """
    A message's `notes` field as the one line shown under the
    excerpt, just before the message. Each known message_id becomes a link
    shown by that message's title, because readers know messages by their
    titles and not by their ids. Returns "" when there is no note.
    """
    text = " ".join(str(text or "").split())
    if not text:
        return ""
    return "**Note:** " + MSGID_RE.sub(
        lambda m: wiki(m.group(1), titles, notenames)
        if m.group(1) in notenames else m.group(0), text)


def linkify_ids(text, notenames):
    """
    Replace bare message_id strings in prose with wikilinks that jump to the
    message note while DISPLAYING the id exactly as written. Only ids present
    in `notenames` (real messages) are linked; anything that merely looks
    id-shaped but is not a known message is left untouched, so no false edges
    are created. Ids already inside a [[...]] wikilink are skipped.
    """
    if not text:
        return text
    out, last = [], 0
    for m in MSGID_RE.finditer(text):
        mid = m.group(1)
        # skip if this id is already inside a wikilink (preceded by [[ )
        if text[max(0, m.start() - 2):m.start()] == "[[":
            continue
        if mid in notenames:
            out.append(text[last:m.start()])
            name = notenames[mid]
            out.append(f"[[{name}|{mid}]]")
            last = m.end()
    out.append(text[last:])
    return linkify_chain_slugs("".join(out))


def linkify_chain_slugs(text):
    """
    Replace thread slugs written as code spans (`divine-love-healing`) with
    wikilinks to the thread's hub, displaying the hub's title. A code span
    cannot hold a link, so the backticks go. Only slugs that have a hub are
    linked; any other code span (a candidate with no hub yet, a field name)
    is left exactly as written, so no dead links are created.
    """
    if not text or not CHAIN_LINKS:
        return text

    def repl(m):
        hub = CHAIN_LINKS.get(m.group(1))
        if not hub:
            return m.group(0)
        name, disp = hub
        return f"[[{THREADS_DIR}/{name}|{disp}]]"
    return SLUG_SPAN_RE.sub(repl, text)


MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+?)(?:\s+\"[^\"]*\")?\)")


# Front-matter fields in carried files (books, practices, talks) whose values
# name something with a hub note in the vault. The value keeps its original
# text as the link label, so nothing is renamed; only a link is added.
# Anything not listed here is left exactly as written.
LINKABLE_FM_FIELDS = {
    "spirit_id": "spirit",
    "spirit_name": "spirit",
    "spirits": "spirit",
    "related_spirits": "spirit",
    "medium": "medium",
    "author": "medium",
    "source_message": "message",
    "related_messages": "message",
    "primary_subjects": "subject",
    "secondary_subjects": "subject",
    "collections": "collection",
    "essential_teachings": "teaching",
}

FM_SCALAR_RE = re.compile(r"^(\s*)([a-z_0-9]+):\s*(.*?)\s*$")

# Nested mappings that Obsidian's properties panel cannot display (it has no
# type for an object), flattened to a single readable string in the order
# given. Message notes already flatten location this way, so carried files
# end up matching them.
FLATTEN_FM_FIELDS = {"location": ["city", "region", "country"]}


def flatten_fm_mappings(lines, end):
    """Collapse nested front-matter mappings in place; returns new (lines, end)."""
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        m = FM_SCALAR_RE.match(line)
        if m and i < end and m.group(2) in FLATTEN_FM_FIELDS and not m.group(3):
            key = m.group(2)
            base = len(m.group(1))
            parts, j = {}, i + 1
            while j < end:
                sub = FM_SCALAR_RE.match(lines[j])
                if not sub or len(sub.group(1)) <= base or not lines[j].startswith(" "):
                    break
                parts[sub.group(2)] = sub.group(3).strip().strip('"').strip("'")
                j += 1
            if parts:
                value = ", ".join(parts.get(k, "") for k in FLATTEN_FM_FIELDS[key]
                                  if parts.get(k))
                out.append(f'{m.group(1)}{key}: "{value}"')
                end -= (j - i - 1)
                i = j
                continue
        out.append(line)
        i += 1
    return out, end
FM_ITEM_RE = re.compile(r"^(\s*)-\s+(.+?)\s*$")


def rewrite_carried_front_matter(text, resolve):
    """
    Turn recognised front-matter values in a carried file into wikilinks.

    Books, practices and talks carry the same vocabulary as messages
    (spirit_id, related_messages, primary_subjects and so on) but arrive as
    plain strings, so Obsidian shows them as text rather than as properties
    that click through and feed the graph. Each recognised value is wrapped
    in a wikilink and quoted, which is what YAML needs for a value opening
    with a bracket. Unrecognised fields, and values with no hub behind them,
    are left untouched: an author who is not a medium, a publisher, a URL.

    `resolve(kind, value)` returns a vault note path or None.
    """
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return text, 0

    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return text, 0

    lines, end = flatten_fm_mappings(lines, end)

    linked = 0
    current_field = None

    def wrap(raw, kind):
        nonlocal linked
        label = raw.strip().strip('"').strip("'")
        if not label or label.startswith("[["):
            return None
        note = resolve(kind, label)
        if not note:
            return None
        linked += 1
        return f'"[[{note}|{label}]]"'

    for i in range(1, end):
        line = lines[i]

        item = FM_ITEM_RE.match(line)
        if item and current_field in LINKABLE_FM_FIELDS:
            new = wrap(item.group(2), LINKABLE_FM_FIELDS[current_field])
            if new:
                lines[i] = f"{item.group(1)}- {new}"
            continue

        scalar = FM_SCALAR_RE.match(line)
        if scalar:
            key, value = scalar.group(2), scalar.group(3)
            current_field = key
            if key in LINKABLE_FM_FIELDS and value and not value.startswith("["):
                new = wrap(value, LINKABLE_FM_FIELDS[key])
                if new:
                    lines[i] = f"{scalar.group(1)}{key}: {new}"
            continue

        if line.strip() and not line.startswith(" "):
            current_field = None

    return "\n".join(lines), linked


def add_title_heading(text):
    """
    Give a carried note a visible title when it has none.

    Message notes are written with a `# Title` heading under their front
    matter, and that heading is what Obsidian Publish shows at the top of the
    page. Carried files that keep their title only in front matter, such as
    the spirit-given prayer files in content/practices/, would otherwise
    appear with no title at all. When the front matter has a `title` and the
    body has no `# ` heading of its own, the heading is inserted directly
    after the front matter. Files that already have a heading, or have no
    front matter or no title field, are returned unchanged.
    """
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return text
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return text
    try:
        fm = yaml.safe_load("\n".join(lines[1:end])) or {}
    except yaml.YAMLError:
        return text
    title = fm.get("title") if isinstance(fm, dict) else None
    body = lines[end + 1:]
    if not title or any(line.startswith("# ") for line in body):
        return text
    while body and not body[0].strip():
        body.pop(0)
    return "\n".join(lines[:end + 1] + ["", f"# {str(title).strip()}", ""] + body)


def link_table_cells(line, cols, row_targets, bar):
    """
    Link the Spirit and Medium cells of a browse-table row.

    content/browse.md lists spirit and medium as plain text. The row already
    identifies its message, so rather than matching names (which vary:
    "Jesus" and "Jesus of Nazareth", "Keea atta Kem" and "Keea Atta Kem"),
    the message's own spirit_id and medium decide the destination, and the
    cell's existing text stays as the label.
    """
    m = MSGID_RE.search(line)
    if not m or m.group(1) not in row_targets:
        return line
    targets = row_targets[m.group(1)]
    cells = line.split("|")
    for kind, idx in cols.items():
        if idx >= len(cells) or kind not in targets:
            continue
        label = cells[idx].strip()
        # Skip cells that are already linked: "[[..." from a previous pass,
        # or "](" from a Markdown link written by generate_browse.py, which
        # the ordinary link rewriter resolves on its own.
        if not label or label.startswith("[[") or "](" in label:
            continue
        cells[idx] = f" [[{targets[kind]}{bar}{label}]] "
    return "|".join(cells)


def rewrite_carried_links(text, notenames, hub_targets, row_targets=None):
    """
    Rewrite a carried page's web links into vault wikilinks.

    Pages under content/ (browse.md, books, practices, talks) are written for
    the published website, so their links are site-relative paths like
    `messages/2019/01/2019-01-21-af-augustine.md`. Those resolve on the web
    and nowhere in Obsidian, whose notes are named for their titles. Every
    link whose target carries a known message_id becomes a wikilink to that
    note, keeping the original link text as the display text; links to other
    known destinations (spirits, collections) resolve through `hub_targets`.
    Anything unrecognised (external URLs, anchors, assets) is left exactly as
    written.

    Markdown tables need special care. content/browse.md is one big table,
    and a wikilink's alias pipe would otherwise be read as a column
    separator, splitting the cell and leaving the link unparsed as literal
    "[[" text. Inside a table row the pipe is backslash-escaped, which
    Obsidian renders correctly.
    """
    if not text:
        return text, 0

    fixed = 0
    out_lines = []
    in_fence = False
    row_targets = row_targets or {}
    cols = {}          # {"spirit": index, "medium": index} for the current table

    for line in text.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue

        in_table = stripped.startswith("|")
        bar = "\\|" if in_table else "|"
        if not in_table:
            cols = {}
        elif not cols:
            # Header row: note which columns hold the spirit and the medium.
            heads = [c.strip().lower() for c in line.split("|")]
            for i, h in enumerate(heads):
                if h == "spirit":
                    cols["spirit"] = i
                elif h == "medium":
                    cols["medium"] = i
        elif row_targets:
            before = line
            line = link_table_cells(line, cols, row_targets, bar)
            fixed += sum(1 for _ in cols) if line != before else 0

        def repl(m):
            nonlocal fixed
            label, target = m.group(1), m.group(2)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                return m.group(0)
            stem = target.split("#")[0].rstrip("/").split("/")[-1]
            stem = re.sub(r"\.(md|html?|ya?ml)$", "", stem)
            if stem in notenames:
                fixed += 1
                return f"[[{notenames[stem]}{bar}{label}]]"
            for k in (target.split("#")[0].strip("/").lower(), stem.lower()):
                if k in hub_targets:
                    fixed += 1
                    return f"[[{hub_targets[k]}{bar}{label}]]"
            return m.group(0)

        out_lines.append(MD_LINK_RE.sub(repl, line))

    return "\n".join(out_lines), fixed


def main():
    if not MESSAGES_DIR.exists():
        print("Run from the repository root (content/messages not found).")
        sys.exit(1)

    parents = load_subject_hierarchy()
    subj_defs, subj_children = load_subject_definitions()
    spirit_profiles = load_profiles(SPIRITS_DIR)
    medium_profiles = load_profiles(MEDIUMS_DIR)
    collection_defs = load_definitions_from_generator(GEN_COLLECTIONS)
    et_defs = load_definitions_from_generator(GEN_ET)
    registry = parse_chain_registry()
    memberships, chain_notes_log = parse_chain_memberships()
    # A NOTE belongs to a chain only if its slug is a minted thread or a
    # holding-pen candidate. Anything else in backticks (a file name, say)
    # would otherwise become a chain page of its own.
    known_slugs = set(registry) | parse_holding_pen_slugs()
    for _mid, _nts in chain_notes_log.items():
        _nts[:] = [(cs if cs in known_slugs or cs == "(general)" else "(general)",
                    t, e, ln) for cs, t, e, ln in _nts]

    # Pass 1: load all messages
    messages = {}
    for path in sorted(MESSAGES_DIR.rglob("*.md")):
        if path.name.count(".") > 1:      # translation files like *.pt-br.md
            continue
        fm, body = load_front_matter(path)
        if not fm or "message_id" not in fm:
            continue
        if fm.get("translation_of"):
            continue
        messages[fm["message_id"]] = (fm, body)
    titles = {mid: fm.get("title", mid).strip() for mid, (fm, _) in messages.items()}

    # Hub notes are FILENAMED BY DISPLAY NAME ("Spirits/John the Beloved.md",
    # "Chains/Who Jesus Was.md", "Collections/Mind & Soul.md") so the file
    # explorer, graph, and quick switcher all read in human language with no
    # plugin needed. These maps resolve ids/slugs to note names, and
    # disambiguate the rare display-name collision with the id in parens.
    def display_map(pairs):
        """[(key, display)] -> {key: (note_name, display)}, collision-safe."""
        out, taken = {}, set()
        for key, disp in sorted(pairs):
            name = filename(disp)
            if name.lower() in taken:
                name = f"{name} ({key})"
            taken.add(name.lower())
            out[key] = (name, disp)
        return out

    all_spirit_ids = set(spirit_profiles)
    for _mid, (_fm, _b) in messages.items():
        if _fm.get("spirit_id"):
            all_spirit_ids.add(_fm["spirit_id"])
        all_spirit_ids.update(_fm.get("spirits") or [])
    spirit_notes = display_map(
        (sp, spirit_profiles.get(sp, {}).get("display")
             or sp.replace("-", " ").title())
        for sp in all_spirit_ids)

    def spirit_link(sp, label=None):
        name, disp = spirit_notes.get(sp, (sp, sp))
        return f"[[Spirits/{name}|{label or disp}]]"

    all_chain_slugs = set(registry)
    for _mems in memberships.values():
        all_chain_slugs.update(cs for cs, _r, _a, _e, _l in _mems)
    for _nts in chain_notes_log.values():
        all_chain_slugs.update(cs for cs, _t, _e, _l in _nts
                               if cs != "(general)")
    chain_notes = display_map(
        (cs, cs.replace("-", " ").title()) for cs in all_chain_slugs)

    def chain_link(cs):
        name, _disp = chain_notes.get(cs, (cs, cs))
        return f"[[{THREADS_DIR}/{name}]]"

    # Every minted thread that gets a hub (it has at least one member or note
    # in the log), so slugs mentioned in log prose can link to it. Holding-pen
    # candidates have no public page until they are minted, so they are not
    # linked; their slugs stay as written.
    hub_slugs = {cs for _mems in memberships.values() for cs, *_ in _mems}
    hub_slugs |= {cs for _nts in chain_notes_log.values() for cs, *_ in _nts
                  if cs != "(general)"}
    hub_slugs &= set(registry)
    CHAIN_LINKS.clear()
    CHAIN_LINKS.update({cs: chain_notes[cs] for cs in hub_slugs
                        if cs in chain_notes})

    # Note filenames are DATE-PREFIXED titles ("YYYY-MM-DD Title") so the
    # file explorer sorts chronologically; the graph shows the human title
    # via the `title` property + the Front Matter Title plugin (Graph
    # feature only). Two messages may still collide (same date AND title),
    # so disambiguate with the message_id, and keep a map from
    # message_id -> note name for every link the vault emits.
    notenames = {}
    folders = {}          # message_id -> "YYYY/MM"
    used = defaultdict(set)   # folder -> {lowercase filenames already taken}
    for mid in sorted(messages):
        date = str(messages[mid][0].get("date", ""))
        year = date[:4] or "undated"
        month = date[5:7] or "00"
        folder = f"{year}/{month}"
        folders[mid] = folder
        base = filename(titles[mid])
        if date:
            base = f"{date} {base}"
        key = base.lower()
        # Disambiguate only against files landing in the SAME folder.
        if key in used[folder]:
            base = f"{base} ({mid})"
            key = base.lower()
        used[folder].add(key)
        notenames[mid] = base

    # For the curator's pages: @message[id] and @door[id].
    MESSAGE_LINKS.clear()
    MESSAGE_DOORS.clear()
    for mid, (fm, _b) in messages.items():
        MESSAGE_LINKS[mid] = wiki(mid, titles, notenames)
        MESSAGE_DOORS[mid] = re.sub(r"\s+", " ", str(fm.get("door") or "")).strip()

    # Rebuild ONLY the generated folders. Everything else in the vault -
    # your Obsidian config in .obsidian/, and anything you write in Notes/ -
    # is preserved across runs and never touched by this script.
    GENERATED = ["Messages", THREADS_DIR, THREADS_WORK_DIR, FIND_DIR,
                 "Subjects", "Spirits", "Collections", "Mediums", "Gatherings",
                 "Essential Teachings"]
    GENERATED += [v for k, v in CONTENT_MIRROR.items()
                  if (CONTENT_DIR / k).is_dir()]
    GENERATED_FILES = ["Ask the Archive.md", "Home.md"]
    GENERATED_FILES += sorted(set(CONTENT_PAGES.values()))
    VAULT.mkdir(exist_ok=True)
    for d in RETIRED_DIRS:
        if (VAULT / d).exists():
            shutil.rmtree(VAULT / d)
    for f in RETIRED_FILES:
        (VAULT / f).unlink(missing_ok=True)
    for d in GENERATED:
        p = VAULT / d
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True)
    GENERATED_FILES += list(VAULT_ROOT_FILES.values())
    # Names this script builds itself, which a curator's page may not take.
    reserved_pages = {name.lower() for name in GENERATED_FILES}
    reserved_pages |= {name.lower() for name in RETIRED_FILES}
    reserved_pages |= {"threads index.md"}
    manifest = VAULT / PAGES_MANIFEST
    if manifest.is_file():
        GENERATED_FILES += [name for name in
                            manifest.read_text(encoding="utf-8").splitlines()
                            if name.strip()]
    for f in GENERATED_FILES:
        (VAULT / f).unlink(missing_ok=True)
    # A configured content/ folder that no longer exists would otherwise
    # leave its vault folder behind from an earlier run, so clear those too.
    for vault_name in CONTENT_MIRROR.values():
        stale = VAULT / vault_name
        if stale.exists() and vault_name not in GENERATED:
            shutil.rmtree(stale)

    # Carry the configured content/ folders and standalone pages into the
    # vault verbatim, preserving internal structure. These are generated
    # output in the repository, so they are copied rather than rebuilt: the
    # repository stays the single source of truth.
    # Map the website's own path segments onto vault hub notes, so a carried
    # page's links to spirits, collections and subjects resolve as well.
    hub_targets = {}
    for sp, (nname, _disp) in spirit_notes.items():
        hub_targets[sp.lower()] = f"Spirits/{nname}"
        hub_targets[f"spirits/{sp}".lower()] = f"Spirits/{nname}"
    for cs, (nname, _disp) in chain_notes.items():
        hub_targets[cs.lower()] = f"{THREADS_DIR}/{nname}"
    for cname in collection_defs:
        hub_targets[slug(cname)] = f"Collections/{filename(cname)}"
        hub_targets[f"collections/{slug(cname)}"] = f"Collections/{filename(cname)}"
    for med in {fm.get("medium") for fm, _b in messages.values() if fm.get("medium")}:
        note = f"Mediums/{filename(med)}"
        hub_targets[slug(med)] = note
        hub_targets[f"mediums/{slug(med)}"] = note
        hub_targets[med.lower()] = note
    for stem, prof in medium_profiles.items():
        note = f"Mediums/{filename(prof.get('display') or stem)}"
        hub_targets[stem.lower()] = note
        hub_targets[f"mediums/{stem}".lower()] = note

    # Per-message destinations for the browse table's Spirit and Medium
    # columns, keyed by message_id so the row's own metadata decides the
    # link rather than a name match.
    row_targets = {}
    for mid, (fm, _b) in messages.items():
        t = {}
        sp = fm.get("spirit_id")
        if sp and sp in spirit_notes:
            t["spirit"] = f"Spirits/{spirit_notes[sp][0]}"
        med = fm.get("medium")
        if med:
            t["medium"] = f"Mediums/{filename(med)}"
        if t:
            row_targets[mid] = t

    mirrored, mirrored_into, missing = 0, [], []
    links_fixed = 0

    # Resolve a front-matter value to its hub note, or None to leave it be.
    spirit_by_name = {}
    for _sp, (_n, _d) in spirit_notes.items():
        spirit_by_name[_sp.lower()] = f"Spirits/{_n}"
        spirit_by_name[_d.lower()] = f"Spirits/{_n}"
    for _sp, _prof in spirit_profiles.items():
        for _a in (_prof.get("aliases") or []):
            spirit_by_name.setdefault(str(_a).lower(),
                                      f"Spirits/{spirit_notes[_sp][0]}")
    medium_by_name = {}
    for _med in {fm.get("medium") for fm, _b in messages.values() if fm.get("medium")}:
        medium_by_name[_med.lower()] = f"Mediums/{filename(_med)}"
    for _stem, _prof in medium_profiles.items():
        _note = f"Mediums/{filename(_prof.get('display') or _stem)}"
        medium_by_name.setdefault(_stem.lower(), _note)
        medium_by_name.setdefault(str(_prof.get("display", "")).lower(), _note)

    def resolve_fm(kind, value):
        v = value.strip()
        if kind == "message":
            return notenames.get(v)
        if kind == "spirit":
            return spirit_by_name.get(v.lower())
        if kind == "medium":
            return medium_by_name.get(v.lower())
        if kind == "subject":
            return f"Subjects/{filename(v)}"
        if kind == "collection":
            return f"Collections/{filename(v)}" if v in collection_defs else None
        if kind == "teaching":
            return f"Essential Teachings/{filename(v)}" if v in et_defs else None
        return None

    def add_prayer_byline(text, source_text):
        """
        Under a prayer page's title, the same byline a message page has:
        Spirit, Medium, Gathering (from the source message, when it has one)
        and Date. Pages that are not prayers are returned unchanged.
        """
        # Fields are read from the source file: in the carried text they have
        # already been rewritten as wikilinks.
        src = source_text.split("\n")
        lines = text.split("\n")
        if not src or src[0].strip() != "---" or not lines or lines[0].strip() != "---":
            return text
        try:
            send = next(i for i in range(1, len(src)) if src[i].strip() == "---")
            pfm = yaml.safe_load("\n".join(src[1:send])) or {}
            end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
        except (StopIteration, yaml.YAMLError):
            return text
        if not isinstance(pfm, dict) or pfm.get("type") != "prayer":
            return text
        head = next((i for i in range(end + 1, len(lines))
                     if lines[i].startswith("# ")), None)
        if head is None:
            return text
        sp = pfm.get("spirit_id", "")
        sname, sdisp = spirit_notes.get(sp, (sp, pfm.get("spirit_name", sp)))
        parts = [f"**Spirit:** [[Spirits/{sname}|{sdisp}]]"]
        med = pfm.get("medium")
        if med:
            parts.append(f"**Medium:** [[Mediums/{filename(med)}|{med}]]")
        src_fm = messages.get(str(pfm.get("source_message", "")), ({}, ""))[0]
        if src_fm.get("gathering"):
            g = src_fm["gathering"]
            parts.append(f"**Gathering:** [[Gatherings/{filename(g)}|{g}]]")
        if pfm.get("date_received"):
            parts.append(f"**Date:** {pfm['date_received']}")
        return "\n".join(lines[:head + 1] + ["", " · ".join(parts)]
                         + lines[head + 1:])

    def carry(src_file, dest):
        """Copy one file, rewriting body links and front-matter values."""
        nonlocal links_fixed
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src_file.suffix.lower() == ".md":
            body = src_file.read_text(encoding="utf-8")
            body, n = rewrite_carried_links(body, notenames, hub_targets,
                                            row_targets)
            body, m = rewrite_carried_front_matter(body, resolve_fm)
            body = add_title_heading(body)
            body = add_prayer_byline(body, src_file.read_text(encoding="utf-8"))
            dest.write_text(body, encoding="utf-8")
            links_fixed += n + m
        else:
            shutil.copy2(src_file, dest)
    for src_name, vault_name in CONTENT_MIRROR.items():
        src = CONTENT_DIR / src_name
        if not src.is_dir():
            missing.append(f"content/{src_name}")
            continue
        n = 0
        for f in sorted(src.rglob("*")):
            if not f.is_file() or f.name.startswith("."):
                continue
            carry(f, VAULT / vault_name / f.relative_to(src))
            n += 1
        mirrored += n
        mirrored_into.append(f"{vault_name} ({n})")
    pages_done = set()
    for src_name, vault_name in CONTENT_PAGES.items():
        src = CONTENT_DIR / src_name
        if vault_name in pages_done or not src.is_file():
            continue
        carry(src, VAULT / vault_name)
        pages_done.add(vault_name)
        mirrored += 1
        mirrored_into.append(vault_name)
    for vault_name in sorted(set(CONTENT_PAGES.values()) - pages_done):
        missing.append(vault_name)

    # Publish reads publish.css (and publish.js, if you add one) from the
    # vault root. Copied verbatim rather than carried, since these are not
    # notes and must not have their links rewritten.
    for src_name, vault_name in VAULT_ROOT_FILES.items():
        src = ROOT / src_name
        if src.is_file():
            shutil.copy2(src, VAULT / vault_name)
            mirrored += 1
            mirrored_into.append(vault_name)
        else:
            missing.append(src_name)
    # Your own space: created once, never regenerated, safe to write in.
    notes = VAULT / "Notes"
    notes.mkdir(exist_ok=True)
    readme = notes / "README.md"
    if not readme.exists():
        readme.write_text(
            "# Notes\n\n"
            "This folder is yours. `generate_vault.py` never touches it.\n\n"
            "Everything else in this vault (Messages, Chains, Subjects,\n"
            "Spirits, Collections, Mediums, Essential Teachings, Home,\n"
            "Ask the Archive, Subjects Index) is GENERATED and is deleted\n"
            "and rebuilt on every run. Never edit those by hand - edit the\n"
            "repository instead, then regenerate.\n\n"
            "Link freely from here into the generated notes; wikilinks like\n"
            "[[2019-04-04-af-matthew]] resolve normally.\n",
            encoding="utf-8")

    by_subject = defaultdict(list)
    by_spirit = defaultdict(list)
    by_mention = defaultdict(list)    # spirit_id -> messages that mention them
    by_collection = defaultdict(list)
    by_medium = defaultdict(list)
    by_gathering = defaultdict(list)
    by_et = defaultdict(list)
    questions_by_category = defaultdict(list)
    chain_members = defaultdict(list)     # slug -> [(role, anchor, msg_id, date, evidence, log_line)]
    chain_witnesses = defaultdict(list)   # slug -> [(date, msg_id, tier, evidence, log_line)]

    # Pass 2: write message notes
    for mid, (fm, body) in sorted(messages.items()):
        date = str(fm.get("date", ""))
        spirit = fm.get("spirit_name") or fm.get("spirit_id", "")
        subjects = [fm.get("primary_subjects")] if fm.get("primary_subjects") else []
        subjects += [s for s in (fm.get("secondary_subjects") or []) if s]
        for chain_slug, role, anchor, evidence, log_line in memberships.get(mid, []):
            chain_members[chain_slug].append(
                (role, anchor, mid, date, evidence, log_line))
        for chain_slug, tier, evidence, log_line in chain_notes_log.get(mid, []):
            if chain_slug != "(general)":
                chain_witnesses[chain_slug].append(
                    (date, mid, tier, evidence, log_line))

        def q(v):
            return '"' + str(v).replace('"', "'") + '"'

        def medium_link(name):
            return f"[[Mediums/{filename(name)}|{name}]]" if name else ""

        def gathering_link(name):
            return f"[[Gatherings/{filename(name)}|{name}]]"

        def subj_link(name):
            return q(f"[[Subjects/{filename(name)}|{name}]]")

        loc = fm.get("location") or {}
        loc_str = ", ".join(x for x in [loc.get("city"), loc.get("region"),
                                        loc.get("country")] if x)
        props = ["---",
                 f"title: {q(titles[mid])}",
                 f"message_id: {mid}",
                 f"aliases: [{mid}]",
                 f"date: {date}",
                 f"spirit: {q(spirit_link(fm.get('spirit_id',''), fm.get('spirit_name')))}",
                 f"medium: {q('[[Mediums/' + filename(fm.get('medium','')) + '|' + fm.get('medium','') + ']]')}",
                 f"location: {q(loc_str)}"]
        if fm.get("gathering"):
            props.append(f"gathering: {q(gathering_link(fm['gathering']))}")
        mt = (fm.get("message_type") or [""])[0]
        props.append(f"message_type: {q(mt)}")
        if fm.get("primary_subjects"):
            props.append(f"primary_subject: {subj_link(fm['primary_subjects'])}")
        sec = fm.get("secondary_subjects") or []
        if sec:
            props.append("secondary_subjects:")
            props += [f"  - {subj_link(s)}" for s in sec]
        kws = fm.get("keywords") or []
        if kws:
            props.append("keywords:")
            props += [f"  - {q(k)}" for k in kws]
        colls = fm.get("collections") or []
        if colls:
            props.append("collections:")
            props += [f"  - {q('[[Collections/' + filename(c) + '|' + c + ']]')}" for c in colls]
        ets = fm.get("essential_teachings") or []
        if ets:
            props.append("essential_teachings:")
            props += [f"  - {q('[[Essential Teachings/' + filename(e) + '|' + e + ']]')}" for e in ets]
        mem_props = memberships.get(mid, [])
        if mem_props:
            props.append("threads:")
            props += [f"  - {q(chain_link(cs))}" for cs, *_ in mem_props]
        mentions = fm.get("spirits") or []
        if mentions:
            props.append("mentions:")
            props += [f"  - {q(spirit_link(sp))}" for sp in mentions]
        if fm.get("canonical_url"):
            props.append(f"canonical_url: {q(fm['canonical_url'])}")
        byline = (f"**Spirit:** {spirit_link(fm.get('spirit_id',''), spirit)} · "
                  f"**Medium:** {medium_link(fm.get('medium',''))}")
        if fm.get("gathering"):
            # shown in the visible byline, since Publish hides properties
            byline += f" · **Gathering:** {gathering_link(fm['gathering'])}"
        byline += f" · **Date:** {date}"
        lines = props + ["---",
                 "",
                 f"# {titles[mid]}",
                 "",
                 byline,
                 ""]
        # --- Reading order: excerpt, note, message, description, related,
        # chains, questions. The door is deliberately NOT shown here: the message
        # page lets the text interpret itself (excerpt = the spirit's own
        # words as epigraph). Doors live on browse surfaces where the
        # invitation belongs.
        excerpt = (fm.get("excerpt") or "").strip()
        if excerpt:
            # italicised, line by line so multi-line excerpts stay in italics
            lines += [f"*{e}*" for e in excerpt.splitlines() if e.strip()] + [""]

        # The note comes last before the message, where the reader is about to
        # need it, and above the rule, so it is never taken for part of the
        # message itself.
        note = reader_note(fm.get("notes"), titles, notenames)
        if note:
            lines += [note, ""]

        lines += ["---", "", body.strip(), "", "---", ""]

        desc = (fm.get("description") or "").strip()
        if desc:
            lines += ["> [!abstract] Description"]
            lines += [f"> {d}" for d in desc.splitlines() if d.strip()] + [""]

        rel = fm.get("related_messages") or []
        if rel:
            lines += ["## Related messages", ""]
            lines += [f"- {wiki(r, titles, notenames)}" for r in rel] + [""]
        mem = memberships.get(mid, [])
        if mem:
            lines += ["## Threads", ""]
            for chain_slug, role, anchor, _ev, _ln in mem:
                mark = " **(anchor)**" if anchor else ""
                lines += [f"- {chain_link(chain_slug)} - {role}{mark}"]
            lines += [""]
        qs = fm.get("questions") or []
        if qs:
            # collapsed by default: the ">%" foldable callout keeps the
            # reading view clean while remaining fully searchable and visible
            lines += ["> [!question]- Questions this message answers"]
            lines += [f"> - {q}" for q in qs] + [""]
            top = parents.get(subjects[0]) or subjects[0] if subjects else "General"
            for q in qs:
                questions_by_category[top].append((q, mid))

        out_dir = VAULT / "Messages" / folders[mid]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{notenames[mid]}.md").write_text(
            "\n".join(lines), encoding="utf-8")

        for s in subjects:
            by_subject[s].append((date, mid))
        by_spirit[fm.get("spirit_id", "unknown")].append((date, mid))
        for sp in mentions:
            by_mention[sp].append((date, mid))
        for c in fm.get("collections") or []:
            by_collection[c].append((date, mid))
        by_medium[fm.get("medium", "Unknown")].append((date, mid))
        if fm.get("gathering"):
            by_gathering[fm["gathering"]].append((date, mid))
        for e in ets:
            by_et[e].append((date, mid))

    # Chain hubs
    #
    # Each hub is the chain as it currently stands: the argument it traces,
    # then the members grouped in role-section order and chronological within
    # each section, EACH WITH THE CURATOR'S EVIDENCE PROSE from the chains log
    # (the facet claimed, the quoted passage, the fence, any demote-if
    # condition). A structural-health line sits at the top so gaps are
    # visible without reading the whole hub, and every entry carries the log
    # file and line it came from so a correction can be made at the source.
    # Witness- and sighting-level NOTEs are listed at the foot rather than
    # discarded.
    health_rows = []          # for the Chains Index
    ctx_located = ctx_missing = 0   # quoted passages, for the build report
    KNOWN_NAMES.update(parents)
    KNOWN_NAMES.update(subj_defs)
    KNOWN_NAMES.update(collection_defs)
    KNOWN_NAMES.update(et_defs)
    KNOWN_NAMES.update(title.strip().strip(",.;:?!") for title in titles.values())
    for chain_slug in sorted(set(chain_members) | set(chain_witnesses)):
        mem = chain_members.get(chain_slug, [])
        cname, cdisp = chain_notes.get(chain_slug, (chain_slug, chain_slug))
        theme, argument = registry.get(chain_slug, ("", ""))

        by_role = defaultdict(list)
        for role, anchor, mid, date, evidence, log_line in mem:
            by_role[role].append((date, anchor, mid, evidence, log_line))

        has_foundation = "Foundation" in by_role
        has_anchor = any(a for _r, a, _m, _d, _e, _l in mem)
        minted = chain_slug in registry
        flags = []
        # Flag wording is reader-facing (this vault is published), so it
        # says what is missing in plain language rather than in the log's
        # working vocabulary.
        if not minted:
            flags.append("still being gathered")
        if not has_foundation:
            flags.append("opening message not yet identified")
        if not has_anchor:
            flags.append("main statement not yet chosen")
        if mem and all(r in ("Testimony",) for r, *_ in mem):
            flags.append("first-hand accounts only so far")
        health_rows.append((chain_slug, cname, cdisp, len(mem),
                            len(chain_witnesses.get(chain_slug, [])), flags))

        # Two renderings of the same chain: the public hub carries only the
        # reader-facing half of each entry; the working mirror carries
        # everything, including the curatorial asides. Exclude the
        # "Chains (working)" folder in Obsidian Publish.
        lines = ["---", f"aliases: [{chain_slug}]", "---", "",
                 f"# Thread: {cdisp}", ""]
        work = ["---", f"aliases: [{chain_slug} working]", "---", "",
                f"# Thread (working): {cdisp}", "",
                (f"Curatorial view of [[{THREADS_DIR}/{cname}|{cdisp}]]. " if minted
                 else "Curatorial view of a holding-pen candidate, which has "
                      "no public page until it is minted. ")
                + "Not published. Under each record, *In context* opens the "
                "paragraph its quoted words come from.", ""]
        if theme:
            # Italic: the theme is the thread's one-line claim, and setting it
            # apart from the argument spine beneath keeps the two from reading
            # as one continuous statement.
            lines += [f"> *{theme}*", ""]
            work += [f"> *{theme}*", ""]
        if argument:
            lines += [f"**The argument it traces:** {linkify_chain_slugs(argument)}", ""]

        status = f"**{len(mem)}** messages"
        if chain_witnesses.get(chain_slug):
            status += f" · **{len(chain_witnesses[chain_slug])}** supporting"
        status += " · " + ("; ".join(flags) if flags else "complete")
        lines += [status, "", "---", ""]

        ordered = [r for r in ROLE_ORDER if r in by_role] + \
                  [r for r in sorted(by_role) if r not in ROLE_ORDER]
        for role in ordered:
            lines += [f"## {role}", ""]
            work += [f"## {role}", ""]
            for date, anchor, mid, evidence, log_line in sorted(by_role[role]):
                mark = " **(anchor)**" if anchor else ""
                pub, priv = split_evidence(evidence)
                head = f"### {date} - {wiki(mid, titles, notenames)}{mark}"
                # The log file and line reference is a curator's tool, so it
                # appears only in the working mirror; the published hub shows
                # the evidence alone.
                ref = f"<small>[{log_ref(log_line)}]</small>"
                # No blank line after the heading: the evidence belongs to the
                # heading above it, and the gap made each member read as two
                # separate blocks.
                lines += [head, linkify_ids(open_capital(pub), notenames), ""]
                work += [head, f"{linkify_ids(pub, notenames)} {ref}".strip(), ""]
                if priv:
                    work += ["> [!note] Curator",
                             "> " + linkify_ids(priv, notenames), ""]
                # The published fold-out quotes only from the reader-facing
                # half, so a curator's aside never surfaces on the site.
                lines += quote_context(pub, mid, messages, titles, notenames,
                                       public=True)[0]
                context, located, missing = quote_context(
                    evidence, mid, messages, titles, notenames)
                work += context
                ctx_located += located
                ctx_missing += missing

        wits = chain_witnesses.get(chain_slug, [])
        if wits:
            lines += ["---", "", "## Also touches on this", "",
                      "*These messages restate or echo the idea rather than "
                      "carry it forward, so they sit alongside the thread "
                      "rather than in it.*", ""]
            work += ["---", "", "## Also touches on this", ""]
            for date, mid, tier, evidence, log_line in sorted(wits):
                head = f"- **{date}** {wiki(mid, titles, notenames)} ({tier})"
                pub, priv = split_evidence(evidence)
                lines += [f"{head} - {linkify_ids(open_capital(pub), notenames)}"]
                work += [f"{head} - {linkify_ids(pub, notenames)}"
                         + (f" **[curator]** {linkify_ids(priv, notenames)}" if priv else "")
                         + f" <small>[{log_ref(log_line)}]</small>"]
                # The fold-out follows its own bullet as a separate block.
                public_context = quote_context(pub, mid, messages, titles,
                                               notenames, public=True)[0]
                if public_context:
                    lines += [""] + public_context
                context, located, missing = quote_context(
                    evidence, mid, messages, titles, notenames)
                if context:
                    work += [""] + context
                ctx_located += located
                ctx_missing += missing
            lines += [""]
            work += [""]

        if minted:
            (VAULT / THREADS_DIR / f"{cname}.md").write_text("\n".join(lines), encoding="utf-8")
        (VAULT / THREADS_WORK_DIR / f"{cname}.md").write_text("\n".join(work), encoding="utf-8")

    # Chains Index: the minted threads, grouped by CHAIN_GROUPS, each with the
    # argument it traces, so a reader can choose a chain and click through.
    # Holding-pen candidates are left off until they are minted.
    idx_lines = ["# Threads Index", "",
                 "The messages in this archive teach things that are not widely "
                 "known, and many of them differ from what the world's "
                 "religions have long taught. There are two kinds of love, and "
                 "two paths a soul can walk, and only the Divine Love brings "
                 "the soul into at-onement with God. The soul, not the mind, is "
                 "where God's Love and Truth are received. Hell is not forever, "
                 "and no soul is ever beyond God's reach. Each of us carries "
                 "into the next life everything we have thought and done, and "
                 "the capacity to love decides where we begin there.", "",
                 "The angels who give these messages do not say such things "
                 "once and move on. They come back to them again and again, "
                 "over many years and through many different voices. They lay "
                 "a teaching down, explain it step by step, answer the doubts "
                 "it raises, show it from a new angle, and tell from their own "
                 "lives what it was like to live it. Taken together, the "
                 "messages make the case for each teaching in the angels' own "
                 "words.", "",
                 "A thread follows one of these teachings through the archive. "
                 "It gathers the messages that carry it and sets them in the "
                 "order the argument needs, so you can read the teaching as it "
                 "was explained, from its first statement to its fullest. "
                 "Every link leads to a whole message, so that each teaching is "
                 "read in full, in the words it was given.", "",
                 "The threads are grouped by theme below, each with the "
                 "argument it traces. Choose one to begin. This part of the "
                 "archive is still being built, and new threads are added as "
                 "more messages are read.", ""]
    pages = {r[0]: (r[1], r[2]) for r in health_rows}
    placed = set()

    def index_entry(cslug):
        cname, cdisp = pages.get(cslug) or chain_notes.get(cslug, (cslug, cslug))
        _theme, argument = registry.get(cslug, ("", ""))
        entry = f"- **[[{THREADS_DIR}/{cname}|{cdisp}]]**"
        if argument:
            entry += f": {argument}"
        return entry

    for group, slugs in CHAIN_GROUPS:
        members = [s for s in slugs if s in registry]
        if not members:
            continue
        idx_lines += [f"## {group}", ""]
        idx_lines += [index_entry(s) for s in members] + [""]
        placed.update(members)
    others = sorted(s for s in registry if s not in placed)
    if others:
        idx_lines += ["## Other threads", ""]
        idx_lines += [index_entry(s) for s in others] + [""]
    (VAULT / FIND_DIR / "Threads Index.md").write_text("\n".join(idx_lines), encoding="utf-8")

    # Category hubs - each opens with its definition / biography, then messages
    def write_hub(folder, name, items, heading, intro=None):
        lines = [f"# {heading}", ""]
        if intro:
            lines += intro
        lines += [f"## Messages ({len(items)})", ""]
        lines += [f"- {d} - {wiki(m, titles, notenames)}" for d, m in sorted(items)] + [""]
        (VAULT / folder / f"{filename(name)}.md").write_text("\n".join(lines), encoding="utf-8")

    for s, items in by_subject.items():
        intro = []
        if subj_defs.get(s):
            intro += [f"> {subj_defs[s]}", ""]
        parent = parents.get(s)
        if parent:
            plink = f"[[Subjects/{filename(parent)}|{parent}]]" if parent in by_subject else parent
            intro += [f"Part of: {plink}", ""]
        kids = subj_children.get(s) or []
        if kids:
            intro += ["Subcategories: " + " · ".join(
                f"[[Subjects/{filename(k)}|{k}]]" if k in by_subject else f"{k}"
                for k in kids), ""]
        write_hub("Subjects", s, items, f"Subject: {s}", intro)

    # A spirit deserves a hub page if they delivered a message, are mentioned
    # in one, or have a curated profile file - otherwise mentions: wikilinks
    # (e.g. [[Spirits/sri-yukteswar]]) dangle as empty unresolved notes.
    for sp in sorted(set(by_spirit) | set(by_mention) | set(spirit_profiles)):
        prof = spirit_profiles.get(sp, {})
        sname, sdisp = spirit_notes.get(
            sp, (filename(sp.replace("-", " ").title()),
                 sp.replace("-", " ").title()))
        lines = ["---", f"aliases: [{sp}]", "---", "",
                 f"# {sdisp}", ""]
        if prof.get("aliases"):
            lines += ["*Also known as: " + ", ".join(prof["aliases"]) + "*", ""]
        if prof.get("description"):
            lines += [linkify_ids(prof["description"], notenames), ""]
        if prof.get("notes"):
            lines += ["## From the archive's notes", "",
                      linkify_ids(prof["notes"], notenames), ""]
        delivered = by_spirit.get(sp, [])
        if delivered:
            lines += [f"## Messages ({len(delivered)})", ""]
            lines += [f"- {d} - {wiki(m, titles, notenames)}"
                      for d, m in sorted(delivered)] + [""]
        mentioned = by_mention.get(sp, [])
        if mentioned:
            lines += [f"## Mentioned in ({len(mentioned)})", ""]
            lines += [f"- {d} - {wiki(m, titles, notenames)}"
                      for d, m in sorted(mentioned)] + [""]
        (VAULT / "Spirits" / f"{sname}.md").write_text(
            "\n".join(lines), encoding="utf-8")

    for c, items in by_collection.items():
        intro = [f"> {collection_defs[c]}", ""] if collection_defs.get(c) else []
        write_hub("Collections", c, items, f"Collection: {c}", intro)

    for mname, items in by_medium.items():
        prof = medium_profiles.get(slug(mname), {})
        intro = []
        if prof.get("description"):
            intro += [linkify_ids(prof["description"], notenames), ""]
        if prof.get("notes"):
            intro += ["## From the archive's notes", "",
                      linkify_ids(prof["notes"], notenames), ""]
        write_hub("Mediums", mname, items, f"Medium: {mname}", intro)

    for g, items in by_gathering.items():
        intro = ([f"> {GATHERING_DESCRIPTIONS[g]}", ""]
                 if GATHERING_DESCRIPTIONS.get(g) else [])
        write_hub("Gatherings", g, items, f"Gathering: {g}", intro)

    # Essential-teaching pages are laid out like the thread pages: each message
    # is an h3, "date - linked title", with the message's door beneath it as a
    # plain line, which reads more easily than italics, so a reader sees what
    # each message teaches before choosing one. A message with no door gets
    # its heading only.
    for e, items in by_et.items():
        lines = [f"# Essential Teaching: {e}", ""]
        if et_defs.get(e):
            lines += [f"> {et_defs[e]}", ""]
        lines += [f"## Messages ({len(items)})", ""]
        for d, m in sorted(items):
            link = wiki(m, titles, notenames)
            door = MESSAGE_DOORS.get(m, "")
            lines += [f"### {d} - {link}"]
            if door:
                lines += [door]
            lines += [""]
        (VAULT / "Essential Teachings" / f"{filename(e)}.md").write_text(
            "\n".join(lines), encoding="utf-8")

    # Ask the Archive
    lines = ["# Ask the Archive", "",
             "Every question the archive answers, grouped by subject area.",
             "Type any part of your question into Obsidian's search to find",
             "the message that answers it.", ""]
    total_q = 0
    for cat in sorted(questions_by_category):
        lines += [f"## {cat}", ""]
        for q, mid in sorted(set(questions_by_category[cat])):
            lines += [f"- {q} → {wiki(mid, titles, notenames)}"]
            total_q += 1
        lines += [""]
    (VAULT / "Ask the Archive.md").write_text("\n".join(lines), encoding="utf-8")

    # Subjects Index - the taxonomy as a linked tree
    data = yaml.safe_load(SUBJECTS_PATH.read_text(encoding="utf-8"))
    idx = ["# Subjects Index", "",
           "The archive's full subject hierarchy. Subjects with messages",
           "link to their hub pages.", ""]
    for cat in data.get("main_categories", []):
        n = cat["name"]
        idx.append(f"- {'[[Subjects/' + filename(n) + '|' + n + ']]' if n in by_subject else n}")
        for sub in cat.get("subcategories", []) or []:
            sn = sub["name"]
            idx.append(f"    - {'[[Subjects/' + filename(sn) + '|' + sn + ']]' if sn in by_subject else sn + ' *(no messages yet)*'}")
    idx.append("")
    (VAULT / FIND_DIR / "Subjects Index.md").write_text("\n".join(idx), encoding="utf-8")

    # Spirits, Mediums and Gatherings indexes: one alphabetical list each, so
    # a reader can find a page without first meeting a link to it.
    def count_note(n, word="message"):
        return f"{n} {word}" + ("" if n == 1 else "s")

    entries = []
    for sp in set(by_spirit) | set(by_mention) | set(spirit_profiles):
        sname, sdisp = spirit_notes.get(
            sp, (filename(sp.replace("-", " ").title()),
                 sp.replace("-", " ").title()))
        n = len(by_spirit.get(sp, []))
        note = f" ({count_note(n)})" if n else " (mentioned only)"
        entries.append((sdisp.lower(), f"- [[Spirits/{sname}|{sdisp}]]{note}"))
    lines = ["# Spirits Index", "",
             "Every spirit who has spoken in the archive, and those the "
             "messages speak of. Each page gathers what the messages say of "
             "that spirit's life, in their own words, and lists their "
             "messages.", ""]
    lines += [e for _k, e in sorted(entries)] + [""]
    (VAULT / FIND_DIR / "Spirits Index.md").write_text("\n".join(lines), encoding="utf-8")

    lines = ["# Mediums Index", "",
             "The mediums who have received the messages in the archive.", ""]
    lines += [f"- [[Mediums/{filename(m)}|{m}]] ({count_note(len(items))})"
              for m, items in sorted(by_medium.items(), key=lambda x: x[0].lower())]
    (VAULT / FIND_DIR / "Mediums Index.md").write_text("\n".join(lines + [""]), encoding="utf-8")

    lines = ["# Gatherings Index", "",
             "Messages received at the same gathering, whether a retreat, a "
             "prayer circle that has met for years, or a sitting of the "
             + (f"[[Gatherings/{filename('Direct Voice')}|Direct Voice]]"
                if "Direct Voice" in by_gathering else "Direct Voice")
             + " circle.", ""]
    lines += [f"- [[Gatherings/{filename(g)}|{g}]] ({count_note(len(items))})"
              for g, items in sorted(by_gathering.items(), key=lambda x: x[0].lower())]
    (VAULT / FIND_DIR / "Gatherings Index.md").write_text("\n".join(lines + [""]), encoding="utf-8")

    # Prayers: every spirit-given prayer in content/practices, by date, each
    # linked to its own page, which links on to the message it came from.
    prayers = []
    for pf in sorted((CONTENT_DIR / "practices").glob("*.md")):
        text = pf.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        pfm = yaml.safe_load(text.split("---", 2)[1]) or {}
        if pfm.get("type") != "prayer":
            continue
        sp = pfm.get("spirit_id", "")
        sname, sdisp = spirit_notes.get(sp, (sp, pfm.get("spirit_name", sp)))
        prayers.append((str(pfm.get("date_received", "")),
                        f"- [[Practices/{pf.stem}|{pfm.get('title', pf.stem)}]], "
                        f"from [[Spirits/{sname}|{sdisp}]], "
                        f"{pfm.get('date_received', '')}"))
    lines = ["# Prayers", ""]
    # The Prayer for Divine Love pages carry no front matter, so they are
    # named here, the modern version first.
    pdl = [(stem, label) for stem, label in (
        ("prayer-for-divine-love-dlsf", "The Prayer for Divine Love"),
        ("prayer-for-divine-love-padgett-contemporary",
         "Padgett's Prayer in Contemporary Language"),
        ("prayer-for-divine-love-original", "The Original Version, 1916"),
    ) if (CONTENT_DIR / "practices" / f"{stem}.md").exists()]
    if pdl:
        lines += ["## The Prayer for Divine Love", "",
                  "The prayer at the heart of this path, asking God for His "
                  "Love.", ""]
        lines += [f"- [[Practices/{stem}|{label}]]" for stem, label in pdl]
        lines += [""]
    lines += ["## Prayers from the Messages", "",
              "Prayers the spirits have given in the messages, each on its own "
              "page with a link to the message it came from.", ""]
    lines += [e for _d, e in sorted(prayers)] + [""]
    (VAULT / FIND_DIR / "Prayers.md").write_text("\n".join(lines), encoding="utf-8")

    # Essential Teachings index: the entry point the Home page points a new
    # reader to, so it opens with the definition of each teaching rather than
    # a bare list of names. Definitions come from generate_essential_teachings.py,
    # which is their single source of truth.
    et_idx = ["# Essential Teachings", "",
              unwrap_paragraphs(ET_INDEX_INTRO).strip(), ""]
    for e in sorted(set(et_defs) | set(by_et)):
        items = by_et.get(e, [])
        et_idx.append(f"## {'[[Essential Teachings/' + filename(e) + '|' + e + ']]' if items else e}")
        # Definition and count sit on adjacent lines, no blank between, so
        # the count reads as a caption to the definition rather than as its
        # own paragraph.
        if et_defs.get(e):
            et_idx.append(et_defs[e])
        et_idx += [f"*{len(items)} messages.*" if items else "*No messages yet.*", ""]
    (VAULT / FIND_DIR / "Essential Teachings Index.md").write_text(
        "\n".join(et_idx), encoding="utf-8")

    # Home
    #
    # The front page of the published site, written for a stranger who
    # arrived with a question rather than for a curator who knows the
    # structure. Prose lives in HOME_INTRO / HOME_SECTIONS as plain text so
    # it can be edited without touching any logic; only the counts are
    # computed, and they are formatted in-place so the page never states a
    # number that has gone stale.
    # Home prose lives in its own file so that updates to this script never
    # overwrite the curator's copy edits. HOME_INTRO / HOME_SECTIONS below are
    # only the fallback used when that file is absent.
    home_source = ROOT / HOME_SOURCE
    if home_source.is_file():
        raw = home_source.read_text(encoding="utf-8")
        parts = re.split(r"^## ", raw, flags=re.M)
        intro_text = parts[0]
        sections = []
        for part in parts[1:]:
            heading, _, body = part.partition("\n")
            sections.append((heading.strip(), body))
    else:
        intro_text, sections = HOME_INTRO, HOME_SECTIONS
        print(f"NOTE: {HOME_SOURCE} not found; using the fallback prose "
              f"built into this script.")

    counts = {
        "messages": f"{len(messages):,}",
        "subjects": f"{len(by_subject):,}",
        "chains": f"{len(chain_members):,}",
        "questions": f"{total_q:,}",
    }
    home = [unwrap_paragraphs(
        resolve_home_links(intro_text.format(**counts), resolve_fm)).strip(), ""]
    for heading, body in sections:
        home += [f"## {heading}", "",
                 unwrap_paragraphs(
                     resolve_home_links(body.format(**counts), resolve_fm)).strip(),
                 ""]
    (VAULT / "Home.md").write_text("\n".join(home), encoding="utf-8")

    # The curator's other standalone pages (see PAGES_SOURCE).
    pages_written = []
    pages_dir = ROOT / PAGES_SOURCE
    for source in (sorted(pages_dir.glob("*.md")) if pages_dir.is_dir() else []):
        raw = source.read_text(encoding="utf-8")
        heading = re.search(r"^# +(.+)$", raw, flags=re.M)
        if not heading:
            print(f"NOTE: {PAGES_SOURCE}/{source.name} has no '# Title' line; "
                  f"skipped.")
            continue
        page_name = filename(heading.group(1)) + ".md"
        if page_name.lower() in reserved_pages:
            print(f"NOTE: {PAGES_SOURCE}/{source.name} would overwrite "
                  f"{page_name}, which this script builds itself; skipped.")
            continue
        if page_name in pages_written:
            print(f"NOTE: {PAGES_SOURCE}/{source.name} has the same title as "
                  f"another page; skipped.")
            continue
        text = PAGE_COUNT_RE.sub(lambda m: counts[m.group(1)], raw)
        text = unwrap_paragraphs(resolve_home_links(text, resolve_fm)).strip()
        (VAULT / page_name).write_text(text + "\n", encoding="utf-8")
        pages_written.append(page_name)
    (VAULT / PAGES_MANIFEST).write_text(
        "\n".join(pages_written) + ("\n" if pages_written else ""),
        encoding="utf-8")

    # Lint pass over the chains log: report rather than drop silently.
    orphan_ids = sorted(mid for mid in set(memberships) | set(chain_notes_log)
                        if mid not in messages)
    # Context and pattern notes bear on no thread by design (the log's
    # closed NOTE vocabulary), so only a graded note without a slug is a
    # real problem worth reporting.
    slugless = [(mid, ln) for mid, nts in chain_notes_log.items()
                for cs, t, _e, ln in nts
                if cs == "(general)" and t not in ("context", "pattern")]
    unregistered = sorted({cs for cs, *_ in
                           ((c, ) for v in memberships.values() for c, *_r in v)}
                          - set(registry))
    if orphan_ids:
        print(f"chains-log lint: {len(orphan_ids)} entry id(s) with no message "
              f"file: {', '.join(orphan_ids[:5])}"
              + (" ..." if len(orphan_ids) > 5 else ""))
    if unregistered:
        print(f"chains-log lint: {len(unregistered)} slug(s) used in member "
              f"lines but absent from the registry table: {', '.join(unregistered)}")
    if slugless:
        print(f"chains-log lint: {len(slugless)} NOTE line(s) with no slug "
              f"(not shown on any chain hub); first at {log_ref(slugless[0][1])}")

    written = sum(1 for _ in (VAULT / "Messages").rglob("*.md"))
    if written != len(messages):
        print(f"WARNING: {len(messages)} messages loaded but {written} notes written "
              f"- a filename collision may have overwritten a note.")
    print(f"Quotes in context: {ctx_located} quoted "
          f"passage(s) shown in their paragraphs, {ctx_missing} not located.")
    print(f"Vault built: {len(messages)} messages, {len(chain_members)} chain hubs, "
          f"{len(by_subject)} subject hubs, {total_q} questions indexed.")
    if mirrored_into:
        print(f"Carried from content/: {mirrored} file(s) into "
              f"{', '.join(mirrored_into)}; {links_fixed} link(s) rewritten "
              f"as wikilinks.")
    if missing:
        print(f"NOTE: configured but not found, nothing carried: "
              f"{', '.join(missing)}.")
    if pages_written:
        print(f"Pages from {PAGES_SOURCE}/: "
              + ", ".join(name[:-3] for name in pages_written) + ".")
    print("Preserved: .obsidian/ (your settings) and Notes/ (your own writing).")
    print(f"Open {VAULT.resolve()} as a vault in Obsidian.")


if __name__ == "__main__":
    main()