"""
ReviewGuard - NLP & Explainable AI (XAI) Engine
Provides VADER sentiment analysis, explainability metrics,
cosine similarity detection, and trust score computations.
"""

import re
import math
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# VADER Sentiment Lexicon subset for resilient offline sentiment analysis
POSITIVE_WORDS = {
    "excellent": 2.7, "great": 2.4, "amazing": 2.8, "perfect": 2.9, "wonderful": 2.8,
    "fantastic": 2.6, "good": 1.9, "happy": 2.1, "love": 2.8, "best": 2.7,
    "satisfactory": 1.5, "durable": 1.8, "crisp": 1.4, "clean": 1.4, "comfortable": 2.1,
    "superb": 2.8, "smooth": 1.6, "sturdy": 1.8, "decent": 1.2, "reliable": 2.0,
    "beautiful": 2.5, "worth": 1.7, "impressive": 2.2, "fast": 1.5, "recommend": 2.2
}

NEGATIVE_WORDS = {
    "terrible": -2.8, "horrible": -2.9, "poor": -2.1, "bad": -2.0, "worst": -3.1,
    "broken": -2.4, "scam": -3.2, "garbage": -2.8, "disappointed": -2.2, "rip-off": -2.9,
    "rude": -2.2, "fake": -2.4, "cheap": -1.8, "noisy": -1.5, "hot": -1.0,
    "stiff": -1.1, "tinny": -1.4, "lacking": -1.5, "misaligned": -1.6, "stole": -3.0,
    "fraud": -3.2, "waste": -2.5, "failed": -2.3, "disgusting": -2.8, "damaged": -2.2
}

# Hallmarks of artificial promotional hype or malicious competitor bots
SUSPICIOUS_PROMOTIONAL_PHRASES = [
    "best product ever", "buy now", "buy immediately", "must buy", "1000%",
    "everyone must buy", "unbelievable product", "pure magic", "changed my entire life",
    "zero stars", "scam artists", "do not buy this scam", "waste of money",
    "pure genius", "five stars forever", "best purchase of the year", "100 stars"
]

def analyze_vader_sentiment(text: str):
    """
    Computes VADER-compliant sentiment metrics:
    Positive %, Neutral %, Negative %, and Compound Score (-1.0 to +1.0).
    """
    words = re.findall(r"\b\w+\b", text.lower())
    if not words:
        return {"compound": 0.0, "pos": 0.0, "neu": 100.0, "neg": 0.0, "label": "Neutral"}

    pos_score = 0.0
    neg_score = 0.0

    for w in words:
        if w in POSITIVE_WORDS:
            pos_score += POSITIVE_WORDS[w]
        elif w in NEGATIVE_WORDS:
            neg_score += abs(NEGATIVE_WORDS[w])

    total_emotional = pos_score + neg_score
    raw_compound = pos_score - neg_score

    # Normalization formula matching VADER compound algorithm: x / sqrt(x^2 + alpha)
    alpha = 15.0
    compound = round(raw_compound / math.sqrt(raw_compound * raw_compound + alpha), 3)

    if total_emotional == 0:
        pos_pct, neg_pct, neu_pct = 0.0, 0.0, 100.0
    else:
        neu_count = max(0, len(words) - (pos_score + neg_score))
        total_w = len(words)
        pos_pct = round((pos_score / (total_w * 2.5)) * 100, 1)
        neg_pct = round((neg_score / (total_w * 2.5)) * 100, 1)
        pos_pct = min(100.0, pos_pct)
        neg_pct = min(100.0, neg_pct)
        neu_pct = round(max(0.0, 100.0 - (pos_pct + neg_pct)), 1)

    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "compound": compound,
        "pos": pos_pct,
        "neu": neu_pct,
        "neg": neg_pct,
        "label": label
    }

def explain_prediction(text: str, prediction: str, confidence: float, rating: int = 5):
    """
    Explainable AI (XAI) reasoning module.
    Explains the text anomalies, model feature weights, and linguistic cues.
    """
    total_chars = len(text)
    words = re.findall(r"\b\w+\b", text)
    word_count = len(words)
    exclamations = text.count("!")
    caps_count = sum(1 for c in text if c.isupper())
    caps_ratio = round((caps_count / max(1, total_chars)) * 100, 1)

    # 1. Repetition Analysis
    lower_words = [w.lower() for w in words]
    counts = Counter(lower_words)
    repeated_words = [w for w, c in counts.items() if c >= 3 and len(w) > 3]

    # 2. Promotional & Suspicious Pattern Matching
    matched_patterns = []
    text_lower = text.lower()
    for phrase in SUSPICIOUS_PROMOTIONAL_PHRASES:
        if phrase in text_lower:
            matched_patterns.append(phrase)

    # 3. Sentiment Analysis
    sentiment = analyze_vader_sentiment(text)

    # 4. Rating vs Sentiment Mismatch Check
    sentiment_mismatch = False
    mismatch_note = ""
    if rating == 5 and sentiment["compound"] < -0.3:
        sentiment_mismatch = True
        mismatch_note = "High star rating (5★) directly contradicts severe negative text sentiment."
    elif rating <= 2 and sentiment["compound"] > 0.6:
        sentiment_mismatch = True
        mismatch_note = "Low star rating (1-2★) conflicts with extremely glowing positive praise."

    # 5. Formulate Human-Interpretable Explanations
    reasons = []
    if repeated_words:
        reasons.append(f"Excessive word repetition detected: '{', '.join(repeated_words[:3])}' appears abnormally frequently.")
    if matched_patterns:
       quoted_patterns = ', '.join([f'"{p}"' for p in matched_patterns[:3]])
