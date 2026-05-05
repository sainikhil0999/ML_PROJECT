# DermaSense AI — Skincare Analytics Platform

> An end-to-end data analytics and machine learning platform built on real Sephora product and review data. DermaSense helps customers find the right skincare products for their skin type using interactive dashboards and trained ML models.

---

## Dataset

**Source:** Kaggle — Sephora Products and Skincare Reviews

**Download link:** https://www.kaggle.com/datasets/nadyinky/sephora-products-and-skincare-reviews

**Files used:**

| File | Rows | Description |
|---|---|---|
| product_info.csv | 8,494 | Product details — name, brand, price, rating, loves, category, ingredients |
| reviews_0-250.csv | ~250k | Customer reviews batch 1 |
| reviews_250-500.csv | ~250k | Customer reviews batch 2 |
| reviews_500-750.csv | ~250k | Customer reviews batch 3 |
| reviews_750-1250.csv | ~500k | Customer reviews batch 4 |
| reviews_1250-end.csv | ~250k | Customer reviews batch 5 |

**Total reviews after concat: 1,094,411**

Place all files inside the `data/` folder of the project.

---

## Project Structure

```
Dermasense-AI/
│
├── app.py                          # Main Streamlit app entry point
│
├── data/                           # Raw CSV data files (download from Kaggle)
│   ├── product_info.csv
│   ├── reviews_0-250.csv
│   ├── reviews_250-500.csv
│   ├── reviews_500-750.csv
│   ├── reviews_750-1250.csv
│   └── reviews_1250-end.csv
│
├── models/                         # Saved ML model .pkl files
│   ├── task1_random_forest.pkl     # Binary classification model
│   ├── task1_scaler.pkl
│   ├── task1_le_skin_type.pkl
│   ├── task1_le_skin_tone.pkl
│   ├── task2_random_forest.pkl     # Regression model
│   ├── task2_scaler.pkl
│   ├── task2_le_category.pkl
│   ├── task3_random_forest.pkl     # Multi-class sentiment model
│   └── task3_scaler.pkl
│
├── components/                     # Reusable UI components
│   ├── __init__.py
│   ├── chart_card.py               # Chart wrapper cards
│   ├── coming_soon.py              # Coming soon placeholder
│   ├── metric_cards.py             # Top metric cards
│   ├── page_header.py              # Page title and description
│   ├── sidebar.py                  # Navigation sidebar
│   └── styles.py                   # Global CSS + Plotly theme
│
├── services/                       # Business logic and data services
│   ├── __init__.py
│   ├── analytics_service.py        # All analytics functions (20+ functions)
│   ├── data_loader.py              # Load and cache CSV data
│   └── ml_service.py              # Load models and run predictions
│
├── utils/                          # Utility helpers
│   ├── __init__.py
│   ├── helpers.py                  # Text cleaning, column normalization
│   └── sentiment.py                # Keyword-based sentiment analysis
│
├── views/                          # Page-level view files
│   ├── __init__.py
│   ├── overview.py                 # Overview page
│   ├── analytics.py                # Analytics dashboard page
│   ├── risk_prediction.py          # ML risk prediction page
│   └── ingredient_assistant.py     # Coming soon page
│
└── requirements.txt                # Python dependencies
```

---

## Pages and Features

### 1. Overview Page

The landing page gives a high-level summary of the entire dataset and platform.

**What it shows:**
- 6 key metrics — total products (8,494), total reviews (1.09M), unique brands (333), average rating (4.19), median price ($35), recommendation rate (84%)
- Platform module cards — Analytics (active), Risk Prediction (active), Ingredient Assistant (coming soon)
- 4 quick highlight cards — most loved product, most reviewed product, top brand, top skin type
- 3 snapshot charts — category distribution, rating distribution, skin type donut
- Sentiment donut chart — Positive / Neutral / Negative based on keyword analysis
- Missing value bar chart — shows which columns had high missing % (sale_price_usd 96.8%, value_price_usd 94.7%)
- 4 EDA key findings — skewness, outliers, multicollinearity, rating distribution

---

### 2. Analytics Dashboard

A fully interactive analytics page with 5 filters and 4 tabs.

**Filters:**
- Brand (multiselect — defaults to top 30)
- Primary Category (multiselect)
- Price range (slider)
- Rating range (slider)
- Skin Type (multiselect — affects Reviews tab)

