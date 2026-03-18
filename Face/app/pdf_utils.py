from typing import List
from PIL import Image

def images_to_pdf(images: List[Image.Image], out_path: str):
    if not images:
        raise ValueError("No images to save")
    rgb_images = [im.convert("RGB") for im in images]
    first, rest = rgb_images[0], rgb_images[1:]
    first.save(out_path, save_all=True, append_images=rest, format="PDF")
