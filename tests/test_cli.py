import base64
import json
import struct
import zlib

from charcard_inspector.cli import load_card, summarize


def make_png(chunks):
    def chunk(ctype, body):
        crc = zlib.crc32(ctype + body) & 0xFFFFFFFF
        return struct.pack(">I", len(body)) + ctype + body + struct.pack(">I", crc)

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    for keyword, text in chunks.items():
        out += chunk(b"tEXt", keyword.encode() + b"\x00" + text.encode())
    out += chunk(b"IEND", b"")
    return out


def test_png_card(tmp_path):
    card = {"spec": "chara_card_v2", "data": {"name": "Test", "description": "hi"}}
    encoded = base64.b64encode(json.dumps(card).encode()).decode()
    path = tmp_path / "card.png"
    path.write_bytes(make_png({"chara": encoded}))
    summary = summarize(load_card(path))
    assert summary["name"] == "Test"
    assert summary["description_chars"] == 2


def test_stripped_png(tmp_path):
    path = tmp_path / "empty.png"
    path.write_bytes(make_png({}))
    try:
        load_card(path)
    except ValueError as exc:
        assert "no character data" in str(exc)
    else:
        raise AssertionError("expected ValueError")
