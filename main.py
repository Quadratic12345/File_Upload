import os
import uuid

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse

app = FastAPI(title="Simple File Upload API")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
def root():
    return {"message": "File Upload API is running"}


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1]
    key = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_DIR, key)

    with open(path, "wb") as f:
        f.write(await file.read())

    return {"key": key, "original_filename": file.filename}


@app.get("/files")
def list_files():
    return {"files": os.listdir(UPLOAD_DIR)}


@app.get("/files/{key}")
def download_file(key: str):
    path = os.path.join(UPLOAD_DIR, key)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path)


@app.delete("/files/{key}")
def delete_file(key: str):
    path = os.path.join(UPLOAD_DIR, key)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    os.remove(path)
    return {"deleted": key}