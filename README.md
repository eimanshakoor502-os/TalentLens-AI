# TalentLens AI

An AI-powered resume screening and job matching platform. Upload PDF resumes, compare them with a job description, and get a match score, matched and missing skills, a ranked candidate list and suggested job roles.

> Match scores measure how similar a resume is to a job description. They are **not** a measure of candidate quality, and the system never uses names, age, gender or other personal characteristics.

## Screenshots

| Dashboard | Resume Analyzer |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Analyzer](docs/screenshots/analyzer.png) |

| Candidate ranking | Job recommendations |
|---|---|
| ![Candidates](docs/screenshots/candidates.png) | ![Recommendations](docs/screenshots/recommendations.png) |

![Reports](docs/screenshots/reports.png)

## Features

- **Resume Analyzer**: upload a PDF resume and a job description, get a calibrated match score, matched skills and missing skills
- **Candidate ranking**: upload up to 20 resumes at once and rank them against one job
- **Skill extraction**: finds technical and professional skills in resumes and job descriptions
- **Education and experience detection**: estimates the highest education level and years of experience (rule-based, shown for information only)
- **Job recommendations**: suggests suitable roles with skills the candidate already has and skills to build
- **Dashboard**: statistics, score distribution chart and most common missing skills
- **Reports**: analysis history stored in SQLite with CSV download
- **Privacy**: only file names, scores and skills are stored, never the resume text

## Tech stack

| Area | Technology |
|---|---|
| Frontend | React (Vite), React Router, Recharts, Lucide icons, plain CSS |
| Backend | Python, Flask, Flask-CORS |
| Machine learning | scikit-learn (TF-IDF, cosine similarity, isotonic regression), pandas, NumPy |
| PDF parsing | PyMuPDF |
| Database | SQLite |
| Testing | pytest |

## How it works

```
Resume PDF -> text extraction -> cleaning -> TF-IDF vector --\
                                                              >-- cosine similarity -> calibration -> match score
Job description -> cleaning -> TF-IDF vector ----------------/

Resume + job text -> skill vocabulary matching -> matched / missing skills
```

1. **Text extraction**: PyMuPDF reads text from the uploaded PDF (scanned image-only PDFs are not supported yet).
2. **TF-IDF**: a vectorizer (1-2 word n-grams, 20,000 features) is fitted on the training split only.
3. **Cosine similarity**: resume and job vectors are compared.
4. **Calibration**: raw cosine scores are small (around 10%), so an isotonic regression maps them onto the 0 to 100 scale of the dataset's reference scores. Ranking order is unchanged.
5. **Skills**: a vocabulary built from the dataset plus extra technical skills is matched with word boundaries, and longer phrases win over shorter ones (for example "rest api" instead of "rest" and "api").

## Dataset

[Resume-Job Fit Dataset](https://huggingface.co/datasets/batuhanmtl/job_resume_fit) from Hugging Face (2,385 resume and job description pairs). Please read the dataset card for its licence and terms. The dataset is not included in this repository and is downloaded by a script (see Installation).

## Evaluation

Evaluated on a held-out 20% test split. The dataset's `ai_match_score` is used as a **reference label**, not as independent ground truth, so these numbers show agreement with the reference scores, not real-world hiring accuracy.

| Metric | Result |
|---|---|
| Spearman correlation with reference score | 0.704 |
| Pearson correlation with reference score | 0.651 |
| Average raw similarity, real resume-job pairs | 12.18 |
| Average raw similarity, randomly shuffled pairs | 3.82 |
| MAE after calibration | 13.73 |
| MAE of always predicting the average | 21.30 |

Real pairs score about three times higher than random pairs, and calibration cuts the error by roughly a third compared with a constant guess.

## Project structure

```
TalentLens-AI/
├── backend/
│   ├── app.py
│   ├── conftest.py
│   ├── routes/          # API endpoints
│   ├── services/        # PDF parser, matching, skills, profile, recommender
│   ├── database/        # SQLite helpers
│   └── tests/           # pytest suite
├── ml/
│   ├── explore.py       # downloads the dataset
│   ├── train.py         # trains the TF-IDF vectorizer and evaluates it
│   ├── calibrate.py     # fits the score calibrator
│   ├── build_skills.py
│   └── build_job_catalog.py
├── frontend/            # React app
└── docs/screenshots/
```

## Installation

You need Python 3.12 and Node.js 18 or newer.

### 1. Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # Windows PowerShell
pip install -r requirements.txt
```

### 2. Generate the ML files

The dataset and trained models are not stored in the repository. Create them once:

```bash
cd ml
pip install -r requirements.txt
python explore.py
python train.py
python calibrate.py
python build_skills.py
python build_job_catalog.py
```

### 3. Run the backend

```bash
cd backend
python app.py
```

The API runs on `http://localhost:5000`.

### 4. Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### 5. Run the tests

```bash
cd backend
python -m pytest -v
```

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/resumes/match` | Analyze one resume (`resume`, `job_description`) |
| POST | `/api/resumes/rank` | Rank up to 20 resumes (`resumes[]`, `job_description`) |
| POST | `/api/resumes/recommend` | Suggest job roles for a resume (`resume`) |
| GET | `/api/stats` | Dashboard statistics |
| GET | `/api/history` | Saved analyses |
| DELETE | `/api/history` | Clear saved analyses |

## Limitations and responsible use

- The matching score is a text similarity baseline. It can miss synonyms and context; a semantic model is planned.
- Skill, education and experience detection are rule-based estimates and can be wrong.
- Scanned (image-only) PDFs are not supported yet.
- The dataset reference scores are not human hiring decisions.
- This tool should support, never replace, a human recruiter's judgement. Do not use it as the only basis for hiring decisions.
- Do not upload real candidates' resumes without their consent.

## Future improvements

- Semantic matching with Sentence Transformers
- OCR for scanned PDFs
- User authentication and per-user history
- Downloadable PDF reports
- Live deployment

## Author

**Eiman Shakoor**, BS Information Technology student, Khwaja Fareed University of Engineering & Information Technology (KFUEIT), Pakistan.

