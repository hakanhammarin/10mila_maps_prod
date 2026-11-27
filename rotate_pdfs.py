#!/usr/bin/env python3
"""
Rotate all PDFs in a folder by a given angle.
Output is written to a separate folder (originals are not modified).
"""

from pathlib import Path
from pypdf import PdfReader, PdfWriter, Transformation

# ==================== Settings ====================
INPUT_DIR  = Path("ungdom")   # folder with PDFs to rotate
OUTPUT_DIR = Path("maps")     # folder for rotated PDFs (can be same as input)
ROTATION   = 90               # degrees CCW: 90, 180, 270
OVERWRITE  = True             # overwrite existing files in OUTPUT_DIR
# ==================================================

def rotate_page_content(page, degrees: int):
    """
    Physically rotate the page content stream (not just metadata).
    This ensures the rotation is visible when pages are merged with pypdf.
    degrees: 90 = CCW, 180 = upside down, 270 = CW
    """
    w = float(page.mediabox.width)
    h = float(page.mediabox.height)

    if degrees == 90:
        # 90° CCW: content rotates, new size is H×W
        transform = Transformation().rotate(90).translate(h, 0)
        new_w, new_h = h, w
    elif degrees == 180:
        transform = Transformation().rotate(180).translate(w, h)
        new_w, new_h = w, h
    elif degrees == 270:
        # 270° CCW = 90° CW
        transform = Transformation().rotate(270).translate(0, w)
        new_w, new_h = h, w
    else:
        raise ValueError(f"ROTATION must be 90, 180, or 270, got {degrees}")

    page.add_transformation(transform)
    page.mediabox.lower_left  = (0, 0)
    page.mediabox.upper_right = (new_w, new_h)

    # Clear any existing /Rotate flag so viewers don't double-rotate
    if "/Rotate" in page:
        del page["/Rotate"]

    return page


def rotate_pdf(src: Path, dst: Path, degrees: int) -> None:
    reader = PdfReader(src)
    writer = PdfWriter()

    for page in reader.pages:
        rotate_page_content(page, degrees)
        writer.add_page(page)

    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "wb") as f:
        writer.write(f)


def main():
    pdf_files = sorted(INPUT_DIR.glob("*.pdf"))

    if not pdf_files:
        print(f"No PDFs found in: {INPUT_DIR.resolve()}")
        return

    for src in pdf_files:
        dst = OUTPUT_DIR / src.name

        if dst.exists() and not OVERWRITE:
            print(f"Skipped (exists): {src.name}")
            continue

        try:
            rotate_pdf(src, dst, ROTATION)
            print(f"Rotated {ROTATION}°: {src.name} -> {dst}")
        except Exception as e:
            print(f"FAILED: {src.name} — {e}")


if __name__ == "__main__":
    main()
