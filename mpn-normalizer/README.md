# mpn-normalizer

Strip distributor packaging and compliance codes off manufacturer part numbers, so a BOM stops looking like five different chips when it is one.

```python
>>> from mpn_normalizer import base, packaging_of
>>> base("LM358DR/NOPB")
'LM358DR'
>>> base("LM358DRCT-ND")
'LM358DR'
>>> base("RN1427TE85L/F")
'RN1427'
>>> packaging_of("MMBT5401-7-F")
['7-inch reel', 'lead-free']
```

## The problem

The same reels get written down differently depending on where you copied them from:

| String | Where it came from |
|---|---|
| `LM358DR` | manufacturer datasheet |
| `LM358DR/NOPB` | TI orderable, lead-free |
| `LM358DR-NOPB` | the same part, typed by a human |
| `LM358DRCT-ND` | Digi-Key, cut tape |
| `LM358DRTR-ND` | Digi-Key, full reel |

Five rows, one part. Multiply that across a 200-line BOM and your stock report says you are short on four items you actually have 3,000 of. People fix this with a hand-maintained Excel mapping table that rots within a quarter.

This library does it with a token table and a conservative rule set.

## Install

```bash
pip install -e .          # from a clone; no dependencies beyond the stdlib
```

## Library

```python
from mpn_normalizer import base, normalize_key, packaging_of, same_part, split_part

base("STM32F103C8T6TR")        # 'STM32F103C8T6'
normalize_key("lm-358dr / nopb")   # 'LM358DR'  — alphanumeric key for matching
same_part("MMBT5401-7-F", "MMBT5401")   # True
split_part("RN1427TE85L/F")
# ('RN1427', [('TE85LF', 'tape & reel (Rohm), lead-free')])
```

`split_part` returns both the base and *what it removed, with the meaning*. If you disagree with a strip, you can see it and override it — nothing is silently guessed.

## Command line

```bash
python -m mpn_normalizer bom.csv                 # auto-detect the MPN column
python -m mpn_normalizer bom.csv -c "Part Number" -o clean.csv
```

```
rows            412
unique parts    337
duplicates      58 part numbers, spread over 133 lines

top duplicates:
  LM358DR                x4  ['LM358DR', 'LM358DR/NOPB', 'LM358DRCT-ND']
  ...
```

`-o` writes the original file plus two columns: `mpn_base` and `packaging`. Column headers are matched in English and Chinese (`型号`, `料号`, `数量`).

## What it deliberately does not do

- **No cross-referencing.** It will not tell you that `LM358` can replace `LM2904`. That judgement needs the actual datasheet — supply voltage, temperature grade, package, input bias current — and a library that guesses it will eventually cost somebody a recalled board.
- **No package inference.** `ATMEGA328P-PU` keeps its `-PU`; guessing `PDIP` from it would be wrong as often as right.
- **No fuzzy matching.** If a part number is unrecognised it is returned unchanged. Missing a duplicate is cheap; corrupting a real part number is not.

## How the rules work

Two tables in `core.py`:

- `SEPARATED_SUFFIXES` — tokens that only mean something when they follow a dash: `-NOPB`, `-7-F`, `-ND`, `-E3`.
- `GLUED_SUFFIXES` — tokens suppliers glue straight onto the part number, longest first: `TE85LF`, `NOPB`, `CT`, `TR`.

Stripping repeats until nothing changes, capped at four tokens, and never leaves a base shorter than four characters. That last guard is what keeps `1N4148` from becoming `1N`.

Adding a suffix you keep hitting is a two-line change — see `tests/test_core.py` for the fixture format.

## Tests

```bash
python -m pytest tests -q
```

MIT licensed. Maintained alongside the component sourcing desk at [icdepo.com](https://icdepo.com/), where the same normalisation feeds a 200k-part catalogue — issues with real-world part numbers are welcome, they are the useful kind.
