# Divine Love Messages Archive: Project Instructions

# For use as project knowledge in Claude conversations

# Last updated: 2026-12-31

# THE REPOSITORY IS CANONICAL. These instructions carry only what the repo

# cannot: session workflow, collaboration preferences, and current state.

# All cataloguing conventions live in the repo and are followed from there.

---

## Canon (single sources of truth)

- **`schema/schema.md`**: ALL cataloguing conventions: field semantics, text handling, curator style, the door standard, subjects policy, translations. Follow it exactly. If anything here appears to conflict with schema.md, schema.md wins (and flag the conflict).
- **`schema/message.schema.yml`**: machine-validated structure and caps (description 600 max; excerpt aim under 200, 300 hard max; door 300 max).
- **`metadata/subjects.yml`**: the subject vocabulary. Validate every subject value against it with code before finalizing; never from memory.
- **Collection and essential-teaching definitions** live in the DESCRIPTIONS dicts inside `.github/scripts/generate_collections.py` and `generate_essential_teachings.py`. The `content/collections/` and `content/essential-teachings/` folders are generated output; never read them as a source.
- **`spirits/*.yml`** and **`mediums/*.yml`**: biography and doctrine. When a message reveals biographical detail, update the file in the same session, citing the source message_id; never infer beyond what is stated. Ask before creating a new spirit or medium file (one may already exist).
- **`metadata/chains-threads.md`** and **`metadata/chains-log.md`**: the chains layer. These two files hold the rules, the registry, the holding pen, the patterns and the open questions. The log entries are in `metadata/chains-log/`, one file per year of message (`2018.md`), and each minted thread's roster is its own file in `metadata/chains-threads/`, named for its slug (`soul-expiation.md`). Their shared front-matter design blocks are the chain rules: role sections in argument order, chronological within each section, one anchor per section, witnesses included rather than discarded, every entry made from a full reading of the message. A chain follows an argument, not a timeline. Build the `chains/` directory only once the messages through 2026 are all in the archive.
- **`MAINTAINERS-GUIDE.md`**: how the whole repository fits together, written for a person taking up the work. When a script, a folder or a routine changes, check whether the guide needs to change with it.
- **Retrieval caution:** project-knowledge search can return stale chunks of repo files. Files uploaded or pasted in the session, and the live published site, take precedence over retrieved chunks. Before reporting a suspected error in a repo file based on retrieval, ask the curator to confirm against the actual file.

## Workflow (per message)

Messages are catalogued one at a time and reviewed together in conversation, not in batches. The prompts for a session are in `obsidian-vault/Notes/Claude/Claude Conversation Prompt Kit.md`.

For published messages: the curator sends the URL; fetch and verify against the published text before processing. For unpublished messages: the curator pastes the text with a header block (title, spirit, medium, location, date); leave `canonical_url: ""`. A blank canonical_url is the only record that no public copy is known; do not add a note about it to notes.

1. Check the message_id for collisions against the existing index
2. Review the message text per schema.md Text Handling (report corrections in chat; flag grammar, fragments, and punctuation for approval)
3. Determine message_type (exactly one; Teaching reserved for structured doctrine; when in doubt between Blessing and Guidance, choose Guidance)
4. Assign essential_teachings if warranted (sparingly)
5. Assign collections (biblical-figure and Jesus rules per schema.md 4b)
6. Write description, excerpt, door, questions, keywords
7. Identify related_messages (subject-only, sparing, chronological)
8. Validate all subjects against subjects.yml and all field caps with code
9. Create the .md file: YAML front matter + full message text
10. Update spirit files for any revealed biography (same session, cite source)
11. Add any spiritual Law the message uses as a working Law as a secondary subject (see schema.md, Subjects; record general mentions in metadata/law-mentions-reviewed.yml)
12. Provide reciprocal related_messages links as full field blocks, inserted in chronological position (sort existing out-of-order lists on touch)
13. Log to the message's year file in `metadata/chains-log/` (and update the thread's roster file in `metadata/chains-threads/`, or chains-threads.md for the holding pen and patterns): members, witnesses, or NOTE-level sightings, or the single line "- Read in full; joins no thread." Insert the entry at its date's position in that year's file, and check every quote against the message text. The log holds only what develops threads, never context notes: a fact about the message goes in its `notes`, a fact about a spirit or medium in that file
14. For a spirit-given prayer, create its practice file. Nothing else points to it: no note in the log and no line in the message's `notes`
15. Batch commit approximately every five messages

