import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

F = '/home/claude/fonts/'
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
LAR = (245, 142, 30)
LAR2 = (241, 90, 37)
GRA = (42, 36, 32)
CRE = (251, 242, 233)
CRE2 = (243, 230, 214)
W, H = 1080, 1350


def font(kind, size, weight=None):
    path = {'corm': F + 'CormorantGaramond%5Bwght%5D.ttf',
            'cormi': F + 'CormorantGaramond-Italic%5Bwght%5D.ttf',
            'karla': F + 'Karla%5Bwght%5D.ttf',
            'mont': MONT}[kind]
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def paper(w, h, base=CRE, seed=1):
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w, 3), np.float32) + np.array(base, np.float32)
    n = rng.normal(0, 1, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
    n = np.array(Image.fromarray(((n * 20) + 128).clip(0, 255).astype('uint8')).resize((w, h), Image.BICUBIC)).astype(np.float32) - 128
    fine = rng.normal(0, 3.0, (h, w)).astype(np.float32)
    a += (n * 0.18 + fine)[:, :, None]
    return Image.fromarray(a.clip(0, 255).astype('uint8'))


def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, maxw, lh=1.3, tracking=0):
    x, y = xy
    for ln in wrap(draw, text, fnt, maxw):
        if tracking:
            cx = x
            for ch in ln:
                draw.text((cx, y), ch, font=fnt, fill=fill)
                cx += draw.textlength(ch, font=fnt) + tracking
        else:
            draw.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size * lh
    return y


def spaced(draw, xy, text, fnt, fill, tracking=4):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def shadow_of(img_rgba, blur=18, offset=(0, 14), opacity=0.28):
    a = img_rgba.split()[-1]
    pad = blur * 3
    sh = Image.new('L', (img_rgba.width + pad * 2, img_rgba.height + pad * 2), 0)
    sh.paste(a, (pad, pad))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * opacity))
    return sh, pad


def paste_shadowed(canvas, obj, xy, blur=18, offset=(0, 14), opacity=0.28):
    sh, pad = shadow_of(obj, blur, offset, opacity)
    black = Image.new('RGBA', sh.size, (30, 20, 10, 255))
    black.putalpha(sh)
    canvas.alpha_composite(black, (int(xy[0] - pad + offset[0]), int(xy[1] - pad + offset[1])))
    canvas.alpha_composite(obj, (int(xy[0]), int(xy[1])))


def polaroid(photo, pw, ph, caption=None, cap_font=None, angle=0, border=26, bottom=110):
    ph_img = ImageOps.fit(photo.convert('RGB'), (pw, ph), Image.LANCZOS)
    card = Image.new('RGBA', (pw + border * 2, ph + border + bottom), (255, 253, 249, 255))
    card.paste(ph_img, (border, border))
    if caption:
        d = ImageDraw.Draw(card)
        tw = d.textlength(caption, font=cap_font)
        d.text(((card.width - tw) / 2, ph + border + (bottom - cap_font.size) / 2 - 8), caption, font=cap_font, fill=GRA)
    if angle:
        card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    return card


def tape(w=150, h=46, angle=0, color=(240, 226, 200, 190)):
    t = Image.new('RGBA', (w, h), color)
    d = ImageDraw.Draw(t)
    for x in range(0, w, 9):
        d.line([(x, 0), (x, 3)], fill=(0, 0, 0, 0))
        d.line([(x + 4, h - 3), (x + 4, h)], fill=(0, 0, 0, 0))
    return t.rotate(angle, resample=Image.BICUBIC, expand=True)


def logo(color=GRA, height=56):
    a = Image.open('/home/claude/ig/src/logo_alpha.png')
    a = a.point(lambda v: 0 if v < 90 else min(255, int((v - 90) * 255 / 140)))
    a = a.resize((int(a.width * height / a.height), height), Image.LANCZOS)
    im = Image.new('RGBA', a.size, color + (255,))
    im.putalpha(a)
    return im


