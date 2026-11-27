"""Pair circles with 'order-code' labels, compare positions per control code, write report + overlays.
usage: analyze.py all.json OUTDIR
"""
import sys, json, re, os, collections, statistics as st
import numpy as np
import pymupdf

PT_MM = 25.4 / 72
TOL = 0.10          # pt; same-code circles further apart than this are reported (0.035 mm on paper)
SAME_PLACE = 6.0    # pt; beyond this two circles with one code are "different places", not a shift

# OCAD glyph outlines (item kinds of the path) -> digit. Unknown shapes become '?' and are reported.
GLYPH = {'llcclccll': '1', 'llccccccccclcccccccccl': '2', 'lccccccclccccccclccccccccccccc': '3',
         'llllllllllllll': '4', 'lccccccccllllllccccccc': '5', 'lccccccccccccccccccccccccccc': '6',
         'lllccclcccl': '7', 'c' * 33: '8', 'c' * 24 + 'l' + 'c' * 9: '8',
         'l' + 'c' * 29: '9', 'l' + 'c' * 29 + 'l': '9', 'c' * 20: '0', 'c' * 33 + 'l': '8', 'l' + 'c' * 27 + 'l': '6', 'c' * 20 + 'l': '0'}

def decode(kinds, h):
    if h < 5: return '-'
    return GLYPH.get(kinds, '?')

def labels_of(glyphs):
    gl = sorted(glyphs, key=lambda g: g[1])
    groups = []
    for k, x0, y0, x1, y1 in gl:
        cy = (y0 + y1) / 2
        for grp in groups:
            gy0, gy1, gx1, gh = grp['y0'], grp['y1'], grp['x1'], grp['h']
            if gy0 - 1 < cy < gy1 + 1 and -1 < x0 - gx1 < (0.9 * gh if grp['g'][-1][4] - grp['g'][-1][2] < 5 else 0.45 * gh) and (y1 - y0 < 5 or abs(y1 - gy1) < 3):
                grp['g'].append((k, x0, y0, x1, y1)); grp['x1'] = x1
                if y1 - y0 >= 5: grp['y0'], grp['y1'] = min(gy0, y0), max(gy1, y1)
                break
        else:
            groups.append({'g': [(k, x0, y0, x1, y1)], 'x1': x1, 'y0': y0, 'y1': y1, 'h': max(y1 - y0, 8)})
    out = []
    for grp in groups:
        t = ''.join(decode(k, y1 - y0) for k, x0, y0, x1, y1 in grp['g'])
        r = (min(g[1] for g in grp['g']), min(g[2] for g in grp['g']), max(g[3] for g in grp['g']), max(g[4] for g in grp['g']))
        out.append((t, r, [g[0] for g in grp['g'] if decode(g[0], g[4] - g[2]) == '?']))
    return out

def pairs_in(t):
    """'10-92' -> [(10,'92')]; touching labels '10-9211-72' -> split where the next order number (n+1) starts."""
    parts = t.split('-')
    if len(parts) == 3:
        o1, mid, c2 = parts; nxt = str(int(o1) + 1) if o1.isdigit() else ''
        if nxt and mid.endswith(nxt) and len(mid) > len(nxt): return [(o1, mid[:-len(nxt)]), (nxt, c2)]
    return re.findall(r'(\d+)-(\d+)', t)

def dist_rect(r, x, y):
    dx = max(r[0] - x, 0, x - r[2]); dy = max(r[1] - y, 0, y - r[3])
    return np.hypot(dx, dy)

def name_of(path): return os.path.splitext(os.path.basename(path))[0]
def folder_of(path): return os.path.basename(os.path.dirname(os.path.abspath(path))) if '/' in path else 'maps'

def main(src, outdir):
    data = json.load(open(src))
    os.makedirs(outdir, exist_ok=True)
    unknown = collections.Counter()
    maps = []
    for m in data:
        if 'genrep' in m['file']: continue  # Håkan: inte genrep
        name, folder = name_of(m['file']), (os.path.dirname(m['file']) or 'maps')
        ocr = m['ocr']
        hdr = sorted(set(re.findall(r'\b[DHUG][0-9X]{3,4}\b', ocr)))
        scale = re.search(r'1:\s?(\d+)\s?(\d{3})', ocr)
        scale = int(scale.group(1) + scale.group(2)) if scale else None
        labs = labels_of(m['glyphs'])
        for _, _, u in labs: unknown.update(u)
        controls, used = [], set()
        circles = m['circles']
        from scipy.optimize import linear_sum_assignment
        items = [(int(o), code, t, r) for t, r, _ in labs for o, code in pairs_in(t)]
        # global label->circle assignment (labels sit up to ~7 radii away, nearest-first mismatches)
        if items and circles:
            cost = np.array([[dist_rect(r, c['x'], c['y']) for c in circles] for _, _, _, r in items])
            li, ci = linear_sum_assignment(cost)
            got = dict(zip(li, ci))
        else: got = {}
        for k, (order, code, t, r) in enumerate(items):
            if k not in got:
                controls.append({'order': order, 'code': code, 'x': None, 'y': None, 'note': f'label {t}: no circle left'}); continue
            i = got[k]; c = circles[i]; used.add(i)
            controls.append({'order': order, 'code': code, 'x': c['x'], 'y': c['y'], 'r': c['r'], 'rms': c['rms'],
                             'label_dist': float(cost[k, i])})
        free = [c for i, c in enumerate(circles) if i not in used]
        maps.append({'name': name, 'folder': folder, 'cls': name[0], 'leg': name[1:-2], 'fork': name[-2:],
                     'w': m['w'], 'h': m['h'], 'R': m['R'], 'blue': m['blue_ref'], 'header': hdr, 'scale': scale,
                     'controls': sorted(controls, key=lambda c: c['order']), 'unlabeled': free,
                     'labels_raw': [t for t, _, _ in labs]})
    json.dump(maps, open(os.path.join(outdir, 'controls.json'), 'w'), indent=1)
    return maps, unknown

if __name__ == '__main__':
    maps, unknown = main(sys.argv[1], sys.argv[2])
    print('unknown glyphs', unknown)
