"""Compare control circle positions per code across courses; write report, CSVs and overlays.
usage: compare.py OUTDIR   (reads OUTDIR/controls.json from analyze.py)
"""
import sys, os, json, csv, collections, itertools
import numpy as np
import pymupdf

PT_MM = 25.4 / 72
TOL = 0.10        # pt (0.035 mm on paper): smaller differences are float noise from the PDF export / circle fit
SAME_PLACE = 6.0  # pt: further apart = a different place, not a shift
PURPLE = (0.81, 0.066, 0.55)
RED = (0.9, 0, 0)

out = sys.argv[1]
maps = json.load(open(os.path.join(out, 'controls.json')))

def groups():
    by = collections.defaultdict(list)
    for m in maps: by[(m['folder'], m['cls'])].append(m)
    g = {f"{f}/{c}": v for (f, c), v in sorted(by.items())}
    # classes printed on the same frame are also compared together (shared controls between classes)
    by_frame = collections.defaultdict(list)
    for m in maps: by_frame[(m['folder'], round(m['w']), round(m['h']))].append(m)
    for (f, w, h), v in by_frame.items():
        cl = sorted({m['cls'] for m in v})
        if len(cl) > 1: g[f"{f}/{'+'.join(cl)}"] = v
    return g

def frame_offsets(ms):
    """Base-map registration: offset of the largest blue area (lake) against the group median."""
    ref = [m['blue'][0] for m in ms if m['blue']]
    med = np.median(np.array(ref), 0)
    res = {}
    for m in ms:
        b = np.array(m['blue'][0]) if m['blue'] else med
        res[m['name']] = (float((b[0]+b[2])/2 - (med[0]+med[2])/2), float((b[1]+b[3])/2 - (med[1]+med[3])/2),
                          float(np.abs((b[2]-b[0]) - (med[2]-med[0])) + np.abs((b[3]-b[1]) - (med[3]-med[1]))))
    return res

def analyse(key, ms):
    fo = frame_offsets(ms)
    by_code = collections.defaultdict(list)
    for m in ms:
        fx, fy, _ = fo[m['name']]
        for c in m['controls']:
            if c['x'] is not None: by_code[c['code']].append((m['name'], c['order'], c['x'] - fx, c['y'] - fy))
    codes = {}
    for code, obs in by_code.items():
        pts = np.array([(x, y) for _, _, x, y in obs])
        # cluster into places
        lab = [-1] * len(obs); k = 0
        for i in range(len(obs)):
            if lab[i] >= 0: continue
            lab[i] = k
            for j in range(i+1, len(obs)):
                if lab[j] < 0 and np.hypot(*(pts[i]-pts[j])) < SAME_PLACE: lab[j] = k
            k += 1
        cnt = collections.Counter(lab); main = cnt.most_common(1)[0][0]
        ref = np.median(pts[[i for i in range(len(obs)) if lab[i] == main]], 0)
        rows = []
        for i, (name, order, x, y) in enumerate(obs):
            dx, dy = x - ref[0], y - ref[1]
            rows.append({'map': name, 'order': order, 'x': x, 'y': y, 'dx': dx, 'dy': dy, 'd': float(np.hypot(dx, dy)),
                         'place': lab[i], 'main': lab[i] == main})
        codes[code] = {'ref': ref.tolist(), 'rows': rows, 'places': k}
    # different codes on (almost) the same spot
    refs = [(c, v['ref']) for c, v in codes.items()]
    close = [(a, b, float(np.hypot(pa[0]-pb[0], pa[1]-pb[1]))) for (a, pa), (b, pb) in itertools.combinations(refs, 2)
             if np.hypot(pa[0]-pb[0], pa[1]-pb[1]) < SAME_PLACE]
    return {'frame': fo, 'codes': codes, 'close': close}

def mm(v): return v * PT_MM

