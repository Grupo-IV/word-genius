"""Desenho nítido em qualquer resolução.

Os ecrãs trabalham sempre em coordenadas lógicas de 1280x720. Este módulo
converte-as para os píxeis reais do monitor, por isso textos, formas e
imagens são criados já no tamanho final, sem ampliar uma imagem pequena. As
curvas têm os contornos suavizados (desenhadas a 4x, reduzidas e guardadas).

``Superficie`` faz o papel de ``pygame.Surface`` e as funções deste módulo o
de ``pygame.draw``, com as mesmas assinaturas.
"""

from functools import lru_cache

import pygame

AA = 4            # sobre-amostragem das curvas
_escala = 1.0
_ao_mudar = []    # funções que limpam caches quando a escala muda


def escala() -> float:
    return _escala


def ao_mudar_escala(funcao):
    _ao_mudar.append(funcao)
    return funcao


def definir_escala(nova: float) -> None:
    global _escala
    if nova != _escala:
        _escala = nova
        for limpar in _ao_mudar:
            limpar()


def px(v: float) -> int:
    return round(v * _escala)


def _esp(v: float) -> int:
    return max(1, px(v)) if v else 0


class Superficie:
    """Superfície com tamanho lógico e píxeis reais à escala do ecrã."""

    __slots__ = ("fis", "w", "h")

    def __init__(self, tamanho=None, *, fis=None, opaca=False):
        if fis is None:
            self.w, self.h = tamanho
            fis = pygame.Surface((max(1, px(self.w)), max(1, px(self.h))),
                                 0 if opaca else pygame.SRCALPHA)
        elif tamanho is None:
            self.w, self.h = (round(v / _escala) for v in fis.get_size())
        else:
            self.w, self.h = tamanho
        self.fis = fis

    def get_size(self):
        return self.w, self.h

    def get_width(self):
        return self.w

    def get_height(self):
        return self.h

    def get_rect(self, **ancoras):
        r = pygame.Rect(0, 0, self.w, self.h)
        for nome, valor in ancoras.items():
            setattr(r, nome, valor)
        return r

    def fill(self, cor, rect=None, special_flags=0):
        self.fis.fill(cor, _rect(rect) if rect is not None else None, special_flags)

    def set_alpha(self, alfa):
        self.fis.set_alpha(alfa)

    def set_clip(self, rect=None):
        self.fis.set_clip(_rect(rect) if rect is not None else None)

    def blit(self, outra, destino=(0, 0), special_flags=0):
        x, y = (destino.x, destino.y) if isinstance(destino, pygame.Rect) else destino
        self.fis.blit(outra.fis, (px(x), px(y)), special_flags=special_flags)


def _rect(r) -> pygame.Rect:
    if not isinstance(r, (pygame.Rect, pygame.FRect)):
        r = pygame.FRect(r)
    x, y = px(r.x), px(r.y)
    return pygame.Rect(x, y, px(r.x + r.w) - x, px(r.y + r.h) - y)


# ---------------------------------------------------------------------------
# Peças suavizadas (em píxeis reais)
# ---------------------------------------------------------------------------
@ao_mudar_escala
def _limpar():
    _elipse_fis.cache_clear()
    _canto_inverso.cache_clear()
    _poligono_fis.cache_clear()


@lru_cache(maxsize=1500)
def _elipse_fis(w: int, h: int, cor: tuple, esp: int) -> pygame.Surface:
    grande = pygame.Surface((w * AA, h * AA), pygame.SRCALPHA)
    grande.fill((*cor[:3], 0))
    pygame.draw.ellipse(grande, cor, grande.get_rect())
    if esp and 2 * esp < min(w, h):
        pygame.draw.ellipse(grande, (*cor[:3], 0),
                            grande.get_rect().inflate(-2 * esp * AA, -2 * esp * AA))
    return pygame.transform.smoothscale(grande, (w, h))


@lru_cache(maxsize=32)
def _canto_inverso(r: int, cor: tuple) -> pygame.Surface:
    grande = pygame.Surface((2 * r * AA, 2 * r * AA), pygame.SRCALPHA)
    grande.fill(cor)
    pygame.draw.circle(grande, (*cor[:3], 0), (r * AA, r * AA), r * AA)
    return pygame.transform.smoothscale(grande, (2 * r, 2 * r))


@lru_cache(maxsize=400)
def _poligono_fis(pontos: tuple, w: int, h: int, cor: tuple) -> pygame.Surface:
    grande = pygame.Surface((w * AA, h * AA), pygame.SRCALPHA)
    grande.fill((*cor[:3], 0))
    pygame.draw.polygon(grande, cor, [(x * AA, y * AA) for x, y in pontos])
    return pygame.transform.smoothscale(grande, (w, h))


