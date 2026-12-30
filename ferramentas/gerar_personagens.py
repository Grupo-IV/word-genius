"""Desenha as personagens e as cenas do jogo em ``recursos/imagens/``.

Personagens originais do Grupo 4, todas com o mesmo traço: cabeça redonda,
contorno escuro grosso e cara simples. Não faz parte do jogo e usa
dependências de desenvolvimento (resvg-py).

    python ferramentas/gerar_personagens.py
"""

import math
from pathlib import Path

import resvg_py

DESTINO = Path(__file__).resolve().parent.parent / "recursos" / "imagens"
TINTA = "#1B1411"
CABELO = "#2B1D18"
BRANCO, CREME = "#F6F1E7", "#FAF7F2"
VERMELHO, DOURADO, VERDE, AZUL, PRETO = "#C8102E", "#EAB308", "#1F6B4A", "#23697A", "#121212"
TRACO = f'stroke="{TINTA}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"'


# ---------------------------------------------------------------------------
# Peças
# ---------------------------------------------------------------------------
def forma(d, cor, extra=TRACO):
    return f'<path d="{d}" fill="{cor}" {extra}/>'


def linha(d, cor=TINTA, esp=4.5):
    return (f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{esp}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def circulo(x, y, r, cor, extra=TRACO):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{cor}" {extra}/>'


def membro(d, cor, esp):
    """Braço ou perna: linha grossa com contorno."""
    return linha(d, TINTA, esp + 9) + linha(d, cor, esp)


def grupo(conteudo, x=0, y=0, k=1.0, rodar=0):
    return f'<g transform="translate({x} {y}) scale({k}) rotate({rodar})">{conteudo}</g>'


def caracois(pontos, r, cor, brilho):
    """Cabelo encaracolado: círculos com contorno comum e um arco de luz."""
    s = "".join(f'<circle cx="{x}" cy="{y}" r="{r + 3.5}" fill="{TINTA}"/>' for x, y in pontos)
    s += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{cor}"/>' for x, y in pontos)
    return s + "".join(linha(f"M{x - r * .45} {y}a{r * .45} {r * .45} 0 0 1 {r * .8} {-r * .2}",
                             brilho, 2) for x, y in pontos)


def arco(raio_x, raio_y, de, ate, n, cy=0):
    """Pontos ao longo de uma elipse (graus; 270 é o cimo da cabeça)."""
    return [(round(raio_x * math.cos(math.radians(de + (ate - de) * i / (n - 1))), 1),
             round(cy + raio_y * math.sin(math.radians(de + (ate - de) * i / (n - 1))), 1))
            for i in range(n)]


# ---------------------------------------------------------------------------
# Cabeças (centro em 0,0; cerca de 42 de raio)
# ---------------------------------------------------------------------------
def base_cabeca(pele, orelha):
    return (circulo(-41, 4, 9, orelha) + circulo(41, 4, 9, orelha)
            + f'<ellipse cx="0" cy="0" rx="41" ry="39" fill="{pele}" {TRACO}/>')


def olhos(y=-1, sobrancelhas=TINTA):
    s = ""
    for x in (-15, 15):
        s += f'<ellipse cx="{x}" cy="{y}" rx="4.2" ry="6" fill="{TINTA}"/>'
        s += f'<circle cx="{x + 1.4}" cy="{y - 2.4}" r="1.6" fill="#FFFFFF"/>'
        s += linha(f"M{x - 6} {y - 13}Q{x} {y - 17} {x + 6} {y - 13}", sobrancelhas, 3)
    return s


def cara(bochecha, aberta=False, aro=None):
    s = (oculos(aro) if aro else "") + olhos()
    for x in (-26, 26):
        s += f'<ellipse cx="{x}" cy="12" rx="6" ry="4" fill="{bochecha}" fill-opacity=".55"/>'
    s += linha("M-4 8Q0 12 4 8", TINTA, 3)
    if aberta:
        return s + forma("M-14 17Q0 21 14 17Q11 32 0 32T-14 17Z", "#FFFFFF",
                         f'stroke="{TINTA}" stroke-width="3.2" stroke-linejoin="round"')
    return s + linha("M-15 18Q0 31 15 18", TINTA, 3.6)


def oculos(aro=TINTA):
    s = "".join(f'<circle cx="{x}" cy="-1" r="12" fill="#FFFFFF" fill-opacity=".28" '
                f'stroke="{aro}" stroke-width="3.4"/>' for x in (-15, 15))
    return s + linha("M-3 -2Q0 -4 3 -2M-27 -2L-39 -4M27 -2L39 -4", aro, 3.4)


def cabeca_kota():
    s = caracois(arco(39, 36, 185, 355, 11), 10, BRANCO, "#CFC5B4")
    s += base_cabeca("#7A4A2C", "#6A3F25")
    s += caracois(arco(31, 33, 212, 328, 8), 8, BRANCO, "#CFC5B4")
    s += caracois(arco(33, 31, 12, 168, 9, 8), 10, BRANCO, "#CFC5B4")
    s += f'<ellipse cx="0" cy="28" rx="27" ry="14" fill="{BRANCO}"/>'
    s += forma("M0 17Q-10 12 -22 21Q-10 27 0 21Q10 27 22 21Q10 12 0 17Z", BRANCO,
               'stroke="#CFC5B4" stroke-width="2" stroke-linejoin="round"')
    s += linha("M-8 29Q0 37 8 29", "#8E2F22", 4)
    s += oculos() + olhos(-1, BRANCO) + linha("M-4 9Q0 13 4 9", TINTA, 3)
    return s


def cabeca_kandengue():
    s = base_cabeca("#935C37", "#7F4D2C")
    s += caracois([(-39, -9), (-35, -18), (39, -9), (35, -18)], 7, CABELO, "#6B5243")
    s += forma("M-40 -14C-40 -58 40 -58 40 -14Q0 -25 -40 -14Z", DOURADO)
    s += linha("M0 -47Q-3 -34 0 -21", "#B78600", 3)
    s += forma("M6 -21Q34 -31 60 -20Q58 -9 40 -11Q22 -14 6 -12Z", VERMELHO)
    s += circulo(0, -47, 4, VERMELHO)
    return s + cara("#C8663F", aberta=True)


def cabeca_jogador(i):
    pele, orelha, boch = [("#8A5533", "#774728", "#C8663F"), ("#5E3922", "#51301C", "#9A4A35"),
                          ("#A66B43", "#935C37", "#D0714A"), ("#75472B", "#663C23", "#B3573B"),
                          ("#4F2F1D", "#452818", "#8C4030")][i]
    luz = "#6B5243"
    corpo = base_cabeca(pele, orelha)
    if i == 0:    # dois puxos altos
        puxo = [(0, 0), (-9, -5), (9, -5), (-7, 6), (7, 6), (0, -11)]
        s = "".join(caracois([(x + dx, -43 + dy) for dx, dy in puxo], 8, CABELO, luz)
                    for x in (-32, 32))
        s += corpo + forma("M-39 -10C-38 -48 38 -48 39 -10C26 -24 10 -28 0 -28S-26 -24 -39 -10Z",
                           CABELO)
        s += linha("M0 -39V-29", luz, 2.5) + circulo(-28, -33, 4.5, DOURADO)
        return s + circulo(28, -33, 4.5, DOURADO) + cara(boch)
    if i == 1:    # cabelo alto
        s = corpo + forma("M-39 -12L-41 -50Q-22 -62 0 -60T41 -50L39 -12Q30 -27 0 -27T-39 -12Z",
                          CABELO)
        return s + linha("M-27 -48Q-20 -52 -14 -48M2 -51Q9 -55 15 -50M-10 -38Q-4 -42 2 -38"
                         "M19 -39Q25 -43 30 -38", luz, 2.5) + cara(boch, aberta=True)
    if i == 2:    # tranças com contas
        s = ""
        for x, cor in ((-43, VERMELHO), (-34, DOURADO), (34, DOURADO), (43, VERMELHO)):
            s += membro(f"M{x * .85} -14Q{x * 1.12} 12 {x} 38", CABELO, 7)
            s += circulo(x, 41, 5, cor)
        s += corpo + forma("M-40 -4C-42 -52 42 -52 40 -4C34 -24 14 -29 0 -30S-34 -24 -40 -4Z",
                           CABELO)
        return s + linha("M-24 -37Q-29 -29 -30 -22M-9 -42L-11 -32M9 -42L11 -32M24 -37Q29 -29 30 -22",
                         luz, 2.5) + cara(boch)
    if i == 3:    # cabelo curto e óculos
        s = corpo + forma("M-39 -9C-42 -50 42 -50 39 -9L33 -20Q20 -27 0 -27T-33 -20Z", CABELO)
        return s + linha("M-18 -36Q-13 -40 -8 -36M6 -38Q11 -42 16 -37", luz, 2.5) + \
            cara(boch, aro="#8E0B20")
    s = forma("M-10 -46C-34 -74 -4 -78 2 -56C12 -78 38 -66 14 -44Z", VERMELHO)  # lenço
    s += corpo + forma("M-41 -6C-46 -58 46 -58 41 -6C28 -22 12 -26 0 -26S-28 -22 -41 -6Z",
                       VERMELHO)
    s += linha("M-36 -23Q0 -48 36 -23", DOURADO, 5)
    return s + circulo(-41, 16, 3.5, DOURADO) + circulo(41, 16, 3.5, DOURADO) + cara(boch)


ROUPA = [(VERMELHO, "#F6DC8A"), (AZUL, "#F3D3BE"), (DOURADO, "#CFE3DD"),
         (VERDE, "#F1E1BF"), (PRETO, "#F2C9C4")]


# ---------------------------------------------------------------------------
# Corpos inteiros (pés em y = 0)
# ---------------------------------------------------------------------------
def sombra(larg):
    return f'<ellipse cx="0" cy="3" rx="{larg}" ry="9" fill="#0F2E22" fill-opacity=".35"/>'


def sapato(x, cor=PRETO, lado=1):
    return forma(f"M{x - 9 * lado} 0V-11H{x + 5 * lado}Q{x + 18 * lado} -9 {x + 18 * lado} 0Z", cor)


def corpo_kota():
    pele = "#7A4A2C"
    s = sombra(58) + membro("M-15 -30V-10M15 -30V-10", pele, 11)
    s += sapato(-16, "#5B3A20", -1) + sapato(16, "#5B3A20")
    s += linha("M62 -122V-2", TINTA, 13) + linha("M62 -122V-2", "#7B5230", 5.5)
    s += forma("M-28 -118C-40 -84 -46 -52 -46 -26Q0 -16 46 -26C46 -52 40 -84 28 -118Z", AZUL)
    s += forma("M-45.500 -41Q0 -31 45.500 -41L46 -26Q0 -16 -46 -26Z", DOURADO)
    s += linha("M-34 -37L-28 -27L-22 -35M-10 -34L-4 -24L2 -34M14 -34L20 -25L26 -35", TINTA, 3)
    s += forma("M-13 -119L0 -92L13 -119Z", CREME)
    s += membro("M27 -106Q48 -98 60 -80", AZUL, 13) + circulo(62, -78, 8.5, pele)
    s += membro("M-27 -106Q-52 -90 -36 -68", AZUL, 13) + circulo(-33, -65, 8.5, pele)
    return s + grupo(cabeca_kota(), 0, -152)


def corpo_kandengue():
    pele = "#935C37"
    s = sombra(50) + forma("M-46 -88Q-46 -98 -34 -98H-16V-46H-36Q-46 -46 -46 -56Z", VERMELHO)
    s += membro("M-11 -34L-15 -10M12 -34L20 -10", pele, 11)
    s += sapato(-15, VERMELHO, -1) + sapato(20, VERMELHO)
    s += forma("M-25 -54H25L29 -26H5L0 -38L-5 -26H-29Z", PRETO)
    s += forma("M-26 -98C-29 -78 -28 -62 -26 -48H26C28 -62 29 -78 26 -98Q0 -108 -26 -98Z", VERDE)
    s += linha("M-15 -101V-49", TINTA, 6)
    s += membro("M24 -90Q46 -88 54 -118", VERDE, 12) + circulo(56, -125, 8.5, pele)
    s += membro("M-24 -90Q-46 -76 -26 -62", VERDE, 12) + circulo(-21, -61, 8, pele)
    return s + grupo(cabeca_kandengue(), 2, -136)


def corpo_jogador():
    pele = "#8A5533"
    s = sombra(46) + membro("M-10 -30L-13 -10M10 -30L13 -10", pele, 10)
    s += sapato(-14, PRETO, -1) + sapato(14)
    s += forma("M-22 -96C-28 -66 -34 -44 -36 -28Q0 -20 36 -28C34 -44 28 -66 22 -96Q0 -104 -22 -96Z",
               VERMELHO)
    s += linha("M-32 -40Q0 -31 32 -40", DOURADO, 5)
    # mapa aberto nas mãos
    s += membro("M-21 -86Q-38 -72 -26 -62", VERMELHO, 11)
    s += membro("M21 -86Q38 -72 26 -62", VERMELHO, 11)
    s += forma("M-27 -76L-9 -71L9 -76L27 -71V-47L9 -52L-9 -47L-27 -52Z", CREME)
    s += linha("M-9 -70V-49M9 -75V-53", "#B9AB90", 2.5)
    s += linha("M-20 -60Q-8 -68 0 -60T20 -62", VERMELHO, 3)
    s += circulo(-28, -61, 7, pele) + circulo(28, -59, 7, pele)
    return s + grupo(cabeca_jogador(0), 0, -132)


# ---------------------------------------------------------------------------
# Cenários
# ---------------------------------------------------------------------------
def embondeiro(x, y, k):
    d = ("M-17 0C-11 -34 -13 -60 -22 -84C-38 -96 -58 -98 -72 -116C-54 -110 -38 -108 -24 -106"
         "C-26 -122 -34 -134 -42 -146C-26 -138 -14 -124 -8 -112C-2 -128 -4 -144 4 -160"
         "C10 -144 10 -128 8 -112C22 -118 38 -122 54 -138C44 -114 30 -98 18 -84C12 -58 12 -34 20 0Z")
    s = f'<path d="{d}" fill="#4A2F1C"/>'
    for cx, cy, r in ((-70, -120, 28), (-40, -150, 30), (6, -164, 34), (54, -142, 29)):
        s += f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * .42:.1f}" fill="#17483A"/>'
        s += (f'<ellipse cx="{cx - 4}" cy="{cy - 4}" rx="{r * .72:.1f}" ry="{r * .22:.1f}" '
              f'fill="#1F6B4A"/>')
    return grupo(s, x, y, k)


