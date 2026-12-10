"""Zoom / Teams .vtt transcript -> compact `Speaker: text` lines (fallback when no connector)."""
import re

_TS = re.compile(r"^\d{2}:\d{2}(?::\d{2})?\.\d{3} --> ")
_VOICE = re.compile(r"^<v(?:\.[\w.-]+)?\s+([^>]+)>(.*)$")  # Teams style, optional <v.class Name>
_TAG = re.compile(r"</?[a-z][^>]*>")


def to_text(vtt: str) -> str:
    turns, in_note = [], False  # [speaker, text]
    lines = [l.strip() for l in vtt.splitlines()]
    for i, line in enumerate(lines):
        if in_note or line.startswith(("NOTE", "STYLE", "REGION")):
            in_note = bool(line)  # these blocks run until a blank line
            continue
        if line and i + 1 < len(lines) and _TS.match(lines[i + 1]):
            continue  # cue identifier (Teams: uuid/12-0)
        if not line or line.startswith("WEBVTT") or line.isdigit() or _TS.match(line):
            continue
        v = _VOICE.match(line)
        if v:
            speaker, text = v.group(1).strip(), _TAG.sub("", v.group(2)).strip()
        else:
            line = _TAG.sub("", line)
            speaker, sep, text = line.partition(": ")  # Zoom style
            if not sep or len(speaker) > 60:
                speaker, text = "", line
        if turns and turns[-1][0] == speaker:
            turns[-1][1] += " " + text
        else:
            turns.append([speaker, text])
    return "\n".join(f"{s}: {t}" if s else t for s, t in turns)
