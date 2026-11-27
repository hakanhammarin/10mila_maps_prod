"""Extract purple control circles + their 'order-code' labels from OCAD map PDFs (read-only).
usage: extract.py OUT.json file.pdf ...
"""
import sys, json, re, subprocess, os, tempfile
from multiprocessing import Pool
import numpy as np
import pymupdf

PURPLE = (0.81, 0.066, 0.55)
BLUE = (0.0, 0.542, 0.814)
def near(c, ref, tol=0.03): return bool(c) and len(c) == 3 and all(abs(a - b) < tol for a, b in zip(c, ref))

def bez(p0, p1, p2, p3, n=6):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.array([p.x, p.y]) for p in (p0, p1, p2, p3)]
    return (1-t)**3*P[0] + 3*(1-t)**2*t*P[1] + 3*(1-t)*t**2*P[2] + t**3*P[3]

def fit(pts):  # algebraic circle fit -> cx, cy, r, rms
    x, y = pts[:, 0], pts[:, 1]
    A = np.c_[2*x, 2*y, np.ones(len(x))]
    (cx, cy, c), *_ = np.linalg.lstsq(A, x*x + y*y, rcond=None)
    r = np.sqrt(c + cx*cx + cy*cy)
    return cx, cy, r, float(np.sqrt(np.mean((np.hypot(x-cx, y-cy) - r)**2)))

def ocr(img_path, psm):
    return subprocess.run(['tesseract', img_path, '-', '--psm', str(psm), '-c',
                           'tessedit_char_whitelist=0123456789-'], capture_output=True, text=True).stdout.strip()

def label_text(glyphs, cache, psm=10):
    key = tuple((''.join(i[0] for i in g['items']), round(g['rect'].x0 - glyphs[0]['rect'].x0, 1),
                 round(g['rect'].width, 1), round(g['rect'].height, 1)) for g in glyphs)
    if key in cache: return cache[key]
    x0 = min(g['rect'].x0 for g in glyphs); y0 = min(g['rect'].y0 for g in glyphs)
    x1 = max(g['rect'].x1 for g in glyphs); y1 = max(g['rect'].y1 for g in glyphs)
    pad = 10
    doc = pymupdf.open(); pg = doc.new_page(width=x1-x0+2*pad, height=y1-y0+2*pad)
    sh = pg.new_shape(); off = pymupdf.Point(pad - x0, pad - y0)
    for g in glyphs:
        for it in g['items']:
            if it[0] == 'l': sh.draw_line(it[1]+off, it[2]+off)
            elif it[0] == 'c': sh.draw_bezier(it[1]+off, it[2]+off, it[3]+off, it[4]+off)
            elif it[0] == 're': sh.draw_rect(it[1] + (off.x, off.y, off.x, off.y))
            elif it[0] == 'qu': sh.draw_quad(pymupdf.Quad(*(p+off for p in it[1])))
        sh.finish(fill=(0, 0, 0), color=None, even_odd=g.get('even_odd', False))
    sh.commit()
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f: p = f.name
    pg.get_pixmap(dpi=300).save(p)
    t = ocr(p, psm); os.unlink(p)
    cache[key] = t
    return t

def header_ocr(page):
    """Black print: find the course name (e.g. H101) on the description sheet."""
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f: p = f.name
    page.get_pixmap(dpi=250, colorspace=pymupdf.csGRAY).save(p)
    t = subprocess.run(['tesseract', p, '-', '--psm', '11'], capture_output=True, text=True).stdout
    os.unlink(p)
    return t

def process(path):
    doc = pymupdf.open(path); page = doc[0]
    dr = page.get_drawings()
    arcs, glyphs, blues = [], [], []
    for d in dr:
        if d['type'] in ('s', 'fs') and near(d.get('color'), PURPLE) and (d.get('width') or 0) >= 1:
            for it in d['items']:
                if it[0] == 'c':
                    b = bez(*it[1:5]); arcs.append(fit(b) + (d['width'], b))
        elif d['type'] == 'f' and near(d.get('fill'), PURPLE) and 1.2 < d['rect'].height < 30 and d['rect'].width < 30:
            glyphs.append(d)
        elif d['type'] == 'f' and near(d.get('fill'), BLUE):
            blues.append(d['rect'])
    # dominant control-circle radius = mode of clean arc radii
    good = [a for a in arcs if a[3] < 0.05 and 5 < a[2] < 20]
    R = float(np.median([a[2] for a in good if abs(a[2] - np.median([g[2] for g in good])) < 1.5])) if good else 10.6
    cand = [a for a in arcs if abs(a[2] - R) < 0.8 and a[3] < 0.3]
    clusters = []
    for a in cand:
        for c in clusters:
            if np.hypot(c[0][0]-a[0], c[0][1]-a[1]) < 2.5: c.append(a); break
        else: clusters.append([a])
    circles = []
    for cl in clusters:
        pts = np.vstack([a[5] for a in cl])
        cx, cy, r, rms = fit(pts)
        ang = np.degrees(np.arctan2(pts[:, 1]-cy, pts[:, 0]-cx))
        cover = len(set((ang // 10).astype(int)))*10
        if cover >= 150: circles.append({'x': float(cx), 'y': float(cy), 'r': float(r), 'rms': rms, 'n_arcs': len(cl), 'cover_deg': cover})
    glyph_list = [[''.join(i[0] for i in g['items']), g['rect'].x0, g['rect'].y0, g['rect'].x1, g['rect'].y1] for g in glyphs]
    big = sorted(blues, key=lambda r: -r.get_area())[:3]
    return {'file': path, 'R': R, 'w': page.rect.width, 'h': page.rect.height,
            'circles': circles, 'glyphs': glyph_list, 'blue_ref': [[r.x0, r.y0, r.x1, r.y1] for r in big],
            'ocr': header_ocr(page)}

if __name__ == '__main__':
    out, files = sys.argv[1], sys.argv[2:]
    with Pool(8) as p: res = p.map(process, files, chunksize=1)
    json.dump(res, open(out, 'w'), indent=1)
