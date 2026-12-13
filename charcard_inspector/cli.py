"""Command line entry point for charcard-inspector."""

import argparse
import base64
import json
import struct
import sys
from pathlib import Path


def read_png_text_chunks(data: bytes) -> dict:
    """Return {keyword: text} for tEXt chunks in a PNG byte string."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    chunks = {}
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if ctype == b"tEXt" and b"\x00" in body:
            keyword, text = body.split(b"\x00", 1)
            chunks[keyword.decode("latin-1")] = text.decode("latin-1")
        pos += 12 + length
        if ctype == b"IEND":
            break
    return chunks


def load_card(path: Path) -> dict:
    """Load a character card from a PNG or JSON file."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        chunks = read_png_text_chunks(data)
        for key in ("ccv3", "chara"):
            if key in chunks:
                return json.loads(base64.b64decode(chunks[key]))
        raise ValueError(
            "no character data found in PNG "
            "(the image was probably re-encoded and the card stripped)"
        )
    return json.loads(data.decode("utf-8"))


def summarize(card: dict) -> dict:
    """Build a short summary of a character card."""
    inner = card.get("data", card)
    book = inner.get("character_book") or {}
    entries = book.get("entries") or []
    extensions = inner.get("extensions") or {}
    return {
        "name": inner.get("name", "(unnamed)"),
        "spec": card.get("spec", "unknown"),
        "description_chars": len(inner.get("description") or ""),
        "first_message_chars": len(inner.get("first_mes") or ""),
        "world_book_entries": len(entries),
        "has_embedded_scripts": bool(extensions.get("regex_scripts")),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="charcard-inspector",
        description="Inspect an AI character card (PNG or JSON).",
    )
    parser.add_argument("path", help="path to a .png or .json character card")
    parser.add_argument("--json", action="store_true", help="print JSON output")
    args = parser.parse_args(argv)
    try:
        summary = summarize(load_card(Path(args.path)))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for key, value in summary.items():
            print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
