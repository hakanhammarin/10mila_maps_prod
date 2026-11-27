#!/usr/bin/env python3
"""
Create map PDFs with overlays for relay teams.
Optimized version with all configuration variables in settings.py

For each team (Lag), creates a multi-page PDF with:
- Page 1 (front): Map + small overlay (text + barcode) bottom-right
- Page 2 (back): Blank page + small overlay + big centered banner

Output: out_maps/Lag<team_number>.pdf
"""

import csv
import os
import warnings
from io import BytesIO
from datetime import datetime
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import code39
from pypdf import PdfReader, PdfWriter, PageObject, Transformation

# Suppress pypdf warnings about malformed source PDFs
warnings.filterwarnings('ignore', message='.*Ignoring wrong pointing object.*')
warnings.filterwarnings('ignore', message='.*Multiple definitions in dictionary.*')

# Suppress all pypdf warnings (alternative approach)
import logging
logging.getLogger('pypdf').setLevel(logging.ERROR)


# Import all settings
from settings import (
    # Paths
    BASE_DIR,
    GAFFLINGAR_CSV,
    MAP_INPUT_DIR,
    MAP_OUTPUT_DIR,

    # Fonts
    FONT_SMALL,
    FONT_BIG,

    # Margins
    RIGHT_MARGIN,
    BOTTOM_MARGIN,

    # Front overlay settings
    FRONT_FONT_SIZE_PT,
    FRONT_BARCODE_WIDTH,
    FRONT_BARCODE_HEIGHT,
    FRONT_BARCODE_CHECKSUM,
    FRONT_BARCODE_X_FROM_RIGHT_MM,
    FRONT_BARCODE_Y_FROM_BOTTOM_MM,
    FRONT_TEXT_Y_FROM_BOTTOM_MM,

    # Back overlay settings
    BACK_FONT_SIZE_PT,
    BACK_BARCODE_WIDTH,
    BACK_BARCODE_HEIGHT,
    BACK_BARCODE_CHECKSUM,
    BACK_BARCODE_X_FROM_RIGHT_MM,
    BACK_BARCODE_Y_FROM_BOTTOM_MM,
    BACK_TEXT_Y_FROM_BOTTOM_MM,
    TIMESTAMP_FONT_SIZE_PT,

    # Overlay padding
    OVERLAY_PAD_X,
    OVERLAY_PAD_Y,

    # Banner settings
    BANNER_FONT_SIZE_PT,
    BANNER_LINE_GAP,
    BANNER_PAD_X,
    BANNER_PAD_Y,
    BANNER_FILL_GRAY,
    MASK_FILL_COLOR_RGB,

    # Extra leg suffix
    EXTRA_LEG_SUFFIX,

    # Budskap PDF insert
    BUDSKAP_PDF,
    BUDSKAP_MARGIN_TOP_MM,
    BUDSKAP_MARGIN_LEFT_MM,

    # Helper functions
    mm_to_pt,
    calculate_front_overlay_position,
    calculate_front_text_position,
    calculate_back_overlay_position,
    calculate_back_text_position,
    calculate_timestamp_position,
    calculate_banner_position,
    calculate_banner_mask,
    calculate_leg_bar_rect,
)


