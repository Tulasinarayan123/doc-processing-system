import uuid
import time
from fastapi import FastAPI, UploadFile
from sqlalchemy import create_engine, Column, String, JSON
from sqlalchemy.orm import sessionmaker, declarative_base
from celery import Celery

app = FastAPI()

# DATABASE
DATABASE_URL = "postgresql://postgres:tulasi321%40T@127.0.0.1:1234/docdb"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True)
    status = Column(String)
    result = Column(JSON)

Base.metadata.create_all(bind=engine)

# CELERY
celery = Celery(
    "worker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)

@celery.task
def process_document(doc_id):
    db = SessionLocal()
    doc = db.query(Document).filter(Document.id == doc_id).first()

    doc.status = "processing"
    db.commit()

    time.sleep(5)

    doc.status = "completed"
    doc.result = {"message": "done"}
    db.commit()
    db.close()

# ROUTES

@app.get("/")
def home():
    return {"message": "API running"}

@app.post("/upload")
async def upload(file: UploadFile):
    db = SessionLocal()
    doc_id = str(uuid.uuid4())

    doc = Document(id=doc_id, status="queued")
    db.add(doc)
    db.commit()

    process_document.delay(doc_id)

    db.close()
    return {"job_id": doc_id}

@app.get("/jobs/{id}")
def get_job(id: str):
    db = SessionLocal()
    doc = db.query(Document).filter(Document.id == id).first()
    db.close()

    return {"status": doc.status, "result": doc.result}