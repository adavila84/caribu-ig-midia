# Protótipo: estilo "objetos de viagem" (16/12/2026)

Feito pela Tech no chat do Caribu Tech, a pedido do Arthur, que achou as artes v2 do lote 1 "muito quadradas".
**É protótipo, não publicação.** Mesmos textos e fotos já aprovados da prévia v2. Falta aplicar no gerador (render.py do repo adavila84/instagram).

## Antes x depois
- Post 34: https://raw.githubusercontent.com/adavila84/caribu-ig-midia/main/prototipo/estilo-objetos/comparacao-34.jpg
- Post 36: https://raw.githubusercontent.com/adavila84/caribu-ig-midia/main/prototipo/estilo-objetos/comparacao-36.jpg
- Reel 35 (9 s, sem áudio): https://raw.githubusercontent.com/adavila84/caribu-ig-midia/main/prototipo/estilo-objetos/35/reel.mp4

Slides em 1080×1350: `34/01.jpg` a `34/06.jpg` e `36/01.jpg` a `36/07.jpg` (ex.: https://raw.githubusercontent.com/adavila84/caribu-ig-midia/main/prototipo/estilo-objetos/34/02.jpg).

## Por que o v2 ficou quadrado (diagnóstico)
1. Todo slide usa a mesma grade: etiqueta, título Cormorant e texto Karla no canto superior esquerdo.
2. Só retângulos: cartão branco com sombra e foto em faixa no topo. Cara de modelo de Canva.
3. Metade de baixo vazia em vários slides (32/3, 37/3, miolo do 34).
4. Nada se sobrepõe, nada é inclinado, nada atravessa de um slide para o outro.
5. Texto de apoio pequeno para o público de 40 a 70 anos.
6. Slide final grafite com logo grande, sempre igual (contra a regra do logo discreto).
7. Reels são fotos paradas com corte seco (o mesmo quadro fica uns 3 s parado).

O melhor elemento do v2 era a etiqueta de bagagem da capa do 36. O estilo novo parte dela.

## Regras do estilo novo
- **Kit de objetos de viagem** como linguagem da marca: polaroid inclinada 2–4° com fita, etiqueta de bagagem, bilhete (com recortes e picote), carimbo redondo, pino numerado, rota tracejada. Usar 2 ou 3 por slide, não todos.
- **Papel creme com textura leve** no lugar do creme chapado.
- **Carrossel contínuo** quando o post tem sequência (roteiro): uma rota atravessa os slides e cada parada tem pino.
- **Escala**: título 90–120 px, número de destaque 300+ px, corpo no mínimo 36–38 px (arte de 1080).
- **Algarismos alinhados** (lnum) no Cormorant: sem isso "10" vira "IO".
- **Ritmo de cor**: creme → foto → um slide laranja cheio no meio.
- **CTA dentro de um bilhete laranja** com a palavra-chave grande; logo pequeno; sem slide grafite.
- **Reel com movimento real**: polaroid entrando, título palavra a palavra, mapa com a rota sendo desenhada e foto de cada parada surgindo; trilha livre embutida no MP4.
- Continuam: sem preço, sem rosto sob texto, foto licenciada, sem IA como foto real, paleta e fontes da marca.

## Código do protótipo
`codigo/`: lib.py (componentes), p34.py, p36.py, r35.py (Pillow + cairocffi + ffmpeg). É referência, não produção:
- fotos recortadas da prévia v2 (no gerador, usar as originais licenciadas);
- logo recortado da arte (usar o arquivo original);
- mapa do Reel: Natural Earth 10m map subunits (domínio público), rota aproximada só ilustrativa;
- caminhos locais fixos (/home/claude/...).