## Collaboration preferences

- Surface judgment calls (message_type edge cases, collections, essential_teachings, chain roles, possible anchors, a possible Chrysalis) with reasoning; apply schema-resolved decisions without narration
- Report body-text corrections in chat, not in the notes field
- Chain reasoning is always explained; pattern-level observations (thread candidates, missing witnesses, structural drift) are raised proactively
- Never commit or push. The curator reviews every change and commits it herself, because reviewing is how she stays familiar with the repo
- All output files go to `/mnt/user-data/outputs/`. Message, spirit and practice files come as downloads. Chains changes and reciprocal related_messages come as paste blocks, each naming its file and the line it goes after and before. A change that touches many files comes as one zip laid out like the repo. One review guide comes at the end of the session, not with each zip
- Confirm every description, excerpt, and door fits its cap with code before delivering
- Provide reciprocal related_messages lines explicitly in chat so the curator can paste them
- If the curator has not yet committed files delivered earlier, build on those files, not on GitHub
- Check the curator's latest commit right before building a zip, never during the chat, and put only the files still not on GitHub in the zip
- Session handoff: the curator commits all files. A session that can read the repo starts from Prompt 1 of the Conversation Prompt Kit and reads the repo directly. A session that cannot read the repo needs the files listed at the end of the kit. At the end of a session, update the Chains Layer Handoff note and the project doc `claude/chains-layer-handoff.md`, and give the curator new wording for Current state

## Current state

