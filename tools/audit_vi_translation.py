"""Audit the Vietnamese gettext catalog against the Python source tree.

This is intentionally a read-only audit. It reports coverage and mechanical
problems without changing translations, so it can be used before every
translation review or release.
"""

from __future__ import annotations

import ast
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "locale" / "vi" / "LC_MESSAGES" / "strings.po"
SKIP_PARTS = {".git", ".venvqt6", ".venv314", "__pycache__", "build", "dist"}


def parse_po(path: Path) -> dict[str, str]:
    catalog: dict[str, str] = {}
    msgid = msgstr = None
    field = None

    for line in path.read_text(encoding="utf-8").splitlines() + [""]:
        if not line.strip():
            if msgid is not None:
                catalog[msgid] = msgstr or ""
            msgid = msgstr = None
            field = None
            continue

        if line.startswith("msgid "):
            field = "msgid"
            msgid = ast.literal_eval(line[6:])
        elif line.startswith("msgstr "):
            field = "msgstr"
            msgstr = ast.literal_eval(line[7:])
        elif line.startswith('"'):
            value = ast.literal_eval(line)
            if field == "msgid" and msgid is not None:
                msgid += value
            elif field == "msgstr" and msgstr is not None:
                msgstr += value

    return catalog


def source_messages() -> tuple[set[str], int]:
    messages: set[str] = set()
    files = 0
    for path in ROOT.rglob("*.py"):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            continue
        files += 1
        for node in ast.walk(tree):
            if not (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "_"
                and node.args
            ):
                continue
            try:
                value = ast.literal_eval(node.args[0])
            except (ValueError, TypeError):
                continue
            if isinstance(value, str):
                messages.add(value)
    return messages, files


def format_tokens(value: str) -> Counter[str]:
    tokens = re.findall(
        r"%%|%(?:\([\w,]+\))?[+#0\- ]*\d*(?:\.\d+)?[a-zA-Z]|\{[^}]+\}",
        value,
    )
    return Counter(tokens)


def main() -> int:
    catalog = parse_po(CATALOG)
    source, source_files = source_messages()
    translated = {key for key, value in catalog.items() if key and value}
    empty = {key for key, value in catalog.items() if key and not value}
    missing = source - set(catalog)
    format_mismatch = {
        key
        for key, value in catalog.items()
        if key and format_tokens(key) != format_tokens(value)
    }
    same = {key for key, value in catalog.items() if key and key == value}

    suspect_terms = (
        "hộp giới hạn",
        "hộp tổ hợp",
        "biên giới",
        "độc thân",
        "chuột cắn",
        "làm đối tượng",
        "khoảng trống cầu",
        "điều này",
        "tập tin",
        "công đoàn",
        "giao lộ",
        "đi qua",
        "được sử dụng để",
    )
    suspect = {
        key
        for key, value in catalog.items()
        if key and any(term in value.lower() for term in suspect_terms)
    }

    print(f"catalog_entries={len(catalog)}")
    print(f"translated_entries={len(translated)}")
    print(f"empty_msgstr={len(empty)}")
    print(f"python_source_files={source_files}")
    print(f"source_messages={len(source)}")
    print(f"source_messages_missing_from_catalog={len(missing)}")
    print(f"format_token_mismatches={len(format_mismatch)}")
    print(f"identical_source_translation={len(same)}")
    print(f"suspect_translation_terms={len(suspect)}")

    if missing:
        print("\n[MISSING]")
        for value in sorted(missing):
            print(value.replace("\n", " / "))
    if format_mismatch:
        print("\n[FORMAT_MISMATCH]")
        for value in sorted(format_mismatch):
            print(value.replace("\n", " / "))
    if suspect:
        print("\n[SUSPECT_TERMS]")
        for value in sorted(suspect):
            print(repr((value, catalog[value])).encode("ascii", "backslashreplace").decode())

    return 1 if missing or empty or format_mismatch else 0


if __name__ == "__main__":
    raise SystemExit(main())
