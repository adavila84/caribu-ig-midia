import os, math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from lib import *

OUT = '/home/claude/ig/out/34'
os.makedirs(OUT, exist_ok=True)
N = 6
CW = W * N
can = paper(CW, H, seed=34).convert('RGBA')

# ---- capa no papel, com polaroid grande
Image.open('lis_capa.jpg').crop((0,700,1080,1350)).save('lis_capa_clean.jpg',quality=95)
# ---- rota (cairo) atravessando todos os slides
pins = [(W + 175, 815), (2 * W + 175, 860), (3 * W + 175, 800), (4 * W + 175, 850)]
start = (930, 1185)
end = (5 * W + 120, 830)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, H)
cx = cairo.Context(surf)
pts = [start, (W - 40, 900)] + pins + [end]


def path(ctx):
    ctx.move_to(*pts[0])
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]; x1, y1 = pts[i]
        dx = (x1 - x0) * 0.5
        ctx.curve_to(x0 + dx, y0 + (40 if i % 2 else -40), x1 - dx, y1 + (-40 if i % 2 else 40), x1, y1)


cx.set_line_cap(cairo.LINE_CAP_ROUND)
path(cx); cx.set_source_rgb(LAR2[0] / 255, LAR2[1] / 255, LAR2[2] / 255); cx.set_line_width(7)
cx.set_dash([26, 16]); cx.stroke()
buf = np.ndarray((H, CW, 4), np.uint8, surf.get_data())
rgba = buf[:, :, [2, 1, 0, 3]].copy()
# un-premultiply
a = rgba[:, :, 3:4].astype(np.float32)
rgba[:, :, :3] = np.where(a > 0, (rgba[:, :, :3].astype(np.float32) * 255 / np.maximum(a, 1)).clip(0, 255), 0).astype(np.uint8)
route = Image.fromarray(rgba, 'RGBA')
# a parte branca só aparece sobre a foto (slide 1)
route_np = np.array(route)
can.alpha_composite(route)

d = ImageDraw.Draw(can)

# ---- conteúdo da capa
pc0 = polaroid(Image.open('lis_capa_clean.jpg'), 860, 560, None, None, angle=3, bottom=30)
paste_shadowed(can, pc0, (95, 560), blur=22, opacity=0.33)
can.alpha_composite(tape(170, 50, angle=-6), (430, 540))
d = ImageDraw.Draw(can)
f4 = font('corm', 600, 600)
d.text((40, -120), '4', font=f4, fill=LAR)
fdias = font('corm', 118, 600)
d.text((370, 150), 'dias em', font=fdias, fill=GRA)
d.text((370, 270), 'Lisboa', font=fdias, fill=GRA)
tag = Image.new('RGBA', (430, 112), LAR2 + (255,))
td = ImageDraw.Draw(tag)
ft = font('cormi', 80, 600)
tw = td.textlength('sem pressa', font=ft)
td.text(((430 - tw) / 2, 4), 'sem pressa', font=ft, fill=(255, 253, 249))
tag = tag.rotate(-4, resample=Image.BICUBIC, expand=True)
paste_shadowed(can, tag, (560, 410), blur=12, opacity=0.3)
d = ImageDraw.Draw(can)
lg = logo(GRA, 46)
can.alpha_composite(lg, (70, 1262))
fa = font('mont', 24, 700)
spaced(d, (770, 1270), 'ARRASTE', fa, LAR2, 5)

