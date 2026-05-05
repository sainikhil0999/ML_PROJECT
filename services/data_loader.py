import pandas as pd
import streamlit as st

from utils.helpers import normalize_columns, clean_text
from utils.sentiment import simple_sentiment


def safe_read_csv(path: str) -> pd.DataFrame:
    try:
        return pd.read_csv(path)
    except Exception:
        try:
            return pd.read_csv(path, engine="python", encoding="utf-8")
        except Exception:
            return pd.read_csv(path, engine="python", encoding="latin1")


@st.cache_data
def load_all_data():
    products_df = safe_read_csv("data/product_info.csv")
    products_df = normalize_columns(products_df)

    review_files = [
        "data/reviews_0-250.csv",
        "data/reviews_250-500.csv",
        "data/reviews_500-750.csv",
        "data/reviews_750-1250.csv",
        "data/reviews_1250-end.csv",
    ]

    review_frames = []
    for file_path in review_files:
        try:
            review_df = safe_read_csv(file_path)
            review_df = normalize_columns(review_df)
            review_frames.append(review_df)
        except Exception:
            pass

    reviews_df = pd.concat(review_frames, ignore_index=True) if review_frames else pd.DataFrame()

    if "review_text" in reviews_df.columns:
        reviews_df["review_text"] = reviews_df["review_text"].astype(str).apply(clean_text)
        reviews_df["sentiment"] = reviews_df["review_text"].apply(simple_sentiment)

    product_numeric_cols = [
        "loves_count", "rating", "price_usd", "value_price_usd",
        "sale_price_usd", "child_count", "child_max_price", "child_min_price"
    ]
    for col in product_numeric_cols:
        if col in products_df.columns:
            products_df[col] = pd.to_numeric(products_df[col], errors="coerce")

    review_numeric_cols = [
        "rating", "helpfulness", "total_feedback_count",
        "total_neg_feedback_count", "total_pos_feedback_count", "price_usd"
    ]
    for col in review_numeric_cols:
        if col in reviews_df.columns:
            reviews_df[col] = pd.to_numeric(reviews_df[col], errors="coerce")

    return products_df, reviews_df


def get_joined_reviews(products_df: pd.DataFrame, reviews_df: pd.DataFrame) -> pd.DataFrame:
    if reviews_df.empty or products_df.empty:
        return pd.DataFrame()

    if "product_id" not in products_df.columns or "product_id" not in reviews_df.columns:
        return pd.DataFrame()

    product_cols = [
        "product_id", "product_name", "brand_name", "primary_category",
        "secondary_category", "tertiary_category", "price_usd",
        "loves_count", "rating"
    ]
    product_cols = [c for c in product_cols if c in products_df.columns]

    return reviews_df.merge(
        products_df[product_cols].drop_duplicates(),
        on="product_id",
        how="left",
        suffixes=("_review", "_product")
    )