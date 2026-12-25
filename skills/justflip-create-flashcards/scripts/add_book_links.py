#!/usr/bin/env python3
"""Add links to a book deck whose card descriptions start with the printed page.

For a deck built by the "Tracking progress through a book or course" recipe, every
`a` starts with `s. 35` / `p. 35` / `S. 35` (or a range, `s. 30–35`). This sets:

- `interest_link` to the book's PDF file name,
- each card's `link` to `#page=<that page>`,
- each deck's `deck_link` to `#page=<lowest page among its cards>`.

Nothing else is touched, so re-importing the result adds the links to cards the
user already has. Cards whose description names no page are reported and left
without a link. Existing links are kept unless --overwrite is given.
"""

import argparse
import json
import re
import sys
from pathlib import Path

PAGE = re.compile(r"\s*(?:s|p|pp|str|S)\.\s*(\d+|[ivxlcdm]+)\b", re.I)


def page_of(card: dict):
    match = PAGE.match(card.get("a") or "")
    return match.group(1) if match else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("content", help="Path to a multi- or single-deck .flashcards JSON")
    parser.add_argument("document", help="File name of the book's PDF, e.g. 'Guitar Method.pdf'")
    parser.add_argument("--output", help="Where to write; defaults to rewriting the input")
    parser.add_argument("--overwrite", action="store_true", help="Replace links that are already set")
    args = parser.parse_args()

    document = Path(args.document).name
    if not document.lower().endswith(".pdf"):
        raise SystemExit("The document must be a PDF file name.")

    path = Path(args.content)
    payload = json.loads(path.read_text(encoding="utf-8"))
    decks = payload["decks"] if "decks" in payload else [payload]

    def put(target: dict, key: str, value: str, after: str) -> dict:
        if target.get(key) and not args.overwrite:
            return target
        items = [(k, v) for k, v in target.items() if k != key]
        index = next((i + 1 for i, (k, _) in enumerate(items) if k == after), len(items))
        items.insert(index, (key, value))
        return dict(items)

    linked = 0
    missing = []
    for deck in decks:
        numbers = []
        cards = []
        for card in deck.get("cards", []):
            page = page_of(card)
            if page is None:
                missing.append(f"{deck.get('deck')}: {card.get('q')}")
                cards.append(card)
                continue
            if page.isdigit():
                numbers.append(int(page))
            cards.append(put(card, "link", f"#page={page}", after="a"))
            linked += 1
        deck["cards"] = cards
        if numbers:
            updated = put(deck, "deck_link", f"#page={min(numbers)}", after="deck")
            deck.clear()
            deck.update(updated)

    updated = put(payload, "interest_link", document, after="interest")
    payload.clear()
    payload.update(updated)

    output = Path(args.output) if args.output else path
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{output.name}: {linked} card links, {len(decks)} decks, interest → {document}")
    for item in missing:
        print(f"warning: no page found — {item}", file=sys.stderr)


if __name__ == "__main__":
    main()
