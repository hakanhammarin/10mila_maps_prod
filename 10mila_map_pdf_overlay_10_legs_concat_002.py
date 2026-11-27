import csv
import os
from io import BytesIO

from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import code39
from reportlab.lib.units import mm

from pypdf import PdfReader, PdfWriter, PageObject

from datetime import datetime

CSV_PATH = "gafflingar.csv"
OUTPUT_DIR = "out_maps"
INPUT_DIR = "maps_flattened"

""" EXTRA_LEG = " - Y" """
EXTRA_LEG = ""

def make_overlay_pdf(code: str, bib: str, relay_leg: str, extra_runner: str,
                     width: float, height: float) -> BytesIO:
    """
    Create an in-memory PDF with TWO pages, both matching the source PDF size.
      Page 1: small overlay (text + Code39) bottom-right, with white mask
      Page 2: same small overlay + big centered 2-line banner,
              both with white masks
    """
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(width, height))

    small_font = "Helvetica"
    big_font = "Helvetica-Bold"  # bold banner

    RIGHT_MARGIN = 5 * mm
    BOTTOM_MARGIN = 5 * mm

    def draw_small_overlay_front():
        """Draw a white box, then text + Code39 barcode bottom-right"""
        font_size_text = 10
        text =  f"Lag {bib} - Str. {relay_leg}{EXTRA_LEG} - {code}"
        c.setFont(small_font, font_size_text)
        text_width = c.stringWidth(text, small_font, font_size_text)

        # barcode
        bc = code39.Standard39(
            code,
            barWidth=0.4 * mm,
            barHeight=4 * mm,
            checksum=False,
        )
        bw = bc.width
        bh = bc.height

        # the overlay area width/height
        overlay_w = max(bw, text_width)
        overlay_h = bh + 4 + font_size_text  # barcode + gap + text

        # some padding around it
        pad_x = 2
        pad_y = 2

        # bottom-right positioning
        x_barcode = width - RIGHT_MARGIN - 20 - bw
        y_barcode = BOTTOM_MARGIN

        # the mask (white box) should cover the entire overlay area
        mask_x = width - RIGHT_MARGIN - 20 - overlay_w - pad_x
        mask_y = BOTTOM_MARGIN - pad_y
        mask_w = overlay_w + pad_x * 2
        mask_h = overlay_h + pad_y * 2

        # draw white mask
        c.saveState()
        c.setFillColorRGB(1, 1, 1)  # white
        c.setStrokeColorRGB(1, 1, 1)  # no visible border
        c.rect(mask_x, mask_y, mask_w, mask_h, fill=1, stroke=0)
        c.restoreState()

        # draw barcode
        bc.drawOn(c, x_barcode, y_barcode)

        # text above barcode, right-aligned
        x_text = width - RIGHT_MARGIN - 40 - text_width
        y_text = y_barcode + bh + 4
        c.drawString(x_text, y_text, text)

    def draw_small_overlay_back():
        """Draw a white box, then text + Code39 barcode bottom-right"""
        font_size_text = 20
        text =  f"Lag {bib} - Str. {relay_leg}{EXTRA_LEG} - Bana {code}"
        c.setFont(small_font, font_size_text)
        text_width = c.stringWidth(text, small_font, font_size_text)

        # barcode
        bc = code39.Standard39(
            code,
            barWidth=0.4 * mm,
            barHeight=12 * mm,
            checksum=False,
        )
        bw = bc.width
        bh = bc.height

        # the overlay area width/height
        overlay_w = max(bw, text_width)
        overlay_h = bh + 4 + font_size_text  # barcode + gap + text

        # some padding around it
        pad_x = 2
        pad_y = 2

        # bottom-right positioning
        x_barcode = width - RIGHT_MARGIN - bw
        y_barcode = BOTTOM_MARGIN

        # the mask (white box) should cover the entire overlay area
        mask_x = width - RIGHT_MARGIN - overlay_w - pad_x
        mask_y = BOTTOM_MARGIN - pad_y
        mask_w = overlay_w + pad_x * 2
        mask_h = overlay_h + pad_y * 2

        # draw white mask
        c.saveState()
        c.setFillColorRGB(1, 1, 1)  # white
        c.setStrokeColorRGB(1, 1, 1)  # no visible border
        c.rect(mask_x, mask_y, mask_w, mask_h, fill=1, stroke=0)
        c.restoreState()

        # draw barcode
        bc.drawOn(c, x_barcode, y_barcode)

        # text above barcode, right-aligned
        x_text = width - RIGHT_MARGIN - 18 - text_width
        y_text = y_barcode + bh + 4
        c.drawString(x_text, y_text, text)
        
        # ISO-8601 timestamp (small font)
        timestamp = datetime.now().isoformat(timespec="seconds")
        ts_font_size = 10
        c.setFont(small_font, ts_font_size)
        ts_width = c.stringWidth(timestamp, small_font, ts_font_size)
        
        x_ts = width - RIGHT_MARGIN - 140 - ts_width 
        y_ts = y_text - ts_font_size - 20
        c.drawString(x_ts, y_ts, timestamp)


    def draw_big_banner():
        """Draw 2-line centered banner with a white mask behind it"""
        row1 = bib
        row2 = f"Str. {relay_leg}{EXTRA_LEG}"

        font_size_big = 200
        line_gap = 30  # space between rows

        c.setFont(big_font, font_size_big)

        # measure widths
        row1_w = c.stringWidth(row1, big_font, font_size_big)
        row2_w = c.stringWidth(row2, big_font, font_size_big)

        total_h = font_size_big * 2 + line_gap
        start_y = (height - total_h) / 2

        row1_y = start_y + font_size_big
        row2_y = row1_y - font_size_big - line_gap

        row1_x = (width - row1_w) / 2
        row2_x = (width - row2_w) / 2

        # --- white mask behind the whole banner block ---
        pad_x = 20
        pad_y = 20
        banner_w = max(row1_w, row2_w) + pad_x * 2
        banner_h = total_h + pad_y * 2
        banner_x = (width - banner_w) / 2
        banner_y = start_y - pad_y

        c.saveState()
        c.setFillColorRGB(1, 1, 1)  # white
        c.setStrokeColorRGB(1, 1, 1)
        c.rect(banner_x, banner_y, banner_w, banner_h, fill=1, stroke=0)
        c.restoreState()

        # now draw the gray, bold text on top
        c.setFillGray(0.5)  # 50% black
        c.setFont(big_font, font_size_big)
        c.drawString(row1_x, row1_y, row1)
        c.drawString(row2_x, row2_y, row2)
        c.setFillGray(0)  # reset to black

    # --- PAGE 1 ---
    draw_small_overlay_front()
    c.showPage()

    # --- PAGE 2 ---
    draw_small_overlay_back()
    draw_big_banner()
    c.showPage()

    c.save()
    buf.seek(0)
    return buf

