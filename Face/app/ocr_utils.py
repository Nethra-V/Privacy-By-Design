from typing import List, Dict, Any, Tuple
import pytesseract
from PIL import Image
import fitz  # PyMuPDF

def _tesseract_tokens(img: Image.Image) -> List[Dict[str, Any]]:
    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    tokens = []
    n = len(data["text"])
    for i in range(n):
        text = data["text"][i]
        if not text or not str(text).strip():
            continue
        x, y, w, h = data["left"][i], data["top"][i], data["width"][i], data["height"][i]
        try:
            conf = float(data.get("conf", ["0"]*n)[i] or 0.0)
        except Exception:
            conf = 0.0
        tokens.append({"text": str(text), "bbox": [x, y, x+w, y+h], "conf": conf, "line_id": int(data.get("line_num", [0]*n)[i])})
    return tokens

def _pymupdf_tokens_from_pdf(pdf_path: str, page_index: int) -> Tuple[List[Dict[str, Any]], Image.Image]:
    doc = fitz.open(pdf_path)
    page = doc[page_index]
    zoom = 2.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    tokens = []
    for (x0, y0, x1, y1, wtext, *_rest) in page.get_text("words"):
        rect = fitz.Rect(x0, y0, x1, y1)
        tr = mat * rect
        tokens.append({"text": wtext, "bbox": [int(tr.x0), int(tr.y0), int(tr.x1), int(tr.y1)], "conf": 100.0, "line_id": -1})
    doc.close()
    return tokens, img

def tokens_from_image(img: Image.Image) -> List[Dict[str, Any]]:
    return _tesseract_tokens(img)

def tokens_from_pdf_page(pdf_path: str, page_index: int) -> Tuple[List[Dict[str, Any]], Image.Image]:
    try:
        tokens, img = _pymupdf_tokens_from_pdf(pdf_path, page_index)
        if tokens:
            return tokens, img
    except Exception:
        pass
    # Fallback: render page then OCR
    doc = fitz.open(pdf_path)
    page = doc[page_index]
    mat = fitz.Matrix(2.0, 2.0)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()
    return _tesseract_tokens(img), img
