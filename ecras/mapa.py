"""Ecrã 4: Mapa."""

import math

import pygame

from ecras.base import Ecra
from ia import astar
from ui import componentes as c
from ui import recursos, tema

BX, BY = 28, 92        # origem do tabuleiro do mapa
LARG, ALT = 1224, 602

LEGENDA = [("L", "Luanda"), ("B", "Bengo"), ("N", "Cuanza-Norte"),
           ("S", "Cuanza-Sul"), ("M", "Malanje")]


class Mapa(Ecra):
    nav_ativo = "Mapa"

    def construir(self):
        self.board = pygame.Rect(BX, BY, LARG, ALT)
        self.partida = self.app.partida
        self.rota_kand = astar.caminho_kandengue(self.app.mapa)

    def _tela(self, no):
        x, y = self.app.mapa.pos(no)
        return (x + BX, y + BY)

    def _abertos(self):
        if self.partida.fim:
            return {}
        return self.app.mapa.vizinhos(self.partida.pos)

    def tratar_evento(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            for no in self._abertos():
                if math.dist(pos, self._tela(no)) <= 34:
                    self.app.entrar_paragem(no)
                    return
        super().tratar_evento(ev, pos)

    # -- Kandengue --
    def _pos_kandengue(self):
        e = self.partida.progresso_kandengue()
        rota = self.rota_kand
        sobre_no = True
        rx, ry = self._tela(self.app.mapa.chegada)
        for i in range(len(rota) - 1):
            a, b = rota[i], rota[i + 1]
            custo = self.app.mapa.custo(a, b)
            if e < custo:
                ax, ay = self._tela(a)
                bx, by = self._tela(b)
                rx = ax + (bx - ax) * e / custo
                ry = ay + (by - ay) * e / custo
                sobre_no = (e == 0)
                break
            e -= custo
        return int(rx), int(ry), sobre_no

    def desenhar(self, surf):
        fundo = recursos.imagem_cobrir_arredondada("mapa_fundo.png", LARG, ALT, 30)
        surf.blit(fundo, self.board.topleft)

        # ligações já feitas (vermelho) e abertas (preto)
        cam = self.partida.caminho
        for i in range(len(cam) - 1):
            pygame.draw.line(surf, tema.VERMELHO, self._tela(cam[i]),
                             self._tela(cam[i + 1]), 12)
        abertos = self._abertos()
        for no in abertos:
            pygame.draw.line(surf, tema.PRETO, self._tela(self.partida.pos),
                             self._tela(no), 10)

        c.texto(surf, "Escolhe o caminho", (BX + 26, BY + 20), tema.FREDOKA_BOLD, 28,
                tema.PRETO)

        # etiquetas de custo (uma por ligação)
        for a, vizinhos in self.app.mapa.ligacoes.items():
            for b, custo in vizinhos.items():
                ax, ay = self._tela(a)
                bx, by = self._tela(b)
                mx, my = (ax + bx) // 2, (ay + by) // 2
                pygame.draw.circle(surf, tema.BRANCO, (mx, my), 17)
                pygame.draw.circle(surf, tema.PRETO, (mx, my), 17, 3)
                c.texto(surf, custo, (mx, my), tema.FREDOKA_BOLD, 18, tema.PRETO,
                        ancora="center")

        # nós
        t = pygame.time.get_ticks() / 1000
        for no, p in self.app.mapa.paragens.items():
            sx, sy = self._tela(no)
            reg = tema.REGIOES[p["regiao"]]
            if no in abertos:
                raio = 40 + int(3 * (math.sin(t * 3) + 1))
                pygame.draw.circle(surf, tema.PRETO, (sx, sy), raio, 8)
            pygame.draw.circle(surf, reg["bg"], (sx, sy), 34)
            pygame.draw.circle(surf, tema.BRANCO, (sx, sy), 34, 5)
            ic = recursos.icone(reg["icone"], 36, reg["fg"])
            surf.blit(ic, ic.get_rect(center=(sx, sy)))
            if no in self.partida.caminho and no != self.partida.pos:
                badge = (sx - 20, sy - 20)
                pygame.draw.circle(surf, tema.BRANCO, badge, 14)
                chk = recursos.icone("ic_certo", 20, tema.VERDE)
                surf.blit(chk, chk.get_rect(center=badge))

        self._marcadores(surf)
        self._legenda(surf)

    def _marcadores(self, surf):
        # Tu (acima da paragem actual)
        tx, ty = self._tela(self.partida.pos)
        tu = pygame.transform.smoothscale(recursos.imagem("tu.png"), (44, 44))
        pilula = pygame.Rect(0, 0, 44, 26)
        pilula.center = (tx, ty - 96)
        pygame.draw.rect(surf, tema.VERMELHO, pilula, border_radius=13)
        c.texto(surf, "Tu", pilula.center, tema.NUNITO_BOLD, 17, tema.BRANCO,
                ancora="center")
        anel = tu.get_rect(center=(tx, ty - 64))
        pygame.draw.circle(surf, tema.BRANCO, anel.center, 25)
        surf.blit(tu, anel)

        # Kandengue
        rx, ry, sobre = self._pos_kandengue()
        desl = 62 if sobre else 44
        kand = pygame.transform.smoothscale(recursos.imagem("kandengue.png"), (44, 44))
        anel = kand.get_rect(center=(rx, ry + desl))
        pygame.draw.circle(surf, tema.BRANCO, anel.center, 25)
        surf.blit(kand, anel)
        pil = pygame.Rect(0, 0, recursos.fonte(tema.NUNITO_BOLD, 17).size("Kandengue")[0] + 24, 26)
        pil.center = (rx, anel.bottom + 16)
        pygame.draw.rect(surf, tema.PRETO, pil, border_radius=13)
        c.texto(surf, "Kandengue", pil.center, tema.NUNITO_BOLD, 17, tema.BRANCO,
                ancora="center")

    def _legenda(self, surf):
        fonte = recursos.fonte(tema.NUNITO_BOLD, 17)
        itens = [(info["nome"], info) for cod, info in
                 ((c_, tema.REGIOES[c_]) for c_, _n in LEGENDA)]
        larg = 20
        larguras = []
        for nome, _info in itens:
            w = 30 + 8 + fonte.size(nome)[0]
            larguras.append(w)
            larg += w + 22
        custo_w = 28 + 8 + fonte.size("Custo em turnos")[0]
        larg += custo_w + 20
        rect = pygame.Rect(0, 0, larg, 48)
        rect.bottomright = (self.board.right - 22, self.board.bottom - 16)
        pygame.draw.rect(surf, tema.BRANCO, rect, border_radius=24)
        x = rect.x + 20
        for (nome, info), w in zip(itens, larguras):
            pygame.draw.circle(surf, info["bg"], (x + 15, rect.centery), 15)
            ic = recursos.icone(info["icone"], 19, info["fg"])
            surf.blit(ic, ic.get_rect(center=(x + 15, rect.centery)))
            c.texto(surf, nome, (x + 30 + 8, rect.centery), tema.NUNITO_BOLD, 17,
                    tema.PRETO, ancora="midleft")
            x += w + 22
        pygame.draw.circle(surf, tema.PRETO, (x + 14, rect.centery), 14, 3)
        c.texto(surf, "1", (x + 14, rect.centery), tema.FREDOKA_BOLD, 16, tema.PRETO,
                ancora="center")
        c.texto(surf, "Custo em turnos", (x + 28 + 8, rect.centery), tema.NUNITO_BOLD,
                17, tema.PRETO, ancora="midleft")
