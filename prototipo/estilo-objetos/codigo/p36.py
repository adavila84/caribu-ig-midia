import os, shutil
from PIL import Image, ImageDraw, ImageOps
from lib import *

OUT = '/home/claude/ig/out/36'
os.makedirs(OUT, exist_ok=True)
shutil.copy('tr_capa.jpg', f'{OUT}/01.jpg')  # capa da etiqueta continua: é a referência do estilo novo

dest = [
    ('tr_arequipa.jpg', '2º', '+183,91%', 'PERU', 'Arequipa', 'Cidade colonial de pedra branca e base para o Cânion do Colca.', -3, CRE),
    ('tr_alicante.jpg', '4º', '+175,11%', 'ESPANHA', 'Alicante', 'Mediterrâneo na Costa Blanca, fora do roteiro mais conhecido da Espanha.', 2.5, LAR),
    ('tr_hanoi.jpg', '9º', '+94,75%', 'VIETNÃ', 'Hanói', 'Porta de entrada para a baía de Ha Long e o norte do Vietnã.', -2, CRE),
    ('tr_bonito.jpg', '10º', '+63,46%', 'MATO GROSSO DO SUL', 'Bonito', 'Rios de água transparente para flutuação, sem sair do Brasil.', 3, CRE),
]
FOOT = 'CRESCIMENTO DAS BUSCAS · SKYSCANNER TRAVEL TRENDS 2027'
for i, (ph, pos, pct, pais, nome, desc, ang, bg) in enumerate(dest):
    s = i + 2
    can = paper(W, H, base=bg, seed=36 + i).convert('RGBA')
    d = ImageDraw.Draw(can)
    on_orange = bg == LAR
    ink = GRA
    accent = (255, 253, 249) if on_orange else LAR
    # posição gigante vazada, sangrando
    fpos = font('corm', 300, 700)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.text((60 if i % 2 == 0 else W - ld.textlength(pos, font=fpos, features=['lnum']) - 60, -70), pos, font=fpos,
            fill=accent + (255,), features=['lnum'])
    can.alpha_composite(lay)
    pol = polaroid(Image.open(ph), 800, 510, None, None, angle=ang, bottom=28)
    px = 150 if i % 2 == 0 else 110
    paste_shadowed(can, pol, (px, 270), blur=22, opacity=0.32)
    can.alpha_composite(tape(170, 50, angle=ang * 2 + 5), (px + pol.width // 2 - 85, 248))
    st = stamp(pct, 'CRESCIMENTO DAS BUSCAS', r=200, color=GRA if on_orange else LAR2, angle=-12 if i % 2 == 0 else 9)
    sx = W - st.width - 20 if i % 2 == 0 else 20
    paste_shadowed(can, st, (sx, 440), blur=10, offset=(0, 6), opacity=0.2)
    d = ImageDraw.Draw(can)
    spaced(d, (110, 935), pais, font('mont', 26, 700), GRA if on_orange else LAR2, 6)
    d.text((104, 965), nome, font=font('corm', 120, 600), fill=ink)
    text_block(d, (110, 1110), desc, font('karla', 38, 400), (60, 50, 44) if on_orange else (70, 60, 52), 860, lh=1.38)
    spaced(d, (110, 1280), FOOT, font('mont', 18, 600), (80, 64, 50) if on_orange else (150, 138, 128), 3)
    d.text((W - 120, 1276), f'{s}/7', font=font('karla', 22, 500), fill=(80, 64, 50) if on_orange else (160, 148, 138))
    can.convert('RGB').save(f'{OUT}/{s:02d}.jpg', quality=92)

# ---- 6: como ler, numa etiqueta de bagagem
can = paper(W, H, seed=46).convert('RGBA')
d = ImageDraw.Draw(can)
spaced(d, (110, 110), 'COMO LER A LISTA', font('mont', 26, 700), LAR2, 6)
text_block(d, (106, 150), 'Ranking de crescimento, não de volume', font('corm', 84, 600), GRA, 900, lh=1.0)
tw_, th_ = 820, 640
tag = Image.new('RGBA', (tw_, th_), (0, 0, 0, 0))
td = ImageDraw.Draw(tag)
c = 90
td.polygon([(c, 0), (tw_ - c, 0), (tw_, c), (tw_, th_), (0, th_), (0, c)], fill=(255, 253, 249, 255))
td.rectangle([0, th_ - 90, tw_, th_], fill=LAR + (255,))
td.ellipse([tw_ / 2 - 26, 34, tw_ / 2 + 26, 86], fill=(0, 0, 0, 0), outline=CRE2 + (255,), width=10)
items = [(True, 'Mede quanto cresceram as buscas por passagem'),
         (True, 'Mostra a posição no top 10 do relatório'),
         (False, 'Não mostra quantas pessoas viajaram')]
y = 140
fi = font('karla', 38, 500)
for ok, t in items:
    col = (46, 140, 87) if ok else LAR2
    td.ellipse([60, y + 4, 108, y + 52], fill=col + (255,))
    if ok:
        td.line([(72, y + 29), (82, y + 40), (98, y + 18)], fill=(255, 255, 255, 255), width=6)
    else:
        td.line([(74, y + 18), (94, y + 38)], fill=(255, 255, 255, 255), width=6)
        td.line([(94, y + 18), (74, y + 38)], fill=(255, 255, 255, 255), width=6)
    yy = text_block(td, (140, y), t, fi, GRA, 620, lh=1.3)
    y = max(yy, y + 60) + 40
spaced(td, (60, th_ - 60), 'SKYSCANNER TRAVEL TRENDS 2027', font('mont', 22, 700), GRA, 4)
tag = tag.rotate(3, resample=Image.BICUBIC, expand=True)
# barbante
d.line([(W / 2 + 60, 330), (W / 2 + 20, 480)], fill=(150, 120, 90), width=4)
paste_shadowed(can, tag, (120, 440), blur=22, opacity=0.3)
d = ImageDraw.Draw(can)
text_block(d, (110, 1205), 'Fonte: Skyscanner, relatório Travel Trends 2027, divulgado em 15/10/2026. Informações conferidas em 16/12/2026.', font('karla', 22, 400), (130, 118, 108), 860)
d.text((W - 120, 1276), '6/7', font=font('karla', 22, 500), fill=(160, 148, 138))
can.convert('RGB').save(f'{OUT}/06.jpg', quality=92)

# ---- 7: CTA no laranja
can = paper(W, H, base=LAR, seed=47).convert('RGBA')
d = ImageDraw.Draw(can)
text_block(d, (106, 200), 'Algum deles está nos seus planos?', font('corm', 120, 600), GRA, 860, lh=1.0)
tk = ticket(860, 380, (255, 253, 249, 255), notch=34)
kd = ImageDraw.Draw(tk)
spaced(kd, (90, 80), 'MANDA NO DIRECT', font('mont', 26, 700), LAR2, 6)
text_block(kd, (88, 130), 'o nome do destino', font('cormi', 96, 600), GRA, 700, lh=1.0)
tk = tk.rotate(-3, resample=Image.BICUBIC, expand=True)
paste_shadowed(can, tk, (90, 640), blur=22, opacity=0.3)
lg = logo(GRA, 46)
can.alpha_composite(lg, ((W - lg.width) // 2, 1250))
can.convert('RGB').save(f'{OUT}/07.jpg', quality=92)

ims = [Image.open(f'{OUT}/{k:02d}.jpg').resize((360, 450)) for k in range(1, 8)]
sh = Image.new('RGB', (360 * 7 + 48, 450), 'white')
for k, im in enumerate(ims):
    sh.paste(im, (k * 368, 0))
sh.save('/home/claude/ig/out/36_tira.jpg', quality=88)
print('ok')