# ---- dias
dias = [
    ('lis_alfama.jpg', 'Dia 1', 'Alfama e Graça', 'Comece no Miradouro da Senhora do Monte e desça a pé até a Sé, sem pressa. À noite, jantar com fado no bairro.', -3, 150, 'Alfama'),
    ('lis_belem.jpg', 'Dia 2', 'Belém', 'Mosteiro dos Jerónimos, Torre de Belém e o pastel de Belém. O Mosteiro fecha às segundas: deixe Belém para outro dia.', 2.5, 230, 'Torre de Belém'),
    ('lis_sintra.jpg', 'Dia 3', 'Sintra', 'Cerca de 40 minutos de trem saindo da estação do Rossio. Reserve o dia inteiro para os palácios e a serra.', -2, 50, 'Palácio da Pena'),
    ('lis_chiado.jpg', 'Dia 4', 'Chiado e Príncipe Real', 'Livrarias, lojas de bairro e um almoço longo. Deixe a tarde livre para voltar ao lugar de que mais gostou.', 3, 210, 'Chiado'),
]
fcap = font('cormi', 46, 600)
feb = font('mont', 26, 700)
fti = font('corm', 92, 600)
fbo = font('karla', 38, 400)
for i, (ph, eb, ti, bo, ang, px, cap) in enumerate(dias):
    ox = (i + 1) * W
    pol = polaroid(Image.open(ph), 700, 470, cap, fcap, angle=ang)
    py = 70 if i % 2 == 0 else 95
    paste_shadowed(can, pol, (ox + px, py))
    tp = tape(160, 48, angle=-ang * 3 + (8 if i % 2 else -8))
    can.alpha_composite(tp, (ox + px + pol.width // 2 - tp.width // 2, py - 22))
    # pino
    pc = pins[i]
    p = pin(i + 1, 38)
    can.alpha_composite(p, (int(pc[0] - p.width / 2), int(pc[1] - p.height / 2)))
    d = ImageDraw.Draw(can)
    tx = ox + 110
    spaced(d, (tx, 905), eb.upper(), feb, LAR2, 6)
    y = 945
    y = text_block(d, (tx, y), ti, fti, GRA, 880, lh=1.0)
    text_block(d, (tx, y + 22), bo, fbo, (70, 60, 52), 860, lh=1.38)

# adesivos extras
d = ImageDraw.Draw(can)
# Belém: etiqueta "fecha às segundas"
lab = Image.new('RGBA', (360, 74), LAR2 + (255,))
ld = ImageDraw.Draw(lab)
spaced(ld, (26, 22), 'FECHA ÀS SEGUNDAS', font('mont', 25, 800), (255, 253, 249), 3)
lab = lab.rotate(-6, resample=Image.BICUBIC, expand=True)
paste_shadowed(can, lab, (2 * W + 640, 450), blur=10, opacity=0.3)
# Sintra: bilhete de trem
tk = ticket(430, 190, (255, 253, 249, 255), notch=22, perf_x=120)
kd = ImageDraw.Draw(tk)
kd.rectangle([0, 0, 118, 190], fill=None)
fk = font('mont', 22, 700)
spaced(kd, (32, 40), 'TREM', fk, LAR2, 3)
kd.text((150, 30), 'Rossio → Sintra', font=font('corm', 44, 700), fill=GRA)
spaced(kd, (150, 100), 'CERCA DE 40 MIN', font('mont', 22, 600), (110, 98, 88), 3)
tk = tk.rotate(5, resample=Image.BICUBIC, expand=True)
paste_shadowed(can, tk, (3 * W + 620, 430), blur=14, opacity=0.3)
# rodapé dia 4
text_block(d, (4 * W + 110, 1262), 'Informações conferidas em 16/12/2026.', font('karla', 22, 400), (130, 118, 108), 860)

# ---- CTA
ox = 5 * W
big = ticket(860, 520, LAR + (255,), notch=34)
bd = ImageDraw.Draw(big)
text_block(bd, (90, 80), 'Quer este roteiro com hotel e transfers?', font('corm', 78, 600), GRA, 690, lh=1.05)
bd.line([(90, 300), (770, 300)], fill=GRA + (90,), width=2)
spaced(bd, (90, 340), 'MANDA NO DIRECT', font('mont', 26, 700), GRA, 6)
bd.text((88, 375), 'LISBOA', font=font('mont', 92, 800), fill=(255, 253, 249))
big = big.rotate(-3, resample=Image.BICUBIC, expand=True)
paste_shadowed(can, big, (ox + 100, 560), blur=22, opacity=0.32)
d = ImageDraw.Draw(can)
text_block(d, (ox + 110, 190), 'Salve para planejar', font('cormi', 70, 500), GRA, 860)
text_block(d, (ox + 110, 285), 'Dá para encaixar no começo ou no fim de uma viagem pela Europa.', font('karla', 36, 400), (70, 60, 52), 800, lh=1.38)
lg = logo(GRA, 46)
can.alpha_composite(lg, (ox + (W - lg.width) // 2, 1250))

# numeração discreta
for s in range(1, N):
    d.text((s * W + W - 120, 1290), f'{s + 1}/{N}', font=font('karla', 22, 500), fill=(160, 148, 138))

can = can.convert('RGB')
for s in range(N):
    can.crop((s * W, 0, (s + 1) * W, H)).save(f'{OUT}/{s + 1:02d}.jpg', quality=92)
can.resize((CW // 4, H // 4), Image.LANCZOS).save('/home/claude/ig/out/34_tira.jpg', quality=88)
print('ok')
