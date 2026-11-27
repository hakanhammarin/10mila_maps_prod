import subprocess
from pathlib import Path

INPUT_DIR = Path("maps")
OUTPUT_DIR = Path("maps_flattened")

OUTPUT_DIR.mkdir(exist_ok=True)

for pdf_path in INPUT_DIR.glob("*.pdf"):
    output_pdf = OUTPUT_DIR / pdf_path.name

    cmd = [
        "gs",
        "-dSAFER",
        "-dBATCH",
        "-dNOPAUSE",
        "-dNOOUTERSAVE",
        "-sDEVICE=pdfwrite",
        "-dPDFSETTINGS=/prepress",
        "-sOutputFile=" + str(output_pdf),
        str(pdf_path),
    ]

    try:
        subprocess.run(cmd, check=True)
        print(f"Flattened: {pdf_path.name}")
    except subprocess.CalledProcessError as e:
        print(f"FAILED: {pdf_path.name}")
