# StudyMate AI — FastAPI + Streamlit + Gemini

A small full-stack LLM application for a student project. FastAPI provides REST endpoints, Google Gemini generates responses, and Streamlit provides the interactive web UI.

## Features
- Explain topics simply
- Summarize text or topics
- Generate practical examples
- Take an interactive 5-10 question quiz with instant answer checking
- Beginner, Intermediate, and Advanced levels
- Download the generated answer as TXT
- API health check and interactive Swagger docs

## Architecture

```text
User -> Streamlit UI -> HTTP POST /ask -> FastAPI -> Google Gemini
     <- Streamlit displays <- JSON response <- Generated answer
```

## Requirements
- Python 3.10+
- Google AI Studio API key
- Internet connection for Gemini

Get an API key at https://aistudio.google.com/app/apikey. Keep it private; never upload `.env` to GitHub.

## 1. Install

Open a terminal in this project folder:

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\\Scripts\\activate
```

**macOS/Linux**
```bash
source venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your API key.

**Windows**
```bash
copy .env.example .env
```

**macOS/Linux**
```bash
cp .env.example .env
```

Example `.env`:
```env
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
FASTAPI_URL=http://127.0.0.1:8000
```

## 2. Start FastAPI

Open Terminal 1:

```bash
uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000  
Swagger docs: http://127.0.0.1:8000/docs  
Health check: http://127.0.0.1:8000/health

## 3. Start Streamlit

Open Terminal 2 in the same project folder, activate the same virtual environment, then run:

```bash
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit, usually http://localhost:8501. Keep both terminals running.

## 4. Test FastAPI directly

Use Swagger at `/docs`, choose `POST /ask`, click **Try it out**, and submit:

```json
{
  "question": "Explain machine learning with a real-world example.",
  "mode": "Explain simply",
  "level": "Beginner"
}
```

Or test with Python:

```python
import requests

response = requests.post(
    "http://127.0.0.1:8000/ask",
    json={
        "question": "Explain what an API is.",
        "mode": "Explain simply",
        "level": "Beginner"
    },
    timeout=90
)
print(response.status_code)
print(response.json())
```

## 5. API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Backend and LLM configuration |
| GET | `/models` | Provider and model name |
| POST | `/ask` | Send prompt to Gemini and return answer |

`POST /ask` accepts `question`, `mode`, and `level`. The response contains `answer`, `mode`, and `model`.

## 6. Google Colab note

The default setup is intended for local execution, where Streamlit and FastAPI can communicate through `127.0.0.1`. In Colab, the two services need tunnel URLs and the frontend's `FASTAPI_URL` must point to the backend tunnel. Do not use the default localhost URL between separately exposed services. For the simplest first demo, run locally using the two-terminal steps above.

## Troubleshooting

- **Missing API key:** ensure `.env` is beside `main.py`, the variable is named `GEMINI_API_KEY`, and restart Uvicorn.
- **Cannot connect:** ensure FastAPI is still running at port 8000 and `FASTAPI_URL` is correct.
- **Gemini quota/model error:** check the key, model availability, and usage limits in Google AI Studio. Free-tier quotas and model availability can change.

## Presentation explanation

1. Streamlit collects the user's prompt and selections.
2. Streamlit sends an HTTP POST request to FastAPI.
3. Pydantic validates the request data.
4. FastAPI constructs a prompt and calls Gemini.
5. Gemini returns generated text.
6. FastAPI sends a JSON response to Streamlit.
7. Streamlit displays the answer.

## Conclusion

This project demonstrates API development, Pydantic validation, LLM integration, and a web UI using FastAPI and Streamlit.
