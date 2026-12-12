# Resume JD Tailor Agent — Local Ollama Edition

A local multi-agent-style application that analyses a resume against a job description, rewrites existing bullets, drafts a cover letter, reviews its own output, performs up to two revisions, and generates interview questions. The LLM runs locally through Ollama. No AWS, OpenAI, Anthropic, or other cloud API credentials are required.

## Important notes

- Resume and job-description input is pasted as plain text. PDF/DOCX upload is not included in this version.
- The match score is a transparent keyword-coverage heuristic, not an ATS score or a prediction of hiring outcomes.
- AI-generated text must be checked. Prompts prohibit inventing qualifications, employers, metrics, or experience, but models can still make mistakes.
- Ollama and its model are free to use locally; you need enough RAM/storage and suitable hardware. Downloading models uses internet and disk space.
- This version uses Python orchestration and Ollama's local `/api/chat` HTTP endpoint.

## Requirements

- Windows, macOS, or Linux
- Python 3.10+
- VS Code (recommended)
- [Ollama](https://ollama.com/download) installed and running
- A model pulled locally (default: `qwen2.5:3b`)

## Step 1 — Install and start Ollama

Install Ollama from https://ollama.com/download. On Windows, launch Ollama after installation. It normally runs a local server at `http://localhost:11434`.

Open PowerShell and download the default model:

```powershell
ollama pull qwen2.5:3b
```

Confirm the model is installed:

```powershell
ollama list
```

Check the local server:

```powershell
Invoke-RestMethod http://localhost:11434/api/tags
```

If the `ollama` command is not recognised, close and reopen PowerShell after installing Ollama.

## Step 2 — Set up the Python application

```powershell
cd C:\Projects\resume-jd-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, run this for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Step 3 — Configure the local model

Open `.env`. The defaults are:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
OLLAMA_TIMEOUT=300
MAX_REVISIONS=2
```

The model name must exactly match a model shown by `ollama list`. No API key is needed. If you later pull another model, update `OLLAMA_MODEL` accordingly.

## Step 4 — Run the application

From the project root, with the virtual environment activated:

```powershell
uvicorn backend.main:app --reload
```

Open:

- App: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Keep Ollama running while using the app. The first model response may take longer while the model loads into memory.

## How it works

1. JD Analyst extracts role level, required skills, preferred skills, tools and responsibilities.
2. Resume Matcher identifies evidence and computes a transparent heuristic match score.
3. Resume Writer rewrites existing resume bullets without adding unsupported claims.
4. Cover Letter Writer drafts a role-specific letter grounded in the supplied resume.
5. Critic reviews the generated content for accuracy, relevance and clarity.
6. The writer revises based on critic feedback, up to `MAX_REVISIONS`.
7. Interview Generator creates role- and candidate-specific preparation questions.

The backend creates a background job and the browser polls its status. Job state is held in memory, so restarting the server clears active and completed jobs.

## Project structure

```text
resume-jd-agent/
├── backend/
│   ├── agents/
│   ├── pipeline/
│   ├── services/ollama_service.py
│   ├── schemas/
│   ├── static/
│   └── main.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Troubleshooting

- **Connection refused / cannot connect to Ollama**: launch Ollama and verify `http://localhost:11434/api/tags` responds.
- **Model not found**: run `ollama pull qwen2.5:3b` and ensure `.env` uses the same model name.
- **Slow responses / timeout**: try a smaller model, close memory-heavy applications, or increase `OLLAMA_TIMEOUT`.
- **Invalid JSON from model**: retry or use a more capable model with better instruction-following.
- **PowerShell activation error**: use the process-scoped execution policy command above.
