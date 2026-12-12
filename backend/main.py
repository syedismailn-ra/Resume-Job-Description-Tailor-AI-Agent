import threading
import traceback
import uuid
from pathlib import Path

from fastapi import (
    BackgroundTasks,
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form,
)
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.schemas.models import AnalyzeRequest
from backend.services.ollama_service import OllamaService
from backend.pipeline.orchestrator import ResumePipeline, STAGES
from io import BytesIO

from pypdf import PdfReader
from docx import Document

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Resume JD Tailor Agent",
    description="A multi-agent-style resume tailoring and interview preparation application.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

jobs: dict[str, dict] = {}
jobs_lock = threading.Lock()

def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    """
    Extract readable text from an uploaded PDF or DOCX resume.
    """

    extension = Path(filename).suffix.lower()

    try:
        if extension == ".pdf":
            pdf = PdfReader(BytesIO(file_bytes))

            text = "\n".join(
                page.extract_text() or ""
                for page in pdf.pages
            )

        elif extension == ".docx":
            document = Document(BytesIO(file_bytes))

            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file. Please upload a PDF or DOCX."
            )

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read the uploaded document: {str(exc)}"
        )

    text = text.strip()

    if len(text) < 80:
        raise HTTPException(
            status_code=400,
            detail=(
                "The uploaded document contains insufficient readable text. "
                "Please check the file or try another resume."
            )
        )

    return text


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "service": "Resume JD Tailor Agent"}



def update_job(
    job_id: str,
    stage_index: int,
    stage_name: str,
    status: str,
    message: str,
    output=None,
):
    with jobs_lock:
        job = jobs.get(job_id)

        if not job:
            return

        job["current_stage"] = stage_name
        job["progress"] = round((stage_index / len(STAGES)) * 100)

        for stage in job["stages"]:
            if stage["name"] == stage_name:
                stage["status"] = status
                stage["message"] = message

                # Store the agent's output when available.
                if output is not None:
                    stage["output"] = output

                break



def execute_pipeline(job_id: str, payload: AnalyzeRequest):
    try:
        llm = OllamaService()
        pipeline = ResumePipeline(llm)
        result = pipeline.run(
            resume=payload.resume,
            job_description=payload.job_description,
            target_role=payload.target_role,
            
progress=lambda i, n, s, m, **kwargs: update_job(
    job_id,
    i,
    n,
    s,
    m,
    output=kwargs.get("output"),
),

        )
        with jobs_lock:
            jobs[job_id]["status"] = "completed"
            jobs[job_id]["progress"] = 100
            jobs[job_id]["current_stage"] = "Completed"
            jobs[job_id]["result"] = result
    except Exception as exc:
        with jobs_lock:
            jobs[job_id]["status"] = "failed"
            jobs[job_id]["error"] = str(exc)
            jobs[job_id]["traceback"] = traceback.format_exc()


@app.post("/api/analyze", status_code=202)
def start_analysis(payload: AnalyzeRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    with jobs_lock:
        jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "current_stage": "Queued",
            "live_outputs": {},
            "stages": [
                {"name": name, "status": "pending", "message": "Waiting"}
                for name in STAGES
            ],
            "result": None,
            "error": None,
        }
    background_tasks.add_task(execute_pipeline, job_id, payload)
    return {"job_id": job_id, "status": "queued"}


@app.post("/api/analyze-upload", status_code=202)
async def start_analysis_upload(
    background_tasks: BackgroundTasks,
    resume_file: UploadFile = File(...),
    job_description: str = Form(...),
    target_role: str = Form(""),
):
    # Check the uploaded file name.
    if not resume_file.filename:
        raise HTTPException(
            status_code=400,
            detail="Please select a resume file."
        )

    # Read the uploaded document.
    file_bytes = await resume_file.read()

    # Prevent excessively large uploads (10 MB maximum).
    if len(file_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File is too large. Maximum size is 10 MB."
        )

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    # Extract the resume text.
    resume_text = extract_resume_text(
        resume_file.filename,
        file_bytes
    )

    # Create the same payload used by the paste-text endpoint.
    payload = AnalyzeRequest(
        resume=resume_text,
        job_description=job_description,
        target_role=target_role,
    )

    # Create a pipeline job.
    job_id = str(uuid.uuid4())

    with jobs_lock:
        jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "current_stage": "Queued",
            "live_outputs": {},
            "stages": [
                {"name": name, "status": "pending", "message": "Waiting"}
                for name in STAGES
            ],
            "result": None,
            "error": None,
        }

    # Start the existing seven-agent pipeline.
    background_tasks.add_task(
        execute_pipeline,
        job_id,
        payload
    )

    return {
        "job_id": job_id,
        "status": "queued",
        "filename": resume_file.filename,
        "extracted_characters": len(resume_text),
    }


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    with jobs_lock:
        job = jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found. It may have expired after a server restart.")
        # Return a shallow copy so response serialisation does not race with updates.
        return dict(job)
