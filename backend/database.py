"""
ReviewGuard - SQLite Database Layer
Persistent storage for users, products, review analyses, and product trust score histories.
"""

import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "reviewguard.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Products Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            product_category TEXT DEFAULT 'General',
            product_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Review Analysis Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_analysis (
            analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            product_name TEXT,
            review_text TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            sentiment TEXT DEFAULT 'Neutral',
            sentiment_compound REAL DEFAULT 0.0,
            sentiment_pos REAL DEFAULT 0.0,
            sentiment_neu REAL DEFAULT 0.0,
            sentiment_neg REAL DEFAULT 0.0,
            rating INTEGER DEFAULT 5,
            indicators TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    # Product Analysis Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_analysis (
            analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            category TEXT DEFAULT 'General',
            total_reviews INTEGER NOT NULL,
            fake_reviews INTEGER NOT NULL,
            genuine_reviews INTEGER NOT NULL,
            trust_score REAL NOT NULL,
            trust_level TEXT NOT NULL,
            avg_rating REAL DEFAULT 4.0,
            sentiment_summary TEXT,
            analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    conn.commit()
    conn.close()
    seed_demo_data_if_empty()

def seed_demo_data_if_empty():
    """Seed initial realistic records so the platform looks rich and functional on initial launch."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as count FROM review_analysis")
    count = cursor.fetchone()["count"]

    if count == 0:
        demo_reviews = [
            ("Samsung Galaxy Smartphone", "Electronics", "The camera quality is excellent. Battery lasts all day and the display is beautiful. Very happy with this purchase.", "Genuine", 94.2, "Positive", 0.86, 0.42, 0.58, 0.0, 5, "Contextual technical details, balanced praise"),
            ("Wireless Bluetooth Headphones", "Electronics", "Amazing amazing amazing! Best product ever! Buy now! Everyone must buy this unbelievable product!", "Fake", 98.7, "Positive", 0.94, 0.65, 0.35, 0.0, 5, "Hyperbolic repetition, promotional urgency, zero specifications"),
            ("HP Laptop", "Computers", "The laptop becomes very hot after one hour of use. The fan is noisy and battery backup is disappointing.", "Genuine", 91.5, "Negative", -0.62, 0.0, 0.72, 0.28, 2, "Specific thermal feedback, constructive criticism"),
            ("Smart Watch", "Wearables", "Fantastic fantastic fantastic! Five stars! Perfect product! Best deal ever! Must buy immediately!", "Fake", 97.4, "Positive", 0.91, 0.58, 0.42, 0.0, 5, "Exclamation spam, aggressive hype, repetitive adjectives"),
            ("Face Moisturizer", "Skincare", "I have been using this moisturizer for three weeks. It absorbs quickly and does not feel greasy. Good value.", "Genuine", 89.8, "Positive", 0.54, 0.24, 0.76, 0.0, 4, "Timeframe mentioned (3 weeks), physical absorption texture"),
            ("Wireless Mouse", "Accessories", "Stopped working after two days. The scroll wheel is not responding and the build quality feels cheap.", "Genuine", 92.1, "Negative", -0.48, 0.0, 0.78, 0.22, 1, "Detailed mechanical failure description"),
            ("Portable Speaker", "Electronics", "Super amazing wonderful fantastic product! Best quality in the entire world! Buy immediately!", "Fake", 98.2, "Positive", 0.93, 0.62, 0.38, 0.0, 5, "Excessive superlatives, bot syntax, promotional call to action"),
            ("Running Shoes", "Fashion", "Comfortable shoes for daily walking. The size fits correctly, although the sole is slightly stiff.", "Genuine", 88.4, "Positive", 0.42, 0.22, 0.78, 0.0, 4, "Nuanced pros and cons, fit sizing details")
        ]

        for p_name, cat, text, pred, conf, sent, comp, pos, neu, neg, rating, ind in demo_reviews:
            # Insert product if needed
            cursor.execute("SELECT product_id FROM products WHERE product_name = ?", (p_name,))
            prod = cursor.fetchone()
            if not prod:
                cursor.execute("INSERT INTO products (product_name, product_category) VALUES (?, ?)", (p_name, cat))
                p_id = cursor.lastrowid
            else:
                p_id = prod["product_id"]

            cursor.execute("""
                INSERT INTO review_analysis (
                    product_id, product_name, review_text, prediction, confidence,
                    sentiment, sentiment_compound, sentiment_pos, sentiment_neu, sentiment_neg,
                    rating, indicators
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (p_id, p_name, text, pred, conf, sent, comp, pos, neu, neg, rating, ind))

        # Seed product analyses
        demo_products = [
            ("Samsung Galaxy Smartphone", "Electronics", 120, 14, 106, 88.3, "High Review Trust", 4.6),
            ("Wireless Bluetooth Headphones", "Electronics", 95, 48, 47, 49.5, "Low Review Trust", 4.1),
            ("HP Laptop", "Computers", 80, 12, 68, 85.0, "High Review Trust", 3.8),
            ("Smart Watch", "Wearables", 110, 52, 58, 52.7, "Low Review Trust", 4.3),
            ("Face Moisturizer", "Skincare", 65, 8, 57, 87.7, "High Review Trust", 4.4),
        ]
        for p_name, cat, tot, fake, gen, trust, lvl, avg_r in demo_products:
            cursor.execute("""
                INSERT INTO product_analysis (
                    product_name, category, total_reviews, fake_reviews, genuine_reviews,
                    trust_score, trust_level, avg_rating
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (p_name, cat, tot, fake, gen, trust, lvl, avg_r))

        conn.commit()

    conn.close()

def save_review_record(product_name, review_text, prediction, confidence, sentiment_dict, rating=5, indicators=""):
    conn = get_connection()
    cursor = conn.cursor()

    product_id = None
    if product_name:
        cursor.execute("SELECT product_id FROM products WHERE product_name = ?", (product_name,))
        row = cursor.fetchone()
        if row:
            product_id = row["product_id"]
        else:
            cursor.execute("INSERT INTO products (product_name) VALUES (?)", (product_name,))
            product_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO review_analysis (
            product_id, product_name, review_text, prediction, confidence,
            sentiment, sentiment_compound, sentiment_pos, sentiment_neu, sentiment_neg,
            rating, indicators, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        product_id,
        product_name or "General Product",
        review_text,
        prediction,
        confidence,
        sentiment_dict.get("label", "Neutral"),
        sentiment_dict.get("compound", 0.0),
        sentiment_dict.get("pos", 0.0),
        sentiment_dict.get("neu", 0.0),
        sentiment_dict.get("neg", 0.0),
        rating,
        indicators,
        datetime.now().isoformat()
    ))
    analysis_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return analysis_id

def save_product_summary(product_name, category, total_reviews, fake_reviews, genuine_reviews, trust_score, trust_level, avg_rating=4.0):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO product_analysis (
            product_name, category, total_reviews, fake_reviews, genuine_reviews,
            trust_score, trust_level, avg_rating, analysis_date
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        product_name, category, total_reviews, fake_reviews, genuine_reviews,
        trust_score, trust_level, avg_rating, datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()

def get_dashboard_metrics():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM review_analysis")
    total_reviews = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as fake FROM review_analysis WHERE prediction = 'Fake'")
    fake_reviews = cursor.fetchone()["fake"]

    genuine_reviews = total_reviews - fake_reviews

    cursor.execute("SELECT COUNT(DISTINCT product_name) as prods FROM review_analysis WHERE product_name IS NOT NULL")
    total_products = cursor.fetchone()["prods"]

    cursor.execute("SELECT AVG(trust_score) as avg_trust FROM product_analysis")
    avg_trust_row = cursor.fetchone()
    avg_trust = round(avg_trust_row["avg_trust"] or (round((genuine_reviews / max(1, total_reviews)) * 100, 1)), 1)

    # Sentiment distribution
    cursor.execute("SELECT sentiment, COUNT(*) as cnt FROM review_analysis GROUP BY sentiment")
    sent_rows = cursor.fetchall()
    sentiment_dist = {"Positive": 0, "Neutral": 0, "Negative": 0}
    for r in sent_rows:
        if r["sentiment"] in sentiment_dist:
            sentiment_dist[r["sentiment"]] = r["cnt"]

    # Rating distribution
    cursor.execute("SELECT rating, COUNT(*) as cnt FROM review_analysis GROUP BY rating ORDER BY rating ASC")
    rating_rows = cursor.fetchall()
    rating_dist = {i: 0 for i in range(1, 6)}
    for r in rating_rows:
        if r["rating"] in rating_dist:
            rating_dist[r["rating"]] = r["cnt"]

    # Product-wise trust scores
    cursor.execute("""
        SELECT product_name, trust_score, trust_level, total_reviews
        FROM product_analysis
        ORDER BY analysis_date DESC LIMIT 6
    """)
    product_scores = [dict(r) for r in cursor.fetchall()]

    conn.close()

    return {
        "total": total_reviews,
        "fake": fake_reviews,
        "genuine": genuine_reviews,
        "fake_percentage": round((fake_reviews / max(1, total_reviews)) * 100, 1),
        "total_products": max(1, total_products),
        "avg_trust_score": avg_trust,
        "sentiment_distribution": sentiment_dist,
        "rating_distribution": rating_dist,
        "product_scores": product_scores
    }

def get_history_records(limit=100):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT analysis_id, product_name, review_text, prediction, confidence,
               sentiment, sentiment_compound, rating, indicators, timestamp
        FROM review_analysis
        ORDER BY analysis_id DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows
