"""Gera as imagens PNG do jogo a partir dos desenhos SVG do protótipo.

Lê ``docs/prototipo/Jogo.dc.html``, extrai os SVG das personagens, paisagens,
logótipo e cena de viagem, e desenha-os em PNG com transparência para
``recursos/imagens/``. Os ícones da interface são gerados em branco, para
serem coloridos no jogo (BLEND_RGBA_MULT).

Uso:
    python ferramentas/gerar_imagens.py

Só é preciso correr quando se quer gerar as imagens outra vez. Não faz parte
do jogo e usa dependências de desenvolvimento (resvg-py).
"""

import re
import sys
from pathlib import Path

import resvg_py

RAIZ = Path(__file__).resolve().parent.parent
PROTOTIPO = RAIZ / "docs" / "prototipo" / "Jogo.dc.html"
DESTINO = RAIZ / "recursos" / "imagens"
XMLNS = 'xmlns="http://www.w3.org/2000/svg"'


def gravar(nome: str, svg: str, largura: int) -> None:
    png = bytes(resvg_py.svg_to_bytes(svg_string=svg, width=largura))
    (DESTINO / nome).write_bytes(png)
    print("  ->", nome, f"({largura}px)")


def blocos_svg(html: str) -> list[str]:
    return re.findall(r"<svg\b.*?</svg>", html, flags=re.DOTALL)


def escolher(blocos: list[str], *, contem: list[str]) -> str:
    for b in blocos:
        if all(s in b for s in contem):
            return b
    raise SystemExit(f"SVG não encontrado: {contem}")


def inner_e_viewbox(bloco: str) -> tuple[str, str]:
    vb = re.search(r'viewBox="([^"]+)"', bloco).group(1)
    inner = bloco[bloco.index(">") + 1 : bloco.rindex("</svg>")]
    return inner, vb


def circular(inner: str, vb: str, largura: int, nome: str) -> None:
    x, y, w, h = (float(v) for v in vb.split())
    cx, cy, r = x + w / 2, y + h / 2, min(w, h) / 2
    svg = (
        f'<svg {XMLNS} viewBox="{vb}" width="{w}" height="{h}">'
        f'<defs><clipPath id="c"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>'
        f'<g clip-path="url(#c)">{inner}</g></svg>'
    )
    gravar(nome, svg, largura)


def rectangular(inner: str, vb: str, largura: int, nome: str) -> None:
    _, _, w, h = (float(v) for v in vb.split())
    svg = f'<svg {XMLNS} viewBox="{vb}" width="{w}" height="{h}">{inner}</svg>'
    gravar(nome, svg, largura)


# Ícones de traço (viewBox 24) desenhados a branco, coloridos depois no jogo.
ICONES = {
    "luanda": ("M4 20V11H9V20M9 11V5H15V20M15 12H20V20M2.5 20H21.5", 2.4),
    "bengo": ("M9.5 21C11 17 11 14 9 11L5 8M14.5 21C13 17 13 14 15 11L19 8M12 12V5M3.5 7H7M17 7H20.5M9.5 4H14.5M7 21H17", 2.4),
    "norte": ("M5 19C4 10 9 4 20 4C20 15 14 20 5 19ZM4 21L14 10", 2.4),
    "sul": ("M3 7C6 4 9 4 12 7S18 10 21 7M3 13C6 10 9 10 12 13S18 16 21 13M3 19C6 16 9 16 12 19S18 22 21 19", 2.4),
    "malanje": ("M2.5 20L8 8L11.5 14L16 5L21.5 20Z", 2.4),
    "relogio": ("M12 2.5A9.5 9.5 0 1 0 12 21.5A9.5 9.5 0 1 0 12 2.5ZM12 7V12L15.5 14", 2.2),
    "definicoes": ("M12 8.5A3.5 3.5 0 1 0 12 15.5A3.5 3.5 0 1 0 12 8.5ZM10.5 3H13.5L14 5.5L16 6.4L18.2 5L20.2 7.2L18.7 9.3L19.4 11L21.5 11.5V13.5L19.2 14L18.4 15.8L19.7 18L17.6 20L15.5 18.6L13.8 19.3L13.3 21.5H10.5L10 19.2L8.3 18.5L6.2 19.8L4.2 17.7L5.6 15.6L4.9 14L2.5 13.5V10.7L4.9 10.2L5.6 8.5L4.3 6.4L6.3 4.3L8.4 5.7L10 5Z", 2.4),
    "mais": ("M12 5V19M5 12H19", 2.6),
    "certo": ("M4.5 12.5L10 18L20 6.5", 3.2),
    "errado": ("M6 6L18 18M18 6L6 18", 3.2),
    "ouvir": ("M3 9H7L12 5V19L7 15H3ZM16 9C17.5 10.5 17.5 13.5 16 15M18.5 6.5C21.5 9.5 21.5 14.5 18.5 17.5", 2.4),
    "musica": ("M9 18V5L20 3V16M9 18A3 3 0 1 1 6 15A3 3 0 0 1 9 18ZM20 16A3 3 0 1 1 17 13A3 3 0 0 1 20 16Z", 2.4),
    "pista": ("M9 18H15M10 21H14M8.5 15C3 11 6 3 12 3S21 11 15.5 15V18H8.5Z", 2.6),
    "dicionario": ("M4 4H10C11.5 4 12 5 12 6V20C12 19 11.5 18 10 18H4ZM20 4H14C12.5 4 12 5 12 6V20C12 19 12.5 18 14 18H20Z", 2.4),
    "progresso": ("M4 20H20M6 20V13H9V20M11 20V8H14V20M16 20V4H19V20", 2.4),
    "como": ("M12 2.5A9.5 9.5 0 1 0 12 21.5A9.5 9.5 0 1 0 12 2.5ZM9 9.5C9 5.5 15 5.5 15 9.5C15 12 12 12 12 14.5M12 17.5V17.6", 2.4),
    "lupa": ("M10.5 4A6.5 6.5 0 1 0 10.5 17A6.5 6.5 0 1 0 10.5 4ZM15.5 15.5L21 21", 2.8),
    "bandeira": ("M5 21V4H19L15.5 8.5L19 13H5", 2.6),
    "cadeado": ("M6 11H18V21H6ZM8.5 11V7.5C8.5 3 15.5 3 15.5 7.5V11", 2.4),
    "caminho": ("M5 20C5 12 19 15 19 6M5 20A2 2 0 1 0 5 19.9M16 7L19 3.5L22 7", 2.2),
    "cartoes": ("M4 7H14V20H4ZM8 7V4H19V17H14", 2.2),
}