**Tab 1 — Products:**
- Top Brands by Product Count (horizontal bar)
- Top Brands by Total Loves (horizontal bar)
- Top Brands by Average Rating (horizontal bar, min 3 products)
- Median Price by Category (horizontal bar)
- Most Loved Products Top 10 (horizontal bar)
- Top Product Highlights / Feature Tags (horizontal bar)
- Product Flags — limited edition, new, online only, out of stock, Sephora exclusive

**Tab 2 — Reviews:**
- Rating Distribution (bar — confirms left skew, 5★ dominates)
- Skin Type Breakdown (donut)
- Most Reviewed Products
- Most Recommended Products (% recommended)
- Helpfulness Leaders
- Best Reviewed Brands
- Worst Reviewed Brands

**Tab 3 — Cross Analysis:**
- Price vs Rating scatter (coloured by category — confirms r ≈ 0.06, no correlation)
- Reviews vs Loves Count scatter (confirms r ≈ 0.68, multicollinearity)
- Recommended % by Category (horizontal bar with colour scale)
- Avg Review Rating by Skin Type (horizontal bar)
- Category × Skin Type grouped bar chart

**Tab 4 — EDA:**
- Price distribution histogram with log scale toggle
- Price by Category box plot (shows outliers)
- Correlation heatmap (reviews ↔ loves_count = 0.68 shown in dark teal)
- Descriptive statistics table (mean vs median — gap indicates skewness)
- Missing value % chart (coloured red/orange/grey by severity)

---

### 3. Risk Prediction (ML Page)

The main ML-powered page. Uses 3 trained Random Forest models to assess product compatibility for a customer's skin profile.

**Models used:**

| Task | Type | Model | Key Metric |
|---|---|---|---|
| Task 1 | Binary Classification | Random Forest | F1 = 97.72% |
| Task 2 | Regression | Random Forest | Best R² = 0.11 |
| Task 3 | Multi-class Classification | Random Forest | Best F1 Macro |

**Customer inputs:**
- Skin type — Oily / Dry / Combination / Normal / Sensitive (clickable buttons)
- Skin tone — Fair / Light / Medium / Tan / Deep / Rich (clickable buttons)
- Skin concerns — Acne, Aging, Hyperpigmentation, Dryness, Redness, Dark Spots, Enlarged Pores, Uneven Texture
- Product category — Skincare / Makeup / Hair / Fragrance / Bath & Body / Any
- Budget slider — $5 to $500
- Minimum product rating slider

**Flow 1 — Product Search:**
Customer types a product name or brand. App shows matching products from the dataset. Customer selects one — all features (price, loves, reviews, rating) auto-fill. ML models run and show:
- Match score ring (0–100%)
- Badge — Great Match / Moderate Match / High Risk
- 3 stat boxes — Recommendation chance %, Predicted rating, Sentiment emoji
- Plain English summary
- Full probability bars for all 3 model outputs

**Flow 2 — Top 5 Picks (no product searched):**
- App filters products by selected category (Skincare filter excludes lip/eye items using secondary_category)
- Takes top 100 products by loves count from that category
- Runs all 3 ML models on every candidate for the specific skin type + tone
- Sorts by composite ML match score
- Applies budget and rating filter after ML ranking
- Shows top 5 personalised picks with rank, ML match %, rating, price, rec %, sentiment

**Match Score Formula:**
```
Match Score = (Rec Chance % × 0.5) + (Predicted Rating / 5.0 × 100 × 0.3) + (Sentiment Score × 0.2)

Sentiment Score: Positive = 100, Neutral = 60, Negative = 20
```

---

## Machine Learning Details

### Data used for training
- Reviews dataset — 926,000+ rows after cleaning
- Features: rating, helpfulness, total_feedback_count, neg_feedback_count, pos_feedback_count, price_usd, skin_type, skin_tone
- Target (Task 1): is_recommended (0 or 1)
- Target (Task 2): product rating (1.0 to 5.0)
- Target (Task 3): sentiment (Negative / Neutral / Positive derived from rating)

