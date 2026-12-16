"""Load and clean Kisan Call Centre records. Rule-based only: no model runs here."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

import pandas as pd

# Unicode blocks -> ISO 15924 script codes. Script detection is a lookup, not a model.
_BLOCKS = [
    (0x0900, 0x097F, "Deva"), (0x0980, 0x09FF, "Beng"), (0x0A00, 0x0A7F, "Guru"),
    (0x0A80, 0x0AFF, "Gujr"), (0x0B00, 0x0B7F, "Orya"), (0x0B80, 0x0BFF, "Taml"),
    (0x0C00, 0x0C7F, "Telu"), (0x0C80, 0x0CFF, "Knda"), (0x0D00, 0x0D7F, "Mlym"),
    (0x0600, 0x06FF, "Arab"), (0xABC0, 0xABFF, "Mtei"), (0x1C50, 0x1C7F, "Olck"),
]
SCRIPT_NAMES = {
    "Latn": "Latin (English / romanised)", "Deva": "Devanagari (Hindi, Marathi…)",
    "Beng": "Bengali-Assamese", "Guru": "Gurmukhi (Punjabi)", "Gujr": "Gujarati",
    "Orya": "Odia", "Taml": "Tamil", "Telu": "Telugu", "Knda": "Kannada",
    "Mlym": "Malayalam", "Arab": "Perso-Arabic (Urdu…)", "Mtei": "Meitei", "Olck": "Ol Chiki",
}

DROP_QUERY_TYPES = {"Weather", "Market Information", "0", "3", ""}
_CONTACT_ONLY = re.compile(
    r"^(please )?(contact|call|consult|visit|सम्पर्क|संपर्क)\b.{0,80}$", re.IGNORECASE
)
_THANKS = re.compile(r"(thank|धन्यवाद|ધન્યવાદ|ਧੰਨਵਾਦ|நன்றி)", re.IGNORECASE)


def script_of(text: str) -> str:
    counts: Counter[str] = Counter()
    for ch in text:
        o = ord(ch)
        if ch.isascii():
            if ch.isalpha():
                counts["Latn"] += 1
            continue
        for lo, hi, name in _BLOCKS:
            if lo <= o <= hi:
                counts[name] += 1
                break
    return counts.most_common(1)[0][0] if counts else "None"


def norm(text: str) -> str:
    text = unicodedata.normalize("NFC", str(text))
    return re.sub(r"\s+", " ", text).strip()


def is_useful_answer(ans: str) -> bool:
    if len(ans) < 15 or ans.upper() in {"NA", "N/A", "NONE", "NIL"}:
        return False
    if _CONTACT_ONLY.match(ans):
        return False
    if _THANKS.search(ans) and len(ans) < 60:
        return False
    return True


def load_clean(path: str = "data/raw/kcc.parquet") -> pd.DataFrame:
    df = pd.read_parquet(path)
    qt = df["QueryType"].fillna("").astype(str).str.strip()
    df = df[~qt.isin(DROP_QUERY_TYPES) & ~qt.str.fullmatch(r"\d+")].copy()
    for col in ("QueryText", "KccAns", "Crop", "QueryType", "StateName", "DistrictName", "Season", "Category"):
        df[col] = df[col].fillna("").map(norm)
    df = df[df["KccAns"].map(is_useful_answer)]
    df = df[df["QueryText"].str.len() >= 8]
    df["dedup_key"] = (df["QueryText"].str.lower() + "||" + df["KccAns"].str.lower())
    df = df.drop_duplicates("dedup_key").drop(columns="dedup_key")
    df["ans_script"] = df["KccAns"].map(script_of)
    df["q_script"] = df["QueryText"].map(script_of)
    df = df[df["ans_script"] != "None"]
    df = df.reset_index(drop=True)
    df.insert(0, "rid", [f"kcc-{i}" for i in range(len(df))])
    return df


def doc_text(row: pd.Series) -> str:
    """The text we embed for a record: the call summary plus the expert answer."""
    crop = f" ({row['Crop']})" if row["Crop"] and row["Crop"] not in row["QueryText"] else ""
    return f"{row['QueryText']}{crop}. {row['KccAns']}"[:800]