def icone(nome: str, d: str, espessura: float, largura: int = 128) -> None:
    svg = (
        f'<svg {XMLNS} viewBox="0 0 24 24" width="24" height="24">'
        f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="{espessura}" '
        f'stroke-linejoin="round" stroke-linecap="round"/></svg>'
    )
    gravar(f"ic_{nome}.png", svg, largura)


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    html = PROTOTIPO.read_text(encoding="utf-8")
    blocos = blocos_svg(html)
    print("Personagens e cenas:")

    # Logótipo (desenha o próprio círculo preto; sem recorte).
    logo = escolher(blocos, contem=['viewBox="0 0 50 50"', "M10 13H40V33"])
    inner, vb = inner_e_viewbox(logo)
    rectangular(inner, vb, 150, "logo.png")

    # Avatares circulares.
    kota = escolher(blocos, contem=['viewBox="0 0 120 120"', 'aria-label="Kota"'])
    inner, vb = inner_e_viewbox(kota)
    circular(inner, vb, 360, "kota.png")

    kand = escolher(blocos, contem=['viewBox="0 0 120 120"', 'aria-label="Kandengue"'])
    inner, vb = inner_e_viewbox(kand)
    circular(inner, vb, 360, "kandengue.png")

    tu = escolher(blocos, contem=['viewBox="0 0 120 120"', "M60 20L72 48"])
    inner, vb = inner_e_viewbox(tu)
    circular(inner, vb, 180, "tu.png")

    # Cena da viagem (Início) e cenas do Fim.
    cena = escolher(blocos, contem=['viewBox="0 0 716 456"'])
    inner, vb = inner_e_viewbox(cena)
    rectangular(inner, vb, 1432, "inicio_cena.png")

    vit = escolher(blocos, contem=["O Kota em Malanje"])
    inner, vb = inner_e_viewbox(vit)
    rectangular(inner, vb, 1240, "fim_vitoria.png")

    der = escolher(blocos, contem=["O Kandengue em Malanje"])
    inner, vb = inner_e_viewbox(der)
    rectangular(inner, vb, 1240, "fim_derrota.png")

    # Paisagens das regiões (janela de entrada na paragem).
    print("Paisagens:")
    for reg, alvo in [("Luanda", "reg_luanda"), ("Bengo", "reg_bengo"),
                      ("Cuanza-Norte", "reg_norte"), ("Cuanza-Sul", "reg_sul"),
                      ("Malanje", "reg_malanje")]:
        b = escolher(blocos, contem=['viewBox="0 0 320 180"', f'aria-label="{reg}"'])
        inner, vb = inner_e_viewbox(b)
        rectangular(inner, vb, 960, f"{alvo}.png")

    # Fundo do mapa (terreno + ligações estáticas; as ligações dinâmicas são
    # desenhadas pelo jogo).
    mapa = escolher(blocos, contem=['viewBox="0 0 1224 602"'])
    inner, vb = inner_e_viewbox(mapa)
    inner = inner.replace("{{ dAberto }}", "M0 0").replace("{{ dFeito }}", "M0 0")
    rectangular(inner, vb, 1224, "mapa_fundo.png")

    # Estrela dos pontos (cor própria).
    estrela = ('M12 2.5L14.9 8.6L21.5 9.5L16.7 14.1L17.9 20.7L12 17.5'
               'L6.1 20.7L7.3 14.1L2.5 9.5L9.1 8.6Z')
    svg = (f'<svg {XMLNS} viewBox="0 0 24 24" width="24" height="24">'
           f'<path d="{estrela}" fill="#EAB308" stroke="#B78600" stroke-width="1.5" '
           f'stroke-linejoin="round" stroke-linecap="round"/></svg>')
    gravar("estrela.png", svg, 128)

    # Triângulo de "play" (preenchido, branco, colorido no jogo).
    svg = (f'<svg {XMLNS} viewBox="0 0 24 24" width="24" height="24">'
           f'<path d="M7 4L19 12L7 20Z" fill="#FFFFFF" stroke="#FFFFFF" '
           f'stroke-width="2.6" stroke-linejoin="round"/></svg>')
    gravar("ic_play.png", svg, 128)

    # Ícones de traço (brancos, coloridos no jogo).
    print("Ícones:")
    for nome, (d, esp) in ICONES.items():
        icone(nome, d, esp)

    print("Concluído. Imagens em", DESTINO)


if __name__ == "__main__":
    sys.exit(main())
