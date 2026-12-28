"""Modais (janelas): base e Pausa/Definições.

Os modais são desenhados por cima do ecrã, com um véu escuro atrás. As
janelas de entrada na paragem e de respostas são acrescentadas nas etapas
do mapa e dos desafios.
"""

import pygame

from jogo import config, desafios
from ui import componentes as c
from ui import recursos, tema

_PAISAGEM = {"L": "reg_luanda", "B": "reg_bengo", "N": "reg_norte",
             "S": "reg_sul", "M": "reg_malanje"}


def _turnos(n: int) -> str:
    return f"{n} turno" if n == 1 else f"{n} turnos"


class Modal:
    def __init__(self, app):
        self.app = app
        self.botoes: list[c.Botao] = []
        self.construir()
        self.foco = c.GestorFoco(self.botoes)

    def construir(self):
        pass

    def tratar_evento(self, ev, pos):
        if self.foco.tratar_evento(ev):
            return
        for b in self.botoes:
            b.clicado(ev, pos)

    def desenhar(self, surf):
        veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        veu.fill(tema.MODAL_VEU)
        surf.blit(veu, (0, 0))
        self.desenhar_dialogo(surf)
        for b in self.botoes:
            b.desenhar(surf)

    def desenhar_dialogo(self, surf):
        pass


