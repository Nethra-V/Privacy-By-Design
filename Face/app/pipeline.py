from typing import Tuple, Dict, Any, List
from PIL import Image
import fitz  # PyMuPDF
import os

from .ocr_utils import tokens_from_image, tokens_from_pdf_page
from .pii_utils import detect_pii
from .visual_utils import detect_faces
from .redact_utils import apply_redactions
from .pdf_utils import images_to_pdf

def process_image(image_path: str, blur_faces: bool = True, redact_mode: str = "black") -> Tuple[str, Dict[str, Any]]:
    img = Image.open(image_path).convert("RGB")
    tokens = tokens_from_image(img)
    pii_hits = detect_pii(tokens)
    face_hits = detect_faces(img) if blur_faces else []
    boxes = pii_hits + face_hits

    redacted = apply_redactions(img, boxes, mode=redact_mode)
    out_pdf = os.path.splitext(image_path)[0] + "_anonymized.pdf"
    images_to_pdf([redacted], out_pdf)

    meta = {
        "source": os.path.basename(image_path),
        "pages": [{
            "page_index": 0,
            "redactions": [{"type": b["type"], "bbox": b["bbox"]} for b in boxes]
        }]
    }
    return out_pdf, meta

def process_pdf(pdf_path: str, blur_faces: bool = True, redact_mode: str = "black") -> Tuple[str, Dict[str, Any]]:
    doc = fitz.open(pdf_path)
    redacted_pages: List[Image.Image] = []
    pages_meta: List[Dict[str, Any]] = []
    for i in range(len(doc)):
        tokens, img = tokens_from_pdf_page(pdf_path, i)
        pii_hits = detect_pii(tokens)
        face_hits = detect_faces(img) if blur_faces else []
        boxes = pii_hits + face_hits
        redacted = apply_redactions(img, boxes, mode=redact_mode)
        redacted_pages.append(redacted)
        pages_meta.append({
            "page_index": i,
            "redactions": [{"type": b["type"], "bbox": b["bbox"]} for b in boxes]
        })
    doc.close()

    out_pdf = os.path.splitext(pdf_path)[0] + "_anonymized.pdf"
    images_to_pdf(redacted_pages, out_pdf)

    meta = {"source": os.path.basename(pdf_path), "pages": pages_meta}
    return out_pdf, meta
