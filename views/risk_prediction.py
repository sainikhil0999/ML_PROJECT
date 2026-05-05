# views/risk_prediction.py
# Fixed: proper category + subcategory filtering
# Fixed: match score explanation
# ML scores first, filters second — truly personalised

import streamlit as st
import pandas as pd
import numpy as np
from components.page_header import render_page_header

try:
    from services.ml_service import predict_task1, predict_task2, predict_task3
    MODELS_AVAILABLE = True
except Exception:
    MODELS_AVAILABLE = False


@st.cache_data
def load_products():
    try:
        df = pd.read_csv('data/product_info.csv')
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
        keep = ['product_id', 'product_name', 'brand_name', 'primary_category',
                'secondary_category', 'price_usd', 'loves_count', 'reviews', 'rating']
        keep = [c for c in keep if c in df.columns]
        df = df[keep].dropna(subset=['product_name', 'price_usd', 'rating'])
        df['loves_count']        = pd.to_numeric(df['loves_count'], errors='coerce').fillna(0)
        df['reviews']            = pd.to_numeric(df['reviews'],     errors='coerce').fillna(0)
        df['price_usd']          = pd.to_numeric(df['price_usd'],   errors='coerce')
        df['secondary_category'] = df['secondary_category'].fillna('')
        return df.dropna(subset=['price_usd'])
    except Exception:
        return pd.DataFrame()


# subcategories to EXCLUDE when customer picks "Skincare (Face only)"
# these are products tagged Skincare but are actually lip/eye/body
LIP_EYE_EXCLUDE = [
    'lip', 'eye', 'lash', 'brow', 'mascara', 'liner',
    'blush', 'foundation', 'concealer', 'contour',
    'bronzer', 'highlighter', 'primer', 'setting'
]

# what secondary categories count as "Face Skincare"
FACE_SKINCARE_INCLUDE = [
    'moisturizer', 'cleanser', 'serum', 'toner', 'mask',
    'treatment', 'sunscreen', 'spf', 'exfoliat', 'acid',
    'retinol', 'vitamin c', 'niacinamide', 'face oil',
    'face wash', 'eye care', 'peel', 'essence', 'mist'
]


def filter_by_category(products_df, selected_category):
    """Filter products by selected category with subcategory cleanup."""

    if selected_category == 'Any':
        return products_df

    # primary category filter
    filtered = products_df[
        products_df['primary_category'].str.strip().str.lower() ==
        selected_category.strip().lower()
    ].copy()

    # extra cleanup for Skincare — remove lip/eye/makeup items
    if selected_category == 'Skincare':
        sec = filtered['secondary_category'].str.lower()

        # exclude rows where secondary category contains lip/eye/makeup keywords
        exclude_mask = sec.apply(
            lambda s: any(kw in s for kw in LIP_EYE_EXCLUDE)
        )
        filtered = filtered[~exclude_mask]

    return filtered if not filtered.empty else products_df


def run_models(row, skin_type, skin_tone, user_rating=4.0):
    price          = float(row.get('price_usd', 35))
    loves_count    = float(row.get('loves_count', 100))
    reviews_count  = float(row.get('reviews', 10))
    helpfulness    = 0.75
    total_feedback = max(int(reviews_count * 0.3), 1)
    neg_feedback   = max(int(total_feedback * 0.1), 0)
    pos_feedback   = total_feedback - neg_feedback
    category       = str(row.get('primary_category', 'Skincare'))
    r1 = predict_task1(
        user_rating, helpfulness, total_feedback,
        neg_feedback, pos_feedback, price,
        skin_type, skin_tone
    )
    r2 = predict_task2(price, loves_count, reviews_count, category)
    r3 = predict_task3(
        helpfulness, total_feedback, price,
        r1['prediction'], skin_type
    )
    return r1, r2, r3