class Pausa(Modal):
    LARG = 520

    def __init__(self, app):
        self.rect = pygame.Rect((config.LARGURA - self.LARG) // 2, 102, self.LARG, 516)
        self.som_rect = pygame.Rect(self.rect.x + 36, self.rect.y + 84,
                                    self.LARG - 72, 72)
        self.mus_rect = self.som_rect.move(0, 86)
        super().__init__(app)

    def construir(self):
        px = self.rect.x + 36
        larg = self.LARG - 72
        y = self.mus_rect.bottom + 20
        self.botoes = [
            c.Botao((px, y, larg, 64), "Continuar", self.app.fechar_modal,
                    icone="ic_play", raio=32, tamanho=23),
            c.Botao((px, y + 78, larg, 64), "Como se joga", self.app.como_se_joga,
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                    esp_borda=3, raio=32, tamanho=23),
            c.Botao((px, y + 156, larg, 64), "Sair para o Início",
                    lambda: self.app.ir("inicio"), fundo=tema.BRANCO,
                    cor_texto=tema.PRETO, borda=tema.PRETO, esp_borda=3, raio=32,
                    tamanho=23),
        ]

    def tratar_evento(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.som_rect.collidepoint(pos):
                self.app.alternar_som()
                return
            if self.mus_rect.collidepoint(pos):
                self.app.alternar_musica()
                return
        super().tratar_evento(ev, pos)

    def _linha_toggle(self, surf, rect, icone, rotulo, ligado):
        pygame.draw.rect(surf, tema.BEGE_CLARO, rect, border_radius=22)
        ic = recursos.icone(icone, 30, tema.PRETO)
        surf.blit(ic, ic.get_rect(midleft=(rect.x + 22, rect.centery)))
        c.texto(surf, rotulo, (rect.x + 22 + 30 + 16, rect.centery),
                tema.FREDOKA_SEMI, 24, tema.PRETO, ancora="midleft")
        tw, th, r = 84, 44, 36
        trilho = pygame.Rect(rect.right - 22 - tw, rect.centery - th // 2, tw, th)
        pygame.draw.rect(surf, tema.VERDE if ligado else tema.CINZA_CLARO, trilho,
                         border_radius=22)
        cx = trilho.right - 4 - r // 2 if ligado else trilho.x + 4 + r // 2
        pygame.draw.circle(surf, tema.BRANCO, (cx, trilho.centery), r // 2)
        marca = recursos.icone("ic_certo" if ligado else "ic_errado", 22, tema.PRETO)
        surf.blit(marca, marca.get_rect(center=(cx, trilho.centery)))

    def desenhar_dialogo(self, surf):
        pygame.draw.rect(surf, tema.BRANCO, self.rect, border_radius=34)
        c.texto(surf, "Definições", (self.rect.x + 36, self.rect.y + 34),
                tema.FREDOKA_BOLD, 36, tema.PRETO)
        self._linha_toggle(surf, self.som_rect, "ic_ouvir", "Som", self.app.som)
        self._linha_toggle(surf, self.mus_rect, "ic_musica", "Música", self.app.musica)


class Entrada(Modal):
    LARG = 660

    def __init__(self, app):
        self.rect = pygame.Rect((config.LARGURA - self.LARG) // 2, 143, self.LARG, 434)
        super().__init__(app)

    def construir(self):
        y = self.rect.y + 230 + 28 + 58 + 24
        larg = (self.LARG - 72 - 14) // 2
        px = self.rect.x + 36
        self.botoes = [
            c.Botao((px, y, larg, 60), "Escolher outro caminho",
                    self.app.fechar_modal, fundo=tema.BRANCO, cor_texto=tema.PRETO,
                    borda=tema.PRETO, esp_borda=3, raio=32, tamanho=21),
            c.Botao((px + larg + 14, y, larg, 60), "Começar desafio",
                    self.app.comecar_desafio, fundo=tema.VERMELHO,
                    cor_texto=tema.BRANCO, raio=32, tamanho=21),
        ]

    def desenhar_dialogo(self, surf):
        no = self.app.alvo
        reg = self.app.mapa.regiao(no)
        info = tema.REGIOES[reg]
        custo = self.app.mapa.custo(self.app.partida.pos, no) or 0

        # moldura branca com imagem no topo
        fundo = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(fundo, tema.BRANCO, fundo.get_rect(), border_radius=34)
        img = recursos.imagem_cobrir_arredondada(
            _PAISAGEM[reg] + ".png", self.LARG, 230, 0,
            cantos=(34, 34, 0, 0))
        fundo.blit(img, (0, 0))
        surf.blit(fundo, self.rect.topleft)

        bx = self.rect.x + 36
        c.texto(surf, info["nome"], (bx, self.rect.y + 230 + 28), tema.FREDOKA_BOLD,
                40, tema.PRETO)
        c.texto(surf, desafios.nome(no), (bx, self.rect.y + 230 + 28 + 50),
                tema.NUNITO_BOLD, 25, tema.PRETO)

        # etiqueta de custo
        rotulo = _turnos(custo)
        lw = recursos.fonte(tema.FREDOKA_BOLD, 25).size(rotulo)[0]
        chip = pygame.Rect(0, 0, 24 + 28 + 10 + lw + 24, 58)
        chip.topright = (self.rect.right - 36, self.rect.y + 230 + 28)
        pygame.draw.rect(surf, tema.AMARELO_SUAVE, chip, border_radius=29)
        ic = recursos.icone("ic_relogio", 28, tema.PRETO)
        surf.blit(ic, ic.get_rect(midleft=(chip.x + 24, chip.centery)))
        c.texto(surf, rotulo, (chip.x + 24 + 28 + 10, chip.centery),
                tema.FREDOKA_BOLD, 25, tema.PRETO, ancora="midleft")


def _balao(surf, rect, texto_str, tamanho=23):
    """Balão de fala do Kota (fundo preto com bico à esquerda)."""
    pygame.draw.rect(surf, tema.PRETO, rect, border_radius=22)
    pygame.draw.polygon(surf, tema.PRETO, [(rect.x, rect.y + 18),
                                           (rect.x - 16, rect.y + 33),
                                           (rect.x, rect.y + 42)])
    c.texto_multilinha(surf, texto_str, (rect.x + 24, rect.y + 18),
                       tema.NUNITO_BOLD, tamanho, tema.BRANCO, rect.width - 48,
                       entrelinha=1.35)


class RespostaCerta(Modal):
    LARG = 600

    def __init__(self, app):
        self.lista = app.res["lista"]
        altura = 134 + 28 + len(self.lista) * 54 + (len(self.lista) - 1) * 12 + 26 + 66 + 34
        self.rect = pygame.Rect((config.LARGURA - self.LARG) // 2,
                                (config.ALTURA - altura) // 2, self.LARG, altura)
        super().__init__(app)

    def construir(self):
        pass  # construído em desenhar porque depende da altura

    def _botao(self):
        y = self.rect.bottom - 34 - 66
        return c.Botao((self.rect.x + 36, y, self.LARG - 72, 66), "Continuar viagem",
                       self.app.continuar_viagem, fundo=tema.VERMELHO,
                       cor_texto=tema.BRANCO, raio=32, tamanho=24)

    def desenhar(self, surf):
        veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        veu.fill(tema.MODAL_VEU)
        surf.blit(veu, (0, 0))
        r = self.rect
        corpo = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(corpo, tema.BRANCO, corpo.get_rect(), border_radius=34)
        pygame.draw.rect(corpo, tema.VERDE, (0, 0, r.width, 134),
                         border_top_left_radius=34, border_top_right_radius=34)
        surf.blit(corpo, r.topleft)
        # cabeçalho
        selo = (r.x + 36 + 39, r.y + 67)
        pygame.draw.circle(surf, tema.BRANCO, selo, 39)
        ic = recursos.icone("ic_certo", 50, tema.VERDE)
        surf.blit(ic, ic.get_rect(center=selo))
        c.texto(surf, "Muito bem!", (r.x + 36 + 78 + 22, r.y + 67), tema.FREDOKA_BOLD,
                44, tema.BRANCO, ancora="midleft")
        ganho = f"+{self.app.res['ganho']} pontos"
        gw = recursos.fonte(tema.FREDOKA_BOLD, 25).size(ganho)[0] + 40
        chip = pygame.Rect(r.right - 36 - gw, r.y + 67 - 23, gw, 46)
        pygame.draw.rect(surf, tema.DOURADO, chip, border_radius=26)
        c.texto(surf, ganho, chip.center, tema.FREDOKA_BOLD, 25, tema.PRETO,
                ancora="center")
        # linhas
        y = r.y + 134 + 28
        for a, b in self.lista:
            linha = pygame.Rect(r.x + 36, y, r.width - 72, 54)
            pygame.draw.rect(surf, tema.BEGE_CLARO, linha, border_radius=18)
            c.texto(surf, a, (linha.x + 24, linha.centery), tema.FREDOKA_BOLD, 34,
                    tema.PRETO, ancora="midleft")
            c.texto(surf, b, (linha.right - 24, linha.centery), tema.NUNITO_BOLD, 25,
                    tema.PRETO, ancora="midright")
            y += 54 + 12
        b = self._botao()
        self.botoes = [b]
        self.foco = c.GestorFoco(self.botoes)
        b.desenhar(surf)


class RespostaErrada(Modal):
    LARG = 680

    def __init__(self, app):
        self.rival = app.res.get("rival", False)
        self.msg = app.res["msg"]
        self.rect = pygame.Rect((config.LARGURA - self.LARG) // 2, 160, self.LARG, 400)
        super().__init__(app)

    def construir(self):
        y = self.rect.bottom - 34 - 66
        self.botoes = [
            c.Botao((self.rect.x + 36, y, self.LARG - 72, 66), "Tentar de novo",
                    self.app.fechar_modal, fundo=tema.VERMELHO, cor_texto=tema.BRANCO,
                    raio=32, tamanho=24),
        ]

    def desenhar_dialogo(self, surf):
        r = self.rect
        corpo = pygame.Surface(r.size, pygame.SRCALPHA)
        pygame.draw.rect(corpo, tema.BRANCO, corpo.get_rect(), border_radius=34)
        pygame.draw.rect(corpo, tema.ROSA_SUAVE, (0, 0, r.width, 108),
                         border_top_left_radius=34, border_top_right_radius=34)
        surf.blit(corpo, r.topleft)
        selo = (r.x + 36 + 32, r.y + 54)
        pygame.draw.circle(surf, tema.VERMELHO, selo, 32)
        ic = recursos.icone("ic_errado", 42, tema.BRANCO)
        surf.blit(ic, ic.get_rect(center=selo))
        tx = r.x + 36 + 64 + 18
        if self.rival:
            c.texto(surf, "Perdeste 1 turno", (tx, r.y + 42), tema.FREDOKA_BOLD, 36,
                    tema.VERMELHO_TEXTO, ancora="midleft")
            c.texto(surf, "O Kandengue perde 1 turno", (tx, r.y + 72), tema.NUNITO_BOLD,
                    20, tema.PRETO, ancora="midleft")
        else:
            c.texto(surf, "Perdeste 1 turno", (tx, r.y + 54), tema.FREDOKA_BOLD, 36,
                    tema.VERMELHO_TEXTO, ancora="midleft")
        # Kota + balão
        kota = pygame.transform.smoothscale(recursos.imagem("kota.png"), (124, 124))
        surf.blit(kota, (r.x + 36, r.y + 138))
        balao = pygame.Rect(r.x + 36 + 124 + 28 + 16, r.y + 150, r.width - 36 - 124 - 28 - 16 - 36, 110)
        _balao(surf, balao, self.msg)