# ---------------------------------------------------------------------------
# Formas (coordenadas lógicas)
# ---------------------------------------------------------------------------
def rect(surf, cor, r, width=0, border_radius=0, *, border_top_left_radius=None,
         border_top_right_radius=None, border_bottom_left_radius=None,
         border_bottom_right_radius=None):
    alvo, r, cor = surf.fis, _rect(r), tuple(cor)
    if r.w <= 0 or r.h <= 0:
        return
    geral = border_radius
    particulares = (border_top_left_radius, border_top_right_radius,
                    border_bottom_left_radius, border_bottom_right_radius)
    maximo = min(r.w, r.h) // 2
    if any(v is not None for v in particulares):
        raios = [min(maximo, px(v or 0)) for v in particulares]
    else:
        raios = [min(maximo, px(geral))] * 4
    esp = _esp(width)
    te, td, be, bd = raios
    if esp:
        alvo.fill(cor, (r.x + te, r.y, r.w - te - td, esp))
        alvo.fill(cor, (r.x + be, r.bottom - esp, r.w - be - bd, esp))
        alvo.fill(cor, (r.x, r.y + te, esp, r.h - te - be))
        alvo.fill(cor, (r.right - esp, r.y + td, esp, r.h - td - bd))
    else:
        topo, base = max(te, td), max(be, bd)
        alvo.fill(cor, (r.x, r.y + topo, r.w, r.h - topo - base))
        alvo.fill(cor, (r.x + te, r.y, r.w - te - td, topo))
        alvo.fill(cor, (r.x + be, r.bottom - base, r.w - be - bd, base))
        for raio, x in ((te, r.x), (td, r.right - td)):
            alvo.fill(cor, (x, r.y + raio, raio, topo - raio))
        for raio, x in ((be, r.x), (bd, r.right - bd)):
            alvo.fill(cor, (x, r.bottom - base, raio, base - raio))
    for raio, x, y, qx, qy in ((te, r.x, r.y, 0, 0), (td, r.right - td, r.y, 1, 0),
                               (be, r.x, r.bottom - be, 0, 1),
                               (bd, r.right - bd, r.bottom - bd, 1, 1)):
        if raio:
            alvo.blit(_elipse_fis(2 * raio, 2 * raio, cor, esp), (x, y),
                      (qx * raio, qy * raio, raio, raio))


def circle(surf, cor, centro, raio, width=0):
    d = max(2, round(2 * raio * _escala))
    surf.fis.blit(_elipse_fis(d, d, tuple(cor), _esp(width)),
                  (round(centro[0] * _escala - d / 2), round(centro[1] * _escala - d / 2)))


def ellipse(surf, cor, r, width=0):
    r = _rect(r)
    surf.fis.blit(_elipse_fis(max(2, r.w), max(2, r.h), tuple(cor), _esp(width)), r)


def polygon(surf, cor, pontos):
    fis = [(x * _escala, y * _escala) for x, y in pontos]
    x0 = int(min(p[0] for p in fis))
    y0 = int(min(p[1] for p in fis))
    w = int(max(p[0] for p in fis)) - x0 + 2
    h = int(max(p[1] for p in fis)) - y0 + 2
    rel = tuple((round(x - x0, 2), round(y - y0, 2)) for x, y in fis)
    surf.fis.blit(_poligono_fis(rel, w, h, tuple(cor)), (x0, y0))


def line(surf, cor, a, b, width=1):
    """Linha suavizada, com as pontas redondas quando é grossa."""
    e = _escala
    pygame.draw.aaline(surf.fis, cor, (a[0] * e, a[1] * e), (b[0] * e, b[1] * e),
                       max(1, px(width)))
    if width >= 4:
        circle(surf, cor, a, width / 2)
        circle(surf, cor, b, width / 2)


def fita(fis, cor, pontos, largura):
    """Linha grossa e contínua por ``pontos`` (píxeis reais), sem falhas nas dobras."""
    raio = largura / 2
    esquerda, direita = [], []
    for i, (x, y) in enumerate(pontos):
        ax, ay = pontos[max(0, i - 1)]
        bx, by = pontos[min(len(pontos) - 1, i + 1)]
        comp = max(1e-6, ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5)
        nx, ny = -(by - ay) / comp * raio, (bx - ax) / comp * raio
        esquerda.append((x + nx, y + ny))
        direita.append((x - nx, y - ny))
    pygame.draw.polygon(fis, cor, esquerda + direita[::-1])
    for p in (pontos[0], pontos[-1]):
        pygame.draw.circle(fis, cor, p, raio)


def cantos(surf, r, raio, cor):
    """Pinta por fora dos cantos, para um conteúdo já desenhado parecer redondo."""
    r, raio = _rect(r), px(raio)
    peca = _canto_inverso(raio, tuple(cor))
    for x, y, qx, qy in ((r.x, r.y, 0, 0), (r.right - raio, r.y, 1, 0),
                         (r.x, r.bottom - raio, 0, 1),
                         (r.right - raio, r.bottom - raio, 1, 1)):
        surf.fis.blit(peca, (x, y), (qx * raio, qy * raio, raio, raio))


_veu: tuple | None = None


def veu(surf, cor, alfa: int):
    """Cobre a superfície toda com uma cor transparente."""
    global _veu
    if alfa <= 0:
        return
    if _veu is None or _veu[0] != (surf.fis.get_size(), tuple(cor[:3])):
        folha = pygame.Surface(surf.fis.get_size())
        folha.fill(cor[:3])
        _veu = ((surf.fis.get_size(), tuple(cor[:3])), folha)
    _veu[1].set_alpha(min(255, alfa))
    surf.fis.blit(_veu[1], (0, 0))
