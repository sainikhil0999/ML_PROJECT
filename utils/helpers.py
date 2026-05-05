import re
import pandas as pd


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    return df


def clean_text(text):
    if pd.isna(text):
        return ""
    text = str(text)
    text = text.replace("\u2028", " ").replace("\u2029", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_tags(text: str) -> list[str]:
    if pd.isna(text) or not str(text).strip():
        return []

    parts = re.split(r",|;|\||/|\u2022", str(text))
    cleaned = []

    for part in parts:
        item = re.sub(r"\s+", " ", part).strip().lower()
        if len(item) >= 2:
            cleaned.append(item)

    return cleaned