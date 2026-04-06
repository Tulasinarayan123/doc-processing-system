import uuid
import time
from fastapi import FastAPI, UploadFile

app = FastAPI()

# In-memory storage (instead of DB)
jobs = {}

@app.get("/")
def home():
    return {"message": "API running"}

@app.post("/upload")
async def upload(file: UploadFile):
    doc_id = str(uuid.uuid4())

    # store initial status
    jobs[doc_id] = {
        "status": "processing",
        "result": None
    }

    # simulate background work
    time.sleep(3)

    jobs[doc_id]["status"] = "completed"
    jobs[doc_id]["result"] = {"message": "done"}

    return {"job_id": doc_id}

@app.get("/jobs/{id}")
def get_job(id: str):
    job = jobs.get(id)

    if not job:
        return {"error": "Job not found"}

    return job