### Preprocessing steps
- Missing values filled with median (numeric) and 'Unknown' (categorical)
- Categorical encoding using LabelEncoder (skin_type, skin_tone, primary_category)
- Log transform applied to skewed columns (price, loves_count, reviews)
- StandardScaler applied for Logistic Regression
- Stratified train/test split (80/20) to preserve class ratio
- class_weight='balanced' used to handle 84:16 class imbalance in is_recommended

### Model Benchmarking Results

**Task 1 — Binary Classification (predict is_recommended):**

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Logistic Regression | 96.24% | 99.06% | 96.42% | 97.72% | 98.51% |
| Decision Tree | 96.04% | 98.94% | 96.29% | 97.60% | 97.77% |
| **Random Forest** | **96.24%** | **99.06%** | **96.42%** | **97.72%** | **98.27%** |
| Naive Bayes | 94.73% | 95.69% | 98.12% | 96.89% | 98.10% |

**Task 2 — Regression (predict product rating):**

| Model | RMSE | MAE | R² |
|---|---|---|---|
| Linear Regression | 0.5068 | 0.3785 | 0.01 |
| Decision Tree | 0.4960 | 0.3611 | 0.05 |
| **Random Forest** | **0.4798** | **0.3533** | **0.11** |

Note: R² is low for all models — price and loves_count are weak predictors of rating. This is expected and confirmed by EDA (r ≈ 0.06 correlation).

**Task 3 — Multi-class Sentiment (Negative / Neutral / Positive):**

| Model | Accuracy | F1 Macro | F1 Weighted |
|---|---|---|---|
| Logistic Regression | — | — | — |
| Decision Tree | — | — | — |
| **Random Forest** | **Best** | **Best** | **Best** |
| Naive Bayes | — | — | — |

### Key EDA findings
- price_usd, reviews, loves_count are right-skewed — median used for imputation
- rating is left-skewed — 64% of reviews are 5 stars
- reviews ↔ loves_count correlation r = 0.68 — multicollinearity identified
- is_recommended imbalance — 84% recommended vs 16% not recommended
- sale_price_usd (96.8%) and value_price_usd (94.7%) dropped — too many missing values

---

## How to Run

### Step 1 — Clone the project
```bash
git clone https://github.com/yourusername/Dermasense-AI.git
cd Dermasense-AI
```

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Download data from Kaggle
Go to: https://www.kaggle.com/datasets/nadyinky/sephora-products-and-skincare-reviews

Download and place all CSV files inside the `data/` folder:
```
Dermasense-AI/
└── data/
    ├── product_info.csv
    ├── reviews_0-250.csv
    ├── reviews_250-500.csv
    ├── reviews_500-750.csv
    ├── reviews_750-1250.csv
    └── reviews_1250-end.csv
```

### Step 4 — Train and save ML models
Open `ML_Analysis.ipynb` in Jupyter and run all cells. At the end run the save models cell — this creates the `models/` folder with all 9 `.pkl` files.

Copy the `models/` folder into `Dermasense-AI/`:
```
Dermasense-AI/
└── models/
    ├── task1_random_forest.pkl
    ├── task1_scaler.pkl
    └── ...
```

### Step 5 — Run the app
```bash
streamlit run app.py
```

Open your browser at: http://localhost:8501

---

## Requirements

```
streamlit
pandas
numpy
plotly
scikit-learn
joblib
seaborn
matplotlib
```

Install all at once:
```bash
pip install streamlit pandas numpy plotly scikit-learn joblib seaborn matplotlib
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Data processing | Pandas, NumPy |
| Visualisation | Plotly, Seaborn, Matplotlib |
| Machine Learning | Scikit-learn (Random Forest, Logistic Regression, Decision Tree, Naive Bayes, Linear Regression) |
| Model persistence | Joblib |
| Language | Python 3.12 |

---

## Author

**Sai Nikhil Vallurupalli**

Project: DermaSense AI — Skincare Analytics Platform

Dataset: Sephora Products and Skincare Reviews (Kaggle)

---

## Notes

- The Risk Prediction page requires ML models to be trained and saved first (see Step 4 above)
- Ingredient Assistant page is coming soon in a future version
- The dataset puts some lip products (e.g. LANEIGE Lip Sleeping Mask) under the Skincare category — the app handles this by filtering using secondary_category to show only face products when Skincare is selected
- Regression task (Task 2) has low R² (0.11) — this is expected because price and popularity are weak predictors of rating. It is included to demonstrate regression benchmarking.
