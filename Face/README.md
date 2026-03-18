# AI-Powered Deidentification of Linked Visual Data (MVP)

A hackathon-ready MVP that redacts **textual PII** (email, phone, Aadhaar, PAN, dates) and **blurs faces** in PDFs/images.
Built with **FastAPI**, **PyMuPDF**, **OpenCV**, and **pytesseract** (optional). Also includes a **Streamlit** demo.

## Quickstart
1. Create venv
```
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
```
2. Install deps
```
pip install -r requirements.txt
```
3. (Optional) Install Tesseract OCR
- Windows (winget): `winget install --id UB-Mannheim.Tesseract-OCR`
- Windows (choco): `choco install tesseract`
- macOS (brew): `brew install tesseract`
- Ubuntu/Debian: `sudo apt-get update && sudo apt-get install -y tesseract-ocr`

4. Run API
```
uvicorn app.app:app --reload --port 8000
```
Open http://localhost:8000/docs

5. Run Streamlit demo (optional)
```
streamlit run app/streamlit_app.py
```

## Project Structure
```
ai-deid/
  app/
    app.py
    pipeline.py
    ocr_utils.py
    pii_utils.py
    visual_utils.py
    redact_utils.py
    pdf_utils.py
    streamlit_app.py
  requirements.txt
  README.md
  .gitignore
```

## Notes
- Digital PDFs (with selectable text) use PyMuPDF word boxes.
- Scanned PDFs/images render to images and use Tesseract OCR for tokens.
- Output is a rasterized PDF (no selectable text).

## Roadmap to Sunday
- Day 1–2: Get API + Streamlit running; test email/phone/Aadhaar/PAN.
- Day 3: Verify faces + redactions.json.
- Day 4: Polish UI (blur vs black option).
- Day 5: Record short demo video + finalize pitch.