def get_match_score(r1, r2, r3):
    sent_map = {'Positive': 100, 'Neutral': 60, 'Negative': 20}
    return round(
        r1['prob_rec']                        * 0.5 +
        (r2['predicted_rating'] / 5.0 * 100) * 0.3 +
        sent_map.get(r3['sentiment'], 60)     * 0.2,
        1
    )


def get_summary(r1, r2, r3, skin_label, concerns):
    score   = get_match_score(r1, r2, r3)
    sent    = r3['sentiment']
    rec_pct = r1['prob_rec']
    rating  = r2['predicted_rating']
    if score >= 75:
        opener = f"Great news! This is a strong match for {skin_label} skin."
    elif score >= 50:
        opener = f"This product could work for {skin_label} skin — check reviews carefully."
    else:
        opener = f"This product may not be ideal for {skin_label} skin."
    lines = [
        opener,
        f"{rec_pct:.0f}% of users with similar skin profiles recommended it.",
        f"Our model predicts a rating of {rating:.1f}/5.0.",
        f"Review sentiment is mostly {sent.lower()}.",
    ]
    if concerns:
        lines.append(
            f"For your concerns ({', '.join(concerns[:3])}), check the ingredient labels."
        )
    return ' '.join(lines)


def _prob_bar(label, value, color):
    st.markdown(f"""
        <div style='margin-bottom:7px;'>
            <div style='display:flex; justify-content:space-between;
                        font-size:12px; color:#475569; margin-bottom:3px;'>
                <span>{label}</span>
                <span style='font-weight:600;'>{value}%</span>
            </div>
            <div style='background:#f1f5f9; border-radius:999px; height:6px;'>
                <div style='background:{color}; width:{min(value, 100)}%;
                            height:6px; border-radius:999px;'></div>
            </div>
        </div>
    """, unsafe_allow_html=True)


def _top5_card(rank, row, r1, r2, r3, score):
    is_rec   = r1['prediction'] == 1
    sent     = r3['sentiment']
    pred_rat = r2['predicted_rating']
    name     = str(row.get('product_name', ''))
    brand    = str(row.get('brand_name', ''))
    price    = row.get('price_usd', 0)
    loves    = int(row.get('loves_count', 0))
    rating   = row.get('rating', 0)
    sec_cat  = str(row.get('secondary_category', ''))
    is_best  = rank == 1
    card_bg  = '#f0fdf4' if is_best else 'white'
    card_brd = '1.5px solid #0f766e' if is_best else '1px solid #e2e8f0'
    if score >= 75:
        badge = 'Great Match'; b_col = '#065f46'; b_bg = '#f0fdf4'
    elif score >= 50:
        badge = 'Moderate';    b_col = '#92400e'; b_bg = '#fff7ed'
    else:
        badge = 'High Risk';   b_col = '#991b1b'; b_bg = '#fef2f2'
    sent_emoji = '😊' if sent == 'Positive' else '😐' if sent == 'Neutral' else '😞'
    rec_color  = '#10b981' if is_rec else '#ef4444'
    sec_tag    = f"<span style='font-size:10px; color:#94a3b8;'>{sec_cat}</span>" if sec_cat else ''

    st.markdown(f"""
        <div style='background:{card_bg}; border:{card_brd};
                    border-radius:16px; padding:14px 16px; margin-bottom:10px;'>
            <div style='display:flex; justify-content:space-between;
                        align-items:flex-start; margin-bottom:10px;'>
                <div style='flex:1; margin-right:8px;'>
                    <span style='font-size:13px; font-weight:700; color:#0f766e;'>
                        #{rank} &nbsp;</span>
                    <span style='font-size:13px; font-weight:700; color:#0f172a;'>
                        {name[:38]}{'...' if len(name) > 38 else ''}</span>
                    <div style='font-size:11px; color:#64748b; margin-top:2px;'>
                        {brand} {sec_tag}</div>
                </div>
                <span style='background:{b_bg}; color:{b_col}; font-size:11px;
                             font-weight:600; padding:3px 10px; border-radius:999px;
                             white-space:nowrap; flex-shrink:0;'>{badge}</span>
            </div>
            <div style='display:grid; grid-template-columns:1fr 1fr 1fr 1fr;
                        gap:6px; text-align:center; margin-bottom:8px;'>
                <div style='background:white; border-radius:10px; padding:6px;'>
                    <div style='font-size:13px; font-weight:700; color:#0f766e;'>
                        {score:.0f}%</div>
                    <div style='font-size:10px; color:#94a3b8;'>ML match</div>
                </div>
                <div style='background:white; border-radius:10px; padding:6px;'>
                    <div style='font-size:13px; font-weight:700; color:#0f172a;'>
                        {rating:.1f}★</div>
                    <div style='font-size:10px; color:#94a3b8;'>rating</div>
                </div>
                <div style='background:white; border-radius:10px; padding:6px;'>
                    <div style='font-size:13px; font-weight:700; color:#0f172a;'>
                        ${price:.0f}</div>
                    <div style='font-size:10px; color:#94a3b8;'>price</div>
                </div>
                <div style='background:white; border-radius:10px; padding:6px;'>
                    <div style='font-size:13px; font-weight:700; color:{rec_color};'>
                        {r1["prob_rec"]:.0f}%</div>
                    <div style='font-size:10px; color:#94a3b8;'>rec %</div>
                </div>
            </div>
            <div style='font-size:11px; color:#64748b;'>
                Predicted: {pred_rat:.1f}/5.0 &nbsp;·&nbsp;
                Sentiment: {sent} {sent_emoji} &nbsp;·&nbsp;
                {loves:,} loves
            </div>
        </div>
    """, unsafe_allow_html=True)


