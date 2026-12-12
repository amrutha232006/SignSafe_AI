# 🤖 SignSafe AI
**Know what you sign, know what you do — Intelligent Contract & T&C Risk Agent**

## Features
- **Plain-English Translation:** Converts complex contracts, rental leases, and T&Cs into clear summaries.
- **Deterministic Red-Flag Scoring (1–10):** Scans for 10 predatory clauses (`auto-renew`, `arbitration`, `class action waiver`, `non-refundable`, `sole discretion`, `third party`, `indemnify`, `irrevocable`, `without notice`) before LLM analysis.
- **Role-Based Risk Lenses:** Tailors explanations for *App Users*, *Tenants*, *Freelancers*, or *Students*.
- **Compare Two Documents Mode:** Side-by-side safety scoring and clause comparison table.
- **Document-Grounded Q&A & Clause Rewriter:** Interactive chatbot to ask questions, rewrite unfair clauses, and draft negotiation emails.

## Quickstart
```bash
pip install -r requirements.txt
set GROQ_API_KEY="your_groq_api_key_here"
streamlit run app.py