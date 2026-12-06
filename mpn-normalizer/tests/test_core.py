import pytest

from mpn_normalizer import base, normalize_key, packaging_of, same_part, split_part


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("LM358DR", "LM358DR"),
        ("LM358DR/NOPB", "LM358DR"),
        ("LM358DR-NOPB", "LM358DR"),
        ("LM358DRCT-ND", "LM358DR"),
        ("LM358DRTR-ND", "LM358DR"),
        ("lm358dr/nopb", "LM358DR"),
        ("LM 358 DR / NOPB", "LM358DR"),
        ("MMBT5401-7-F", "MMBT5401"),
        ("1N4148W-7-F", "1N4148W"),
        ("RN1427TE85L/F", "RN1427"),
        ("STM32F103C8T6TR", "STM32F103C8T6"),
        ("ATMEGA328P-PU", "ATMEGA328P-PU"),   # PDIP suffix must survive
        ("LM431ACMX/NOPB", "LM431ACMX"),
        ("TPS54331DR", "TPS54331DR"),          # ambiguous, left alone on purpose
        ("MP1584EN", "MP1584EN"),
        ("", ""),
        (None, ""),
    ],
)
def test_base(raw, expected):
    assert base(raw) == expected


def test_packaging_labels():
    assert packaging_of("LM358DR/NOPB") == ["lead-free (RoHS)"]
    assert packaging_of("MMBT5401-7-F") == ["7-inch reel", "lead-free"]


def test_normalize_key_dedupes_sku_variants():
    variants = [
        "LM358DR",
        "LM358DR/NOPB",
        "LM358DRCT-ND",
        "LM358DRTR-ND",
        "lm-358dr / nopb",
    ]
    assert len({normalize_key(v) for v in variants}) == 1


def test_same_part():
    assert same_part("MMBT5401-7-F", "MMBT5401")
    assert not same_part("LM358DR", "LM2904DR")


def test_split_part_reports_core():
    core, stripped = split_part("RN1427TE85L/F")
    assert core == "RN1427"
    assert stripped
