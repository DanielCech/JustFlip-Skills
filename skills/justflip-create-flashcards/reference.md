# JustFlip Flashcard Content Reference

Use this reference when producing files for the JustFlip app's **content creation** import flow.

## Supported output types

- `.flashcards`: JSON only
- `.flashcards.zip`: ZIP bundle with `content.json` plus optional media

The app also accepts `.flashcard` / `.flashcard.zip` naming for content import, but this public skill defaults to `.flashcards` / `.flashcards.zip` because the current JustFlip codebase and tests use those names for generated examples while still falling back to the content schema during import.

## Required top-level JSON

```json
{
  "format": "flashcard-content",
  "version": "1",
  "interest": "Interest Name",
  "interest_icon": "brain.head.profile",
  "deck": "Deck Name",
  "deck_q_lang": "en",
  "deck_a_lang": "cs",
  "cards": [
    {
      "q": "Question",
      "a": "Answer"
    }
  ]
}
```

### Interest icon

`interest_icon` is an optional top-level SF Symbol name for the interest. It is
the same value selected in the app’s Create Interest / Edit Interest picker.
Choose it from [interest_icons.md](interest_icons.md), using the exact symbol
name. The app applies it only when the imported interest has no icon yet, so a
user’s existing choice is preserved on re-import.

### Interest link