def append_map_pages(
    writer: PdfWriter,
    lag: str,
    template_name: str,
    leg_no: str,
):

    source_pdf_filename = os.path.join(INPUT_DIR, f"{template_name}.pdf")

    if not os.path.exists(source_pdf_filename):
        print(f"WARNING: missing template {source_pdf_filename}")
        return

    code = f"{template_name}"

    reader = PdfReader(source_pdf_filename)
    src_page = reader.pages[0]
    src_width = float(src_page.mediabox.width)
    src_height = float(src_page.mediabox.height)

    overlay_buf = make_overlay_pdf(
        code=code,
        bib=lag,
        relay_leg=str(leg_no),
        extra_runner="1",
        width=src_width,
        height=src_height,
    )

    overlay_reader = PdfReader(overlay_buf)
    overlay_p1 = overlay_reader.pages[0]
    overlay_p2 = overlay_reader.pages[1]

    # Page 1: map + overlay
    page1 = PageObject.create_blank_page(width=src_width, height=src_height)
    page1.merge_page(src_page)
    page1.merge_page(overlay_p1)
    writer.add_page(page1)

    # Page 2: blank + overlay + banner
    page2 = PageObject.create_blank_page(width=src_width, height=src_height)
    page2.merge_page(overlay_p2)
    writer.add_page(page2)

def main():
    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        if not reader.fieldnames or "Lag" not in reader.fieldnames:
            raise ValueError("CSV must contain a 'Lag' column")

        # All columns except 'Lag' are treated as leg columns
        leg_columns = [h for h in reader.fieldnames if h != "Lag"]

        for row in reader:
            lag = row["Lag"].strip()
            if not lag:
                continue

            print(f"Processing Lag {lag}")
            writer = PdfWriter()

            for leg_header in leg_columns:
                template = row[leg_header].strip()

                if not template:
                    continue  # blank = unused leg

                relay_leg = leg_header.strip()

                append_map_pages(
                    writer=writer,
                    lag=lag,
                    template_name=template,
                    leg_no=relay_leg,
                )

            if writer.get_num_pages() == 0:
                print(f"No pages generated for Lag {lag}")
                continue

            os.makedirs(OUTPUT_DIR, exist_ok=True)
            out_path = os.path.join(OUTPUT_DIR, f"Lag{lag}.pdf")

            with open(out_path, "wb") as f:
                writer.write(f)

            print(f"Written: {out_path}")



if __name__ == "__main__":
    main()