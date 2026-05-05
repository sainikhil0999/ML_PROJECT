from collections import Counter
import pandas as pd
import numpy as np

from utils.helpers import split_tags


def _safe_bool_rate(series: pd.Series):
    if series.empty:
        return None
    mapped = series.astype(str).str.lower().isin(["true", "1", "yes"])
    return mapped.mean()


def get_overview_metrics(products_df: pd.DataFrame, reviews_df: pd.DataFrame):
    total_products = len(products_df)
    total_reviews = len(reviews_df)
    total_brands = products_df["brand_name"].nunique() if "brand_name" in products_df.columns else 0
    avg_rating = round(products_df["rating"].mean(), 2) if "rating" in products_df.columns else "N/A"
    median_price = f"${int(products_df['price_usd'].median())}" if "price_usd" in products_df.columns else "N/A"

    recommended_pct = "N/A"
    if "is_recommended" in reviews_df.columns and not reviews_df.empty:
        rate = _safe_bool_rate(reviews_df["is_recommended"].dropna())
        if rate is not None:
            recommended_pct = f"{round(rate * 100, 1)}%"

    return {
        "Products": f"{total_products:,}",
        "Reviews": f"{total_reviews:,}",
        "Brands": f"{total_brands:,}",
        "Avg Rating": f"⭐ {avg_rating}",
        "Median Price": median_price,
        "Recommended": recommended_pct,
    }


def get_quick_highlights(products_df: pd.DataFrame, reviews_df: pd.DataFrame):
    most_loved_product = "N/A"
    if {"product_name", "loves_count"}.issubset(products_df.columns):
        temp = products_df.dropna(subset=["loves_count"]).sort_values("loves_count", ascending=False)
        if not temp.empty:
            row = temp.iloc[0]
            most_loved_product = f"{row['product_name']} ({int(row['loves_count']):,} loves)"

    most_reviewed_product = "N/A"
    if "product_name" in reviews_df.columns:
        vc = reviews_df["product_name"].dropna().astype(str).value_counts()
        if not vc.empty:
            most_reviewed_product = f"{vc.index[0]} ({vc.iloc[0]:,} reviews)"

    top_brand = "N/A"
    if "brand_name" in products_df.columns:
        vc = products_df["brand_name"].dropna().astype(str).value_counts()
        if not vc.empty:
            top_brand = f"{vc.index[0]} ({vc.iloc[0]} products)"

    top_skin_type = "N/A"
    if "skin_type" in reviews_df.columns:
        vc = reviews_df["skin_type"].dropna().astype(str).value_counts()
        if not vc.empty:
            top_skin_type = f"{vc.index[0].title()} ({vc.iloc[0]:,} reviews)"

    return {
        "Most Loved Product": most_loved_product,
        "Most Reviewed Product": most_reviewed_product,
        "Top Brand": top_brand,
        "Top Skin Type": top_skin_type,
    }


def get_category_distribution(products_df: pd.DataFrame):
    if "primary_category" not in products_df.columns:
        return pd.DataFrame(columns=["category", "count"])
    df = products_df["primary_category"].dropna().astype(str).value_counts().reset_index()
    df.columns = ["category", "count"]
    return df


def get_rating_distribution(reviews_df: pd.DataFrame):
    if "rating" not in reviews_df.columns:
        return pd.DataFrame(columns=["rating", "count"])
    df = reviews_df["rating"].dropna().value_counts().sort_index().reset_index()
    df.columns = ["rating", "count"]
    return df


def get_skin_type_breakdown(reviews_df: pd.DataFrame):
    if "skin_type" not in reviews_df.columns:
        return pd.DataFrame(columns=["skin_type", "count"])
    df = reviews_df["skin_type"].dropna().astype(str).value_counts().reset_index()
    df.columns = ["skin_type", "count"]
    df["skin_type"] = df["skin_type"].str.title()
    return df


def get_top_brands_by_count(products_df: pd.DataFrame, top_n=12):
    if "brand_name" not in products_df.columns:
        return pd.DataFrame(columns=["brand_name", "count"])
    df = products_df["brand_name"].dropna().astype(str).value_counts().head(top_n).reset_index()
    df.columns = ["brand_name", "count"]
    return df.sort_values("count")


def get_top_brands_by_loves(products_df: pd.DataFrame, top_n=12):
    if not {"brand_name", "loves_count"}.issubset(products_df.columns):
        return pd.DataFrame(columns=["brand_name", "loves_count"])
    df = (
        products_df.groupby("brand_name", as_index=False)["loves_count"]
        .sum()
        .sort_values("loves_count", ascending=False)
        .head(top_n)
    )
    return df.sort_values("loves_count")