def ticket(w, h, fill, notch=26, perf_x=None):
    """bilhete com recortes semicirculares nas laterais e picote"""
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=fill)
    cy = h // 2
    d.ellipse([-notch, cy - notch, notch, cy + notch], fill=(0, 0, 0, 0))
    d.ellipse([w - notch, cy - notch, w + notch, cy + notch], fill=(0, 0, 0, 0))
    if perf_x:
        for y in range(18, h - 18, 22):
            d.ellipse([perf_x - 4, y, perf_x + 4, y + 8], fill=(0, 0, 0, 0))
    return t


def stamp(text_big, text_ring, r=150, color=LAR2, angle=-10, disk=(255, 250, 242, 235)):
    S = r * 2 + 20
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    if disk:
        d.ellipse([c - r, c - r, c + r, c + r], fill=disk)
    d.ellipse([c - r, c - r, c + r, c + r], outline=color + (255,), width=7)
    d.ellipse([c - r + 16, c - r + 16, c + r - 16, c + r - 16], outline=color + (255,), width=3)
    fb = font('corm', int(r * 0.6), 700)
    tw = d.textlength(text_big, font=fb, features=['lnum'])
    while tw > (r - 44) * 2:
        fb = font('corm', fb.size - 4, 700); tw = d.textlength(text_big, font=fb, features=['lnum'])
    bb = d.textbbox((0, 0), text_big, font=fb, features=['lnum'])
    d.text((c - tw / 2, c - (bb[3] + bb[1]) / 2 + 6), text_big, font=fb, fill=color + (255,), features=['lnum'])
    d.line([(c - r * 0.45, c + r * 0.42), (c + r * 0.45, c + r * 0.42)], fill=color + (255,), width=3)
    d.line([(c - r * 0.45, c - r * 0.36), (c + r * 0.45, c - r * 0.36)], fill=color + (255,), width=3)
    # texto em arco
    fr = font('mont', int(r * 0.13), 700)
    ring_r = r - 41
    total = sum(d.textlength(ch, font=fr) + 3 for ch in text_ring)
    ang = -math.pi / 2 - (total / ring_r) / 2
    for ch in text_ring:
        cw = d.textlength(ch, font=fr) + 3
        a = ang + (cw / 2) / ring_r
        g = Image.new('RGBA', (fr.size * 2, fr.size * 2), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((fr.size - (cw - 3) / 2, fr.size * 0.45), ch, font=fr, fill=color + (255,))
        g = g.rotate(-math.degrees(a + math.pi / 2), resample=Image.BICUBIC)
        im.alpha_composite(g, (int(c + ring_r * math.cos(a) - fr.size), int(c + ring_r * math.sin(a) - fr.size)))
        ang += cw / ring_r
    # textura de carimbo: falhas
    rng = np.random.default_rng(3)
    al = np.array(im.split()[-1]).astype(np.float32)
    holes = rng.random(al.shape) < 0.03
    al[holes] *= 0.2
    al = Image.fromarray(al.astype('uint8')).filter(ImageFilter.GaussianBlur(0.6))
    im.putalpha(al)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


def pin(n, r=34, fill=LAR2, active=True):
    S = r * 2 + 8
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if active:
        d.ellipse([4, 4, S - 4, S - 4], fill=fill + (255,), outline=(255, 253, 249, 255), width=5)
        col = (255, 253, 249, 255)
    else:
        d.ellipse([4, 4, S - 4, S - 4], fill=CRE + (255,), outline=fill + (255,), width=4)
        col = fill + (255,)
    f = font('corm', int(r * 1.2), 700)
    t = str(n)
    bb = d.textbbox((0, 0), t, font=f, features=['lnum'])
    d.text((S / 2 - (bb[2] + bb[0]) / 2, S / 2 - (bb[3] + bb[1]) / 2 - 2), t, font=f, fill=col, features=['lnum'])
    return im
