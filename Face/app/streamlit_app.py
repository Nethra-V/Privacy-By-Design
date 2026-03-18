import streamlit as st
import tempfile, os, json
from app.pipeline import process_pdf, process_image

st.set_page_config(page_title="AI De-identification MVP", layout="centered")
st.title("🔒 AI-Powered Deidentification (MVP)")

uploaded = st.file_uploader("Upload a PDF or Image", type=["pdf","png","jpg","jpeg","bmp","tif","tiff"])
blur_faces = st.checkbox("Blur faces", value=True)
mode = st.radio("Text redaction mode", ["black", "blur"], horizontal=True)

if uploaded is not None and st.button("Anonymize"):
    with tempfile.TemporaryDirectory() as td:
        in_path = os.path.join(td, uploaded.name)
        with open(in_path, "wb") as f:
            f.write(uploaded.read())

        if uploaded.name.lower().endswith(".pdf"):
            out_pdf, meta = process_pdf(in_path, blur_faces=blur_faces, redact_mode=mode)
        else:
            out_pdf, meta = process_image(in_path, blur_faces=blur_faces, redact_mode=mode)

        st.success("Done! Download results below.")
        st.download_button("📥 Download anonymized PDF", data=open(out_pdf, "rb").read(), file_name=os.path.basename(out_pdf))
        st.download_button("📥 Download redactions.json", data=json.dumps(meta, indent=2), file_name="redactions.json")
