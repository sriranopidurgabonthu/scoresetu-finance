# ScoreSetu — Explainable Credit Scoring for Thin-File Users

> **Synthetic Data Disclaimer:** This prototype is trained exclusively on 100% synthetic transaction data and rule-based synthetic repayment labels. It is **not** a real credit bureau score or underwriting decision.

ScoreSetu helps lenders and thin-file applicants (students, gig delivery workers, and Kirana shopkeepers) understand creditworthiness from alternative cash-flow data—with plain-language SHAP explanations (English, Hindi, Telugu), a live What-If Simulator, a 3-step improvement roadmap, and a lender governance & fairness dashboard.

---

## Architecture

```mermaid
flowchart LR
    U[User / Browser] -->|Next.js App Router :3000| FE[Frontend UI + Recharts]
    FE -->|REST JSON /api/*| API[FastAPI Backend :8000]
    API --> FEAT[Feature Extractor<br/>13 Cash-Flow & Bill Features]
    FEAT --> ML[GradientBoosting + SHAP<br/>300-900 Scale + EN/HI/TE]
    API <--> DB[(SQLite: users, transactions, audit_logs)]
```

---

## Tech Stack
- **Frontend:** Next.js 16 (App Router), TypeScript, Tailwind CSS, Recharts, Lucide Icons
- **Backend:** FastAPI (Python), Pydantic v2, SQLite
- **ML & Explainability:** scikit-learn (`GradientBoostingClassifier`), SHAP (`TreeExplainer`), 100% offline template-based EN/HI/TE explanations

---

## Setup & One-Command Run

1. **Install dependencies** (already done if cloned with `.venv` & `node_modules`):
   ```bash
   npm install
   npm --prefix frontend install
   backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
   ```
2. **Generate synthetic data & train model** (already seeded in `backend/data/`):
   ```bash
   cd backend
   .venv\Scripts\python.exe -m app.data_gen.generator --users 5000
   .venv\Scripts\python.exe -m app.ml.train
   ```
3. **Start both frontend & backend with one command:**
   ```bash
   npm run dev
   ```
   - **Web App:** http://localhost:3000
   - **API Docs:** http://localhost:8000/docs

---

## Running Tests

```bash
npm run test:backend
npm run build:frontend
```

---

## 2-Minute Demo Script

1. **Landing (`/`):** Highlight the synthetic-data disclaimer and click **Try Demo**.
2. **Profile & Consent (`/demo`):** Select **Ravi Kumar (Gig Worker)** (or upload a CSV using the **Sample CSV** button). Review the **Data Consent** screen showing exact fields analyzed and masked account (`XXXX7319`), check consent, and click **I Consent — Compute Score**.
3. **Applicant View:** Show the **300–900 Score Gauge**, **Confidence Badge**, **SHAP Factor Chart**, and plain-language positive/negative reasons. Switch the language dropdown to **हिन्दी** or **తెలుగు** to show instant offline translation.
4. **What-If Simulator:** Move **On-Time Bill & Rent Ratio** to `98%` and **Minimum Balance Cushion** to `₹5,000` to watch the score update live, then review the **3-Step Improvement Roadmap**.
5. **Lender & Governance Views:** Switch to **Lender View** (recommended ₹ limit, tenure, risk flags), **Audit Log** (immutable scoring trail), and **Fairness Report** (`PASS` parity across gender and region).
