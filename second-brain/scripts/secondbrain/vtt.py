"""Zoom / Teams .vtt transcript -> compact `Speaker: text` lines (fallback when no connector)."""
import re

_TS = re.compile(r"^\d{2}:\d{2}(?::\d{2})?\.\d{3} --> ")
_VOICE = re.compile(r"^<v ([^>]+)>(.*?)(?:</v>)?$")  # Teams style


def to_text(vtt: str) -> str:
    turns = []  # [speaker, text]
    for line in vtt.splitlines():
        line = line.strip()
        if not line or line == "WEBVTT" or line.isdigit() or _TS.match(line) or line.startswith("NOTE"):
            continue
        v = _VOICE.match(line)
        if v:
            speaker, text = v.group(1).strip(), v.group(2).strip()
        else:
            speaker, sep, text = line.partition(": ")  # Zoom style
            if not sep or len(speaker) > 60:
                speaker, text = "", line
        if turns and turns[-1][0] == speaker:
            turns[-1][1] += " " + text
        else:
            turns.append([speaker, text])
    return "\n".join(f"{s}: {t}" if s else t for s, t in turns)
