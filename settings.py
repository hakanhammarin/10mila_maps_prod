#!/usr/bin/env python3
"""
Central configuration file for 10mila map generation scripts.
All configurable variables are defined here for easy maintenance.
"""

from pathlib import Path
from reportlab.lib.units import mm

# ==================== General Paths ====================
BASE_DIR = Path(__file__).parent
GAFFLINGAR_CSV = BASE_DIR / "gafflingar.csv"
LEGS_NAMES_CSV = BASE_DIR / "legs_names.csv"

# ==================== PDF Generation Settings ====================
# Input/Output directories for map generation
MAP_INPUT_DIR = BASE_DIR / "maps"
MAP_OUTPUT_DIR = BASE_DIR / "out_maps_20260323"

# PDF version preservation
PRESERVE_PDF_VERSION = True  # Preserve PDF version from source PDFs (e.g., PDF 1.7)

# ==================== Font Settings ====================
# Font directory and file paths
FONTS_DIR = BASE_DIR / "fonts"
FONT_GENEVA = FONTS_DIR / "Geneva.ttf"
FONT_SFNS_ROUNDED = FONTS_DIR / "SFNSRounded.ttf"
FONT_ROBOTO_MEDIUM = FONTS_DIR / "Roboto-Medium.ttf"
FONT_ROBOTO_REGULAR = FONTS_DIR / "Roboto-Regular.ttf"

# Font names (built-in Helvetica fonts)
FONT_SMALL = "Helvetica"
FONT_BIG = "Helvetica-Bold"

# ==================== Page Margins ====================
RIGHT_MARGIN_MM = 0
BOTTOM_MARGIN_MM = 0
RIGHT_MARGIN = RIGHT_MARGIN_MM * mm
BOTTOM_MARGIN = BOTTOM_MARGIN_MM * mm

# ==================== Small Overlay Settings (Front Page) ====================
# Front page small overlay (bottom-right corner)
FRONT_FONT_SIZE_PT = 12
FRONT_BARCODE_WIDTH_MM = 0.4
FRONT_BARCODE_HEIGHT_MM = 4
FRONT_BARCODE_WIDTH = FRONT_BARCODE_WIDTH_MM * mm
FRONT_BARCODE_HEIGHT = FRONT_BARCODE_HEIGHT_MM * mm
FRONT_BARCODE_CHECKSUM = False

# Front overlay positioning (absolute from edges in mm)
FRONT_BARCODE_X_FROM_RIGHT_MM = 10  # barcode distance from right edge
FRONT_BARCODE_Y_FROM_BOTTOM_MM = 10  # barcode distance from bottom edge
FRONT_TEXT_X_FROM_RIGHT_MM = 55     # text distance from right edge
FRONT_TEXT_Y_FROM_BOTTOM_MM = 10    # text distance from bottom edge (barcode height + gap)

# ==================== Small Overlay Settings (Back Page) ====================
# Back page small overlay (bottom-right corner)
BACK_FONT_SIZE_PT = 20
BACK_BARCODE_WIDTH_MM = 0.4
BACK_BARCODE_HEIGHT_MM = 12
BACK_BARCODE_WIDTH = BACK_BARCODE_WIDTH_MM * mm
BACK_BARCODE_HEIGHT = BACK_BARCODE_HEIGHT_MM * mm
BACK_BARCODE_CHECKSUM = False

# Back overlay positioning (absolute from edges in mm)
BACK_BARCODE_X_FROM_RIGHT_MM = 16   # barcode distance from right edge
BACK_BARCODE_Y_FROM_BOTTOM_MM = 10  # barcode distance from bottom edge (above the leg bar)
BACK_TEXT_X_FROM_RIGHT_MM = 80      # text distance from right edge
BACK_TEXT_Y_FROM_BOTTOM_MM = 10     # text distance from bottom edge (above the leg bar)

# Timestamp settings
TIMESTAMP_FONT_SIZE_PT = 10
TIMESTAMP_X_FROM_RIGHT_MM = 200     # timestamp distance from right edge
TIMESTAMP_Y_FROM_BOTTOM_MM = 10    # timestamp distance from bottom edge (above the leg bar)

# ==================== Leg Bar Settings (Back Page) ====================
# Grey rectangle on the bottom edge of the back page, in slot <leg> of N equal
# slots from the left. A team's maps stacked in leg order show one unbroken bar.
LEG_BAR_SLOTS = {"H": 10, "D": 7, "U": 4}  # slots across the page, by first letter of the course code
LEG_BAR_HEIGHT_MM = 4
LEG_BAR_Y_FROM_BOTTOM_MM = 5    # print-area margin
LEG_BAR_SIDE_MARGIN_MM = 5      # left and right margin; the slots share the width between them

# ==================== Overlay Padding ====================
OVERLAY_PAD_X = 2  # horizontal padding around overlay
OVERLAY_PAD_Y = 2  # vertical padding around overlay

# ==================== Big Banner Settings (Back Page) ====================
# Banner font size and spacing
BANNER_FONT_SIZE_PT = 200
BANNER_LINE_GAP = 30  # space between rows
BANNER_PAD_X = 20  # horizontal padding around banner
BANNER_PAD_Y = 20  # vertical padding around banner

# Banner colors (RGB values 0-1)
BANNER_FILL_GRAY = 0.5  # 50% gray for text
MASK_FILL_COLOR_RGB = (1, 1, 1)  # white for background mask

