import os, zipfile, tempfile, uuid, json
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from .pipeline import process_pdf, process_image

app = FastAPI(title="AI Deidentification (MVP)", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/anonymize")
async def anonymize(
    file: UploadFile = File(...),
    blur_faces: bool = Form(True),
    redact_mode: str = Form("black"),
):
    tmpdir = tempfile.mkdtemp(prefix="uploads_")
    in_path = os.path.join(tmpdir, file.filename)
    with open(in_path, "wb") as f:
        f.write(await file.read())

    ext = os.path.splitext(file.filename)[1].lower()
    if ext == ".pdf":
        out_pdf, meta = process_pdf(in_path, blur_faces=blur_faces, redact_mode=redact_mode)
    elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"]:
        out_pdf, meta = process_image(in_path, blur_faces=blur_faces, redact_mode=redact_mode)
    else:
        return {"error": f"Unsupported file type: {ext}"}

    meta_path = os.path.join(tmpdir, "redactions.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    zip_path = os.path.join(tmpdir, f"anonymized_{uuid.uuid4().hex}.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(out_pdf, arcname=os.path.basename(out_pdf))
        z.write(meta_path, arcname="redactions.json")

    return FileResponse(zip_path, media_type="application/zip", filename=os.path.basename(zip_path))
