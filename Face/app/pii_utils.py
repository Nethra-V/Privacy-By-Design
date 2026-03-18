import re
from typing import List, Dict, Any

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?91[-\s]?)?[6-9]\d{9}")
AADHAAR_RE = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")
PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
DATE_RE = re.compile(r"\b(?:\d{1,2}[-/\.]\d{1,2}[-/\.]\d{2,4}|\d{4}[-/\.]\d{1,2}[-/\.]\d{1,2})\b")

def detect_pii(tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    hits: List[Dict[str, Any]] = []
    for t in tokens:
        text = (t.get("text") or "").strip()
        if not text:
            continue
        bbox = t["bbox"]
        for tname, pattern in (
            ("email", EMAIL_RE),
            ("phone", PHONE_RE),
            ("aadhaar", AADHAAR_RE),
            ("pan", PAN_RE),
            ("date", DATE_RE),
        ):
            if pattern.search(text):
                hits.append({"type": tname, "bbox": bbox, "text": text})
                break
    return hits
