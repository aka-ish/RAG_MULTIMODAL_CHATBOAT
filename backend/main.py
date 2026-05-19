from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

import shutil
import os
import fitz

from pydantic import BaseModel

from database import engine, SessionLocal
from models import Base, UploadedFile

from video_processing import extract_audio_from_video
from audio_processing import transcribe_audio

from rag import (
    store_text_in_vector_db,
    ask_question,
    store_audio_segments,
    ask_audio_question,
    generate_summary,
)

# ==============================
# CREATE DATABASE TABLES
# ==============================

Base.metadata.create_all(bind=engine)


# ==============================
# FASTAPI APP
# ==============================

app = FastAPI()


# ==============================
# CORS
# ==============================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================
# UPLOAD FOLDER
# ==============================

UPLOAD_FOLDER = "uploads"

latest_uploaded_text = ""

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ==============================
# CHAT REQUEST MODEL
# ==============================


class ChatRequest(BaseModel):
    question: str


# ==============================
# HOME ROUTE
# ==============================


@app.get("/")
def home():

    return {"message": "RAG Backend Running Successfully"}


# ==============================
# UPLOAD PDF API
# ==============================


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    # Save file path
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    # Save uploaded file
    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(file.file, buffer)

    # Store metadata in SQLite
    db = SessionLocal()

    new_file = UploadedFile(filename=file.filename, filepath=file_path)

    db.add(new_file)

    db.commit()

    # ==============================
    # PDF TEXT EXTRACTION
    # ==============================

    pdf_document = fitz.open(file_path)

    extracted_text = ""

    for page in pdf_document:

        extracted_text += page.get_text()

    pdf_document.close()

    # ==============================
    # STORE EMBEDDINGS IN CHROMADB
    # ==============================

    total_chunks = store_text_in_vector_db(extracted_text)

    global latest_uploaded_text

    latest_uploaded_text = extracted_text

    return {
        "message": "PDF uploaded successfully",
        "filename": file.filename,
        "chunks_created": total_chunks,
    }


@app.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):

    # Save audio file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(file.file, buffer)

    # Transcribe audio
    result = transcribe_audio(file_path)
    store_audio_segments(result["segments"])

    global latest_uploaded_text

    latest_uploaded_text = result["text"]

    # print(result)

    return {
        "message": "Audio uploaded successfully",
        "transcript": result["text"],
        "segments": result["segments"],
    }


# ==============================
# VIDEO UPLOAD API
# ==============================


@app.post("/upload-video")
async def upload_video(file: UploadFile = File(...)):

    # Save video file
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(file.file, buffer)

    # Extract audio
    audio_path = extract_audio_from_video(file_path)

    # Whisper transcription
    result = transcribe_audio(audio_path)

    # Store embeddings
    store_audio_segments(result["segments"])

    # Generate summary
    summary = generate_summary(result["text"])

    global latest_uploaded_text

    latest_uploaded_text = result["text"]

    return {
        "message": "Video uploaded successfully",
        "summary": summary,
        "transcript": result["text"],
        "segments": result["segments"],
    }


# ==============================
# CHAT API
# ==============================


@app.post("/chat")
async def chat(request: ChatRequest):

    answer = ask_question(request.question)

    return {"question": request.question, "answer": answer}


# ==============================
# AUDIO CHAT API
# ==============================


@app.post("/audio-chat")
async def audio_chat(request: ChatRequest):

    result = ask_audio_question(request.question)

    return result


# ==============================
# GENERATE SUMMARY API
# ==============================

@app.get("/generate-summary")
async def get_summary():

    global latest_uploaded_text

    if latest_uploaded_text == "":

        return {
            "summary": "No uploaded content found"
        }

    summary = generate_summary(
        latest_uploaded_text
    )

    return {
        "summary": summary
    }