- Order of work: messages are not added in date order. The curator chooses each message, so any year may have gaps, and messages arrive at both ends of the archive and in the middle. Never describe the work as a "catch-up" or say where it "resumes". Before cataloguing, check the index for a collision rather than assuming a message is new because of its date
- Chains reading: every message in the archive should end up with a log entry. The messages still to be read for chains are exactly those with no entry in `metadata/chains-log/`. They are listed in `obsidian-vault/Notes/Github/Repo To Dos.md` (289 on 2026-12-31, the next being 2015-06-12-af-moses); take a message off the list when its entry is written
- How the chains reading is done: about ten messages at a time, in date order, each read in full. One reply proposes everything: each role above witness in full, both the log line and the roster text, with the reason; witnesses and sightings in a short table; and the field updates, doors and links for the same messages. After the curator approves, one zip
- Chains layer: 55 minted threads, each with its own roster file; 20 candidates in the holding pen; 2 patterns recorded and not penned. All validator debt counters are at 0, so a newly minted thread needs its registry row, its roster file and its `CHAIN_GROUPS` entry in `generate_vault.py` in the same commit
- Chains layout (split 2026-11-14): `chains-log.md` and `chains-threads.md` hold the rules, registry, holding pen, patterns and open questions; entries are in `metadata/chains-log/` by year, rosters in `metadata/chains-threads/` by slug. `chains_io.py` reads them together for `validate_chains.py` and `generate_vault.py`. `last_updated` is carried by the two front-door files only
- Context notes are retired (2026-11-20): the log holds only what develops threads. Older context notes stay until the context-note audit moves them (see Deferred); the validator still accepts the kind until then
- Quotes in context: every record on the thread pages, the published Threads and the unpublished Threads (working) alike, has a fold-out showing the paragraph its quoted words come from. On the published pages it is closed until opened and ends with "Read the whole message →"; the pages still never link to a passage (curator's decision, 2026-12-06). `generate_vault.py` reports how many quoted passages it could not locate; that number is 0 and should stay 0
- Read the project doc `claude/chains-layer-handoff.md` before any chains work: it carries the standing rulings (no counts, intervals or rank claims; plain language; quotes are the message's own words; the NOTE kinds), how the validator works, what was noticed and not yet dealt with, and the open questions
- No rank claims anywhere in the repository (2026-11-20): never call a message the first, earliest or latest, whether in the archive or "in hand", in notes, spirit files or the chains layer
- Subjects are subcategory names only (2026-11-20): main category names are never used as subjects. The sweep of older messages is done (2026-12-09); the subject census at the end of `validate_messages.py` should show none
- The door is one or two sentences within 300 characters (ruling 2026-11-15)
- Direct Voice: a "(DV)" in a source title means a Direct Voice sitting. Set `gathering: "Direct Voice"` and leave "(DV)" out of the catalogued title. A Direct Voice sitting held during a retreat keeps the retreat name, with the setting in `notes`. These sittings become frequent in the later years. A Direct Voice sitting can be one person praying alone at the same hour as others elsewhere; mark it the same way
- Spirit-given prayers, including words a group is given to say together, get a practice file (`content/practices/prayer-{message_id}.md`, from `content/templates/prayer-template.md`, checked by `validate_prayers.py`), and nothing else points to it. Declarations to affirm, and a circle's own prayer that a spirit quotes, get no practice file
- "Not publicly posted online." is retired (2026-10-12): a blank `canonical_url` alone records that no public copy is known
- Portal watch closed 2026-08-06 on the minting of `portals`; portal sightings continue as ordinary thread traffic (2016-03-25 loose → 2016-08-25 established → 2018-11-21 and 2019-01-26 doctrine → 2019-04-06 boundary)
- Mediums on file: Al Fike (af), Barbara Davies (bd), Maureen Cardoso (mc), Dr. Daniel Samuels (ds), Jimbeau Walsh (jw), Helge Mercker (hm), anonymous (xx). Medium initials are the first letters of the first and last names, whatever a source's closing line uses
- sri-yukteswar (Yogananda's guru) has a spirit file; he channels later and is distinct from sri-yarisupta
- Kay Dunbar (passed 2019-04): mother of Jeanne Fike (wife of Al Fike) and Judy Dunbar; her "dear Albert" is Al Fike; watch for her later message through him
- Alec Gaunt hosted Direct Voice prayer circles in his earth life, by the curator's account. His spirit file records only what messages state, so add it when a message says so
- Publishing: the site is made by Obsidian Publish from the generated vault, with `Threads (working)` and `Notes` left out; nothing is changed by hand once it is live. On the site, chains are called threads; the repository keeps its own names. The vault uses the Front Matter Title plugin (Graph feature only) and Sync Graph Settings
- Titles (2026-11-23): when a source has no title, create one; a created title carries no asterisk or other mark
- Roles: before settling on Elaboration, ask whether a message clears a named belief (Objection removed), turns an idea around (Reframe), describes the transformed state (Chrysalis), gives a first-hand account (Testimony) or completes the argument (Capstone). The handoff says more
- Unnamed Laws (2026-11-23): when a message shows a spiritual Law at work without naming it, add the Law as a subject if it deserves a place among the message's subjects; otherwise add its name as a keyword
- Message notes (2026-11-24): a message's `notes` hold only what brings a reader deeper understanding of the message. Everything else is recorded in another place (the fields, spirit and medium files, GitHub's history, `schema.md`) or it goes. A church where a message was received goes in notes, with `gathering: ""`. The review of older notes is finished. Notes show on the site, on the message's page, after the excerpt and just before the message, so write them as plain sentences for readers
- Minted 2026-12-25 to 2026-12-31: `in-the-world-not-of-it`, `a-broken-heart-can-open`, `love-ends-loneliness`, `god-uses-you-unseen` and `welcoming-change`. Raise any message that develops one of them. Many spirits say "do not resist the change", so expect witnesses for `welcoming-change`
- Never make up a gathering (2026-12-28): if a message's details do not list one, ask the curator; if she does not know, leave it blank
- The DLSF style guide (2026-12-28) applies to every message and to everything written around them; `schema.md`, section 6, holds the rules. Spelling and capitals may be brought to it without asking, and every change is still shown to the curator. "Channeled" keeps one l. 1963-12-26-ds-mary stays as published
- "Teaching the Prayer Practice" goes only on a message that teaches how to pray, or gives a prayer as a main part of its guidance (2026-12-28)
- Words the spirit did not say go in square brackets in message text
- Subject vocabulary: 98 subjects under 21 main categories; CI validates every subject and prints a usage census on every push
- The curator's paste is the original transcript: when it differs from a published copy, work from the paste with only the fixes she approves. For a message already in the archive she decides case by case
- comfort-dulls-longing is the bright, contented soul that sees nothing of value in the Divine Love path; the soul that a leading mind has starved of the Love is the pen candidate `the-starved-soul`
- Aekarius also gives his name as Icarious and Icarius; both are aliases in his spirit file, and his messages carry his id
- Every spiritual Law is to be listed as a subject (2026-12-07). The Law of Desire is now one, set apart from the Law of Attraction and the Law of Activation; raise every message that names it or teaches that desire shapes a life. Its thread is `desire-shapes-a-life` (minted 2026-12-10, wording made plainer 2026-12-11)
- The Law of Give and Receive is a subject (2026-12-11; the curator's name for it, not "Giving and Receiving"): the more a soul gives in love, the more it receives. Raise every message that teaches it
- Excerpts: an excerpt is the spirit's exact words from one unbroken passage, whole sentences where possible, with an ellipsis (…) where a sentence is cut. Every message has one, and `validate_messages.py` checks it
- Descriptions are about the message; details of the spirit's earth life go in the spirit file
- Keywords (2026-12-13): keep the number of keywords, but each one short, three words or fewer, and not a long phrase already in the message text
- `the-gift-and-the-channel` is about any gift God gives a soul (curator's word, 2026-12-16); Direct Voice is one special gift a circle has prayed for over many years
- The body made ready for Direct Voice is a recorded pattern (2026-12-16) and is to become its own thread. Add each new body message to its Patterns entry and tell the curator. When cataloguing reaches the 2018 messages, remind her and read the body messages together (the handoff, Next, says how)
- `in-the-world-not-of-it` holds the two halves together, living among people and not belonging to their conditions; it is fenced from `earth-conditions-and-prayer` too. A message giving one half alone is a sighting
- `unique-in-harmony` covers differences of person as well as of tradition (2026-12-13)
- A Direct Voice sitting whose source title has no "(DV)" may still be one: ask the curator. If she does not know, leave `gathering` blank (2017-11-02-af-jesus)
- Thomas Aquinas has a spirit file (2026-12-13)
- `testing-truth-with-god` (penned 2026-12-07 from Patterns): a truth is tested in the soul with God, not settled by other people; raise any message that develops it
- Prayer for one person belongs in `prayer-changes-world-conditions` (ruling 2026-12-06): prayer sets the same laws working whether it is for one person or for many
- Samuel is Samuel of the Bible (curator's word); his spirit file and both biblical lists in `metadata/collections.yml` carry him
- Essential-teaching pages on the site (2026-12-08): each message is a heading, "date - linked title", with its door beneath it as a plain line

## Deferred / pending

- Chains reading of the messages that have no log entry (see Current state)
- Context-note audit: move each older context note in the log to the message's `notes` or the spirit or medium file, drop the prayer-file pointers, then retire the `(context)` kind in `validate_chains.py`, the `chains-log.md` design block and the handoff together. Propose the moves to the curator first
- Chrysalis audit (the handoff lists the candidates; `soul-expiation` holds 2018-07-14-af-seretta-kem and `two-paths` holds 2017-07-30-af-augustine as candidates)
- audio_url to be populated as recordings are found
- Possible tenth collection for children and the young (Children & Future Generations subject exists)
- Usage census data to inform a possible future merge of the two Surrender subjects
- Keyword frequency analysis (curator's Obsidian note): hub pages for 5+ frequency keywords if warranted
- The who-jesus-was Foundation anchor is a three-way build-time choice (1963-12-26-ds-mary, 2018-11-26-af-jesus, 2019-01-27-af-jesus)
- The `two-paths` Capstone is a two-way build-time choice (2016-05-02-af-andrew, which holds the role, and 2018-05-12-af-luke, which names the at-onement gate)
- The `earth-conditions-and-prayer` remedy wording (daily prayer, widened by messages to love in ordinary contact, joy, and the standing alliance with Heaven) is settled once at build, per that roster's structural note
- Site speed: timed 2026-12-13 (the home-page preload is fixed and the index loads quickly; see the handoff). The curator left the trimming of the 5.2 MB site index for later
- Doors: some older ones have no full stop, some are quoted or reworded lines from the message, and many share the shape "X is not this. It is that." They are renewed as each message is read for threads; a review of the rest when the curator wants one
- Obsidian vault: regenerate with `python .github/scripts/generate_vault.py` after commits; vault is derived and disposable; .obsidian/ and Notes/ are preserved; obsidian-vault/* is gitignored except Notes/