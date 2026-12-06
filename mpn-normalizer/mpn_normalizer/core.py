"""mpn_normalizer.core — manufacturer part number normalisation.

The problem this solves: the same physical chip shows up in a BOM, an
ERP export and a distributor cart as three different strings, because every
supplier glues its own packaging / compliance code onto the part number.

    LM358DR          TI, SOIC-8, tape & reel
    LM358DR/NOPB     same part, lead-free
    LM358DR-NOPB     same part, different separator
    LM358DRCT-ND     Digi-Key cut-tape SKU
    LM358DRTR-ND     Digi-Key tape & reel SKU

``base("LM358DR/NOPB")`` -> ``"LM358DR"``, so you can group, de-duplicate
and match inventory without a 40k-row manual mapping table.

Deliberately conservative: it only strips tokens that are *known* packaging
or compliance markers, and only from the tail. Anything unrecognised is left
alone, because silently mangling a real part number costs more than missing
a de-duplication.
"""

from __future__ import annotations

import re
import unicodedata

__all__ = [
    "normalize_key",
    "split_part",
    "base",
    "packaging_of",
    "same_part",
]

# ---------------------------------------------------------------------------
# Token tables
# ---------------------------------------------------------------------------

# Stripped from the tail when they follow a dash: "MMBT5401-7-F", "LM358DR-ND"
SEPARATED_SUFFIXES = {
    # compliance
    "NOPB": "lead-free (RoHS)",
    "PBF": "lead-free (RoHS)",
    "NPB": "lead-free (RoHS)",
    "LF": "lead-free",
    "G": "lead-free (RoHS)",
    "E3": "lead-free (RoHS)",
    "E4": "lead-free (RoHS)",
    # packaging
    "TR": "tape & reel",
    "T": "tape & reel",
    "T1": "tape & reel",
    "T3": "tape & reel",
    "T4": "tape & reel",
    "R1": "tape & reel",
    "RL": "tape & reel",
    "RLT": "tape & reel",
    "REEL": "tape & reel",
    "TAPE": "tape & reel",
    "CT": "cut tape",
    "CD": "cut tape",
    "DKR": "cut tape",
    "TUBE": "tube",
    "TRAY": "tray",
    "ND": "distributor SKU",
    "7": "7-inch reel",
    "13": "13-inch reel",
    "F": "lead-free",
}

# Stripped from the tail when glued straight onto the part number,
# longest first: "RN1427TE85L", "LM358DRCT", "STM32F103C8T6TR"
GLUED_SUFFIXES = [
    "TE85LF", "TE85L", "NOPB", "PBF", "REEL", "TAPE", "TRAY",
    "DKR", "RLT", "TR", "CT", "ND", "E3", "E4", "RL",
]

# Glued tokens get their own label where it differs from the separated table.
GLUED_MEANING = {
    "TE85L": "tape & reel (Rohm)",
    "TE85LF": "tape & reel (Rohm), lead-free",
    "ND": "distributor SKU",
    "DKR": "cut tape",
    "CT": "cut tape",
    "TR": "tape & reel",
    "RL": "tape & reel",
    "RLT": "tape & reel",
    "E3": "lead-free (RoHS)",
    "E4": "lead-free (RoHS)",
    "NOPB": "lead-free (RoHS)",
    "PBF": "lead-free (RoHS)",
    "REEL": "tape & reel",
    "TAPE": "tape & reel",
    "TRAY": "tray",
}

# Never stripped, whatever the table says.
PROTECTED = {
    "SOIC", "TSSOP", "SSOP", "QFN", "DFN", "BGA", "LQFP", "TQFP", "MSOP",
}

_MIN_CORE = 4          # never leave a "base" shorter than this
_MAX_STRIPS = 4

_JUNK = re.compile(r"[\s/\\_,#;|&+*]+")
_ALLOWED = re.compile(r"[^A-Z0-9.\-]")
_DASH = re.compile(r"-{2,}")


def _clean(mpn: str) -> str:
    s = unicodedata.normalize("NFKC", str(mpn)).strip().upper()
    s = _JUNK.sub("", s)          # "LM358DR/NOPB" -> "LM358DRNOPB"
    s = _ALLOWED.sub("-", s)
    s = _DASH.sub("-", s).strip("-")
    return s


def split_part(mpn: str) -> tuple[str, list[tuple[str, str]]]:
    """Return ``(base_part_number, [(stripped_token, meaning), ...])``."""
    if mpn is None:
        return "", []
    s = _clean(mpn)
    if not s:
        return "", []

    stripped: list[tuple[str, str]] = []
    changed = True
    while changed and len(stripped) < _MAX_STRIPS:
        changed = False

        # 1) glued suffix on the last dashed segment
        parts = [p for p in s.split("-") if p]
        if len(parts) > 1:
            # e.g. "LM358DRCT-ND" -> after ND we handle "LM358DRCT" below
            pass
        tail = parts[-1] if parts else ""
        for suf in GLUED_SUFFIXES:
            if tail.endswith(suf) and len(tail) - len(suf) >= _MIN_CORE:
                core = tail[: -len(suf)]
                if core in PROTECTED:
                    continue
                parts[-1] = core
                stripped.append((suf, GLUED_MEANING.get(suf, "packaging")))
                s = "-".join(parts)
                changed = True
                break
        if changed:
            continue

        # 2) separated suffix: tail segment that is *only* a known token
        parts = [p for p in s.split("-") if p]
        while len(parts) > 1 and len(stripped) < _MAX_STRIPS:
            tail = parts[-1]
            meaning = SEPARATED_SUFFIXES.get(tail)
            if meaning is None:
                break
            if len(parts[0]) <= 3:      # "1N-4148"? don't eat the part
                break
            parts.pop()
            stripped.append((tail, meaning))
            changed = True
        s = "-".join(parts)

    return s, stripped


def base(mpn: str) -> str:
    """Part number with packaging / compliance suffixes removed."""
    return split_part(mpn)[0]


def normalize_key(mpn: str) -> str:
    """Comparison key: upper-case alphanumerics of the base part number."""
    return re.sub(r"[^A-Z0-9]", "", base(mpn))


def packaging_of(mpn: str) -> list[str]:
    """What was stripped, e.g. ``["lead-free (RoHS)", "tape & reel"]``."""
    return sorted({meaning for _, meaning in split_part(mpn)[1]})


def same_part(a: str, b: str) -> bool:
    """True when two strings denote the same orderable part."""
    ka, kb = normalize_key(a), normalize_key(b)
    return bool(ka) and ka == kb