def get_top_brands_by_rating(products_df: pd.DataFrame, top_n=12, min_products=3):
    if not {"brand_name", "rating"}.issubset(products_df.columns):
        return pd.DataFrame(columns=["brand_name", "avg_rating", "product_count"])
    df = (
        products_df.groupby("brand_name")
        .agg(avg_rating=("rating", "mean"), product_count=("rating", "count"))
        .reset_index()
    )
    df = df[df["product_count"] >= min_products]
    df["avg_rating"] = df["avg_rating"].round(2)
    return df.sort_values("avg_rating", ascending=False).head(top_n).sort_values("avg_rating")


def get_avg_price_by_category(products_df: pd.DataFrame):
    if not {"primary_category", "price_usd"}.issubset(products_df.columns):
        return pd.DataFrame(columns=["primary_category", "price_usd"])
    df = (
        products_df.groupby("primary_category", as_index=False)["price_usd"]
        .median()
        .sort_values("price_usd", ascending=True)
    )
    df["price_usd"] = df["price_usd"].round(0)
    return df


def get_most_loved_products(products_df: pd.DataFrame, top_n=10):
    if not {"product_name", "brand_name", "loves_count"}.issubset(products_df.columns):
        return pd.DataFrame(columns=["product_name", "brand_name", "loves_count"])
    df = (
        products_df[["product_name", "brand_name", "loves_count"]]
        .dropna(subset=["loves_count"])
        .sort_values("loves_count", ascending=False)
        .head(top_n)
    )
    df["product_short"] = df["product_name"].str[:35] + "…"
    return df.sort_values("loves_count")


def get_highlights_frequency(products_df: pd.DataFrame, top_n=15):
    if "highlights" not in products_df.columns:
        return pd.DataFrame(columns=["highlight", "count"])
    counter = Counter()
    for text in products_df["highlights"].dropna():
        counter.update(split_tags(text))
    df = pd.DataFrame(counter.most_common(top_n), columns=["highlight", "count"])
    return df.sort_values("count")


def get_flag_counts(products_df: pd.DataFrame):
    flags = ["limited_edition", "new", "online_only", "out_of_stock", "sephora_exclusive"]
    rows = []
    for flag in flags:
        if flag in products_df.columns:
            count_true = products_df[flag].astype(str).str.lower().isin(["true", "1", "yes"]).sum()
            rows.append((flag.replace("_", " ").title(), int(count_true)))
    return pd.DataFrame(rows, columns=["flag", "count"]).sort_values("count")


def get_price_distribution(products_df: pd.DataFrame):
    if "price_usd" not in products_df.columns:
        return pd.Series(dtype=float)
    return products_df["price_usd"].dropna()


def get_price_by_category_box(products_df: pd.DataFrame):
    if not {"primary_category", "price_usd"}.issubset(products_df.columns):
        return pd.DataFrame()
    return products_df[["primary_category", "price_usd"]].dropna()


def get_most_reviewed_products(reviews_df: pd.DataFrame, top_n=10):
    if "product_name" not in reviews_df.columns:
        return pd.DataFrame(columns=["product_name", "count"])
    df = reviews_df["product_name"].dropna().astype(str).value_counts().head(top_n).reset_index()
    df.columns = ["product_name", "count"]
    df["product_short"] = df["product_name"].str[:32] + "…"
    return df.sort_values("count")


def get_most_recommended_products(reviews_df: pd.DataFrame, top_n=10, min_reviews=5):
    if not {"product_name", "is_recommended"}.issubset(reviews_df.columns):
        return pd.DataFrame(columns=["product_name", "recommended_pct", "review_count"])
    temp = reviews_df.copy()
    temp["is_recommended_bool"] = temp["is_recommended"].astype(str).str.lower().isin(["true", "1", "yes"])
    df = (
        temp.groupby("product_name")
        .agg(recommended_pct=("is_recommended_bool", "mean"), review_count=("is_recommended_bool", "count"))
        .reset_index()
    )
    df = df[df["review_count"] >= min_reviews]
    df["recommended_pct"] = (df["recommended_pct"] * 100).round(1)
    df["product_short"] = df["product_name"].str[:32] + "…"
    return df.sort_values("recommended_pct", ascending=False).head(top_n).sort_values("recommended_pct")