# ==================== Budskap PDF Insert (Back Page) ====================
BUDSKAP_PDF = BASE_DIR / "budskap" / "budskap_landscape.pdf"
BUDSKAP_MARGIN_TOP_MM = 5   # margin from top edge
BUDSKAP_MARGIN_LEFT_MM = 30  # margin from left edge

# ==================== Extra Leg Suffix ====================
# Add suffix to relay leg display (e.g., " - Y" for extra runners)
EXTRA_LEG_SUFFIX = ""  # Empty string or " - Y"

# ==================== PDF Flattening Settings ====================
# Directories for PDF flattening
FLATTEN_INPUT_DIR = BASE_DIR / "maps"
FLATTEN_OUTPUT_DIR = BASE_DIR / "maps_flattened"

# Ghostscript settings
GS_DEVICE = "pdfwrite"
GS_PDF_SETTINGS = "/prepress"

# ==================== Helper Functions ====================
def mm_to_pt(mm_value):
    """Convert millimeters to points."""
    return mm_value * mm

def calculate_front_overlay_position(width, height, overlay_width, barcode_width):
    """Calculate position for front page barcode (absolute from edges)."""
    x_barcode = width - (FRONT_BARCODE_X_FROM_RIGHT_MM * mm) - barcode_width
    y_barcode = FRONT_BARCODE_Y_FROM_BOTTOM_MM * mm
    return x_barcode, y_barcode

def calculate_front_text_position(width, height, text_width, barcode_height):
    """Calculate position for front page text (absolute from edges)."""
    x_text = width - (FRONT_TEXT_X_FROM_RIGHT_MM * mm) - text_width
    y_text = FRONT_TEXT_Y_FROM_BOTTOM_MM * mm
    return x_text, y_text

def calculate_back_overlay_position(width, height, overlay_width, barcode_width):
    """Calculate position for back page barcode (absolute from edges)."""
    x_barcode = width - (BACK_BARCODE_X_FROM_RIGHT_MM * mm) - barcode_width
    y_barcode = BACK_BARCODE_Y_FROM_BOTTOM_MM * mm
    return x_barcode, y_barcode

def calculate_back_text_position(width, height, text_width, barcode_height):
    """Calculate position for back page text (absolute from edges)."""
    x_text = width - (BACK_TEXT_X_FROM_RIGHT_MM * mm) - text_width
    y_text = BACK_TEXT_Y_FROM_BOTTOM_MM * mm
    return x_text, y_text

def calculate_timestamp_position(width, height, ts_width, text_y):
    """Calculate position for timestamp (absolute from edges)."""
    x_ts = width - (TIMESTAMP_X_FROM_RIGHT_MM * mm) - ts_width
    y_ts = TIMESTAMP_Y_FROM_BOTTOM_MM * mm
    return x_ts, y_ts

def calculate_banner_position(width, height, row1_width, row2_width):
    """Calculate positions for centered banner."""
    total_h = BANNER_FONT_SIZE_PT * 2 + BANNER_LINE_GAP
    start_y = (height - total_h) / 2

    row1_y = start_y + BANNER_FONT_SIZE_PT
    row2_y = row1_y - BANNER_FONT_SIZE_PT - BANNER_LINE_GAP

    row1_x = (width - row1_width) / 2
    row2_x = (width - row2_width) / 2

    return row1_x, row1_y, row2_x, row2_y, start_y, total_h

def calculate_banner_mask(width, height, row1_width, row2_width, start_y, total_h):
    """Calculate dimensions for banner background mask."""
    banner_w = max(row1_width, row2_width) + BANNER_PAD_X * 2
    banner_h = total_h + BANNER_PAD_Y * 2
    banner_x = (width - banner_w) / 2
    banner_y = start_y - BANNER_PAD_Y

    return banner_x, banner_y, banner_w, banner_h

def calculate_leg_bar_rect(code, relay_leg, width):
    """Return (x, y, w, h) in points for this leg's bar slot, or None if no bar applies."""
    slots = LEG_BAR_SLOTS.get(code[:1].upper())
    if not slots or not relay_leg.isdigit() or not 1 <= int(relay_leg) <= slots:
        return None
    side = LEG_BAR_SIDE_MARGIN_MM * mm
    slot_w = (width - 2 * side) / slots
    return (side + (int(relay_leg) - 1) * slot_w, LEG_BAR_Y_FROM_BOTTOM_MM * mm,
            slot_w, LEG_BAR_HEIGHT_MM * mm)


if __name__ == "__main__":
    # Self-check: the leg bar slots tile the width between the side margins, in leg order.
    w = 320 * mm
    rects = [calculate_leg_bar_rect("H101", str(leg), w) for leg in range(1, 11)]
    assert abs(rects[0][0] - LEG_BAR_SIDE_MARGIN_MM * mm) < 1e-6
    assert all(abs(a[0] + a[2] - b[0]) < 1e-6 for a, b in zip(rects, rects[1:]))
    assert abs(rects[-1][0] + rects[-1][2] - (w - LEG_BAR_SIDE_MARGIN_MM * mm)) < 1e-6
    assert calculate_leg_bar_rect("H101", "11", w) is None
    assert calculate_leg_bar_rect("X101", "1", w) is None
    print("settings self-check OK")
