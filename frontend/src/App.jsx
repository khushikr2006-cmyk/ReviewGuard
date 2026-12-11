import React, { useState } from "react";
import {
  ShieldCheck,
  ShieldAlert,
  Search,
  History,
  LayoutDashboard,
  Sparkles,
  Trash2
} from "lucide-react";

const API = import.meta.env.VITE_API_URL || "http://localhost:5000";

const runLocalFallback = (text, rating = 5) => {
  const t = text.toLowerCase();
  const suspiciousKeywords = [
    "best product ever", "buy now", "buy immediately", "amazing amazing",
    "five stars", "unbelievable offer", "must buy", "scam", "1000%",
    "pure magic", "changed my entire life", "zero stars", "scam artists"
  ];
  const matched = suspiciousKeywords.filter((kw) => t.includes(kw));
  const exclamations = (text.match(/!/g) || []).length;
  const isFake = matched.length > 0 || exclamations >= 3;
  const confidence = isFake ? 94.6 : 89.2;

  let comp = 0.25;
  if (t.includes("great") || t.includes("excellent") || t.includes("amazing") || t.includes("happy")) {
    comp = 0.82;
  } else if (t.includes("poor") || t.includes("terrible") || t.includes("disappointing") || t.includes("scam")) {
    comp = -0.71;
  }

  const reasons = [];
  if (matched.length) reasons.push(`Promotional phrasing detected: "${matched[0]}"`);
  if (exclamations >= 3) reasons.push(`Too many exclamation marks (${exclamations} found).`);
  if (isFake) reasons.push("Lacks specific product details and balanced feedback.");
  else reasons.push("Balanced tone with realistic product experience.");

  if ((rating === 5 && comp < -0.3) || (rating <= 2 && comp > 0.6)) {
    reasons.push("Star rating contradicts the tone of the review.");
  }

  return {
    prediction: isFake ? "Fake" : "Genuine",
    confidence,
    review: text,
    rating,
    sentiment: {
      label: comp > 0.05 ? "Positive" : comp < -0.05 ? "Negative" : "Neutral"
    },
    explanation: { reasons }
  };
};