def get_helpfulness_leaders(reviews_df: pd.DataFrame, top_n=10, min_reviews=5):
    if not {"product_name", "helpfulness"}.issubset(reviews_df.columns):
        return pd.DataFrame(columns=["product_name", "helpfulness", "review_count"])
    df = (
        reviews_df.groupby("product_name")
        .agg(helpfulness=("helpfulness", "mean"), review_count=("helpfulness", "count"))
        .reset_index()
    )
    df = df[df["review_count"] >= min_reviews]
    df["helpfulness"] = df["helpfulness"].round(3)
    df["product_short"] = df["product_name"].str[:32] + "…"
    return df.sort_values("helpfulness", ascending=False).head(top_n).sort_values("helpfulness")


def get_best_reviewed_brands(reviews_df: pd.DataFrame, top_n=10, min_reviews=10):
    if not {"brand_name", "rating"}.issubset(reviews_df.columns):
        return pd.DataFrame(columns=["brand_name", "avg_rating", "review_count"])
    df = (
        reviews_df.groupby("brand_name")
        .agg(avg_rating=("rating", "mean"), review_count=("rating", "count"))
        .reset_index()
    )
    df = df[df["review_count"] >= min_reviews]
    df["avg_rating"] = df["avg_rating"].round(2)
    return df.sort_values("avg_rating", ascending=False).head(top_n).sort_values("avg_rating")


def get_worst_reviewed_brands(reviews_df: pd.DataFrame, top_n=10, min_reviews=10):
    if not {"brand_name", "rating"}.issubset(reviews_df.columns):
        return pd.DataFrame(columns=["brand_name", "avg_rating", "review_count"])
    df = (
        reviews_df.groupby("brand_name")
        .agg(avg_rating=("rating", "mean"), review_count=("rating", "count"))
        .reset_index()
    )
    df = df[df["review_count"] >= min_reviews]
    df["avg_rating"] = df["avg_rating"].round(2)
    return df.sort_values("avg_rating", ascending=True).head(top_n).sort_values("avg_rating", ascending=False)


def get_sentiment_distribution(reviews_df: pd.DataFrame):
    if "sentiment" not in reviews_df.columns:
        return pd.DataFrame(columns=["sentiment", "count"])
    df = reviews_df["sentiment"].value_counts().reset_index()
    df.columns = ["sentiment", "count"]
    return df


def get_recommended_by_category(joined_df: pd.DataFrame):
    if not {"primary_category", "is_recommended"}.issubset(joined_df.columns):
        return pd.DataFrame(columns=["primary_category", "recommended_pct"])
    temp = joined_df.copy()
    temp["is_recommended_bool"] = temp["is_recommended"].astype(str).str.lower().isin(["true", "1", "yes"])
    df = (
        temp.groupby("primary_category", as_index=False)["is_recommended_bool"]
        .mean()
        .rename(columns={"is_recommended_bool": "recommended_pct"})
    )
    df["recommended_pct"] = (df["recommended_pct"] * 100).round(1)
    return df.sort_values("recommended_pct", ascending=False)


def get_avg_review_rating_by_skin_type(reviews_df: pd.DataFrame):
    if not {"skin_type", "rating"}.issubset(reviews_df.columns):
        return pd.DataFrame(columns=["skin_type", "avg_rating"])
    df = (
        reviews_df.groupby("skin_type", as_index=False)["rating"]
        .mean()
        .rename(columns={"rating": "avg_rating"})
    )
    df["avg_rating"] = df["avg_rating"].round(2)
    df["skin_type"] = df["skin_type"].str.title()
    return df.sort_values("avg_rating", ascending=False)


def get_category_vs_skin_type(joined_df: pd.DataFrame):
    if not {"primary_category", "skin_type"}.issubset(joined_df.columns):
        return pd.DataFrame(columns=["primary_category", "skin_type", "count"])
    df = joined_df.groupby(["primary_category", "skin_type"]).size().reset_index(name="count")
    df["skin_type"] = df["skin_type"].str.title()
    return df


def get_correlation_matrix(products_df: pd.DataFrame):
    cols = [c for c in ["price_usd", "rating", "reviews", "loves_count"] if c in products_df.columns]
    if len(cols) < 2:
        return pd.DataFrame()
    return products_df[cols].corr().round(3)


def get_reviews_vs_loves(products_df: pd.DataFrame, sample_n=500):
    cols = ["product_name", "brand_name", "reviews", "loves_count", "primary_category", "rating"]
    cols = [c for c in cols if c in products_df.columns]
    df = products_df[cols].dropna()
    if len(df) > sample_n:
        df = df.sample(sample_n, random_state=42)
    return df