def overlay(key, ms, res, path_pdf, path_png):
    w, h = ms[0]['w'], ms[0]['h']
    doc = pymupdf.open()
    legs = sorted({m['leg'] for m in ms}, key=lambda s: int(s) if s.isdigit() else 0)
    flagged = {c for c, v in res['codes'].items() if any(r['d'] > TOL for r in v['rows'])}

    def page_all(title, sel):
        pg = doc.new_page(width=w, height=h)
        sh = pg.new_shape()
        for m in sel:
            fx, fy, _ = res['frame'][m['name']]
            for c in m['controls']:
                if c['x'] is None: continue
                sh.draw_circle((c['x'] - fx, c['y'] - fy), m['R'])
        sh.finish(color=PURPLE, width=0.25); sh.commit()
        codes_here = {c['code'] for m in sel for c in m['controls'] if c['x'] is not None}
        for code in codes_here:
            ref = res['codes'][code]['ref']
            col = RED if code in flagged else (0.3, 0.3, 0.3)
            pg.insert_text((ref[0] + ms[0]['R'] + 2, ref[1] + 3), code, fontsize=7, color=col)
            if code in flagged:
                pg.draw_circle(ref, ms[0]['R'] * 1.8, color=RED, width=0.6)
        pg.insert_text((20, 30), title, fontsize=14)
        pg.insert_text((20, 46), f"{len(sel)} kartor, endast lila kontrollringar (0,25 pt linje). Röd ring = koden avviker mellan banorna (> {mm(TOL):.3f} mm).", fontsize=8)
        return pg

    first = page_all(f"{key}: alla banor", ms)
    for leg in legs:
        sel = [m for m in ms if m['leg'] == leg]
        page_all(f"{key}: sträcka {leg} ({', '.join(m['name'] for m in sel)})", sel)
    # zoomed insets for every flagged code
    colors = [(0.81, 0.066, 0.55), (0, 0.45, 0.8), (0, 0.6, 0.3), (0.9, 0.5, 0), (0.5, 0.2, 0.7), (0.6, 0.4, 0.2), (0, 0.6, 0.6), (0.85, 0, 0.2)]
    for code in sorted(flagged, key=lambda c: int(c)):
        v = res['codes'][code]
        rows = sorted(v['rows'], key=lambda r: (not r['main'], r['map']))
        pg = doc.new_page(width=595, height=842)
        pg.insert_text((40, 50), f"{key}: kod {code} – förstorad ×20 runt referenspunkten (median)", fontsize=13)
        Z = 20.0; cx, cy = 297, 330; ref = v['ref']
        R = ms[0]['R']
        # 1 mm grid on paper
        for i in range(-6, 7):
            g = i / PT_MM * Z * 0.1  # 0.1 mm steps
            pg.draw_line((cx + g, cy - 6/PT_MM*Z*0.1), (cx + g, cy + 6/PT_MM*Z*0.1), color=(0.85, 0.85, 0.85), width=0.3)
            pg.draw_line((cx - 6/PT_MM*Z*0.1, cy + g), (cx + 6/PT_MM*Z*0.1, cy + g), color=(0.85, 0.85, 0.85), width=0.3)
        pg.insert_text((cx - 6/PT_MM*Z*0.1, cy + 6/PT_MM*Z*0.1 + 12), "rutnät 0,1 mm på papperet", fontsize=7, color=(0.5, 0.5, 0.5))
        groups_xy = collections.defaultdict(list)
        for r in rows:
            if r['d'] < SAME_PLACE: groups_xy[(round(r['dx'], 2), round(r['dy'], 2))].append(r['map'])
        y = 520
        pg.insert_text((40, y), "Karta (ordning)   dx mm   dy mm   avstånd mm", fontsize=9); y += 14
        for n, ((dx, dy), names) in enumerate(sorted(groups_xy.items(), key=lambda t: -len(t[1]))):
            col = colors[n % len(colors)]
            px, py = cx + dx * Z, cy + dy * Z
            pg.draw_circle((px, py), 2.5, color=col, fill=col)
            # arc of the ring itself near the centre would be off-page at x20; draw the centre cross and a short arc
            pg.draw_line((px - 8, py), (px + 8, py), color=col, width=0.6)
            pg.draw_line((px, py - 8), (px, py + 8), color=col, width=0.6)
            orders = {r['map']: r['order'] for r in rows}
            txt = ', '.join(f"{nm}({orders[nm]})" for nm in sorted(names))
            for line in [txt[i:i+95] for i in range(0, len(txt), 95)] or ['']:
                pg.insert_text((40, y), line, fontsize=7.5, color=col); y += 10
            pg.insert_text((470, y - 10), f"{mm(dx):+.3f} {mm(dy):+.3f}  {mm(np.hypot(dx, dy)):.3f}", fontsize=7.5, color=col)
            y += 3
        far = [r for r in rows if r['d'] >= SAME_PLACE]
        if far:
            y += 6
            pg.insert_text((40, y), "På annan plats (> %.1f mm bort), troligen annan kontroll med samma kod:" % mm(SAME_PLACE), fontsize=8, color=RED); y += 11
            for r in far:
                pg.insert_text((40, y), f"{r['map']}({r['order']}): {mm(r['dx']):+.1f} / {mm(r['dy']):+.1f} mm", fontsize=7.5, color=RED); y += 10
    doc.save(path_pdf, garbage=3, deflate=True)
    first = doc[0]
    first.get_pixmap(dpi=200).save(path_png)

def main():
    G = groups()
    report = json.load(open(os.path.join(out, 'controls.json')))
    summary = {}
    allrows = []
    for key, ms in G.items():
        if len(ms) < 2: continue
        res = analyse(key, ms)
        summary[key] = res
        safe = key.replace('/', '_').replace('+', '')
        overlay(key, ms, res, os.path.join(out, f"overlay_{safe}.pdf"), os.path.join(out, f"overlay_{safe}.png"))
        for code, v in res['codes'].items():
            for r in v['rows']:
                allrows.append([key, code, r['map'], r['order'], f"{mm(r['x']):.3f}", f"{mm(r['y']):.3f}",
                                f"{mm(r['dx']):+.3f}", f"{mm(r['dy']):+.3f}", f"{mm(r['d']):.3f}", 'ja' if r['d'] > TOL else ''])
    with open(os.path.join(out, 'kontroller_alla.csv'), 'w', newline='') as f:
        wr = csv.writer(f, delimiter=';')
        wr.writerow(['grupp', 'kod', 'karta', 'ordning', 'x_mm', 'y_mm', 'dx_mm', 'dy_mm', 'avvikelse_mm', 'avviker'])
        wr.writerows(sorted(allrows, key=lambda r: (r[0], int(r[1]), r[2])))
    json.dump({k: {'frame': v['frame'], 'close': v['close'],
                   'codes': {c: {'ref': x['ref'], 'places': x['places'], 'rows': x['rows']} for c, x in v['codes'].items()}}
               for k, v in summary.items()}, open(os.path.join(out, 'summary.json'), 'w'), indent=1)

main()
