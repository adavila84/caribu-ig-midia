import json, math, subprocess, os
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageOps
from lib import *

RW, RH, FPS = 1080, 1920, 30
DUR = 9.0
NF = int(DUR * FPS)
OUT = '/home/claude/ig/out/35'
os.makedirs(OUT, exist_ok=True)

# ---------- projeção
LON0, LON1, LAT0, LAT1 = -7.3, -1.3, 54.9, 58.75
k = math.cos(math.radians(57))
MX0, MY0, MW = 40, 420, 1000
sc = MW / ((LON1 - LON0) * k)
MH = (LAT1 - LAT0) * sc


def P(lat, lon):
    return (MX0 + (lon - LON0) * k * sc, MY0 + (LAT1 - lat) * sc)


def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3


def ease_io(t):
    t = max(0, min(1, t)); return 3 * t * t - 2 * t * t * t


def back(t):
    t = max(0, min(1, t)); c = 1.9
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def cairo_to_pil(surf, w, h):
    buf = np.ndarray((h, w, 4), np.uint8, surf.get_data()).copy()
    rgba = buf[:, :, [2, 1, 0, 3]]
    a = rgba[:, :, 3:4].astype(np.float32)
    rgba[:, :, :3] = np.where(a > 0, (rgba[:, :, :3] * 255.0 / np.maximum(a, 1)).clip(0, 255), 0).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


# ---------- mapa base (desenhado uma vez)
geo = json.load(open('mu.geojson'))
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, RW, RH)
cx = cairo.Context(surf)
for f in geo['features']:
    name = f['properties'].get('SUBUNIT')
    if name not in ('Scotland', 'England', 'Northern Ireland', 'Ireland', 'Isle of Man'):
        continue
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys:
        ring = poly[0]
        cx.new_path()
        for j, (lon, lat) in enumerate(ring):
            x, y = P(lat, lon)
            (cx.move_to if j == 0 else cx.line_to)(x, y)
        cx.close_path()
        if name == 'Scotland':
            cx.set_source_rgb(234 / 255, 219 / 255, 198 / 255)
        else:
            cx.set_source_rgb(242 / 255, 232 / 255, 218 / 255)
        cx.fill_preserve()
        cx.set_source_rgba(150 / 255, 125 / 255, 100 / 255, 0.55 if name == 'Scotland' else 0.25)
        cx.set_line_width(1.6)
        cx.stroke()
mapimg = cairo_to_pil(surf, RW, RH)

# ---------- rota (estrada aproximada, só ilustrativa)
wps = [(55.953, -3.189), (56.12, -3.94), (56.39, -4.62), (56.82, -5.11), (57.06, -4.79),
       (57.274, -5.516), (57.28, -5.71), (57.24, -5.91), (57.41, -6.19)]
pts = np.array([P(*w) for w in wps])


def catmull(p, n=40):
    p = np.vstack([p[0], p, p[-1]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-2])
    return np.array(out)


curve = catmull(pts)
seg = np.hypot(*np.diff(curve, axis=0).T)
cum = np.concatenate([[0], np.cumsum(seg)])
L = cum[-1]
# progresso em que a rota chega em cada parada
stops = {'edi': 0.0, 'eil': cum[40 * 5] / L, 'sky': 1.0}

# ---------- elementos
fcap = font('cormi', 40, 600)
pol_edi = polaroid(Image.open('sc_edi.jpg'), 330, 260, 'Edimburgo', fcap, angle=-4, border=16, bottom=70)
pol_eil = polaroid(Image.open('sc_eilean.jpg'), 330, 260, 'Eilean Donan', fcap, angle=3, border=16, bottom=70)
pol_sky = polaroid(Image.open('sc_skye.jpg'), 330, 260, 'Ilha de Skye', fcap, angle=-3, border=16, bottom=70)
hero = polaroid(Image.open('sc_skye.jpg'), 940, 740, None, None, angle=0, border=26, bottom=30)

bg = paper(RW, RH, seed=35).convert('RGBA')
words = ['Escócia', 'além de', 'Edimburgo']
fw = font('corm', 150, 600)
fsub = font('karla', 42, 500)
lg = logo(GRA, 46)

cta = ticket(900, 300, LAR + (255,), notch=30)
cd = ImageDraw.Draw(cta)
spaced(cd, (80, 70), 'QUER ESTE ROTEIRO? MANDA NO DIRECT', font('mont', 24, 700), GRA, 4)
cd.text((76, 115), 'ESCOCIA', font=font('mont', 110, 800), fill=(255, 253, 249))
cta = cta.rotate(-3, resample=Image.BICUBIC, expand=True)


def rot_scale(img, s, ang=0):
    if s <= 0.01:
        return None
    im = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    if ang:
        im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    return im


def center_paste(can, im, cxy, alpha=1.0):
    if im is None:
        return
    if alpha < 1:
        a = im.split()[-1].point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    can.alpha_composite(im, (int(cxy[0] - im.width / 2), int(cxy[1] - im.height / 2)))


