import re
from collections import Counter

import pandas as pd

from utils.helpers import clean_text


def simple_sentiment(text: str) -> str:
    text = clean_text(text).lower()
    if not text:
        return "Neutral"

    positive_words = {
        "good", "great", "love", "excellent", "smooth", "hydrating", "amazing",
        "gentle", "perfect", "best", "glow", "helped", "soft", "works", "nice",
        "favorite", "effective", "calming", "soothing"
    }

    negative_words = {
        "bad", "broke", "breakout", "irritation", "irritated", "burn", "burning",
        "dry", "sticky", "worse", "worst", "rash", "itchy", "greasy", "acne",
        "redness", "painful", "oily", "allergy"
    }

    words = set(re.findall(r"[a-zA-Z]+", text))
    positive_score = len(words & positive_words)
    negative_score = len(words & negative_words)

    if positive_score > negative_score:
        return "Positive"
    if negative_score > positive_score:
        return "Negative"
    return "Neutral"


def top_keywords(text_series: pd.Series, keywords: set[str], top_n: int = 8):
    counter = Counter()

    for text in text_series.dropna().astype(str):
        words = re.findall(r"[a-zA-Z]+", text.lower())
        for word in words:
            if word in keywords:
                counter[word] += 1

    return counter.most_common(top_n)