# 10mila Map Generator

Automated PDF generation system for creating orienteering relay team maps with custom overlays and barcodes.

## Overview

This system generates personalized map PDFs for relay teams (Swedish: "stafettlag"). Each team receives a multi-page PDF containing:
- **Page 1 (Front)**: Map with small overlay (team info + barcode)
- **Page 2 (Back)**: Large centered banner with team number and leg number

## Features

✅ **Batch Processing**: Generate PDFs for multiple teams from CSV
✅ **Multiple Configurations**: Support for different race categories (U, HD, etc.)
✅ **PDF Version Preservation**: Maintains PDF 1.7 compatibility
✅ **Barcode Integration**: Code39 barcodes for tracking
✅ **Customizable Layout**: All positions and sizes configurable via settings
✅ **CSV File Selection**: Interactive selection of input CSV files

## File Structure

```
map/
├── settings.py                    # Central configuration (paths, layout, fonts)
├── map_generator_optimized.py     # Main generation script
├── map_generator_genrep2027.py    # Genrep 2027 variant (no budskap, CSV as argument)
├── make_genrep2027.py             # Builds Genrep 2027 base maps (maps/genrep2027/)
├── flatten_pdfs.py                # Flatten source PDFs via Ghostscript
├── pdf_flattener_optimized.py     # PDF flattening utility
├── rotate_pdfs.py                 # Rotate PDFs utility
├── fonts/                         # Font directory (Geneva, Roboto, SFNSRounded)
├── budskap/                       # Back-page message (budskap) PDFs
├── maps*/                         # Source map PDFs (input, not in git)
├── out_maps*/                     # Generated PDFs (output, not in git)
├── gafflingar*.csv                # Team forking files (not in git)
├── legs_names.csv                 # Leg name labels
└── README.md
```

> **Note:** Input maps (`maps*`), generated output (`out_maps*`), team forking
> files (`gafflingar*`) and zip archives are excluded from git — see `.gitignore`.

## CSV File Format

### Team Configuration (gafflingar*.csv)

The CSV file defines which teams get which maps for each leg:

```csv
Lag,1,2,3,4,5,6
501,D101,D201,D301,D401,D501,D601
801,U101,U201,U301,U401
1001,U101,U201,U301,U401
```

**Columns:**
- `Lag`: Team number
- `1`, `2`, `3`, etc.: Leg numbers (column headers are leg identifiers)

**Values:**
- Map template names (e.g., `D101`, `U201`)
- Empty cells = no map for that leg

**Example Files:**
- `gafflingar_H_utan_str_4.csv` - Herrar (Men) category
- `gafflingar_D_utan_str_3.csv` - Damer (Women) category
- `gafflingar_U.csv` - Ungdom (Youth) category
- `gafflingar_genrep_D.csv` / `gafflingar_genrep_U.csv` - Genrep (rehearsal)

## Installation

### 1. Install Python

#### macOS
```bash
# Using Homebrew (recommended)
brew install python3

# Verify installation
python3 --version
```

#### Windows
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run the installer
3. ✅ **IMPORTANT:** Check "Add Python to PATH" during installation
4. Verify installation:
```cmd
python --version
```

### 2. Install Required Python Packages

#### Core Packages (Both Platforms)
```bash
# Install PDF generation and manipulation libraries
pip3 install reportlab pypdf

# Verify installation
pip3 list | grep -E "reportlab|pypdf"
```

**Expected output:**
```
pypdf          4.x.x
reportlab      4.x.x
```

### 3. Install Platform-Specific Packages

#### macOS - For Printing Support

**Install System Dependencies:**
```bash
# Install Poppler (PDF utilities)
brew install poppler

# Verify pdftops is installed
pdftops -v
```

**Install CUPS Python Bindings:**
```bash
# Install pycups for printer support
sudo pip3 install pycups

# Verify installation
pip3 list | grep pycups
```

**Check Available Printers:**
```bash
# List CUPS printer options
lpoptions -p _10_0_0_19 -l
```

#### Windows - For Printing Support

**Install Windows Print Support:**
```cmd
# Install pywin32 for Windows printing
pip install pywin32

# Verify installation
pip list | findstr pywin32
```

### 4. Verify Complete Installation

```bash
# List all installed packages
pip3 list

# Expected packages:
# - reportlab
# - pypdf
# - pycups (macOS only)
# - pywin32 (Windows only)
```

### System Requirements Summary

**Minimum Requirements:**
- Python 3.7+
- `reportlab` - PDF generation and barcode support
- `pypdf` - PDF manipulation and merging

**Optional Requirements (for printing):**
- **macOS:** `pycups`, `poppler`
- **Windows:** `pywin32`

## Usage

### 1. Generate Map PDFs

```bash
cd map
python3 map_generator_optimized.py
```

**Interactive Selection:**
```
=== Select Gafflingar CSV File ===

  1. gafflingar.csv
  2. gafflingar_HD.csv
  3. gafflingar_U.csv

Enter number (1-3): 2
✅ Selected: gafflingar_HD.csv

Processing Lag 501
Written: out_maps/Lag501.pdf
Processing Lag 801
Written: out_maps/Lag801.pdf
```

