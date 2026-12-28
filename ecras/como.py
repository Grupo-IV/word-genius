"""Ecrã 3: Como se joga."""

import pygame

from ecras.base import Ecra
from ui import componentes as c
from ui import recursos, tema

PASSOS = [
    ("1", "ic_caminho", tema.AMARELO_SUAVE, tema.DOURADO_TEXTO, None,
     "Escolhe o caminho"),
    ("2", "ic_cartoes", tema.ROSA_SUAVE, tema.VERMELHO_ESCURO, None,
     "Resolve o desafio"),
    ("3", None, None, None, "kota.png",
     "Se errares, perdes 1 turno e o Kota ajuda-te"),
    ("4", None, None, None, "kandengue.png",
     "Chega antes do Kandengue"),
]


class Como(Ecra):
    nav_ativo = None

    def construir(self):
        self.cartoes = []
        for i in range(4):
            self.cartoes.append(pygame.Rect(28 + i * (292 + 18), 222, 292, 340))
        self.botoes = [
            c.Botao((0, 608, 320, 66), "Entendi",
                    lambda: self.app.ir(self.app.anterior or "inicio"),
                    fundo=tema.VERMELHO, cor_texto=tema.BRANCO, raio=32, tamanho=24),
        ]
        self.botoes[0].rect.centerx = 640

    def desenhar(self, surf):
        c.texto(surf, "Como se joga", (640, 132), tema.FREDOKA_BOLD, 38, tema.PRETO,
                ancora="midtop")
        for rect, (num, ic, bg, fg, img, desc) in zip(self.cartoes, PASSOS):
            pygame.draw.rect(surf, tema.BRANCO, rect, border_radius=26)
            topo = (rect.x + 26, rect.y + 28)
            if img:
                figura = pygame.transform.smoothscale(recursos.imagem(img), (92, 92))
                surf.blit(figura, topo)
            else:
                sq = pygame.Rect(*topo, 92, 92)
                pygame.draw.rect(surf, bg, sq, border_radius=26)
                icone = recursos.icone(ic, 54, fg)
                surf.blit(icone, icone.get_rect(center=sq.center))
            c.texto(surf, num, (rect.right - 26, rect.y + 28), tema.FREDOKA_BOLD, 56,
                    tema.CINZA, ancora="topright")
            c.texto_multilinha(surf, desc, (rect.x + 26, rect.y + 28 + 92 + 22),
                               tema.FREDOKA_SEMI, 26, tema.PRETO, rect.width - 52,
                               entrelinha=1.25)
        for b in self.botoes:
            b.desenhar(surf)
