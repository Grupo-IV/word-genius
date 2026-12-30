"""Carregamento e cache de letras e imagens.

Os tamanhos pedidos são lógicos (ecrã de 1280x720). As letras e as imagens
são criadas nos píxeis reais do monitor (ver ``ui/desenho.py``) e guardadas,
para não repetir trabalho em cada fotograma.
"""

from functools import lru_cache

import pygame

from jogo import config
from ui import desenho

_originais: dict[str, pygame.Surface] = {}


class Fonte:
    """Tipo de letra com medidas lógicas e desenho à escala do ecrã."""

    def __init__(self, ficheiro: str, tamanho: int):
        self._f = pygame.font.Font(str(config.LETRAS / ficheiro),
                                   max(6, desenho.px(tamanho)))

    def size(self, s) -> tuple[int, int]:
        w, h = self._f.size(str(s))
        return round(w / desenho.escala()), round(h / desenho.escala())

    def render(self, s, _suave, cor) -> desenho.Superficie:
        return desenho.Superficie(fis=self._f.render(str(s), True, cor))


@lru_cache(maxsize=None)
def fonte(ficheiro: str, tamanho: int) -> Fonte:
    return Fonte(ficheiro, tamanho)


@lru_cache(maxsize=800)
def texto(ficheiro: str, tamanho: int, s: str, cor: tuple) -> desenho.Superficie:
    return fonte(ficheiro, tamanho).render(s, True, cor)


def _original(nome: str) -> pygame.Surface:
    if nome not in _originais:
        _originais[nome] = pygame.image.load(str(config.IMAGENS / nome)).convert_alpha()
    return _originais[nome]


@lru_cache(maxsize=200)
def figura(nome: str, tamanho: tuple[int, int]) -> desenho.Superficie:
    """Imagem reduzida para ``tamanho`` (lógico)."""
    fis = pygame.transform.smoothscale(_original(nome),
                                       (desenho.px(tamanho[0]), desenho.px(tamanho[1])))
    return desenho.Superficie(tamanho, fis=fis)


@lru_cache(maxsize=300)
def icone(nome: str, tamanho: int, cor: tuple[int, int, int]) -> desenho.Superficie:
    """Devolve um ícone (PNG branco) escalado e pintado com ``cor``."""
    lado = desenho.px(tamanho)
    fis = pygame.transform.smoothscale(_original(f"{nome}.png"), (lado, lado))
    fis.fill((*cor, 255), special_flags=pygame.BLEND_RGBA_MULT)
    return desenho.Superficie((tamanho, tamanho), fis=fis)


@lru_cache(maxsize=24)
def imagem_cobrir_arredondada(nome: str, largura: int, altura: int, raio: int,
                              cantos: tuple | None = None) -> desenho.Superficie:
    """Imagem que cobre (largura x altura), cortada ao centro e arredondada."""
    base = _original(nome)
    w, h = desenho.px(largura), desenho.px(altura)
    esc = max(w / base.get_width(), h / base.get_height())
    grande = pygame.transform.smoothscale(
        base, (max(w, round(base.get_width() * esc)), max(h, round(base.get_height() * esc))))
    x, y = (grande.get_width() - w) // 2, (grande.get_height() - h) // 2
    fora = desenho.Superficie((largura, altura), fis=grande.subsurface((x, y, w, h)).copy())
    if raio or cantos:
        te, td, be, bd = cantos or (raio,) * 4
        mascara = desenho.Superficie((largura, altura))
        desenho.rect(mascara, (255, 255, 255), (0, 0, largura, altura),
                     border_top_left_radius=te, border_top_right_radius=td,
                     border_bottom_left_radius=be, border_bottom_right_radius=bd)
        fora.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return fora


@desenho.ao_mudar_escala
def limpar():
    for cache in (fonte, texto, figura, icone, imagem_cobrir_arredondada):
        cache.cache_clear()


def precarregar():
    """Lê as imagens uma a uma (usado pela abertura para não haver paragens)."""
    for caminho in sorted(config.IMAGENS.glob("*.png")):
        _original(caminho.name)
        yield caminho.name