def frame_A(t):
    """gancho: polaroid cai e título entra palavra a palavra"""
    can = bg.copy()
    # polaroid cai girando e assenta; zoom lento dentro da foto
    a = ease(t / 0.55)
    zoom = 1.0 + 0.06 * (t / 2.6)
    ph = ImageOps.fit(Image.open('sc_skye.jpg'), (int(940 / zoom), int(740 / zoom)), Image.LANCZOS, centering=(0.5, 0.4)).resize((940, 740), Image.BICUBIC)
    card = Image.new('RGBA', (992, 796), (255, 253, 249, 255)); card.paste(ph, (26, 26))
    ang = -2.5 + (1 - a) * 10
    im = rot_scale(card, 0.86 + 0.14 * a, ang)
    sh, pad = shadow_of(im, 26, opacity=0.33 * a)
    black = Image.new('RGBA', sh.size, (30, 20, 10, 255)); black.putalpha(sh)
    cy = 560 - (1 - a) * 260
    can.alpha_composite(black, (int(540 - im.width / 2 - pad), int(cy - im.height / 2 - pad + 18)))
    center_paste(can, im, (540, cy), alpha=min(1, a * 1.6))
    can.alpha_composite(tape(190, 54, angle=4), (445, int(cy - 420)))
    d = ImageDraw.Draw(can)
    spaced(d, (90, 1055), 'ROTEIRO CARIBU', font('mont', 28, 700), LAR2, 7)
    y = 1100
    for i, w in enumerate(words):
        tw = max(0, min(1, (t - 0.45 - i * 0.28) / 0.35))
        if tw > 0:
            e = ease(tw)
            lay = Image.new('RGBA', (RW, 200), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((84, 0), w, font=fw, fill=(LAR2 if i == 1 else GRA) + (255,))
            al = lay.split()[-1].point(lambda v: int(v * e)); lay.putalpha(al)
            can.alpha_composite(lay, (0, int(y + (1 - e) * 50)))
        y += 160
    ts = max(0, min(1, (t - 1.45) / 0.4))
    if ts > 0:
        lay = Image.new('RGBA', (RW, 80), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((92, 0), 'Das Highlands à Ilha de Skye', font=fsub, fill=(70, 60, 52, 255))
        lay.putalpha(lay.split()[-1].point(lambda v: int(v * ease(ts))))
        can.alpha_composite(lay, (0, 1600))
    can.alpha_composite(lg, (90, 1800))
    return can


route_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, RW, RH)


def frame_C(t):
    """mapa: rota desenhando, pinos e polaroids aparecendo"""
    can = bg.copy()
    can.alpha_composite(mapimg)
    d = ImageDraw.Draw(can)
    spaced(d, (90, 150), 'DE CARRO, SEM PRESSA', font('mont', 28, 700), LAR2, 7)
    d.text((84, 190), 'Edimburgo → Skye', font=font('corm', 112, 600), fill=GRA)
    prog = ease_io((t - 0.35) / 3.9)
    # rota
    cx = cairo.Context(route_surf)
    cx.set_operator(cairo.OPERATOR_CLEAR); cx.paint(); cx.set_operator(cairo.OPERATOR_OVER)
    n = np.searchsorted(cum, prog * L)
    if n > 1:
        cx.move_to(*curve[0])
        for p in curve[1:n]:
            cx.line_to(*p)
        cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
        cx.set_source_rgba(1, 1, 1, 0.9); cx.set_line_width(17); cx.stroke_preserve()
        cx.set_source_rgb(LAR2[0] / 255, LAR2[1] / 255, LAR2[2] / 255); cx.set_line_width(8); cx.stroke()
    can.alpha_composite(cairo_to_pil(route_surf, RW, RH))
    # carrinho na ponta (círculo)
    if 0 < prog < 1:
        hx, hy = curve[min(n, len(curve) - 1)]
        d = ImageDraw.Draw(can)
        d.ellipse([hx - 16, hy - 16, hx + 16, hy + 16], fill=(255, 253, 249), outline=LAR2, width=6)
    # paradas
    conf = [('edi', wps[0], pol_edi, (-300, 90), 1, 'Começo'),
            ('eil', wps[5], pol_eil, (330, 60), 2, 'Na estrada'),
            ('sky', wps[8], pol_sky, (230, -300), 3, 'O auge')]
    for key, ll, pol, off, num, _lab in conf:
        reach = stops[key]
        tt = (prog - reach) * 3.9 / 0.45 if prog >= reach - 1e-3 else -1
        if key == 'sky' and prog >= 0.999:
            tt = (t - 4.25) / 0.45
        if key == 'edi':
            tt = (t - 0.2) / 0.45
        if tt < 0:
            continue
        x, y = P(*ll)
        s = back(tt)
        center_paste(can, rot_scale(pin(num, 30), max(0.01, s)), (x, y))
        ps = back((tt - 0.25) / 0.9) if tt > 0.25 else 0
        if ps > 0:
            im = rot_scale(pol, ps)
            sh, pad = shadow_of(im, 14, opacity=0.3)
            black = Image.new('RGBA', sh.size, (30, 20, 10, 255)); black.putalpha(sh)
            px, py = x + off[0], y + off[1]
            can.alpha_composite(black, (int(px - im.width / 2 - pad), int(py - im.height / 2 - pad + 10)))
            center_paste(can, im, (px, py))
    # CTA
    tc = (t - 5.0) / 0.5
    if tc > 0:
        e = back(tc)
        center_paste(can, cta, (540, 1785 + (1 - e) * 400))
    return can


def frame(i):
    t = i / FPS
    TA, TB = 2.6, 3.0
    if t < TA:
        return frame_A(t)
    if t < TB:
        u = ease_io((t - TA) / (TB - TA))
        A = frame_A(TA - 0.001); C = frame_C(0)
        can = Image.new('RGBA', (RW, RH))
        off = int(u * RH)
        can.alpha_composite(A.crop((0, off, RW, RH)), (0, 0)) if off < RH else None
        can.alpha_composite(C.crop((0, 0, RW, off)), (0, RH - off)) if off > 0 else None
        return can
    return frame_C(t - TB)


ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{RW}x{RH}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{OUT}/reel_prototipo.mp4'],
                      stdin=subprocess.PIPE)
import sys
only = [int(a) for a in sys.argv[1:]]
for i in (only or range(NF)):
    im = frame(i).convert('RGB')
    if only:
        im.save(f'/home/claude/ig/out/r35_f{i}.jpg', quality=85)
    else:
        ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
print('ok')
