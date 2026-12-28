"""Carregamento e cache de letras e imagens, e ajudas de desenho.

Tudo é desenhado numa superfície fixa de 1280x720; o ``main`` trata de
escalar para a janela sem deformar. Assim as medidas dos ecrãs são sempre
as mesmas e os cliques acertam no sítio certo em qualquer tamanho.
"""

import pygame

from jogo import config

_fontes: dict[tuple[str, int], pygame.font.Font] = {}
_imagens: dict[str, pygame.Surface] = {}
_icones: dict[tuple[str, int, tuple], pygame.Surface] = {}


def fonte(ficheiro: str, tamanho: int) -> pygame.font.Font:
    chave = (ficheiro, tamanho)
    if chave not in _fontes:
        _fontes[chave] = pygame.font.Font(str(config.LETRAS / ficheiro), tamanho)
    return _fontes[chave]


def imagem(nome: str) -> pygame.Surface:
    if nome not in _imagens:
        caminho = config.IMAGENS / nome
        _imagens[nome] = pygame.image.load(str(caminho)).convert_alpha()
    return _imagens[nome]


def icone(nome: str, tamanho: int, cor: tuple[int, int, int]) -> pygame.Surface:
    """Devolve um ícone (PNG branco) escalado e pintado com ``cor``."""
    chave = (nome, tamanho, tuple(cor))
    if chave not in _icones:
        base = imagem(nome if nome.endswith(".png") else f"{nome}.png")
        esc = pygame.transform.smoothscale(base, (tamanho, tamanho))
        pintado = esc.copy()
        pintado.fill((*cor, 255), special_flags=pygame.BLEND_RGBA_MULT)
        _icones[chave] = pintado
    return _icones[chave]


def cobrir(surf: pygame.Surface, largura: int, altura: int) -> pygame.Surface:
    """Escala a imagem para cobrir (largura x altura), cortando o excesso."""
    sw, sh = surf.get_size()
    escala = max(largura / sw, altura / sh)
    nw, nh = max(1, round(sw * escala)), max(1, round(sh * escala))
    grande = pygame.transform.smoothscale(surf, (nw, nh))
    x, y = (nw - largura) // 2, (nh - altura) // 2
    return grande.subsurface((x, y, largura, altura)).copy()


def arredondar(surf: pygame.Surface, raio: int, cantos: tuple | None = None) -> pygame.Surface:
    """Arredonda os cantos de uma superfície (devolve uma cópia com alfa)."""
    w, h = surf.get_size()
    mascara = pygame.Surface((w, h), pygame.SRCALPHA)
    if cantos is None:
        pygame.draw.rect(mascara, (255, 255, 255, 255), (0, 0, w, h), border_radius=raio)
    else:
        te, td, be, bd = cantos
        pygame.draw.rect(mascara, (255, 255, 255, 255), (0, 0, w, h),
                         border_top_left_radius=te, border_top_right_radius=td,
                         border_bottom_left_radius=be, border_bottom_right_radius=bd)
    fora = surf.convert_alpha()
    fora.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return fora


def imagem_cobrir_arredondada(nome: str, largura: int, altura: int, raio: int,
                              cantos: tuple | None = None) -> pygame.Surface:
    return arredondar(cobrir(imagem(nome), largura, altura), raio, cantos)
