# services/ml_service.py

import joblib
import numpy as np

MODELS_PATH = 'models'


def load_task1_models():
    model        = joblib.load(f'{MODELS_PATH}/task1_random_forest.pkl')
    scaler       = joblib.load(f'{MODELS_PATH}/task1_scaler.pkl')
    le_skin_type = joblib.load(f'{MODELS_PATH}/task1_le_skin_type.pkl')
    le_skin_tone = joblib.load(f'{MODELS_PATH}/task1_le_skin_tone.pkl')
    return model, scaler, le_skin_type, le_skin_tone


def load_task2_models():
    model       = joblib.load(f'{MODELS_PATH}/task2_random_forest.pkl')
    scaler      = joblib.load(f'{MODELS_PATH}/task2_scaler.pkl')
    le_category = joblib.load(f'{MODELS_PATH}/task2_le_category.pkl')
    return model, scaler, le_category


def load_task3_models():
    model  = joblib.load(f'{MODELS_PATH}/task3_random_forest.pkl')
    scaler = joblib.load(f'{MODELS_PATH}/task3_scaler.pkl')
    return model, scaler


def predict_task1(rating, helpfulness, total_feedback,
                  neg_feedback, pos_feedback, price,
                  skin_type, skin_tone):
    model, scaler, le_skin_type, le_skin_tone = load_task1_models()

    skin_type_classes = list(le_skin_type.classes_)
    skin_type_val = (
        le_skin_type.transform([skin_type])[0]
        if skin_type in skin_type_classes else 0
    )

    skin_tone_classes = list(le_skin_tone.classes_)
    skin_tone_val = (
        le_skin_tone.transform([skin_tone])[0]
        if skin_tone in skin_tone_classes else 0
    )

    features = np.array([[
        rating, helpfulness, total_feedback,
        neg_feedback, pos_feedback, price,
        skin_type_val, skin_tone_val
    ]])

    prediction  = model.predict(features)[0]
    probability = model.predict_proba(features)[0]

    return {
        'prediction'  : int(prediction),
        'label'       : 'Recommended ✅' if prediction == 1 else 'Not Recommended ❌',
        'prob_not_rec': round(probability[0] * 100, 1),
        'prob_rec'    : round(probability[1] * 100, 1),
    }


def predict_task2(price, loves_count, reviews_count, category):
    model, scaler, le_category = load_task2_models()

    category_classes = list(le_category.classes_)
    cat_val = (
        le_category.transform([category])[0]
        if category in category_classes else 0
    )

    log_price   = np.log1p(price)
    log_loves   = np.log1p(loves_count)
    log_reviews = np.log1p(reviews_count)

    features = np.array([[log_price, log_loves, log_reviews, cat_val]])

    predicted_rating = model.predict(features)[0]
    predicted_rating = float(np.clip(predicted_rating, 1.0, 5.0))

    return {
        'predicted_rating': round(predicted_rating, 2),
    }


def predict_task3(helpfulness, total_feedback, price,
                  is_recommended, skin_type):
    model, scaler = load_task3_models()

    le_skin_type      = joblib.load(f'{MODELS_PATH}/task1_le_skin_type.pkl')
    skin_type_classes = list(le_skin_type.classes_)
    skin_type_val     = (
        le_skin_type.transform([skin_type])[0]
        if skin_type in skin_type_classes else 0
    )

    features = np.array([[
        helpfulness, total_feedback, price,
        int(is_recommended), skin_type_val
    ]])

    prediction    = model.predict(features)[0]
    probabilities = model.predict_proba(features)[0]
    class_labels  = model.classes_

    prob_dict = {
        label: round(prob * 100, 1)
        for label, prob in zip(class_labels, probabilities)
    }

    emoji_map = {
        'Positive': '😊 Positive',
        'Neutral' : '😐 Neutral',
        'Negative': '😞 Negative',
    }

    return {
        'sentiment'    : prediction,
        'label'        : emoji_map.get(prediction, prediction),
        'probabilities': prob_dict,
    }