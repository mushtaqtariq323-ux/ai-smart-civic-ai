# AI Smart Civic Services

**Problem-Solving Hackathon Project**  
*Artificial Intelligence & Data Science*

---

## Project Overview

An end-to-end **AI-powered civic complaint and service-management application**.  
Citizens submit local-service complaints. The system uses **genuine AI** to:

1. **Classify** the complaint (Road / Water / Waste / Electricity / Drainage / Safety / Other)
2. **Predict priority** (Low / Medium / High / Critical)
3. **Generate an actionable summary** for the service team

Administrators can view, filter, update status, assign departments and see analytics.

---

## Core Principle

> Build one intelligent platform that allows citizens to report local problems and enables service teams to understand, classify, prioritize and track those problems.

---

## Features

| Feature | Status |
|---------|--------|
| Citizen complaint submission | ✅ |
| Mandatory AI Classification | ✅ |
| Mandatory AI Priority Prediction | ✅ |
| Mandatory AI Summarization | ✅ |
| OOP Architecture (Complaint, AIAnalyzer, DatabaseManager, ComplaintManager) | ✅ |
| SQLite Database | ✅ |
| Admin Dashboard (view / filter / update) | ✅ |
| Search & Filters | ✅ |
| Statistics & Charts (Category, Priority, Status) | ✅ |
| Error Handling | ✅ |
| Explainable AI (model info + confidence) | ✅ |

---

## Technology Stack

- **Frontend / UI**: Streamlit
- **Backend Logic**: Python + Object-Oriented Classes
- **AI / ML**: scikit-learn (TF-IDF + Multinomial Naive Bayes) + Keyword Rules (Hybrid)
- **Database**: SQLite
- **Visualization**: Plotly
- **Deployment ready**: Local / Streamlit Cloud / Railway etc.

---

## Project Structure

```
ai_civic_services/
├── app.py                      # Main Streamlit application
├── requirements.txt
├── README.md
├── models/
│   ├── __init__.py
│   ├── complaint.py            # Complaint entity (OOP)
│   ├── ai_analyzer.py          # Mandatory AI service
│   ├── database.py             # DatabaseManager
│   └── complaint_manager.py    # Business logic orchestrator
└── data/
    └── civic_complaints.db     # Created automatically
```

---

## How to Run

```bash
# 1. Go to project folder
cd ai_civic_services

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app will open in your browser (usually http://localhost:8501).

---

## AI Details (Explainability)

**What AI receives**  
- Complaint text (description)  
- Optional location  

**What AI does**  
- Hybrid classification: TF-IDF + MultinomialNB trained on synthetic civic complaints + keyword rules  
- Priority prediction using urgency keywords + category impact  
- Template-based actionable summarization  

**What AI returns**  
- Category + confidence  
- Priority + confidence  
- Short summary for service team  
- Human-readable explanation  

**Limitations**  
- Trained on a small synthetic dataset  
- Works best with clear English descriptions  
- Confidence scores are approximate  
- Not a substitute for human judgment on critical safety issues  

---

## Example User Journey

1. Citizen submits: *“There is a large water leak near the main road and traffic is becoming difficult.”*
2. AI analyzes → Category: **Water**, Priority: **High**
3. AI Summary generated for the service team
4. Complaint stored with ID, status = Open, department assigned
5. Admin can filter, update status, view analytics

---

## Batch Alignment

This implementation covers:

- **Advanced / AI & Data Science batch**: Classification + Priority + Summarization + Dashboard + Deployable
- **Statistics batch**: Frequency tables, percentages, most-common, resolution rate, charts
- **OOP batch**: Clear classes with single responsibility (Complaint, AIAnalyzer, DatabaseManager, ComplaintManager)

---

## Submission Checklist

- [x] Working application with AI
- [x] OOP architecture
- [x] Statistics / Analytics
- [x] Search & Filters
- [x] Error handling
- [x] README with architecture & AI explanation
- [ ] Public deployment (user can deploy on Streamlit Cloud / Render)
- [ ] Demo video (user to record)

---

**Built for the AI Smart Civic Services Problem-Solving Hackathon**