export default function App() {
  const [activeTab, setActiveTab] = useState("detect");
  const [loading, setLoading] = useState(false);
  const [review, setReview] = useState("");
  const [rating, setRating] = useState(5);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!review.trim()) return;

    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ review, rating: Number(rating) })
      });

      if (!response.ok) throw new Error("Backend unavailable");
      const data = await response.json();
      const entry = { ...data, review, rating: Number(rating) };
      setResult(entry);
      setHistory((prev) => [entry, ...prev]);
    } catch {
      const fallback = runLocalFallback(review, Number(rating));
      setResult(fallback);
      setHistory((prev) => [fallback, ...prev]);
    } finally {
      setLoading(false);
    }
  };

  const isFake = result?.prediction === "Fake";
  const fakeCount = history.filter((item) => item.prediction === "Fake").length;
  const genuineCount = history.filter((item) => item.prediction === "Genuine").length;

  const navItems = [
    { id: "detect", label: "Detect", icon: Search },
    { id: "history", label: "History", icon: History },
    { id: "summary", label: "Summary", icon: LayoutDashboard }
  ];

  return (
    <div style={{
      minHeight: "100vh",
      backgroundColor: "#f8fafc",
      color: "#0f172a",
      fontFamily: "system-ui, -apple-system, sans-serif",
      padding: "32px 16px"
    }}>
      <div style={{ maxWidth: "600px", margin: "0 auto" }}>
        
        {/* Top Header & Icon Bar Placed Above */}
        <header style={{
          backgroundColor: "#ffffff",
          padding: "16px 20px",
          borderRadius: "12px",
          border: "1px solid #e2e8f0",
          marginBottom: "20px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px"
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
            <ShieldCheck size={26} color="#2563eb" />
            <span style={{ fontSize: "1.25rem", fontWeight: 700 }}>ReviewGuard</span>
          </div>

          {/* All Navigation Icons Placed Above */}
          <nav style={{ display: "flex", gap: "8px" }}>
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setActiveTab(item.id)}
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    gap: "4px",
                    padding: "8px 14px",
                    borderRadius: "8px",
                    border: isActive ? "1px solid #bfdbfe" : "1px solid transparent",
                    backgroundColor: isActive ? "#eff6ff" : "transparent",
                    color: isActive ? "#2563eb" : "#64748b",
                    fontSize: "0.75rem",
                    fontWeight: 600,
                    cursor: "pointer"
                  }}
                >
                  <Icon size={18} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>
        </header>

        {/* TAB 1: DETECT */}
        {activeTab === "detect" && (
          <>
            <form onSubmit={handleAnalyze} style={{
              backgroundColor: "#ffffff",
              padding: "20px",
              borderRadius: "12px",
              border: "1px solid #e2e8f0"
            }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "10px" }}>
                <label style={{ fontWeight: 600, fontSize: "0.9rem" }}>Review Text</label>
                <div style={{ display: "flex", gap: "6px" }}>
                  <button
                    type="button"
                    onClick={() => {
                      setRating(4);
                      setReview("I bought these linen pants for daily wear. They fit true to size at the waist and feel breathable, though they wrinkle slightly after sitting.");
                      setResult(null);
                    }}
                    style={{ display: "flex", alignItems: "center", gap: "4px", fontSize: "0.75rem", padding: "4px 8px", borderRadius: "6px", border: "1px solid #cbd5e1", background: "#f8fafc", cursor: "pointer" }}
                  >
                    <Sparkles size={12} /> Genuine Sample
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setRating(5);
                      setReview("OMG BEST PANTS EVER!! 100% MUST BUY RIGHT NOW!! Super amazing wonderful quality, buy immediately!!");
                      setResult(null);
                    }}
                    style={{ display: "flex", alignItems: "center", gap: "4px", fontSize: "0.75rem", padding: "4px 8px", borderRadius: "6px", border: "1px solid #cbd5e1", background: "#f8fafc", cursor: "pointer" }}
                  >
                    <Sparkles size={12} /> Fake Sample
                  </button>
                </div>
              </div>

              <textarea
                rows={5}
                value={review}
                onChange={(e) => setReview(e.target.value)}
                placeholder="Paste a customer review here..."
                required
                style={{
                  width: "100%",
                  padding: "12px",
                  borderRadius: "8px",
                  border: "1px solid #cbd5e1",
                  fontSize: "0.95rem",
                  lineHeight: 1.5,
                  resize: "vertical",
                  boxSizing: "border-box",
                  marginBottom: "14px"
                }}
              />

              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "10px" }}>
                <select
                  value={rating}
                  onChange={(e) => setRating(e.target.value)}
                  style={{
                    padding: "9px 12px",
                    borderRadius: "8px",
                    border: "1px solid #cbd5e1",
                    backgroundColor: "#fff",
                    fontSize: "0.9rem"
                  }}
                >
                  <option value={5}>5 Stars</option>
                  <option value={4}>4 Stars</option>
                  <option value={3}>3 Stars</option>
                  <option value={2}>2 Stars</option>
                  <option value={1}>1 Star</option>
                </select>

                <div style={{ display: "flex", gap: "8px" }}>
                  {review && (
                    <button
                      type="button"
                      onClick={() => { setReview(""); setResult(null); }}
                      style={{
                        padding: "9px 14px",
                        borderRadius: "8px",
                        border: "1px solid #cbd5e1",
                        backgroundColor: "#fff",
                        color: "#475569",
                        cursor: "pointer"
                      }}
                    >
                      Clear
                    </button>
                  )}
                  <button
                    type="submit"
                    disabled={loading || !review.trim()}
                    style={{
                      padding: "9px 18px",
                      borderRadius: "8px",
                      border: "none",
                      backgroundColor: "#2563eb",
                      color: "#ffffff",
                      fontWeight: 600,