def pedra(x, y, w, h, cor, luz):
    """Uma das Pedras Negras de Pungo Andongo."""
    return (f'<path d="M{x} {y}C{x + w * .02} {y - h * .75} {x + w * .25} {y - h} {x + w * .52} '
            f'{y - h}S{x + w * .97} {y - h * .7} {x + w} {y}Z" fill="{cor}"/>'
            + linha(f"M{x + w * .24} {y - h * .38}Q{x + w * .27} {y - h * .7} {x + w * .43} "
                    f"{y - h * .84}", luz, w * .045))


def paisagem(w, h, horizonte, sol, pedras_x, caminho_x):
    """Fundo comum: céu quente, pedras, colinas e caminho."""
    y = horizonte
    s = ('<defs><linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#F0B64F"/><stop offset="1" stop-color="#F9E3B2"/>'
         f'</linearGradient></defs><rect width="{w}" height="{h}" fill="url(#ceu)"/>')
    sx, sy, sr = sol
    s += circulo(sx, sy, sr * 1.35, "#FFF3D2", 'fill-opacity=".35"')
    s += circulo(sx, sy, sr, "#FFF3D2", "")
    k = h / 456
    for dx, larg, alt, cor in ((-150, 130, 120, "#4A4138"), (120, 140, 135, "#332C26"),
                               (-50, 200, 195, "#1D1916")):
        s += pedra(pedras_x + dx * k, y + 26 * k, larg * k, alt * k, cor, "#6E6453")
    s += (f'<path d="M0 {y}C{w * .2} {y - 34 * k} {w * .42} {y - 14 * k} {w * .6} {y}S{w * .9} '
          f'{y - 20 * k} {w} {y - 6 * k}V{h}H0Z" fill="#B5622F"/>')
    s += (f'<path d="M0 {y + 34 * k}C{w * .25} {y - 6 * k} {w * .55} {y + 26 * k} {w} '
          f'{y + 14 * k}V{h}H0Z" fill="#7F9A4B"/>')
    s += (f'<path d="M0 {y + 92 * k}C{w * .3} {y + 56 * k} {w * .7} {y + 78 * k} {w} '
          f'{y + 84 * k}V{h}H0Z" fill="#1F6B4A"/>')
    cx = caminho_x
    s += (f'<path d="M{cx} {y + 18 * k}C{cx + 60 * k} {y + 48 * k} {cx - 150 * k} {y + 60 * k} '
          f'{cx - 90 * k} {y + 96 * k}C{cx - 40 * k} {y + 126 * k} {cx - 210 * k} {y + 160 * k} '
          f'{cx - 300 * k} {h}H{cx + 170 * k}C{cx + 150 * k} {y + 160 * k} {cx + 60 * k} '
          f'{y + 116 * k} {cx + 14 * k} {y + 90 * k}C{cx - 40 * k} {y + 60 * k} {cx + 90 * k} '
          f'{y + 46 * k} {cx + 12 * k} {y + 18 * k}Z" fill="#F3E3B8"/>')
    return s


