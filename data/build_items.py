"""Builds data/items.csv and data/items_norms.csv from two published word-norm datasets.

Turkish words, their English translations and Turkish age of acquisition (AoA):
    Göz, İ., Tekcan, A. İ., & Aktan Erciyes, A. (2017). Behavior Research Methods, 49,
    1736-1746. ESM 1 (PDF). We use the young-adult ratings (university students, 7-point scale).
English AoA (in years):
    Kuperman, V., Stadthagen-Gonzalez, H., & Brysbaert, M. (2012). Behavior Research
    Methods, 44, 978-990. Data file from the 2013 erratum (doi:10.3758/s13428-013-0348-8).

The source files are not redistributed here; download them from TR_URL and EN_URL. Needs
`pdftotext` (poppler) and `pip install openpyxl`:

    python data/build_items.py goz2017_esm1.pdf kuperman2012_erratum.xlsx

Selection, with no hand-picked words:
1. keep pairs whose English translation is one word rated by Kuperman et al.;
2. drop translations shared by two Turkish words (the flashcard cue would be ambiguous);
3. drop English AoA < MIN_EN_AOA, words a university student most likely already knows;
4. drop cognates and shared loanwords (SIMILARITY, plus the ones it misses in LOANWORDS),
   and the entries in UNSUITABLE; keep one word per family (not both intelligent-zeki and
   intelligence-zekâ), the first in the Turkish list;
5. difficulty = mean of the Turkish and English AoA, each min-max scaled over the pairs left;
6. sort by difficulty and take 40 evenly spaced ranks, so the deck covers the whole range.
"""
from __future__ import annotations

import csv
import re
import subprocess
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

_ESM = "https://static-content.springer.com/esm/art%3A10.3758%2F"
TR_URL = _ESM + "s13428-016-0817-y/MediaObjects/13428_2016_817_MOESM1_ESM.pdf"
EN_URL = _ESM + "s13428-013-0348-8/MediaObjects/13428_2013_348_MOESM1_ESM.xlsx"

N_ITEMS = 40
MIN_EN_AOA = 8.0
SIMILARITY = 0.5
LOANWORDS = {"kimya", "lüks", "nakavt"}   # chemistry, luxury, knockout
# Insults and a sexual term; "cami" (mosque) is an everyday word for Turkish speakers, so the
# late English AoA (14.1) says nothing about them.
UNSUITABLE = {"kahpe", "ebleh", "oynaş", "cami"}

DATA = Path(__file__).resolve().parent
ROW = re.compile(r"^\s*(\S.*?)\s{2,}(\S.*?)\s{2,}(\d\.\d+ \(.*)$")
PHONETIC = str.maketrans({"ç": "ch", "ş": "sh", "ğ": "g", "ı": "i", "ö": "o", "ü": "u",
                          "â": "a", "î": "i", "û": "u"})


def read_turkish(pdf: str) -> list[dict]:
    text = subprocess.run(["pdftotext", "-layout", pdf, "-"], check=True,
                          capture_output=True).stdout.decode("utf-8")
    rows = []
    for line in text.splitlines():
        m = ROW.match(line)
        if not m or m[1] == "AVERAGE (SD)":
            continue
        # mean and SD for: overall, children, young adults, middle aged, older adults
        means = re.findall(r"(\d\.\d+) \(", m[3])
        rows.append({"tr": m[1], "en": m[2].lower(), "tr_aoa": float(means[2])})
    assert len(rows) == 600, f"expected 600 words, parsed {len(rows)}"
    return rows


def read_english(xlsx: str) -> dict[str, float]:
    import openpyxl

    rows = openpyxl.load_workbook(xlsx, read_only=True).worksheets[0].iter_rows(values_only=True)
    header = next(rows)
    w, r = header.index("Word"), header.index("Rating.Mean")
    return {str(x[w]).lower(): float(x[r]) for x in rows if isinstance(x[r], (int, float))}


def similar(tr: str, en: str) -> bool:
    a = tr.lower().translate(PHONETIC).replace("k", "c")
    b = en.replace("ph", "f").replace("k", "c").replace("y", "i")
    return SequenceMatcher(None, a.replace("y", "i"), b).ratio() >= SIMILARITY


def same_family(a: dict, b: dict) -> bool:
    return a["en"][:5] == b["en"][:5] and a["tr"][:3] == b["tr"][:3]


def scale(rows: list[dict], key: str) -> list[float]:
    lo, hi = min(r[key] for r in rows), max(r[key] for r in rows)
    return [(r[key] - lo) / (hi - lo) for r in rows]


def select(turkish: list[dict], english: dict[str, float]) -> tuple[list[dict], list[dict]]:
    shared = Counter(r["en"] for r in turkish)
    pool = [
        {**r, "en_aoa": english[r["en"]]}
        for r in turkish
        if r["en"] in english and shared[r["en"]] == 1 and english[r["en"]] >= MIN_EN_AOA
        and not similar(r["tr"], r["en"]) and r["tr"] not in LOANWORDS | UNSUITABLE
    ]
    pool = [r for i, r in enumerate(pool) if not any(same_family(r, q) for q in pool[:i])]
    for r, a, b in zip(pool, scale(pool, "tr_aoa"), scale(pool, "en_aoa")):
        r["difficulty"] = (a + b) / 2
    pool.sort(key=lambda r: (r["difficulty"], r["tr"]))
    picked = [pool[round(i * (len(pool) - 1) / (N_ITEMS - 1))] for i in range(N_ITEMS)]
    return pool, picked


def main() -> None:
    pool, picked = select(read_turkish(sys.argv[1]), read_english(sys.argv[2]))
    with open(DATA / "items.csv", "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(["item_id", "en", "tr", "difficulty"])
        for i, r in enumerate(picked, 1):
            out.writerow([f"w{i:02d}", r["en"], r["tr"], f"{r['difficulty']:.3f}"])
    with open(DATA / "items_norms.csv", "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(["item_id", "en", "tr", "en_aoa_years", "tr_aoa_1to7", "difficulty"])
        for i, r in enumerate(picked, 1):
            out.writerow([f"w{i:02d}", r["en"], r["tr"], f"{r['en_aoa']:.2f}",
                          f"{r['tr_aoa']:.2f}", f"{r['difficulty']:.3f}"])
    print(f"{len(picked)} items from {len(pool)} eligible pairs")


if __name__ == "__main__":
    main()