`interest_link` is an optional top-level link for the interest: the document or
web page the whole interest comes from. See [Links](#links).

## Multi-deck JSON

```json
{
  "format": "flashcard-content",
  "version": "1",
  "interest": "Interest Name",
  "decks": [
    {
      "deck": "Deck A",
      "deck_q_lang": "en",
      "deck_a_lang": "cs",
      "cards": [
        {
          "q": "Question",
          "a": "Answer"
        }
      ]
    }
  ]
}
```

## Deck fields

- `deck`: required deck name
- `deck_icon`: optional SF Symbol name
- `deck_link`: optional link for the deck, see [Links](#links)
- `deck_q_lang`: default BCP 47 language tag for questions
- `deck_a_lang`: default BCP 47 language tag for answers

## Card fields

- `q`: question text
- `a`: answer text
- `q_lang`, `a_lang`: per-card language overrides
- `note`: optional author / AI comment, ignored by import
- `q_image`, `q_audio`, `q_pdf`: question-side media filename
- `a_image`, `a_audio`, `a_pdf`: answer-side media filename
- `q_image_description`, `a_image_description`: text VoiceOver reads for that side's image
- `q_image_license`, `a_image_license`: licence / attribution shown from the card's info button
- `magnifier`: optional Bool, default `true` — `false` hides the ZOOM action for this card's photos (e.g. when enlarging would give the answer away)
- `kind`: optional card kind — `"standard"` (default) or `"progressTracker"` (alias key: `type`)
- `progress`: optional, progress trackers only — starting completion, 0–100 (a value ≤ 1 is read as a 0…1 fraction); omitted means 0
- `link`: optional link for the card (any kind, trackers included), see [Links](#links)

At least one of `q` or `a` should be present.

## Links

A link says where an interest, a deck or a card comes from. The learner follows
it with *Open Link* in the item's menu (in a review: the paperclip beside Ask AI,
once the card is turned over). A PDF opens inside the app at the linked page; a
web address opens in the in-app browser. Links are free and optional.

A link is one line of text in one of four forms:

| Form | Example | Meaning |
|---|---|---|
| web address | `https://example.com/chapter-2` | must start with `https://` |
| document | `Guitar Method.pdf` | a PDF by **file name only** — no folder, no path |
| document and page | `Guitar Method.pdf#page=14` | the page **printed** as 14 |
| place alone | `#page=14` | page 14 of the link above it |

- Keys: top-level `interest_link`, per-deck `deck_link`, per-card `link`
  (an image-occlusion group takes one `link` for all its cards).
- A place alone takes the rest from above: a card's from its deck's link, and when
  the deck has none or only a place, from the interest's. Name the document once,
  on the interest; put `#page=N` on decks and cards.
- Only a place is inherited. A card without `link` has no link, whatever its deck
  and interest have — give every card a `link` when its page is known.
- Pages are the printed page numbers (`#page=14`, `#page=xii`), not the PDF's
  page index. The app finds the printed number through the PDF's page labels and
  falls back to counting from the first page when the PDF has none. Check with
  `pdfinfo` / a viewer whether the PDF carries page labels; if it does not and
  its front matter shifts the numbering, tell the user.
- The document is never packed into the file and never copied into the app. The
  learner keeps it in iCloud Drive or on the device, and the first time a link is
  followed the app asks for the folder that holds it. The file name in the link
  must match the real file name exactly (case and accents aside).
- On re-import, a link in the file replaces the one in the app; a missing or
  blank link keeps what the app has. So adding links to an already imported deck
  is a plain re-import — as long as `q` and `a` are unchanged.
- Text in any other form is kept but cannot be followed. Do not put prose,
  several addresses or `http://` addresses in a link.

```json
{
  "format": "flashcard-content",
  "version": "1",
  "interest": "Guitar Method",
  "interest_link": "Guitar Method.pdf",
  "decks": [
    {
      "deck": "06 · Left hand",
      "deck_link": "#page=30",
      "cards": [
        { "q": "What is the one-finger-per-fret rule?", "a": "Each finger covers one fret of a four-fret span.", "link": "#page=31" },
        { "q": "6.3 · Chromatic 1–2–3–4", "a": "p. 31 · 60 BPM, eighth notes", "kind": "progressTracker", "link": "#page=31" }
      ]
    }
  ]
}
```

## Progress trackers

A progress tracker is a non-review card: the app shows a name and a 0–100 % bar
the user adjusts themselves. Trackers never enter review sessions or SRS — they
track practiced skills (songs in a repertoire, techniques, exercises, long-term
goals) rather than recall.

```json
{ "q": "Blackbird", "a": "Fingerpicking, verse tempo 90",
  "kind": "progressTracker", "progress": 60 }
```

- `q` is the tracker **name** (required); `a` is an optional one-line description.
- Media fields, language tags, TTS spoken forms, LaTeX and code rules do not
  apply to trackers — keep them plain text.
- **Trackers are a JustFlip Pro feature and strictly opt-in**: emit them only
  after the user explicitly confirmed they want tracking (ask first when the
  material merely suggests it, mentioning the Pro requirement). Mixing
  flashcards and trackers in one deck is fine.
- On re-import, an existing tracker's stored progress is preserved — the file's
  `progress` value only seeds newly created trackers.
- Re-import matches decks by name and cards by their exact `q` **and** `a`. Renaming
  a tracker (or editing its description) therefore imports it as a new card next
  to the old one, and its progress does not carry over. When regenerating a deck
  the user has already imported, tell them to delete the old interest first.

### Tracking progress through a book or course

When the user wants to track reading and practice through a book (method book,
textbook, course with chapters), the user must be able to find every tracker in
the book. **Mirror the book's own structure and numbering.**

Structure:

- One interest per book; `interest` = the book title. One deck per chapter, in book
  order, named `"NN · Chapter title"` with the two-digit chapter number
  (`"06 · Levá ruka"`).
- Appendices that contain practice material (drills, groove library, repertoire)
  get their own deck `"A · Title"`. Purely reference appendices (cheat sheet,
  glossary, blank diagrams) share one final deck (`"Appendices"` in the book's
  language, e.g. `"Přílohy"`) with one tracker each, `q` = `"A · Title"`.
- First card of every chapter deck is a reading tracker: `q` = `"6 · Read chapter"`
  in the book's language (`"6 · Čtení kapitoly"`), `a` = page range and main
  section topics (`"p. 30–35 · Hand position · Shifts · Ghost notes"`).
- Then the practice trackers **in book order** (page → section → task): named
  exercises, pieces/etudes/songs, grooves, metronome drills, tasks from exercise
  boxes, one tracker per week of a multi-week plan, one tracker per daily routine.
- Sidebars (tips, warnings, summaries, theory boxes, listening notes) are reading,
  not trackers. A task that only restates a named exercise is folded into that
  exercise's description, not duplicated.

Numbering in `q` (≤ ~50 characters):

- Prefix with the number of the book section the item is printed in:
  `"7.7 · Groove 3: octave funk in G"`. Before the first section, use the chapter
  number. Appendix sections: `"B.2 · …"`.
- Items of a task box (end-of-chapter "Exercises" box and similar lists): the
  section the box follows plus the task's position in the box —
  `"6.9 · Task 1: Finger pressure test"` (Czech: `"6.9 · Úkol 1: Test síly prstů"`).
  Several tasks merged into one tracker: `"Task 1–2"`. Gaps in the numbering are
  fine when tasks were folded into named exercises.
- An item that already has its own number in the book (`Exercise 5.3`, `Etude 2`,
  `Drill 12`, `Week 3`, `Step 4`) keeps it after the section prefix; the box and task
  number then go into the description. A checklist or worksheet covering a whole
  box is one tracker without a task number.

Description `a` (≤ ~160 characters, one line): start with the **printed** page
number and, if the item is in a box, the box label — `"p. 35, Exercises · …"`
(Czech: `"s. 35, Cvičení · …"`, `"s. 39, rámeček Oktávy, úkol 1 · …"`) — then the
concrete goal: tempo, key, time, "done when" criterion.

Links: set `interest_link` to the book's PDF file name, each chapter deck's
`deck_link` to `#page=<first page of the chapter>`, and every tracker's `link` to
`#page=<the page its description starts with>` (see [Links](#links)). The page in
the link and the page in the description are always the same printed number.
For a deck that already follows this recipe, `scripts/add_book_links.py
"<deck>.flashcards" "<Book>.pdf"` derives all three from the descriptions and
changes nothing else, so the user can re-import the file over the deck they have.

Locate every tracker in the **final PDF / printed book**, not in sources or
paraphrases: `pdftotext -layout` gives one page per form feed with the printed page
number in the footer, running headers name the chapter, and numbered section
headings start at column 0. Source files (LaTeX, Markdown) are fine for drafting
the list of trackers, but section and page numbers must match what the reader sees.
For a long book, draft the trackers first, then do a separate pass that maps each
tracker to section, page, box and task, and apply the numbering from that map in
one script so the format stays consistent. Every tracker must be found; report any
that are not.

```json
{
  "deck": "06 · Levá ruka",
  "deck_link": "#page=30",
  "cards": [
    { "q": "6 · Čtení kapitoly", "a": "s. 30–35 · Postoj ruky · Simandl · Ghost notes", "kind": "progressTracker", "link": "#page=30" },
    { "q": "6.3 · Chromatika 1–2–3–4", "a": "s. 31 · 60 BPM, osminy · pak permutace", "kind": "progressTracker", "link": "#page=31" },
    { "q": "6.9 · Úkol 1: Test síly prstů", "a": "s. 35, Cvičení · Povoluj tlak, dokud tón nedrnčí", "kind": "progressTracker", "link": "#page=35" }
  ]
}
```

## Language tags

Always set language tags when practical for better TTS and audio-learning behavior.

```json
{
  "format": "flashcard-content",
  "version": "1",
  "interest": "English-Czech Vocabulary",
  "deck_q_lang": "en",
  "deck_a_lang": "cs",
  "cards": [
    {
      "q": "image",
      "a": "obrázek, image{imidž} člověka"
    }
  ]
}
```

## Math content

The app renders LaTeX directly from card text.

- Inline math: `$<latex>$`
- Inline math with spoken text: `$<latex>${<spoken form>}`
- Block math: `$$<latex>$$` on dedicated lines
- Block math with spoken text: put `{<spoken form>}` immediately after the closing `$$`
- Block math renders centred at ~1.6× body size and shrinks to the card width if
  too wide. Use it for any side that is only a formula — inline `$…$` stays body
  size and left-aligned, which leaves a short formula small on an empty card.

Do **not** generate math images.

## Code blocks & syntax highlighting

Card text is Markdown. The app renders fenced code blocks with native syntax highlighting driven by the fence language tag:

    ```swift
    let greeting = "Hello"
    ```

Supported languages (aliases in parentheses):

| Tag | Aliases |
| --- | --- |
| `swift` | — |
| `python` | `py`, `python3` |
| `javascript` | `js`, `jsx`, `node` |
| `typescript` | `ts`, `tsx` |
| `java` | — |
| `kotlin` | `kt`, `kts` |
| `c` | `h` |
| `cpp` | `c++`, `cc`, `cxx`, `hpp` |
| `csharp` | `cs`, `c#` |
| `objectivec` | `objc`, `objective-c`, `m` |
| `go` | `golang` |
| `rust` | `rs` |
| `ruby` | `rb` |
| `php` | — |
| `sql` | — |
| `bash` | `sh`, `shell`, `zsh` |
| `smalltalk` | `st`, `pharo`, `squeak` |
| `json` | — |
| `yaml` | `yml` |

Rules:

- Always tag fenced blocks with the language when you know it. Tags are case-insensitive identifiers (letters, digits, `+#._-`).
- A missing or unknown tag is safe: the block falls back to plain monospaced rendering. Prefer the real language name over omitting the tag.
- Keep code lines under roughly 30 characters so blocks fit a phone screen without wrapping.
- Do **not** embed pre-classified token spans (`language`/`spans`/`kind` JSON) in card text. Span payloads belong to JustFlip's internal rich-document format and are not accepted by the `flashcard-content` schema — the app tokenizes automatically from the fence tag.

## Spoken text for TTS

A `{...}` group overrides speech output for the content it follows — but the parser
consumes it after **exactly four hosts**. Anywhere else the braces fall through and
are drawn on the card.

| Host | Example |
| --- | --- |
| inline math | `$c^2${c squared}` |
| image | `![image]{a red apple}` |
| block-math closing fence | `$${V equals S p times v}` |
| bracketed text | `[CRDT]{see-ar-dee-tee}` |

`[visible]{spoken}` is the general-purpose form: it takes any text, and nests inside
emphasis because emphasis is a style toggle rather than a wrapper —
`*[F♯ major]{F sharp major}*` renders italic and speaks correctly.

```text
[debt]{det}               ✅
*[shi]{shee}*             ✅
debt{det}                 ❌ renders as "debt{det}"
*B minor*{B minor}        ❌ renders as "B minor{B minor}"
```

Braces inside fenced or inline code are safe — code is never inline-parsed, so a
Kotlin `"${name.length}"` template needs no escaping.

Reserve hints for what TTS actually gets wrong: `♯` and `♭`, formulas, acronyms,
romanised syllables, and degree lists like `[1 – ♭3 – 5]{one, minor third, perfect
fifth}`. A hint that repeats already-correct text is noise.

## Display blocks

A `:::` fence sets how a block is presented. Content inside parses with the normal
inline rules.

```text
::: hero
あ
:::
```

| Style | Rendering | Use for |
| --- | --- | --- |
| `hero` | ~4× body size, centred | A side that **is** a glyph, symbol or single short word being recognised — not a formula |
| `center` | body size, centred | Short answers, captions |

- The style name is case-insensitive; `centre` is accepted for `center`.
- Blank lines inside a block split it into several paragraphs, all keeping the style.
- Notes belong **outside** the block so they stay body text.
- Hero scales text only: inline math (`$…$`) inside it stays at body size, so a
  formula-only side belongs in a `$$` block, not in `::: hero`.
- An unrecognised style renders as an ordinary paragraph, and an unterminated block
  keeps its content — so neither loses the author's text.
- Presentation only: `plainText`, search, export and the speech projection are
  identical with or without a display block.

## Mermaid diagrams

A fenced block tagged `mermaid` renders as a diagram. It is stored as an ordinary
code block, so older app versions show the source.

- Rendered families: `graph`/`flowchart`, `sequenceDiagram`, `stateDiagram` /
  `stateDiagram-v2`, `classDiagram`, `erDiagram`. The header is the first
  non-comment line and is case-insensitive.
- Anything else, a missing header, more than 60 lines or more than 2 000
  characters renders as code.
- A side containing a diagram must contain only that one fenced block.
- Card-size limits and forbidden syntax: see SKILL.md → Diagrams.

## Generated images

- Images must be raster (PNG preferred, JPEG for photos). SVG is not displayed;
  convert it first (`scripts/svg_to_png.sh`, which uses `rsvg-convert` or
  ImageMagick and renders 1 200 px wide on a white plate).
- A side whose text is empty and which has an image is laid out as a whole-side
  picture that fills the card.

## Card layouts

The app picks a side's layout from its content; there is no layout field.

| Layout | Side content | How it renders |
|---|---|---|
| Text | text only | fitted text (`::: hero` / `::: center` for display text) |
| Picture | image, empty text | the image fills the whole card |
| Captioned picture | image + one short line | the line on top, the image filling the rest of the card |
| Text + picture | image + longer text | text first, the image squeezed into what is left — **avoid** |
| Diagram | one ```` ```mermaid ```` block | the diagram fills the card |

Every side has a "…" button that opens its full content (labelled "… More" next to ZOOM); a side with a large
image (≥ 512 px on its longest edge) or a diagram also gets a ZOOM button, and
tapping a picture in the full-content sheet opens it full screen. Zooming is a
fallback, not a layout: author so the card reads without it — Picture or
Captioned picture, with the explanation on the other side.

## ZIP layout

```text
deck-name.flashcards.zip
├── content.json
├── images/
├── audio/
└── pdfs/
```

Rules:

- Media field values must be filenames, not paths.
- Image files belong in `images/` (PNG or JPEG — never SVG).
- Audio files belong in `audio/`.
- PDF files belong in `pdfs/`.
- Every referenced file must exist in the ZIP.

## Important scope boundary

This skill targets **content creation** imports only.

It does **not** generate the full JustFlip exchange / backup schema with UUIDs, timestamps, and SRS progress unless the user explicitly asks for that different format.
