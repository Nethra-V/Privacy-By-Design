from typing import List, Dict
from PIL import Image, ImageDraw, ImageFilter

def apply_redactions(img: Image.Image, boxes: List[Dict], mode: str = "black") -> Image.Image:
    out = img.copy()
    draw = ImageDraw.Draw(out)
    for b in boxes:
        x1,y1,x2,y2 = map(int, b["bbox"])
        if mode == "black":
            draw.rectangle([x1,y1,x2,y2], fill="black")
        else:
            crop = out.crop((x1,y1,x2,y2)).filter(ImageFilter.GaussianBlur(radius=12))
            out.paste(crop, (x1,y1))
    return out
