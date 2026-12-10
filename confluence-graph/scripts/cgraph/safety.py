"""Vendored from second-brain/scripts/secondbrain/safety.py (each skill zips standalone; a test keeps them identical below this line).
Trust-boundary scan run on every capture before it touches disk.

BLOCK: data that must never sit in a personal knowledge base (PHI, credentials).
FLAG:  sensitive but legitimate exec content (MNPI, privilege); saved with a sensitivity tag.
shortcut: regex heuristics, not a DLP engine; your company's Purview/DLP remains the control of record.
"""
import re

BLOCK = {
    "ssn": r"\b\d{3}[- ]\d{2}[- ]\d{4}\b",
    "mrn": r"\b(?:MRN|medical record (?:no|number|#))\b[\s:#.]*\d{5,}",
    "dob": r"(?:\bDOB\b|\bD\.O\.B\.?|\bdate of birth\b)\s*[:\-]?\s*\d[\d/.\- ]{4,}\d",
    "patient-name": r"\b(?:patient|pt|subject)\.?\s*name\s*[:#]\s*[A-Za-z'-]+(?:[ \t]+[A-Za-z'-]+){0,2}",
    # the ID token must contain a digit, so "patient numbers are below plan" stays legal
    "patient-id": r"\b(?:patient|pt|subject|subj)\.?\s*(?:(?:initials|id|no\.?|number)\b|#)\s*[:#]?\s*(?=[\w-]*\d)[A-Z0-9][\w-]*"
                  r"|\b(?:patient|subject)\s+\d{3,}(?:-\d+)+\b",
    "secret": r"\b(?:password|passwd|api[_-]?key|secret)\s*[:=]\s*\S{6,}|\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b",
    "card": r"\b(?:card|visa|mastercard|amex|credit)\b\D{0,20}(?:\d[ -]?){13,16}\b",  # keyword-anchored: PO/SAP numbers pass
}
FLAG = {
    "mnpi": r"\b(?:MNPI|material non-?public|insider list|top[- ]?line(?: results| data| readout)?|unblind\w*|"
            r"interim analysis|DSMB|data readout|phase (?:[123]|I{1,3})\w? readout|"
            r"term sheet|acquisition target|merger|earnings guidance|PDUFA|complete response letter)\b",
    "privileged": r"\b(?:attorney[- ]client|privileged (?:and|&) confidential|legal hold)\b",
}
_BLOCK = {k: re.compile(v, re.I) for k, v in BLOCK.items()}
_FLAG = {k: re.compile(v, re.I) for k, v in FLAG.items()}


def _luhn(digits: str) -> bool:
    nums = [int(c) for c in re.sub(r"^\D*", "", digits) if c.isdigit()][::-1]
    total = sum(n if i % 2 == 0 else (n * 2 - 9 if n > 4 else n * 2) for i, n in enumerate(nums))
    return 13 <= len(nums) <= 16 and total % 10 == 0


def _hits(text, patterns):
    for kind, rx in patterns.items():
        for m in rx.finditer(text):
            if kind == "card" and not _luhn(m.group()):
                continue
            yield kind, m


def scan(text: str) -> dict:
    """{'block': [(kind, line_no, excerpt)], 'flag': [kind, ...]}"""
    blocked = [(k, text.count("\n", 0, m.start()) + 1, m.group()[:40]) for k, m in _hits(text, _BLOCK)]
    flagged = sorted({k for k, _ in _hits(text, _FLAG)})
    return {"block": blocked, "flag": flagged}


def redact(text: str) -> str:
    """Mask every BLOCK hit; overlapping hits are merged, then replaced back to front."""
    merged = []
    for start, end in sorted(m.span() for _, m in _hits(text, _BLOCK)):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    for start, end in reversed(merged):
        text = text[:start] + "[REDACTED]" + text[end:]
    return text
