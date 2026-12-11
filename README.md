# ReviewGuard — AI-Powered Review Intelligence Platform 🛡️
> *"Shop Smarter. Trust Better. Detect Fake Reviews."*

ReviewGuard is an advanced AI-powered online product review intelligence and fake review detection system inspired by modern platforms such as ReviewDetector, FakeFind, and RateBud. It integrates Machine Learning, Natural Language Processing, VADER Sentiment Valence Analysis, and Explainable AI (XAI) to deliver enterprise-grade credibility auditing for consumer feedback.

---

## 🌟 Key Upgraded Features

### 1. Multi-Dimensional Review Analysis
- **Single Review Inspection**: Evaluates review authenticity, confidence %, Product Trust Score (0–100), VADER sentiment compound score, and linguistic specificity score.
- **Explainable AI (XAI)**: Demystifies predictions through identified textual patterns, promotional hype keywords, punctuation anomaly densities, and capitalization ratios.
- **Rating vs. Sentiment Anomaly Detection**: Highlights contradictions (e.g. 5-star ratings with scathing complaints or 1-star ratings with hyperbolic praise).

### 2. Bulk & CSV File Ingestion
- Batch review analysis supporting multi-line text input and direct `.csv` file upload.
- Automatically parses `review`, `reviews`, or `review_text` columns.
- Table filtering by classification (Fake vs Genuine), search keyword, and instant CSV export.

### 3. Product URL Analysis
- Validates product URLs from major shopping platforms (**Amazon, Flipkart, Walmart, BestBuy**).
- Transparent integrity policy: informs users when anti-scraping protections restrict automated DOM crawling and offers immediate review ingestion for verified product URLs.

### 4. Product Trust Score System
- Evaluates aggregate review credibility across four distinct tiers:
  - **80 – 100%**: High Review Trust
  - **60 – 79%**: Moderate Review Trust
  - **40 – 59%**: Low Review Trust
  - **0 – 39%**: Very Low Review Trust
- Features an interactive circular progress indicator with transparent methodology disclosures.

### 5. Head-to-Head Product Comparison
- Compare two or more products side-by-side.
- Evaluates Trust Score, total review counts, genuine %, deception %, and positive vs. negative sentiment balance with interactive Recharts bar charts.

### 6. Multi-Model ML Benchmark Lab
- Evaluates and compares three classification algorithms:
  - **Support Vector Machine (LinearSVC with Probability Calibration)**
  - **Logistic Regression (C=1.5, TF-IDF N-Grams 1–2)**
  - **Random Forest Classifier (n_estimators=100)**
- Displays real benchmark metrics (Accuracy, Precision, Recall, F1-Score) and Confusion Matrices.

### 7. SQLite Persistent Database
- Fully persistent backend storage utilizing SQLite (`reviewguard.db`).
- Stores `users`, `products`, `review_analysis`, and `product_analysis`.
- Preserves audit logs and dashboard analytics across server restarts.

---

## 📁 Upgraded Project Architecture

```
ReviewGuard/
│
├── backend/
│   ├── app.py                  # Flask RESTful API server with all 12 endpoints
│   ├── database.py             # SQLite database layer with schema & persistence
│   ├── nlp_engine.py           # VADER sentiment, XAI explanations, & cosine similarity
│   ├── train_model.py          # Multi-model training benchmark (SVM, LogReg, RF)
│   ├── requirements.txt        # Backend dependencies
│   ├── reviews.csv             # Balanced, diverse review corpus
│   ├── reviewguard.db          # SQLite persistent database file
│   └── model/
│       ├── fake_review_model.pkl   # Serialized champion model pipeline
│       └── model_metrics.json      # Benchmark evaluation metrics & confusion matrices
│
└── frontend/
    ├── index.html              # HTML5 entry with Inter font
    ├── package.json            # React 18, Vite, Lucide-React, Recharts
    ├── vite.config.js          # Vite configuration
    └── src/
        ├── App.jsx             # Comprehensive 11-page SaaS intelligence dashboard
        ├── App.css             # Dark navy, purple, and white glassmorphic theme
        └── main.jsx            # React root mounter
```

---

## 🔌 API Endpoints Reference

| Endpoint | Method | Description |
|---|:---:|---|
| `/` | `GET` | Health check & API version status |
| `/api/predict` | `POST` | Single review analysis with VADER, XAI, and SQLite persistence |
| `/api/bulk-predict` | `POST` | Batch review predictions with aggregate Trust Score summary |
| `/api/upload` | `POST` | Multipart CSV file upload with automated column mapping |
| `/api/product-analysis`| `POST` | Generates product trust scores & sentiment split from reviews |
| `/api/product-url` | `POST` | Validates e-commerce product URLs with transparent retrieval |
| `/api/compare-products`| `POST` | Multi-product comparative analysis and winner detection |
| `/api/explain` | `POST` | Explainable AI (XAI) deep-dive feature attribution |
| `/api/similarity` | `POST` | Detects duplicate and near-identical reviews via TF-IDF cosine similarity |
| `/api/dashboard` | `GET` | Actual persistent dashboard statistics retrieved from SQLite |
| `/api/history` | `GET` | Paginated review analysis audit logs |
| `/api/model-performance`| `GET` | Benchmark comparison metrics (Accuracy, F1, Confusion Matrices) |
| `/api/sample-products` | `GET` | Curated demo products catalog |
| `/api/export-csv` | `GET` | Downloadable CSV export of the complete review audit history |

---

## 🚀 Quickstart Guide

### 1. Backend (Flask + SQLite + Scikit-Learn)

```powershell
cd ReviewGuard/backend

# Install dependencies
pip install -r requirements.txt

# (Optional) Retrain & benchmark the models
python train_model.py

# Launch the Flask API server (runs on http://127.0.0.1:5000)
python app.py
```

### 2. Frontend (React 18 + Vite + Recharts + Lucide)

```powershell
cd ReviewGuard/frontend

# Install node dependencies
npm install

# Start Vite dev server (runs on http://localhost:5173)
npm run dev
```

---

## 🔬 Research & Academic Methodology
- **Separation of Polarity and Authenticity**: A critical or negative review reporting genuine product defects is not marked as fake; conversely, overly enthusiastic praise is penalized if contextual specifics are absent.
- **Feature Attribution**: The Explainable AI system provides reasons derived from word repetition, punctuation entropy, capitalization shouting ratios, and TF-IDF n-gram weights.
