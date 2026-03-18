#!/usr/bin/env python3
"""
blur_signatures.py

Detect and blur/pixelate signatures in a document image using
stroke-density + contour heuristics.

Usage:
    python blur_signatures.py --input input.jpg --output output.jpg --method pixelate --debug
"""

import cv2
import numpy as np
import argparse
import os
from typing import List, Tuple

def merge_overlapping_boxes(boxes: np.ndarray, iou_thresh: float = 0.2) -> List[Tuple[int,int,int,int]]:
    """Merge overlapping boxes (boxes: Nx4 array of [x1,y1,x2,y2])."""
    if len(boxes) == 0:
        return []
    boxes_list = boxes.tolist()
    merged = []
    while boxes_list:
        a = boxes_list.pop(0)
        ax1, ay1, ax2, ay2 = a
        a_area = max(1, (ax2-ax1)) * max(1, (ay2-ay1))
        i = 0
        while i < len(boxes_list):
            b = boxes_list[i]
            bx1, by1, bx2, by2 = b
            inter_x1 = max(ax1, bx1); inter_y1 = max(ay1, by1)
            inter_x2 = min(ax2, bx2); inter_y2 = min(ay2, by2)
            if inter_x2 <= inter_x1 or inter_y2 <= inter_y1:
                i += 1
                continue
            inter_area = max(0, inter_x2-inter_x1) * max(0, inter_y2-inter_y1)
            b_area = max(1, (bx2-bx1)) * max(1, (by2-by1))
            iou = inter_area / float(a_area + b_area - inter_area + 1e-9)
            if iou > iou_thresh:
                # merge into a
                ax1 = min(ax1, bx1); ay1 = min(ay1, by1)
                ax2 = max(ax2, bx2); ay2 = max(ay2, by2)
                a_area = max(1, (ax2-ax1)) * max(1, (ay2-ay1))
                boxes_list.pop(i)
            else:
                i += 1
        merged.append((int(ax1), int(ay1), int(ax2), int(ay2)))
    return merged

def blur_signatures(
    img_bgr: np.ndarray,
    method: str = "pixelate",
    debug: bool = False,
    min_width_ratio: float = 0.06,
    min_height_ratio: float = 0.02,
    fill_ratio_min: float = 0.002,
    fill_ratio_max: float = 0.6,
    aspect_ratio_min: float = 2.0
) -> np.ndarray:
    """
    Detect candidate signature regions and blur/pixelate them.
    Parameters:
      - img_bgr: input image (BGR numpy array).
      - method: 'pixelate' or 'blur'.
      - debug: if True, draw red rectangles around detected regions (in result).
      - min_width_ratio / min_height_ratio: minimum box dims relative to image size.
      - fill_ratio_min/max: acceptable fraction of ink pixels inside candidate box.
      - aspect_ratio_min: w/h minimum (signatures are typically wide).
    Returns processed BGR image.
    """
    img = img_bgr.copy()
    h, w = img.shape[:2]

    # 1) Preprocess: grayscale -> slight blur -> adaptive threshold (invert so strokes are white)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3,3), 0)
    # blockSize must be odd and >1; C tunes thresholding
    th = cv2.adaptiveThreshold(blur, 255,
                               cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv2.THRESH_BINARY_INV,
                               blockSize=25, C=9)

    # 2) Morphological closing to join strokes horizontally (signatures often elongated)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 3))
    closed = cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel, iterations=1)

    # 3) Find external contours
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    candidates = []
    min_w = max(50, int(w * min_width_ratio))
    min_h = max(15, int(h * min_height_ratio))

    for cnt in contours:
        x, y, cw, ch = cv2.boundingRect(cnt)
        rect_area = cw * ch
        if rect_area == 0:
            continue
        # Reject boxes that are too small
        if cw < min_w or ch < min_h:
            continue

        # compute ink (white) pixel ratio inside box on thresholded (th)
        roi_bin = th[y:y+ch, x:x+cw]
        white_px = cv2.countNonZero(roi_bin)
        fill_ratio = white_px / float(rect_area)

        # aspect ratio check
        aspect = cw / float(ch) if ch > 0 else 0.0

        # heuristics to identify signature-like contours
        if fill_ratio < fill_ratio_min or fill_ratio > fill_ratio_max:
            continue
        if aspect < aspect_ratio_min:
            continue

        candidates.append((x, y, cw, ch, fill_ratio, aspect))

    # Merge candidate boxes to reduce fragmentation
    boxes = []
    for (x, y, cw, ch, _, _) in candidates:
        boxes.append([x, y, x+cw, y+ch])
    boxes = np.array(boxes, dtype=int) if boxes else np.empty((0,4), dtype=int)
    merged = merge_overlapping_boxes(boxes, iou_thresh=0.2) if len(boxes)>0 else []

    # Apply blur/pixelation
    out = img.copy()
    for (x1, y1, x2, y2) in merged:
        # clamp
        x1 = max(0, x1); y1 = max(0, y1)
        x2 = min(w, x2); y2 = min(h, y2)
        if x2 <= x1 or y2 <= y1:
            continue
        roi = out[y1:y2, x1:x2]
        if roi.size == 0:
            continue

        if method == "pixelate":
            # pixelation: downscale then upscale
            small_w = max(1, (x2-x1)//10)
            small_h = max(1, (y2-y1)//10)
            small = cv2.resize(roi, (small_w, small_h), interpolation=cv2.INTER_LINEAR)
            pixelated = cv2.resize(small, (x2-x1, y2-y1), interpolation=cv2.INTER_NEAREST)
            out[y1:y2, x1:x2] = pixelated
        else:
            # gaussian blur with adaptive kernel size
            kx = max(3, ((x2-x1)//7) | 1)
            ky = max(3, ((y2-y1)//7) | 1)
            if kx % 2 == 0: kx += 1
            if ky % 2 == 0: ky += 1
            out[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (kx, ky), 0)

        if debug:
            cv2.rectangle(out, (x1, y1), (x2, y2), (0,0,255), 2)

    return out

def process_file(input_path: str, output_path: str, **kwargs):
    """Read image, run blur_signatures, write output."""
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input not found: {input_path}")
    img = cv2.imdecode(np.fromfile(input_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        # fallback to normal imread (handles common cases)
        img = cv2.imread(input_path, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Failed to load image. Unsupported format or corrupted file.")
    out = blur_signatures(img, **kwargs)
    # write using imencode then tofile to support unicode paths on Windows
    ext = os.path.splitext(output_path)[1].lower()
    if ext == "":
        ext = ".jpg"
        output_path += ext
    _, enc = cv2.imencode(ext, out)
    enc.tofile(output_path)
    return output_path

def cli():
    parser = argparse.ArgumentParser(description="Detect & blur signatures in an image.")
    parser.add_argument("--input", "-i", required=True, help="Input image path (jpg/png/tiff).")
    parser.add_argument("--output", "-o", required=True, help="Output image path.")
    parser.add_argument("--method", "-m", choices=["pixelate", "blur"], default="pixelate",
                        help="How to redact found signatures (pixelate is recommended).")
    parser.add_argument("--debug", action="store_true", help="Draw detection boxes on output for debugging.")
    args = parser.parse_args()
    print("Processing:", args.input)
    out_path = process_file(args.input, args.output, method=args.method, debug=args.debug)
    print("Saved:", out_path)

if __name__ == "__main__":
    cli()