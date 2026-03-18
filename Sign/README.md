Signature De-Identification (Blurring Tool)

This project provides a Python script to detect and blur/pixelate signatures in scanned documents or images.  
It uses OpenCV image processing techniques (stroke density, contours, aspect ratio filters) to automatically locate signature-like regions anywhere in the document and redact them.

---

Requirements

- Operating System: Windows / macOS / Linux
- Python: 3.8 – 3.12 (tested)
- Dependencies:
  - opencv-python
  - numpy

---

Installation

1. Clone or copy the project files to your local machine.  
   Ensure the script file blur_signatures.py is present.

2. Create and activate a Python virtual environment:

   bash
   python -m venv venv

   - On macOS/Linux:
     bash
     source venv/bin/activate
     
   - On Windows (PowerShell):
     powershell
     .\venv\Scripts\Activate.ps1
     

3. Install dependencies:

   bash
   pip install --upgrade pip
   pip install opencv-python numpy
   

---

Running the Script

The script is executed from the command line and requires:

1. --input (or -i) : Path to input image (jpg/png/tiff)
2. --output (or -o) : Path where blurred image will be saved
3. --method (optional) : Blurring method (pixelate or blur)  
  - Default = pixelate
4. --debug (optional) : Draws red boxes around detected signature regions for inspection

Example Commands

Pixelation (default):
bash
python blur_signatures.py --input sample.jpg --output sample_out.jpg


Gaussian blur:
bash
python blur_signatures.py -i sample.jpg -o sample_out.jpg -m blur


Debug mode (show detection boxes):
bash
python blur_signatures.py -i sample.jpg -o sample_out_dbg.jpg -m pixelate --debug


---

Input & Output

- Input: A scanned document or image containing signatures.  
  Supported formats: .jpg, .jpeg, .png, .tiff.

- Output: A new image file saved at the specified path with the detected signature regions blurred or pixelated.  

Example:

- Input: form1.jpg
- Command:  
  bash
  python blur_signatures.py -i form1.jpg -o form1_blurred.jpg -m pixelate
  
- Output: form1_blurred.jpg (signature areas pixelated)

---

License
This project is for research and educational purposes. Use responsibly when handling sensitive data.