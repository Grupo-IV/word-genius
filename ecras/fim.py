"""Ecrã 12: Fim (vitória ou derrota)."""

import random

import pygame

from ecras.base import Ecra
from jogo import config
from ui import componentes as c
from ui import desenho, recursos, tema


class Fim(Ecra):
    nav_ativo = None

    def construir(self):
        cores = (tema.DOURADO, tema.VERMELHO, tema.VERDE, tema.BRANCO, tema.AZUL)
        self.t = 0.0
        self.papelinhos = [(random.randint(0, 1270), random.randint(-700, -10),
                            random.randint(130, 260), random.randint(7, 13),
                            random.choice(cores)) for _ in range(90)]
        self.ganhou = self.app.partida.ganhou
        self.img = pygame.Rect(28, 92, 1252 - 560 - 22 - 28, 602)
        self.painel = pygame.Rect(self.img.right + 22, 92, 560, 602)
        self.botoes = [
            c.Botao((self.painel.x + 48, self.painel.bottom - 48 - 70, 300, 70),
                    "Ver resultado", lambda: self.app.ir("resultado"),
                    fundo=tema.VERMELHO, cor_texto=tema.BRANCO, raio=32, tamanho=25),
        ]

    def actualizar(self, dt):
        self.t += dt

    def desenhar(self, surf):
        nome = "fim_vitoria.png" if self.ganhou else "fim_derrota.png"
        img = recursos.imagem_cobrir_arredondada(nome, self.img.width, self.img.height, 30)
        surf.blit(img, self.img.topleft)

        desenho.rect(surf, tema.BRANCO, self.painel, border_radius=26)
        x = self.painel.x + 48
        if self.ganhou:
            selo = (x + 46, self.painel.y + 100)
            desenho.circle(surf, tema.VERDE, selo, 46)
            ic = recursos.icone("ic_bandeira", 50, tema.BRANCO)
            surf.blit(ic, ic.get_rect(center=selo))
            y = c.texto_multilinha(surf, "Chegaste primeiro!", (x, selo[1] + 70),
                                   tema.FREDOKA_BOLD, 56, tema.PRETO, 464,
                                   entrelinha=1.15)
            chip_w = recursos.fonte(tema.FREDOKA_BOLD, 32).size("+20 pontos")[0] + 48
            chip = pygame.Rect(x, y + 20, chip_w, 56)
            desenho.rect(surf, tema.AMARELO_SUAVE, chip, border_radius=26)
            c.texto(surf, "+20 pontos", chip.center, tema.FREDOKA_BOLD, 32,
                    tema.DOURADO_TEXTO, ancora="center")
            if self.app.desbloqueou:
                nivel = self.app.partida.nivel + 1
                c.texto(surf, f"Abriste o nível {nivel}: {config.NIVEIS[nivel]['nome']}",
                        (x, chip.bottom + 36), tema.FREDOKA_SEMI, 25, tema.VERDE_TEXTO,
                        ancora="midleft")
        else:
            kand = recursos.figura("kandengue.png", (108, 108))
            surf.blit(kand, (x, self.painel.y + 92))
            c.texto_multilinha(surf, "O Kandengue chegou primeiro",
                               (x, self.painel.y + 92 + 108 + 30), tema.FREDOKA_BOLD,
                               52, tema.PRETO, 464, entrelinha=1.15)
        if self.ganhou and self.t < 12:
            for x, y, vel, lado, cor in self.papelinhos:
                py = y + vel * self.t
                if -20 < py < 720:
                    desenho.rect(surf, cor, (x, py, lado, lado * 1.4), border_radius=3)
        for b in self.botoes:
            b.desenhar(surf)
