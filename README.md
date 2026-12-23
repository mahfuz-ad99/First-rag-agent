# ASTU Study Companion

A study assistant for course notes. It combines RAG (answers with sources), an agent with tools (quizzes and study plans) and an evaluation of answer quality.

**Stack:** LlamaIndex, Gemini, FastAPI, Streamlit, DeepEval

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

1. Copy `.env.example` to `.env` and add your Google API key.
2. Put your notes (.txt, .pdf or .docx) in `data/`.

## Run

Terminal 1:

```
uvicorn api:api --reload
```

Terminal 2:

```
streamlit run app.py
```

Then open http://localhost:8501.

## Evaluate

```
pip install -r requirements-eval.txt
python eval/run_eval.py
```

## Results

On 30 test questions (18 easy, 6 hard, 6 out of scope):

- Faithfulness: 1.00 (easy), 1.00 (hard)
- Relevancy: 0.99 (easy), 0.98 (hard)
- Out-of-scope refusals: 6/6

Fixing the notes conversion (equation text was being dropped) turned a wrongly refused question into a correct answer. See [EVALUATION.md](EVALUATION.md) for the method, before/after tables and limitations.
