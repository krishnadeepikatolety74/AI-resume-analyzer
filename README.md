# Resume Screening Assistant
Assignee: Sathwik | By: Rithvik | 12 May 2026
No JavaScript · No Paid APIs · Fully Local

---

## Run Locally (3 steps)

```bash
# 1. Install
pip install -r requirements.txt

# 2. Run
python app.py

# 3. Open in browser
http://localhost:5000
```

---

## Project Files

```
resume_app/
├── app.py                    ← Flask backend + skill extraction engine
├── requirements.txt
├── templates/
│   ├── index.html            ← Upload / Paste form (CSS-only tabs)
│   ├── results.html          ← Results page with grouped sections
│   └── _candidate_card.html  ← Reusable candidate card partial
├── static/
│   └── css/
│       └── style.css         ← Full design system, no JS
└── uploads/                  ← Temp folder (auto-cleaned after each run)
```

---

## How Scoring Works (Local Python, No API)

1. **Extract text** from PDF (PyPDF2) or plain TXT
2. **Detect skills** — scan resume against a 100+ keyword dictionary across 6 categories:
   - Programming, Data & Analytics, ML/AI, Cloud & DevOps, Soft Skills, Other Tools
3. **Parse job description** — extract skill keywords + general keywords
4. **Compute match score** — `(matched skills / JD skills) × 75% + (keyword hits / total) × 25%`
5. **Recommend** — SHORTLIST ≥70%, CONSIDER 40–69%, REJECT <40%
6. **Extract metadata** — candidate name (from first lines), experience (regex), education (keyword lookup)

---

## Features

- Upload multiple PDF/TXT resumes at once
- Or paste resume text directly
- Ranked results grouped by: Shortlisted / Consider / Not Matching
- Summary stats: total, shortlisted, avg match score
- Per-candidate: match %, skill breakdown by category, missing skills
- Expandable skill details per card (pure CSS `<details>` — no JS)
- Print-friendly layout

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3 + Flask |
| PDF Parsing | PyPDF2 |
| Templating | Jinja2 (built into Flask) |
| Frontend | HTML5 + CSS3 only — zero JavaScript |
| AI/Scoring | Pure Python regex + dictionary matching |
| APIs | None — fully offline |
