#!/usr/bin/env python3
"""
Flatten PDF files using Ghostscript.
Optimized version with all configuration variables in settings.py

This script processes all PDF files in the input directory and creates
flattened versions in the output directory using Ghostscript.
"""

import subprocess
from pathlib import Path

from settings import (
    FLATTEN_INPUT_DIR,
    FLATTEN_OUTPUT_DIR,
    GS_DEVICE,
    GS_PDF_SETTINGS,
)


def flatten_pdfs():
    """Flatten all PDFs in the input directory using Ghostscript."""
    # Ensure output directory exists
    FLATTEN_OUTPUT_DIR.mkdir(exist_ok=True)

    # Process all PDF files in input directory
    for pdf_path in FLATTEN_INPUT_DIR.glob("*.pdf"):
        output_pdf = FLATTEN_OUTPUT_DIR / pdf_path.name

        # Build Ghostscript command
        cmd = [
            "gs",
            "-dSAFER",
            "-dBATCH",
            "-dNOPAUSE",
            "-dNOOUTERSAVE",
            f"-sDEVICE={GS_DEVICE}",
            f"-dPDFSETTINGS={GS_PDF_SETTINGS}",
            f"-sOutputFile={output_pdf}",
            str(pdf_path),
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(f"✅ Flattened: {pdf_path.name}")
        except subprocess.CalledProcessError as e:
            print(f"❌ FAILED: {pdf_path.name}")
            if e.stderr:
                print(f"   Error: {e.stderr}")


def main():
    """Main function."""
    print(f"Flattening PDFs from {FLATTEN_INPUT_DIR} to {FLATTEN_OUTPUT_DIR}")
    flatten_pdfs()
    print("Done!")


if __name__ == "__main__":
    main()