def svg(w, h, conteudo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">{conteudo}</svg>')


def cena_abertura():
    s = paisagem(1280, 720, 440, (960, 230, 104), 905, 900)
    s += embondeiro(1190, 500, 1.5)
    s += grupo(corpo_kota(), 745, 668, 1.3)
    s += grupo(corpo_jogador(), 930, 684, 1.3)
    return svg(1280, 720, s + grupo(corpo_kandengue(), 1108, 668, 1.3))


def cena_inicio():
    s = paisagem(716, 456, 248, (560, 96, 46), 500, 390) + embondeiro(96, 306, 1.2)
    s += grupo(corpo_kota(), 218, 428, 1.12) + grupo(corpo_jogador(), 366, 438, 1.12)
    return svg(716, 456, s + grupo(corpo_kandengue(), 512, 428, 1.12))


def cena_fim(vitoria):
    s = paisagem(620, 540, 330, (110, 104, 48), 440, 330)
    s += linha("M196 440V244M444 440V244", TINTA, 17) + linha("M196 440V244M444 440V244", "#7B5230", 8)
    s += forma("M184 214H456V270H184Z", VERMELHO)
    s += "".join(f'<path d="M{x} 262L{x + 17} 224L{x + 34} 262Z" fill="{cor}"/>'
                 for x, cor in zip(range(192, 440, 43), [CREME, DOURADO] * 3))
    if vitoria:
        s += grupo(corpo_jogador(), 250, 506, 1.3) + grupo(corpo_kota(), 398, 500, 1.3)
    else:
        s += grupo(corpo_kandengue(), 320, 506, 1.45)
    return svg(620, 540, s)


def retrato(cabeca, roupa, fundo, k=0.93, y=62):
    """Retrato redondo de 120x120."""
    s = '<defs><clipPath id="r"><circle cx="60" cy="60" r="60"/></clipPath></defs>'
    s += f'<g clip-path="url(#r)"><rect width="120" height="120" fill="{fundo}"/>'
    s += forma("M14 130C14 104 36 97 60 97S106 104 106 130Z", roupa)
    return svg(120, 120, s + grupo(cabeca, 60, y, k) + "</g>")


def gravar(nome, desenho, largura):
    (DESTINO / nome).write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=desenho, width=largura)))
    print("  ->", nome)


def main():
    gravar("kota.png", retrato(cabeca_kota(), AZUL, "#F6DC8A"), 420)
    gravar("kandengue.png", retrato(cabeca_kandengue(), VERDE, "#CFE3DD"), 420)
    for i, (roupa, fundo) in enumerate(ROUPA):
        gravar(f"jogador_{i}.png", retrato(cabeca_jogador(i), roupa, fundo, 0.86, 67), 420)
    gravar("abertura_cena.png", cena_abertura(), 2560)
    gravar("inicio_cena.png", cena_inicio(), 2148)
    gravar("fim_vitoria.png", cena_fim(True), 1860)
    gravar("fim_derrota.png", cena_fim(False), 1860)


if __name__ == "__main__":
    main()
