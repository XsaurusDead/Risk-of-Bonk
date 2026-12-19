"""Keeps the C++ sources pure ASCII so every compiler/code page reads them the same way.

Non-ASCII characters inside string literals become \\uXXXX escapes (TEXT("Münze") -> TEXT("M\\u00FCnze")),
non-ASCII characters in comments are transliterated. Run it after editing German texts in the code:

    python3 Tools/escape_source.py
"""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Source")
TRANSLIT = {"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss", "–": "-", "—": "-",
            "…": "...", "·": "-", "×": "x", "°": " deg", "„": '"', "“": '"', "”": '"', "»": '"', "«": '"', "’": "'"}


def convert(text):
    out = []
    i = 0
    state = "code"  # code, string, char, line_comment, block_comment
    while i < len(text):
        c = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if state == "code":
            if c == "/" and nxt == "/":
                state = "line_comment"
            elif c == "/" and nxt == "*":
                state = "block_comment"
            elif c == '"':
                state = "string"
            elif c == "'":
                state = "char"
        elif state in ("string", "char"):
            if c == "\\":
                out.append(c + nxt)
                i += 2
                continue
            if (state == "string" and c == '"') or (state == "char" and c == "'"):
                state = "code"
            elif ord(c) > 127:
                code = ord(c)
                out.append("\\u%04X" % code if code <= 0xFFFF else "\\U%08X" % code)
                i += 1
                continue
        elif state == "line_comment":
            if c == "\n":
                state = "code"
        elif state == "block_comment":
            if c == "*" and nxt == "/":
                out.append("*/")
                i += 2
                state = "code"
                continue
        if ord(c) > 127:
            out.append(TRANSLIT.get(c, "?"))
        else:
            out.append(c)
        i += 1
    return "".join(out)


def main():
    changed = 0
    for folder, _, files in os.walk(ROOT):
        for name in files:
            if not name.endswith((".h", ".cpp", ".cs")):
                continue
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            new = convert(text)
            if new != text:
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new)
                changed += 1
                print("escaped", os.path.relpath(path, ROOT))
    bad = []
    for folder, _, files in os.walk(ROOT):
        for name in files:
            if name.endswith((".h", ".cpp", ".cs")):
                data = open(os.path.join(folder, name), "rb").read()
                if any(b > 127 for b in data):
                    bad.append(name)
    print(f"{changed} file(s) changed; non-ASCII left in: {bad or 'none'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