**Output:** `out_maps/Lag{team_number}.pdf`

Each PDF contains 2 pages per leg (front + back).

### 2. Generate Genrep 2027 Maps

```bash
# Build the Genrep 2027 base maps (one per course in the given CSVs)
python3 make_genrep2027.py gafflingar_genrep_D.csv gafflingar_genrep_U.csv

# Generate team PDFs (no budskap on the back page)
python3 map_generator_genrep2027.py gafflingar_genrep_D.csv
```

**Input:** `maps/genrep2027/` · **Output:** `out_maps_genrep2027/`

### 3. Flatten PDFs (Optional)

Flatten source PDFs to remove layers:

```bash
python3 flatten_pdfs.py          # Ghostscript-based
python3 pdf_flattener_optimized.py
```

**Input:** `maps/` directory
**Output:** `maps_flattened/` directory

## Configuration

All settings are in [`settings.py`](settings.py). Edit this file to customize layout, fonts, and positioning.

### Key Settings

#### Page Layout
```python
# Front page overlay (bottom-right)
FRONT_FONT_SIZE_PT = 12           # Text size
FRONT_BARCODE_X_FROM_RIGHT_MM = 10  # Barcode position from right edge
FRONT_BARCODE_Y_FROM_BOTTOM_MM = 10 # Barcode position from bottom edge
FRONT_TEXT_X_FROM_RIGHT_MM = 55   # Text position from right edge
FRONT_TEXT_Y_FROM_BOTTOM_MM = 10  # Text position from bottom edge
```

#### Back Page Banner
```python
BACK_FONT_SIZE_PT = 20            # Overlay text size
BANNER_FONT_SIZE_PT = 200         # Large banner text size
BANNER_FILL_GRAY = 0.5            # Banner text color (0.5 = 50% gray)
```

#### Barcode Settings
```python
FRONT_BARCODE_WIDTH_MM = 0.4      # Barcode bar width
FRONT_BARCODE_HEIGHT_MM = 4       # Barcode height
BACK_BARCODE_HEIGHT_MM = 12       # Back page barcode height
```

### Position System

All positions use **absolute positioning** from edges in millimeters:

- `X_FROM_RIGHT_MM`: Distance from right edge
- `Y_FROM_BOTTOM_MM`: Distance from bottom edge

**Example:**
```python
FRONT_TEXT_X_FROM_RIGHT_MM = 55   # Text is 55mm from right edge
FRONT_TEXT_Y_FROM_BOTTOM_MM = 10  # Text is 10mm from bottom edge
```

## Output Format

### Generated PDF Structure

**Lag501.pdf** (for team with 3 legs):
```
Page 1: Front - D101 map + small overlay
Page 2: Back  - Large banner "501 / Str. 1"
Page 3: Front - D201 map + small overlay
Page 4: Back  - Large banner "501 / Str. 2"
Page 5: Front - D301 map + small overlay
Page 6: Back  - Large banner "501 / Str. 3"
```

### Front Page Elements
- Background: Scaled source map PDF
- Bottom-right overlay:
  - Barcode (Code39)
  - Text: "Lag {team} - Str. {leg} - {map_code}"

### Back Page Elements
- White background
- Centered banner:
  - Row 1: Team number (e.g., "501")
  - Row 2: Leg label (e.g., "Str. 1")
- Bottom-right overlay:
  - Barcode (Code39)
  - Text: "Lag {team} - Str. {leg} - Bana {map_code}"
  - Timestamp: ISO-8601 format

## Customization Examples

### Change Text Size
```python
# settings.py
FRONT_FONT_SIZE_PT = 14  # Increase from 12 to 14
BACK_FONT_SIZE_PT = 24   # Increase from 20 to 24
```

### Move Barcode Position
```python
# Move barcode 5mm closer to edge
FRONT_BARCODE_X_FROM_RIGHT_MM = 5  # Was 10
```

### Change Banner Color
```python
BANNER_FILL_GRAY = 0.3  # Darker gray (0.0 = black, 1.0 = white)
```

## Troubleshooting

### Missing Source PDFs
```
WARNING: missing template maps_flattened/D101.pdf
```
**Solution:** Ensure all map templates referenced in CSV exist in `maps_flattened/`

### Import Errors
```
ImportError: cannot import name 'X' from 'settings'
```
**Solution:** Check that `settings.py` is in the same directory

### Font Issues
```
FileNotFoundError: fonts/Roboto-Medium.ttf
```
**Solution:** Ensure all fonts are in the `fonts/` directory

## Advanced Features

### PDF Version Preservation
The system preserves PDF 1.7 version from source PDFs:
```python
PRESERVE_PDF_VERSION = True  # In settings.py
```

### Custom Leg Suffix
Add suffix to relay leg display:
```python
EXTRA_LEG_SUFFIX = " - Y"  # Displays as "Str. 1 - Y"
```

### White Mask Control
Overlay masks can be toggled by commenting/uncommenting in the code.

## License

Internal use for 10mila orienteering event.

## Support

For issues or questions, contact the event organizer.