def make_overlay_pdf(code, bib, relay_leg, extra_runner, width, height):
    """
    Create an in-memory PDF with TWO pages, both matching the source PDF size.
      Page 1: small overlay (text + Code39) bottom-right, with white mask
      Page 2: same small overlay + big centered 2-line banner,
              both with white masks
    """
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(width, height))

    def draw_small_overlay_front():
        """Draw a white box, then text + Code39 barcode bottom-right (front page)"""
        text = f"Lag {bib} - Str. {relay_leg}{EXTRA_LEG_SUFFIX} - {code}"
        c.setFont(FONT_SMALL, FRONT_FONT_SIZE_PT)
        text_width = c.stringWidth(text, FONT_SMALL, FRONT_FONT_SIZE_PT)

        # Create barcode
        bc = code39.Standard39(
            code,
            barWidth=FRONT_BARCODE_WIDTH,
            barHeight=FRONT_BARCODE_HEIGHT,
            checksum=FRONT_BARCODE_CHECKSUM,
        )
        bw = bc.width
        bh = bc.height

        # Calculate overlay dimensions using absolute positions
        overlay_w = max(bw, text_width)
        # Height = text Y position - barcode Y position + font size
        overlay_h = (FRONT_TEXT_Y_FROM_BOTTOM_MM - FRONT_BARCODE_Y_FROM_BOTTOM_MM) * mm_to_pt(1) + FRONT_FONT_SIZE_PT

        # Calculate positions using helper functions
        x_barcode, y_barcode = calculate_front_overlay_position(width, height, overlay_w, bw)

        # Calculate mask position (using absolute positioning)
        # mask_x = width - mm_to_pt(FRONT_BARCODE_X_FROM_RIGHT_MM) - overlay_w - OVERLAY_PAD_X
        # mask_y = mm_to_pt(FRONT_BARCODE_Y_FROM_BOTTOM_MM) - OVERLAY_PAD_Y
        # mask_w = overlay_w + OVERLAY_PAD_X * 2
        # mask_h = overlay_h + OVERLAY_PAD_Y * 2

        # Draw white mask
        #c.saveState()
        #c.setFillColorRGB(*MASK_FILL_COLOR_RGB)
        #c.setStrokeColorRGB(*MASK_FILL_COLOR_RGB)
        #c.rect(mask_x, mask_y, mask_w, mask_h, fill=1, stroke=0)
        #c.restoreState()

        # Draw barcode
        bc.drawOn(c, x_barcode, y_barcode)

        # Draw text
        x_text, y_text = calculate_front_text_position(width, height, text_width, bh)
        c.drawString(x_text, y_text, text)

    def draw_small_overlay_back():
        """Draw a white box, then text + Code39 barcode bottom-right (back page)"""
        text = f"Lag {bib} - Str. {relay_leg}{EXTRA_LEG_SUFFIX} - Bana {code}"
        c.setFont(FONT_SMALL, BACK_FONT_SIZE_PT)
        text_width = c.stringWidth(text, FONT_SMALL, BACK_FONT_SIZE_PT)

        # Create barcode
        bc = code39.Standard39(
            code,
            barWidth=BACK_BARCODE_WIDTH,
            barHeight=BACK_BARCODE_HEIGHT,
            checksum=BACK_BARCODE_CHECKSUM,
        )
        bw = bc.width
        bh = bc.height

        # Calculate overlay dimensions using absolute positions
        overlay_w = max(bw, text_width)
        # Height = barcode Y position + barcode height - text Y position + font size
        # (text is below barcode on back page)
        overlay_h = (mm_to_pt(BACK_BARCODE_Y_FROM_BOTTOM_MM) + bh - mm_to_pt(BACK_TEXT_Y_FROM_BOTTOM_MM)) + BACK_FONT_SIZE_PT

        # Calculate positions using helper functions
        x_barcode, y_barcode = calculate_back_overlay_position(width, height, overlay_w, bw)

        # Calculate mask position (using absolute positioning)
        #mask_x = width - mm_to_pt(BACK_BARCODE_X_FROM_RIGHT_MM) - overlay_w - OVERLAY_PAD_X
        #mask_y = mm_to_pt(BACK_TEXT_Y_FROM_BOTTOM_MM) - OVERLAY_PAD_Y
        #mask_w = overlay_w + OVERLAY_PAD_X * 2
        #mask_h = overlay_h + OVERLAY_PAD_Y * 2

        # Draw white mask
        #c.saveState()
        #c.setFillColorRGB(*MASK_FILL_COLOR_RGB)
        #c.setStrokeColorRGB(*MASK_FILL_COLOR_RGB)
        #c.rect(mask_x, mask_y, mask_w, mask_h, fill=1, stroke=0)
        #c.restoreState()

        # Draw barcode
        bc.drawOn(c, x_barcode, y_barcode)

        # Draw text
        x_text, y_text = calculate_back_text_position(width, height, text_width, bh)
        c.drawString(x_text, y_text, text)

        # Draw ISO-8601 timestamp
        timestamp = datetime.now().isoformat(timespec="seconds")
        c.setFont(FONT_SMALL, TIMESTAMP_FONT_SIZE_PT)
        ts_width = c.stringWidth(timestamp, FONT_SMALL, TIMESTAMP_FONT_SIZE_PT)

        x_ts, y_ts = calculate_timestamp_position(width, height, ts_width, y_text)
        c.drawString(x_ts, y_ts, timestamp)

    def draw_big_banner():
        """Draw 2-line centered banner with a white mask behind it"""
        row1 = str(bib)
        row2 = f"Str. {relay_leg}{EXTRA_LEG_SUFFIX}"

        c.setFont(FONT_BIG, BANNER_FONT_SIZE_PT)

        # Measure widths
        row1_w = c.stringWidth(row1, FONT_BIG, BANNER_FONT_SIZE_PT)
        row2_w = c.stringWidth(row2, FONT_BIG, BANNER_FONT_SIZE_PT)

        # Calculate positions using helper function
        row1_x, row1_y, row2_x, row2_y, start_y, total_h = calculate_banner_position(
            width, height, row1_w, row2_w
        )

        # Calculate mask dimensions
        banner_x, banner_y, banner_w, banner_h = calculate_banner_mask(
            width, height, row1_w, row2_w, start_y, total_h
        )

        # Draw white mask
        c.saveState()
        c.setFillColorRGB(*MASK_FILL_COLOR_RGB)
        c.setStrokeColorRGB(*MASK_FILL_COLOR_RGB)
        c.rect(banner_x, banner_y, banner_w, banner_h, fill=1, stroke=0)
        c.restoreState()

        # Draw gray, bold text on top
        c.setFillGray(BANNER_FILL_GRAY)
        c.setFont(FONT_BIG, BANNER_FONT_SIZE_PT)
        c.drawString(row1_x, row1_y, row1)
        c.drawString(row2_x, row2_y, row2)
        c.setFillGray(0)  # reset to black

    # --- PAGE 1 (Front) ---
    draw_small_overlay_front()
    c.showPage()

    # --- PAGE 2 (Back) ---
    # Leg bar first, so text and barcode stay on top of it
    leg_bar = calculate_leg_bar_rect(code, relay_leg, width)
    if leg_bar:
        c.setFillGray(BANNER_FILL_GRAY)  # same grey as the big banner text
        c.rect(*leg_bar, fill=1, stroke=0)
        c.setFillGray(0)  # reset to black
    draw_small_overlay_back()
    draw_big_banner()
    c.showPage()

    c.save()
    buf.seek(0)
    return buf