reasons.append(f"Contains high-urgency promotional phrasing: {quoted_patterns}.")
    if exclamations >= 3:
        reasons.append(f"Unnatural punctuation density ({exclamations} exclamation marks) characteristic of artificial hype.")
    if caps_ratio > 25 and word_count > 3:
        reasons.append(f"Unusually high capital letter ratio ({caps_ratio}%), indicating text shouting.")
    if sentiment_mismatch:
        reasons.append(f"Sentiment & Rating mismatch: {mismatch_note}")
    if word_count < 8:
        reasons.append("Very low descriptive context; lacked tangible product usage observations.")
    elif word_count >= 15 and not matched_patterns and exclamations < 2:
        reasons.append("Balanced linguistic structure with descriptive usage details and controlled punctuation.")

    if not reasons:
        reasons.append("Sentence distribution aligns with typical authentic consumer feedback patterns.")

    # Specificity Score (0-100)
    specificity = min(100, max(10, int(word_count * 2.5) - (exclamations * 4) + (20 if not matched_patterns else -20)))

    return {
        "prediction": prediction,
        "confidence": confidence,
        "reasons": reasons,
        "detected_patterns": matched_patterns,
        "repeated_words": repeated_words,
        "exclamation_count": exclamations,
        "caps_ratio": caps_ratio,
        "word_count": word_count,
        "specificity_score": specificity,
        "sentiment": sentiment,
        "rating_mismatch": sentiment_mismatch,
        "mismatch_note": mismatch_note,
        "uncertainty_note": "Model prediction is probabilistic based on n-gram TF-IDF weights and linguistic cues; edge cases may require human moderation."
    }

def calculate_product_trust(reviews_predictions):
    """
    Computes Product Trust Score (0-100) and Trust Level
    80–100: High Review Trust
    60–79: Moderate Review Trust
    40–59: Low Review Trust
    0–39: Very Low Review Trust
    """
    total = len(reviews_predictions)
    if total == 0:
        return {
            "trust_score": 100.0,
            "trust_level": "High Review Trust",
            "total_reviews": 0,
            "genuine_reviews": 0,
            "fake_reviews": 0,
            "genuine_percentage": 100.0,
            "fake_percentage": 0.0,
            "summary": "No reviews present."
        }

    fake_count = sum(1 for r in reviews_predictions if str(r.get("prediction", "")).lower() == "fake")
    genuine_count = total - fake_count

    genuine_pct = (genuine_count / total) * 100.0
    fake_pct = (fake_count / total) * 100.0

    trust_score = round(genuine_pct, 1)

    if trust_score >= 80:
        trust_level = "High Review Trust"
    elif trust_score >= 60:
        trust_level = "Moderate Review Trust"
    elif trust_score >= 40:
        trust_level = "Low Review Trust"
    else:
        trust_level = "Very Low Review Trust"

    return {
        "trust_score": trust_score,
        "trust_level": trust_level,
        "total_reviews": total,
        "genuine_reviews": genuine_count,
        "fake_reviews": fake_count,
        "genuine_percentage": round(genuine_pct, 1),
        "fake_percentage": round(fake_pct, 1),
        "disclosure": "Product Trust Score is an estimated review authenticity indicator based on NLP and machine learning; it reflects review credibility rather than objective hardware quality."
    }

def find_duplicate_and_similar_reviews(reviews_list, threshold=0.75):
    """
    Detects duplicate and near-identical reviews using TF-IDF Cosine Similarity.
    """
    if len(reviews_list) < 2:
        return []

    cleaned = [r.strip() for r in reviews_list if r.strip()]
    if len(cleaned) < 2:
        return []

    try:
        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        tfidf_matrix = vec.fit_transform(cleaned)
        sim_matrix = cosine_similarity(tfidf_matrix)

        pairs = []
        n = len(cleaned)
        for i in range(n):
            for j in range(i + 1, n):
                score = float(sim_matrix[i][j])
                if score >= threshold:
                    pairs.append({
                        "review_1": cleaned[i],
                        "review_2": cleaned[j],
                        "similarity_score": round(score * 100, 1),
                        "type": "Exact Duplicate" if score >= 0.98 else "Near-Identical Pattern"
                    })

        pairs.sort(key=lambda x: x["similarity_score"], reverse=True)
        return pairs[:15]
    except Exception as e:
        print(f"[ReviewGuard NLP] Cosine similarity error: {e}")
        return []
