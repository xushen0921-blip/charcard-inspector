# charcard-inspector

A small command-line tool for inspecting AI character cards.

It reads PNG character cards (the `chara` / `ccv3` tEXt chunks used by
SillyTavern-compatible clients) and JSON character cards, then prints a
summary: name, description length, first message length, world book entry
count, and whether the card carries embedded scripts.

## Why

Character cards are often shared as images. When an image is re-encoded by a
chat app, the embedded card data is silently stripped and the file becomes an
empty shell. This tool tells you in one command whether a card file still
contains its data.

## Usage

```bash
python -m charcard_inspector card.png
python -m charcard_inspector card.json
python -m charcard_inspector --json card.png
```

## Install

```bash
pip install -e .
```

## License

MIT