def append_map_pages(writer, lag, template_name, leg_no, preserve_version=True):
    """Append front and back pages for a single map/leg to the writer."""
    source_pdf_filename = os.path.join(MAP_INPUT_DIR, f"{template_name}.pdf")

    if not os.path.exists(source_pdf_filename):
        print(f"WARNING: missing template {source_pdf_filename}")
        return None

    code = f"{template_name}"

    reader = PdfReader(source_pdf_filename)
    src_page = reader.pages[0]
    src_width = float(src_page.mediabox.width)
    src_height = float(src_page.mediabox.height)

    # Preserve PDF version from source
    pdf_version = reader.pdf_header if preserve_version else None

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

    # Page 2: blank + overlay + banner + budskap PDF insert
    page2 = PageObject.create_blank_page(width=src_width, height=src_height)
    page2.merge_page(overlay_p2)

    # Merge budskap PDF in upper-left corner
    if os.path.exists(BUDSKAP_PDF):
        budskap_reader = PdfReader(str(BUDSKAP_PDF))
        budskap_page = budskap_reader.pages[0]
        budskap_w = float(budskap_page.mediabox.width)
        budskap_h = float(budskap_page.mediabox.height)

        # Position: upper-left with configurable margins
        tx = mm_to_pt(BUDSKAP_MARGIN_LEFT_MM)
        ty = src_height - mm_to_pt(BUDSKAP_MARGIN_TOP_MM) - budskap_h

        # Use intermediate page to avoid mediabox clipping
        budskap_page.add_transformation(Transformation().translate(tx, ty))
        budskap_page.mediabox.lower_left = (0, 0)
        budskap_page.mediabox.upper_right = (src_width, src_height)
        page2.merge_page(budskap_page)

    writer.add_page(page2)

    # Return PDF version for preservation
    return pdf_version


def select_csv_file():
    """
    Scan for gafflingar*.csv files and let user choose one.
    Returns the selected CSV file path.
    """
    # Find all gafflingar*.csv files in the BASE_DIR
    csv_files = sorted(BASE_DIR.glob("gafflingar*.csv"))

    if not csv_files:
        print("❌ No gafflingar*.csv files found!")
        print(f"   Looking in: {BASE_DIR}")
        return None

    # If only one file found, use it automatically
    if len(csv_files) == 1:
        print(f"✅ Using CSV file: {csv_files[0].name}")
        return csv_files[0]

    # Multiple files found - let user choose
    print("\n=== Select Gafflingar CSV File ===\n")
    for i, csv_file in enumerate(csv_files, 1):
        print(f"  {i}. {csv_file.name}")

    while True:
        try:
            choice = input(f"\nEnter number (1-{len(csv_files)}): ").strip()
            choice_num = int(choice)

            if 1 <= choice_num <= len(csv_files):
                selected = csv_files[choice_num - 1]
                print(f"✅ Selected: {selected.name}\n")
                return selected
            else:
                print(f"❌ Please enter a number between 1 and {len(csv_files)}")
        except ValueError:
            print("❌ Please enter a valid number")
        except KeyboardInterrupt:
            print("\n\n❌ Cancelled by user")
            return None


def main():
    """Main function to generate all map PDFs."""
    # Let user select CSV file (or use default if only one exists)
    csv_file = select_csv_file()
    if csv_file is None:
        return

    with open(csv_file, newline="", encoding="utf-8-sig") as f:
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
            pdf_version = None

            for leg_header in leg_columns:
                template = row[leg_header].strip()

                if not template:
                    continue  # blank = unused leg

                relay_leg = leg_header.strip()

                version = append_map_pages(
                    writer=writer,
                    lag=lag,
                    template_name=template,
                    leg_no=relay_leg,
                )

                # Capture PDF version from first successful page
                if pdf_version is None and version is not None:
                    pdf_version = version

            if writer.get_num_pages() == 0:
                print(f"No pages generated for Lag {lag}")
                continue

            # Preserve PDF version from source
            if pdf_version:
                writer._header = pdf_version.encode() if isinstance(pdf_version, str) else pdf_version

            os.makedirs(MAP_OUTPUT_DIR, exist_ok=True)
            out_path = os.path.join(MAP_OUTPUT_DIR, f"Lag{lag}.pdf")

            with open(out_path, "wb") as f:
                writer.write(f)

            print(f"Written: {out_path}")


if __name__ == "__main__":
    main()