def render():
    render_page_header(
        'Risk Prediction',
        'Find out if a skincare product is right for your skin — powered by ML.'
    )

    if not MODELS_AVAILABLE:
        st.error('ML models not found. Please run ML notebook and save models first.')
        st.info(
            '1. Open ML_Analysis.ipynb\n'
            '2. Run all cells\n'
            '3. Run the save models cell at the end\n'
            '4. Copy models/ folder into Dermasense-AI/\n'
            '5. Restart Streamlit'
        )
        return

    products_df = load_products()
    if products_df.empty:
        st.error('Product data not found. Make sure data/product_info.csv exists.')
        return

    # model badges
    st.markdown("""
        <div style='display:flex; gap:8px; margin-bottom:18px; flex-wrap:wrap;'>
            <div style='background:#f0fdf4; border:1px solid #bbf7d0; border-radius:999px;
                        padding:5px 14px; font-size:12px; font-weight:600; color:#065f46;'>
                Task 1 → Random Forest (F1: 97.72%)
            </div>
            <div style='background:#fff7ed; border:1px solid #fed7aa; border-radius:999px;
                        padding:5px 14px; font-size:12px; font-weight:600; color:#92400e;'>
                Task 2 → Random Forest (Best R²)
            </div>
            <div style='background:#f5f3ff; border:1px solid #ddd6fe; border-radius:999px;
                        padding:5px 14px; font-size:12px; font-weight:600; color:#5b21b6;'>
                Task 3 → Random Forest (Best F1 Macro)
            </div>
        </div>
    """, unsafe_allow_html=True)

    # step indicators
    st.markdown("""
        <div style='display:flex; gap:8px; margin-bottom:20px; flex-wrap:wrap;'>
            <div style='background:#f0fdf4; border:1px solid #bbf7d0; border-radius:999px;
                        padding:5px 14px; font-size:12px; font-weight:600; color:#065f46;
                        display:flex; align-items:center; gap:6px;'>
                <span style='background:#0f766e; color:white; width:18px; height:18px;
                             border-radius:50%; display:inline-flex; align-items:center;
                             justify-content:center; font-size:10px; flex-shrink:0;'>1</span>
                Tell us about your skin
            </div>
            <div style='background:#f8fafc; border:1px solid #e2e8f0; border-radius:999px;
                        padding:5px 14px; font-size:12px; font-weight:500; color:#64748b;
                        display:flex; align-items:center; gap:6px;'>
                <span style='background:#94a3b8; color:white; width:18px; height:18px;
                             border-radius:50%; display:inline-flex; align-items:center;
                             justify-content:center; font-size:10px; flex-shrink:0;'>2</span>
                Search or browse products
            </div>
            <div style='background:#f8fafc; border:1px solid #e2e8f0; border-radius:999px;
                        padding:5px 14px; font-size:12px; font-weight:500; color:#64748b;
                        display:flex; align-items:center; gap:6px;'>
                <span style='background:#94a3b8; color:white; width:18px; height:18px;
                             border-radius:50%; display:inline-flex; align-items:center;
                             justify-content:center; font-size:10px; flex-shrink:0;'>3</span>
                See your ML results
            </div>
        </div>
    """, unsafe_allow_html=True)

    # session state
    if 'skin_type_sel' not in st.session_state:
        st.session_state.skin_type_sel = 'Oily'
    if 'skin_tone_sel' not in st.session_state:
        st.session_state.skin_tone_sel = 'Medium'
    if 'category_sel' not in st.session_state:
        st.session_state.category_sel = 'Skincare'

    skin_type_map = {
        'Oily': 'oily', 'Dry': 'dry', 'Combination': 'combination',
        'Normal': 'normal', 'Sensitive': 'Unknown'
    }
    skin_tone_map = {
        t: t.lower() for t in ['Fair', 'Light', 'Medium', 'Tan', 'Deep', 'Rich']
    }

    left_col, right_col = st.columns([1.1, 1], gap='large')

    # ══════════════════════════════════════════════════════════════════════════
    # LEFT — input form
    # ══════════════════════════════════════════════════════════════════════════
    with left_col:
        st.markdown("""
            <div style='background:white; border:1px solid #e2e8f0;
                        border-radius:20px; padding:24px 26px;'>
        """, unsafe_allow_html=True)

        # skin type
        st.markdown("<div style='font-size:13px; font-weight:600; color:#0f172a; margin-bottom:8px;'>What is your skin type?</div>", unsafe_allow_html=True)
        skin_types = ['Oily', 'Dry', 'Combination', 'Normal', 'Sensitive']
        sk_cols    = st.columns(len(skin_types))
        for i, s in enumerate(skin_types):
            with sk_cols[i]:
                t = 'primary' if st.session_state.skin_type_sel == s else 'secondary'
                if st.button(s, key=f'sk_{s}', use_container_width=True, type=t):
                    st.session_state.skin_type_sel = s
                    st.rerun()

        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

        # skin tone
        st.markdown("<div style='font-size:13px; font-weight:600; color:#0f172a; margin-bottom:8px;'>Your skin tone</div>", unsafe_allow_html=True)
        skin_tones = ['Fair', 'Light', 'Medium', 'Tan', 'Deep', 'Rich']
        st_cols    = st.columns(len(skin_tones))
        for i, tone in enumerate(skin_tones):
            with st_cols[i]:
                t = 'primary' if st.session_state.skin_tone_sel == tone else 'secondary'
                if st.button(tone, key=f'st_{tone}', use_container_width=True, type=t):
                    st.session_state.skin_tone_sel = tone
                    st.rerun()

        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

        # skin concerns
        st.markdown("<div style='font-size:13px; font-weight:600; color:#0f172a; margin-bottom:8px;'>Skin concerns <span style='font-size:11px; color:#94a3b8; font-weight:400;'>(select all that apply)</span></div>", unsafe_allow_html=True)
        concerns_list     = [
            'Acne', 'Aging', 'Hyperpigmentation', 'Dryness',
            'Redness', 'Dark Spots', 'Enlarged Pores', 'Uneven Texture'
        ]
        selected_concerns = []
        cc = st.columns(4)
        for i, concern in enumerate(concerns_list):
            with cc[i % 4]:
                if st.checkbox(concern, key=f'con_{concern}'):
                    selected_concerns.append(concern)

        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

        # product category
        st.markdown("""
            <div style='font-size:13px; font-weight:600; color:#0f172a; margin-bottom:4px;'>
                What type of product are you looking for?</div>
            <div style='font-size:11px; color:#94a3b8; margin-bottom:8px;'>
                Skincare filters face products only — no lip or eye items</div>
        """, unsafe_allow_html=True)
        categories = ['Skincare', 'Makeup', 'Hair', 'Fragrance', 'Bath & Body', 'Any']
        cat_cols   = st.columns(len(categories))
        for i, cat in enumerate(categories):
            with cat_cols[i]:
                t = 'primary' if st.session_state.category_sel == cat else 'secondary'
                if st.button(cat, key=f'cat_{cat}', use_container_width=True, type=t):
                    st.session_state.category_sel = cat
                    st.rerun()

        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

        # budget
        st.markdown("<div style='font-size:13px; font-weight:600; color:#0f172a; margin-bottom:6px;'>Your budget</div>", unsafe_allow_html=True)
        budget = st.slider('Budget', 5, 500, 80, 5, format='$%d', label_visibility='collapsed')
        st.caption(f'Products up to ${budget}')

        st.markdown("<div style='margin-top:14px'></div>", unsafe_allow_html=True)

        # min rating
        min_rating = st.slider('Minimum product rating', 1.0, 5.0, 3.5, 0.5)

        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)

        # product search
        st.markdown("""
            <div style='font-size:13px; font-weight:600; color:#0f172a; margin-bottom:4px;'>
                Search for a specific product</div>
            <div style='font-size:12px; color:#94a3b8; margin-bottom:8px;'>
                Leave empty → ML finds your top 5 picks based on skin type and tone</div>
        """, unsafe_allow_html=True)

        search_query     = st.text_input('Search', placeholder='e.g. moisturizer, Clinique, vitamin C serum...', label_visibility='collapsed')
        selected_product = None

        if search_query and len(search_query) >= 2:
            mask = (
                products_df['product_name'].str.contains(search_query, case=False, na=False) |
                products_df['brand_name'].str.contains(search_query, case=False, na=False)
            )
            results = products_df[mask].head(8)
            if not results.empty:
                opts = ['-- tap to select a product --'] + [
                    f"{row['product_name']} — {row['brand_name']} (${row['price_usd']:.0f})"
                    for _, row in results.iterrows()
                ]
                choice = st.selectbox('Results', opts, label_visibility='collapsed')
                if choice != '-- tap to select a product --':
                    idx              = opts.index(choice) - 1
                    selected_product = results.iloc[idx]
                    st.markdown(f"""
                        <div style='background:#f0fdf4; border:1px solid #bbf7d0;
                                    border-radius:12px; padding:12px 14px; margin-top:6px;'>
                            <div style='font-size:11px; font-weight:600; color:#065f46; margin-bottom:4px;'>
                                Product auto-filled</div>
                            <div style='font-size:12px; color:#475569;'>
                                <b>{selected_product.get('product_name','')}</b><br>
                                {selected_product.get('brand_name','')} &nbsp;·&nbsp;
                                ${selected_product.get('price_usd',0):.0f} &nbsp;·&nbsp;
                                {selected_product.get('rating',0):.1f}★ &nbsp;·&nbsp;
                                {int(selected_product.get('loves_count',0)):,} loves
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
            else:
                st.caption('No products found. Try a different search term.')

        st.markdown("<div style='margin-top:20px'></div>", unsafe_allow_html=True)

        predict_clicked = st.button('🔍  Analyse & Predict', use_container_width=True, type='primary')
        st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # RIGHT — results
    # ══════════════════════════════════════════════════════════════════════════
    with right_col:

        skin_type_val = skin_type_map.get(st.session_state.skin_type_sel, 'oily')
        skin_tone_val = skin_tone_map.get(st.session_state.skin_tone_sel, 'medium')

        if not predict_clicked:
            st.markdown(f"""
                <div style='background:white; border:1px solid #e2e8f0;
                            border-radius:20px; padding:60px 30px; text-align:center;'>
                    <div style='font-size:3rem; margin-bottom:14px;'>🛡️</div>
                    <div style='font-size:1.1rem; font-weight:700; color:#94a3b8; margin-bottom:12px;'>
                        No Assessment Yet</div>
                    <div style='font-size:13px; color:#94a3b8; line-height:1.9;'>
                        <b style="color:#0f172a;">Your selections:</b><br>
                        Skin type: <b style="color:#0f766e;">{st.session_state.skin_type_sel}</b><br>
                        Skin tone: <b style="color:#0f766e;">{st.session_state.skin_tone_sel}</b><br>
                        Category: <b style="color:#0f766e;">{st.session_state.category_sel}</b><br>
                        Budget: <b style="color:#0f766e;">${budget}</b><br><br>
                        Search a product above or click<br>
                        <b style="color:#0f766e;">Analyse & Predict</b> for top 5 picks.
                    </div>
                </div>
            """, unsafe_allow_html=True)

        else:
            try:
                # ══════════════════════════════════════════════════════════════
                # FLOW 1 — specific product
                # ══════════════════════════════════════════════════════════════
                if selected_product is not None:
                    with st.spinner('Running ML models on this product...'):
                        pname      = selected_product.get('product_name', 'Product')
                        brand      = selected_product.get('brand_name', '')
                        r1, r2, r3 = run_models(selected_product, skin_type_val, skin_tone_val)

                    score    = get_match_score(r1, r2, r3)
                    summary  = get_summary(r1, r2, r3, st.session_state.skin_type_sel, selected_concerns)
                    is_rec   = r1['prediction'] == 1
                    sent     = r3['sentiment']
                    pred_rat = r2['predicted_rating']

                    if score >= 75:
                        badge='Great Match'; b_col='#065f46'; b_bg='#f0fdf4'; ring='#0f766e'
                    elif score >= 50:
                        badge='Moderate Match'; b_col='#92400e'; b_bg='#fff7ed'; ring='#f59e0b'
                    else:
                        badge='High Risk'; b_col='#991b1b'; b_bg='#fef2f2'; ring='#ef4444'

                    sent_emoji = '😊' if sent=='Positive' else '😐' if sent=='Neutral' else '😞'
                    sent_color = '#10b981' if sent=='Positive' else '#f59e0b' if sent=='Neutral' else '#ef4444'

                    # score explanation
                    st.markdown(f"""
                        <div style='background:#f8fafc; border:1px solid #e2e8f0;
                                    border-radius:12px; padding:10px 14px; margin-bottom:12px;
                                    font-size:12px; color:#475569;'>
                            <b>How the {score:.0f}% match score is calculated:</b><br>
                            Recommendation chance ({r1["prob_rec"]:.0f}%) × 50% weight +
                            Predicted rating ({pred_rat:.1f}/5.0) × 30% weight +
                            Sentiment ({sent}) × 20% weight
                        </div>
                    """, unsafe_allow_html=True)

                    st.markdown(f"""
                        <div style='background:white; border:1px solid #e2e8f0;
                                    border-radius:20px; padding:20px 22px; margin-bottom:12px;'>
                            <div style='font-size:11px; font-weight:600; color:#94a3b8;
                                        text-transform:uppercase; letter-spacing:0.5px;
                                        margin-bottom:12px;'>Risk Analysis</div>
                            <div style='display:flex; align-items:center; gap:16px; margin-bottom:14px;'>
                                <div style='width:86px; height:86px; border-radius:50%;
                                            border:5px solid {ring}; background:white;
                                            display:flex; flex-direction:column;
                                            align-items:center; justify-content:center; flex-shrink:0;'>
                                    <span style='font-size:22px; font-weight:700; color:{ring};'>
                                        {score:.0f}%</span>
                                    <span style='font-size:10px; color:#94a3b8;'>match</span>
                                </div>
                                <div>
                                    <div style='font-size:15px; font-weight:700; color:#0f172a; margin-bottom:3px;'>
                                        {pname[:42]}{'...' if len(pname)>42 else ''}</div>
                                    <div style='font-size:12px; color:#64748b; margin-bottom:8px;'>{brand}</div>
                                    <span style='background:{b_bg}; color:{b_col}; font-size:12px;
                                                 font-weight:600; padding:4px 12px; border-radius:999px;'>
                                        {badge}</span>
                                </div>
                            </div>
                            <div style='display:grid; grid-template-columns:1fr 1fr 1fr;
                                        gap:8px; margin-bottom:14px;'>
                                <div style='text-align:center; background:#f8fafc; border-radius:12px; padding:10px 6px;'>
                                    <div style='font-size:16px; font-weight:700;
                                                color:{"#10b981" if is_rec else "#ef4444"};'>
                                        {r1["prob_rec"]:.0f}%</div>
                                    <div style='font-size:10px; color:#94a3b8; margin-top:2px;'>
                                        rec. chance</div>
                                </div>
                                <div style='text-align:center; background:#f8fafc; border-radius:12px; padding:10px 6px;'>
                                    <div style='font-size:16px; font-weight:700; color:#0f172a;'>
                                        {pred_rat:.1f}★</div>
                                    <div style='font-size:10px; color:#94a3b8; margin-top:2px;'>
                                        pred. rating</div>
                                </div>
                                <div style='text-align:center; background:#f8fafc; border-radius:12px; padding:10px 6px;'>
                                    <div style='font-size:18px;'>{sent_emoji}</div>
                                    <div style='font-size:10px; color:{sent_color}; margin-top:2px; font-weight:600;'>
                                        {sent}</div>
                                </div>
                            </div>
                            <div style='background:#f8fafc; border-radius:12px;
                                        padding:12px 14px; font-size:12px;
                                        color:#475569; line-height:1.7;'>
                                {summary}
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

                    st.markdown("<div style='font-size:11px; font-weight:600; color:#94a3b8; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:10px;'>Model breakdown</div>", unsafe_allow_html=True)
                    _prob_bar('Not Recommended', r1['prob_not_rec'], '#ef4444')
                    _prob_bar('Recommended',     r1['prob_rec'],     '#10b981')
                    st.markdown("<div style='margin-bottom:6px'></div>", unsafe_allow_html=True)
                    _prob_bar('Predicted rating score', round(pred_rat/5.0*100, 1), '#0f766e')
                    st.markdown("<div style='margin-bottom:6px'></div>", unsafe_allow_html=True)
                    prob_colors = {'Positive':'#10b981','Neutral':'#f59e0b','Negative':'#ef4444'}
                    for label, prob in r3['probabilities'].items():
                        _prob_bar(f'Sentiment — {label}', prob, prob_colors.get(label,'#94a3b8'))

                    if selected_concerns:
                        st.markdown(f"""
                            <div style='background:#f8fafc; border:1px solid #e2e8f0;
                                        border-radius:12px; padding:10px 14px; margin-top:10px;'>
                                <div style='font-size:11px; font-weight:600; color:#94a3b8;
                                            text-transform:uppercase; margin-bottom:6px;'>Your concerns</div>
                                <div style='display:flex; flex-wrap:wrap; gap:6px;'>
                                    {''.join([f"<span style='background:white; border:1px solid #e2e8f0; border-radius:999px; padding:3px 10px; font-size:11px; color:#475569;'>{c}</span>" for c in selected_concerns])}
                                </div>
                            </div>
                        """, unsafe_allow_html=True)

                # ══════════════════════════════════════════════════════════════
                # FLOW 2 — top 5 picks with fixed category filter
                # ══════════════════════════════════════════════════════════════
                else:
                    st.markdown(f"""
                        <div style='font-size:1rem; font-weight:700; color:#0f172a; margin-bottom:4px;'>
                            Top 5 {st.session_state.category_sel} picks
                            for {st.session_state.skin_type_sel} skin</div>
                        <div style='font-size:12px; color:#64748b; margin-bottom:14px;'>
                            ML scores products for your skin profile first,
                            then filters by category, budget ${budget} and rating ≥{min_rating}★
                        </div>
                    """, unsafe_allow_html=True)

                    # step 1 — filter by category + subcategory cleanup
                    pool = filter_by_category(products_df, st.session_state.category_sel)

                    # step 2 — take top 100 from clean pool
                    candidates = pool.nlargest(100, 'loves_count')

                    # step 3 — ML scores all candidates for this skin type + tone
                    with st.spinner(
                        f'ML scoring {st.session_state.category_sel} products '
                        f'for {st.session_state.skin_type_sel} '
                        f'{st.session_state.skin_tone_sel} skin...'
                    ):
                        scored = []
                        for _, row in candidates.iterrows():
                            try:
                                r1, r2, r3 = run_models(row, skin_type_val, skin_tone_val)
                                scored.append({
                                    'row': row, 'r1': r1, 'r2': r2, 'r3': r3,
                                    'score': get_match_score(r1, r2, r3)
                                })
                            except Exception:
                                continue

                    # step 4 — sort by ML score
                    scored = sorted(scored, key=lambda x: x['score'], reverse=True)

                    # step 5 — apply budget + rating AFTER ML ranking
                    top5 = [
                        item for item in scored
                        if item['row'].get('price_usd', 0) <= budget
                        and item['row'].get('rating', 0)   >= min_rating
                    ][:5]

                    # fallback
                    if not top5:
                        st.warning(
                            f'No {st.session_state.category_sel} products found '
                            f'under ${budget} with rating ≥{min_rating}★. '
                            f'Showing best ML matches regardless of budget.'
                        )
                        top5 = scored[:5]

                    if top5:
                        # score explanation
                        st.markdown(f"""
                            <div style='background:#f8fafc; border:1px solid #e2e8f0;
                                        border-radius:12px; padding:10px 14px;
                                        margin-bottom:10px; font-size:12px; color:#475569;'>
                                <b>How ML match % is calculated:</b>
                                Recommendation chance × 50% +
                                Predicted rating × 30% +
                                Review sentiment × 20%
                            </div>
                        """, unsafe_allow_html=True)

                        st.markdown(f"""
                            <div style='background:#f0fdf4; border:1px solid #bbf7d0;
                                        border-radius:12px; padding:10px 14px;
                                        margin-bottom:14px; font-size:12px; color:#065f46;'>
                                These <b>{st.session_state.category_sel}</b> products are ranked
                                by how well they suit <b>{st.session_state.skin_type_sel}</b> skin
                                with <b>{st.session_state.skin_tone_sel}</b> tone —
                                based on patterns from 926,000+ real reviews.
                            </div>
                        """, unsafe_allow_html=True)

                        for rank, item in enumerate(top5, 1):
                            _top5_card(
                                rank, item['row'],
                                item['r1'], item['r2'], item['r3'],
                                item['score']
                            )
                    else:
                        st.error('Could not generate recommendations. Please try again.')

            except FileNotFoundError:
                st.error('Model .pkl files not found in models/ folder!')
                st.info('Run save models cell in ML_Analysis.ipynb and copy models/ into Dermasense-AI/')
            except Exception as e:
                st.error(f'Prediction error: {str(e)}')
                st.caption('Check all model .pkl files are saved correctly.')