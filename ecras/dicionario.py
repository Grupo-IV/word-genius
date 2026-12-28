"""Ecrã 14: Dicionário (pesquisa e filtro por região)."""

import unicodedata

import pygame

from ecras.base import Ecra
from jogo import desafios
from ui import componentes as c
from ui import recursos, tema

FILTROS = ["B", "N", "S", "M"]  # sem Luanda (não tem desafios)
COLS = [(0.30, "Palavra"), (0.25, "Significado"), (0.22, "Plural"), (0.23, "Região")]


def sem_acentos(texto: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", texto)
                   if unicodedata.category(ch) != "Mn").lower()


class Dicionario(Ecra):
    nav_ativo = "Dicionário"

    def construir(self):
        self.palavras = desafios.carregar_palavras()
        self.campo = pygame.Rect(1252 - 420, 98, 420, 54)
        self.filtro_rects = []
        self.tabela = pygame.Rect(28, 236, 1224, 450)

    def _filtradas(self):
        hist = self.app.hist()
        q = sem_acentos(self.app.q.strip())
        out = []
        for w in self.palavras:
            if self.app.reg and self.app.reg not in w["regioes"]:
                continue
            desc = hist.descoberta(w["palavra"])
            if q:
                if not desc:
                    continue
                campos = [w["palavra"], w["significado"], w["plural"]]
                if not any(q in sem_acentos(t) for t in campos):
                    continue
            out.append((w, desc))
        return out

    def tratar_evento(self, ev, pos):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_BACKSPACE:
                self.app.q = self.app.q[:-1]
            elif ev.unicode and ev.unicode.isprintable():
                self.app.q += ev.unicode
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            for rect, cod in self.filtro_rects:
                if rect.collidepoint(pos):
                    self.app.reg = None if self.app.reg == cod else cod
        super().tratar_evento(ev, pos)

    def desenhar(self, surf):
        c.texto(surf, "Dicionário", (28, 120), tema.FREDOKA_BOLD, 34, tema.PRETO,
                ancora="midleft")
        # campo de pesquisa
        pygame.draw.rect(surf, tema.BRANCO, self.campo, border_radius=27)
        pygame.draw.rect(surf, tema.PRETO, self.campo, width=3, border_radius=27)
        lupa = recursos.icone("ic_lupa", 24, tema.PRETO)
        surf.blit(lupa, lupa.get_rect(midleft=(self.campo.x + 18, self.campo.centery)))
        texto = self.app.q or "Pesquisa"
        cor = tema.PRETO if self.app.q else tema.CINZA_CLARO
        c.texto(surf, texto, (self.campo.x + 54, self.campo.centery), tema.NUNITO_BOLD,
                20, cor, ancora="midleft")

        # filtros
        c.texto(surf, "Região", (28, 196), tema.FREDOKA_SEMI, 22, tema.PRETO,
                ancora="midleft")
        x = 120
        self.filtro_rects = []
        for cod in FILTROS:
            info = tema.REGIOES[cod]
            ativo = self.app.reg == cod
            nome = info["nome"]
            larg = 9 + 32 + 10 + recursos.fonte(tema.NUNITO_XBOLD, 18).size(nome)[0] + 18
            if ativo:
                larg += 26
            rect = pygame.Rect(x, 174, larg, 48)
            pygame.draw.rect(surf, tema.PRETO if ativo else tema.BRANCO, rect,
                             border_radius=24)
            dot = (rect.x + 9 + 16, rect.centery)
            pygame.draw.circle(surf, info["bg"], dot, 16)
            ic = recursos.icone(info["icone"], 20, info["fg"])
            surf.blit(ic, ic.get_rect(center=dot))
            c.texto(surf, nome, (rect.x + 9 + 32 + 10, rect.centery), tema.NUNITO_XBOLD,
                    18, tema.BRANCO if ativo else tema.PRETO, ancora="midleft")
            if ativo:
                xi = recursos.icone("ic_errado", 20, tema.BRANCO)
                surf.blit(xi, xi.get_rect(midright=(rect.right - 14, rect.centery)))
            self.filtro_rects.append((rect, cod))
            x += larg + 12

        self._tabela(surf)

    def _tabela(self, surf):
        t = self.tabela
        corpo = pygame.Surface(t.size, pygame.SRCALPHA)
        pygame.draw.rect(corpo, tema.BRANCO, corpo.get_rect(), border_radius=26)
        surf.blit(corpo, t.topleft)
        # cabeçalho
        pygame.draw.rect(surf, tema.PRETO, (t.x, t.y, t.width, 50),
                         border_top_left_radius=26, border_top_right_radius=26)
        xs = [t.x]
        for frac, _ in COLS:
            xs.append(xs[-1] + int(t.width * frac))
        for (frac, titulo), x in zip(COLS, xs):
            c.texto(surf, titulo, (x + 24, t.y + 25), tema.NUNITO_XBOLD, 18, tema.BRANCO,
                    ancora="midleft")
        linhas = self._filtradas()
        y = t.y + 50
        if not linhas:
            c.texto(surf, "Sem resultados", (t.centerx, y + 60), tema.NUNITO_BOLD, 24,
                    tema.PRETO, ancora="center")
            return
        for w, desc in linhas:
            pygame.draw.rect(surf, tema.BEGE_LINHA, (t.x, y, t.width, 2))
            cy = y + 31
            if desc:
                c.texto(surf, w["palavra"], (xs[0] + 24, cy), tema.FREDOKA_SEMI, 24,
                        tema.PRETO, ancora="midleft")
                c.texto(surf, w["significado"], (xs[1] + 24, cy), tema.NUNITO_BOLD, 22,
                        tema.PRETO, ancora="midleft")
                c.texto(surf, w["plural"], (xs[2] + 24, cy), tema.NUNITO_BOLD, 22,
                        tema.PRETO, ancora="midleft")
            else:
                ic = recursos.icone("ic_cadeado", 24, tema.CINZA)
                surf.blit(ic, ic.get_rect(midleft=(xs[0] + 24, cy)))
                c.texto(surf, "Por descobrir", (xs[0] + 24 + 34, cy), tema.FREDOKA_MEDIO,
                        24, tema.CINZA, ancora="midleft")
            rx = xs[3] + 24
            for ch in w["regioes"]:
                info = tema.REGIOES[ch]
                pygame.draw.circle(surf, info["bg"], (rx + 17, cy), 17)
                ir = recursos.icone(info["icone"], 21, info["fg"])
                surf.blit(ir, ir.get_rect(center=(rx + 17, cy)))
                rx += 42
            y += 62
