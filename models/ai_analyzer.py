"""
AIAnalyzer Class - Core AI Service (Mandatory AI Component)
Implements:
1. Complaint Classification (category prediction)
2. Priority Prediction
3. AI Summarization

Uses hybrid approach:
- Keyword rules for explainability & reliability
- TF-IDF + Multinomial Naive Bayes for genuine ML classification
"""

import re
from typing import Dict, Any, List, Tuple
from collections import Counter
import pickle
import os

# Scikit-learn for genuine ML
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


class AIAnalyzer:
    """
    Responsible for all AI operations on civic complaints.
    This class is the mandatory AI component of the system.
    """

    # Keyword dictionaries for rule-based layer + feature engineering
    CATEGORY_KEYWORDS = {
        "Road": [
            "pothole", "broken road", "damaged road", "road damage",
            "pavement", "asphalt", "highway", "sidewalk", "footpath",
            "road", "street", "traffic jam", "bridge"
        ],
        "Water": [
            "water leak", "water leakage", "water pipe", "burst pipe",
            "water supply", "no water", "water shortage", "water cut",
            "drinking water", "tap is leaking", "pipe has burst",
            "water", "leak", "leakage", "pipe", "tap", "supply", "flooding"
        ],
        "Waste": [
            "garbage", "waste", "trash", "rubbish", "bin", "dump", "litter",
            "overflow", "dirty", "sanitation", "solid waste", "collection"
        ],
        "Electricity": [
            "electricity", "power", "light", "streetlight", "street light",
            "outage", "blackout", "transformer", "wire", "pole", "electric",
            "no power", "current", "bulb"
        ],
        "Drainage": [
            "drain", "drainage", "sewer", "sewage", "manhole", "clogged",
            "blocked drain", "overflowing drain", "waterlogging", "stagnant"
        ],
        "Safety": [
            "unsafe", "danger", "accident", "crime", "theft", "dark",
            "street light not working", "broken railing", "hazard", "risk",
            "security", "police", "emergency"
        ]
    }

    PRIORITY_KEYWORDS = {
        "Critical": [
            "urgent", "emergency", "immediate", "danger", "life", "accident",
            "critical", "flooding", "fire", "collapse", "severe", "major leak",
            "traffic blocked", "hazardous", "risk to life"
        ],
        "High": [
            "serious", "important", "high", "major", "significant", "blocked",
            "overflowing", "large", "big problem", "many people", "school",
            "hospital", "main road"
        ],
        "Medium": [
            "problem", "issue", "need", "fix", "repair", "please", "attention"
        ],
        "Low": [
            "minor", "small", "little", "sometime", "occasionally", "suggestion"
        ]
    }

    def __init__(self):
        self.model = None
        self.is_trained = False
        self._train_classifier()

    def _generate_training_data(self) -> Tuple[List[str], List[str]]:
        """Generate synthetic labeled training data for the classifier."""
        samples = [
            # Road
            ("There is a big pothole on the main road near the market", "Road"),
            ("Road is completely damaged after the rain, traffic is stuck", "Road"),
            ("Broken pavement and street near my house", "Road"),
            ("Highway has many holes, vehicles are damaged", "Road"),
            ("Footpath is broken and dangerous for walking", "Road"),
            # Water
            ("There is a large water leak near the main road", "Water"),
            ("Water pipe has burst and water is flowing on the street", "Water"),
            ("No water supply in our area for 3 days", "Water"),
            ("Drinking water is dirty and smelling bad", "Water"),
            ("Tap is leaking continuously, water wastage", "Water"),
            # Waste
            ("Garbage bin is overflowing and smelling very bad", "Waste"),
            ("Trash is not collected for one week, street is dirty", "Waste"),
            ("Solid waste dumped near the park", "Waste"),
            ("Rubbish everywhere after the festival", "Waste"),
            ("Need more dustbins in the colony", "Waste"),
            # Electricity
            ("Streetlight is not working since last week, area is dark", "Electricity"),
            ("Power outage every evening in our locality", "Electricity"),
            ("Electric pole is leaning dangerously", "Electricity"),
            ("No electricity for 8 hours daily", "Electricity"),
            ("Broken wires hanging on the road", "Electricity"),
            # Drainage
            ("Drain is clogged and water is overflowing on road", "Drainage"),
            ("Manhole is open and very dangerous", "Drainage"),
            ("Sewage water entering houses after rain", "Drainage"),
            ("Blocked drainage causing waterlogging", "Drainage"),
            ("Bad smell from the drain near school", "Drainage"),
            # Safety
            ("Dark street with no lights, unsafe for women at night", "Safety"),
            ("Broken railing on the bridge, accident risk", "Safety"),
            ("Open manhole without cover, children can fall", "Safety"),
            ("Suspicious activity and theft cases increasing", "Safety"),
            ("Street is unsafe after 8 PM", "Safety"),
            # Other
            ("Park benches are broken and need repair", "Other"),
            ("Public toilet is not clean", "Other"),
            ("Bus stop shelter is damaged", "Other"),
            ("Need more greenery in the area", "Other"),
            ("Noise pollution from nearby factory", "Other"),
        ]
        texts, labels = zip(*samples)
        return list(texts), list(labels)

    def _train_classifier(self):
        """Train TF-IDF + MultinomialNB classifier (genuine ML)."""
        texts, labels = self._generate_training_data()
        self.model = Pipeline([
            ("tfidf", TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=(1, 2),
                max_features=500
            )),
            ("clf", MultinomialNB(alpha=0.5))
        ])
        self.model.fit(texts, labels)
        self.is_trained = True

    def _keyword_score(self, text: str, keywords: List[str]) -> float:
        """Weighted keyword matches (longer / more specific phrases score higher)."""
        text_lower = text.lower()
        score = 0.0
        for kw in keywords:
            if kw in text_lower:
                # Longer phrases get higher weight
                score += 1.0 + (len(kw.split()) - 1) * 0.6
        return score

    def classify_category(self, description: str) -> Tuple[str, float]:
        """
        Predict complaint category using hybrid ML + rules.
        Returns (category, confidence)
        """
        if not description or not description.strip():
            return "Other", 0.0

        # ML prediction
        ml_pred = self.model.predict([description])[0]
        proba = self.model.predict_proba([description])[0]
        ml_conf = float(max(proba))

        # Keyword scores for all categories
        keyword_scores = {}
        for cat, kws in self.CATEGORY_KEYWORDS.items():
            keyword_scores[cat] = self._keyword_score(description, kws)

        best_kw_cat = max(keyword_scores, key=keyword_scores.get)
        best_kw_score = keyword_scores[best_kw_cat]

        # Strong keyword evidence wins
        if best_kw_score >= 1.8:
            conf = min(0.96, 0.55 + best_kw_score * 0.12)
            return best_kw_cat, conf
        # Medium keyword + ML agreement
        elif best_kw_score >= 1.0 and ml_pred == best_kw_cat:
            return ml_pred, max(ml_conf, 0.78)
        # Prefer ML when keywords are weak
        else:
            return ml_pred, ml_conf

    def predict_priority(self, description: str, category: str = "") -> Tuple[str, float]:
        """
        Predict priority level based on urgency keywords and category.
        Returns (priority, confidence)
        """
        text = description.lower()
        scores = {p: self._keyword_score(text, kws) for p, kws in self.PRIORITY_KEYWORDS.items()}

        # Category-based boost
        high_impact = {"Safety", "Water", "Drainage", "Electricity"}
        if category in high_impact:
            scores["High"] += 1
            scores["Critical"] += 0.5

        # Length and intensity heuristics
        if any(w in text for w in ["urgent", "emergency", "immediately", "danger", "life"]):
            scores["Critical"] += 3
        if any(w in text for w in ["many people", "school", "hospital", "main road", "traffic"]):
            scores["High"] += 2

        best = max(scores, key=scores.get)
        total = sum(scores.values()) + 0.1
        conf = scores[best] / total

        # Default fallback
        if scores[best] == 0:
            return "Medium", 0.5

        return best, min(0.98, conf)

    def generate_summary(self, description: str, category: str, priority: str) -> str:
        """
        Generate a short actionable summary for the service team.
        Template + key phrase extraction style.
        """
        # Clean and shorten description
        clean = re.sub(r'\s+', ' ', description.strip())
        if len(clean) > 120:
            clean = clean[:117] + "..."

        # Actionable template based on category
        action_map = {
            "Road": "Inspect and repair road surface / pothole",
            "Water": "Investigate water leak / supply issue and fix pipeline",
            "Waste": "Schedule garbage collection and clear overflow",
            "Electricity": "Check and restore streetlight / power supply",
            "Drainage": "Clear blocked drain / cover open manhole",
            "Safety": "Assess safety hazard and take protective measures",
            "Other": "Review and assign to appropriate municipal team"
        }
        action = action_map.get(category, "Review and take necessary action")

        summary = f"[{priority}] {category} issue at reported location. {clean} → Recommended: {action}."
        return summary

    def analyze(self, description: str, location: str = "") -> Dict[str, Any]:
        """
        Full AI analysis pipeline.
        Input: complaint text (+ optional location)
        Output: category, priority, summary, confidence scores, explanation
        """
        if not description or len(description.strip()) < 5:
            return {
                "category": "Other",
                "priority": "Low",
                "summary": "Insufficient information provided.",
                "category_confidence": 0.0,
                "priority_confidence": 0.0,
                "explanation": "Description too short for reliable analysis."
            }

        category, cat_conf = self.classify_category(description)
        priority, pri_conf = self.predict_priority(description, category)
        summary = self.generate_summary(description, category, priority)

        explanation = (
            f"Category predicted as '{category}' (confidence: {cat_conf:.0%}) "
            f"using TF-IDF + Naive Bayes hybrid model + keyword rules. "
            f"Priority set to '{priority}' (confidence: {pri_conf:.0%}) "
            f"based on urgency keywords and category impact."
        )

        return {
            "category": category,
            "priority": priority,
            "summary": summary,
            "category_confidence": round(cat_conf, 3),
            "priority_confidence": round(pri_conf, 3),
            "explanation": explanation,
            "location_hint": location
        }

    def get_model_info(self) -> Dict[str, str]:
        """Return information about the AI model for explainability."""
        return {
            "model_type": "Hybrid: TF-IDF + Multinomial Naive Bayes + Keyword Rules",
            "training_data": "Synthetic labeled civic complaint examples (35 samples)",
            "features": "Unigram + Bigram TF-IDF vectors",
            "outputs": "Category classification, Priority prediction, Actionable summary",
            "limitations": (
                "Trained on small synthetic dataset. May misclassify unusual phrasing. "
                "Keyword rules help but are language-dependent (English). "
                "Not a replacement for human judgment on critical safety issues. "
                "Confidence scores are approximate."
            )
        }
