"""Janelas por cima do ecrã, com um véu escuro atrás: definições, entrada na
paragem, lição do Kota, resposta certa e resposta errada."""

import pygame

from jogo import angola, config, desafios
from ui import componentes as c
from ui import desenho, recursos, tema

LARGURA, ALTURA = config.LARGURA, config.ALTURA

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

    def principal(self):
        """Botão que a tecla Enter activa quando nenhum tem o foco."""
        return self.botoes[-1]

    def escape(self):
        self.app.fechar_modal()

    def tratar_evento(self, ev, pos):
        if self.foco.tratar_evento(ev):
            return
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.principal().activar()
            return
        for b in list(self.botoes):
            if b.clicado(ev, pos):
                return

    def desenhar(self, surf):
        self.desenhar_dialogo(surf)
        for b in self.botoes:
            b.desenhar(surf)

    def desenhar_dialogo(self, surf):
        pass


_QUALIDADE = {"auto": "Automática", "alta": "Alta", "leve": "Leve"}


class Pausa(Modal):
    LARG = 800

    def __init__(self, app):
        self.rect = pygame.Rect((LARGURA - self.LARG) // 2, 130, self.LARG, 460)
        meio = (self.LARG - 72 - 16) // 2
        self.linhas = {}
        for i, nome in enumerate(("som", "musica", "ecra_inteiro", "qualidade")):
            self.linhas[nome] = pygame.Rect(
                self.rect.x + 36 + (i % 2) * (meio + 16),
                self.rect.y + 96 + (i // 2) * 88, meio, 72)
        super().__init__(app)

    def construir(self):
        meio = (self.LARG - 72 - 16) // 2
        x, y = self.rect.x + 36, self.rect.y + 288
        claro = dict(fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                     esp_borda=3, raio=32, tamanho=22)
        self.botoes = [
            c.Botao((x, y, meio, 62), "Continuar", self.app.fechar_modal,
                    icone="ic_play", raio=32, tamanho=22),
            c.Botao((x + meio + 16, y, meio, 62), "Como se joga",
                    self.app.como_se_joga, **claro),
            c.Botao((x, y + 76, meio, 62), "Sair para o Início",
                    lambda: self.app.ir("inicio"), **claro),
            c.Botao((x + meio + 16, y + 76, meio, 62), "Sair do jogo",
                    self.app.sair, **claro),
        ]

    def principal(self):
        return self.botoes[0]

    def tratar_evento(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for nome, r in self.linhas.items():
                if r.collidepoint(pos):
                    self.app.alternar(nome)
                    self.app.audio.tocar("clique")
                    return
        super().tratar_evento(ev, pos)

    def _linha(self, surf, rect, icone, rotulo):
        fundo = tema.BEGE_LINHA if rect.collidepoint(c.RATO) else tema.BEGE_CLARO
        desenho.rect(surf, fundo, rect, border_radius=22)
        x = rect.x + 22
        if icone:
            ic = recursos.icone(icone, 28, tema.PRETO)
            surf.blit(ic, ic.get_rect(midleft=(x, rect.centery)))
            x += 42
        c.texto(surf, rotulo, (x, rect.centery), tema.FREDOKA_SEMI, 22, tema.PRETO,
                ancora="midleft")

    def _interruptor(self, surf, rect, ligado):
        tw, th, r = 84, 44, 36
        trilho = pygame.Rect(rect.right - 18 - tw, rect.centery - th // 2, tw, th)
        desenho.rect(surf, tema.VERDE if ligado else tema.CINZA_CLARO, trilho,
                     border_radius=22)
        cx = trilho.right - 4 - r // 2 if ligado else trilho.x + 4 + r // 2
        desenho.circle(surf, tema.BRANCO, (cx, trilho.centery), r // 2)
        marca = recursos.icone("ic_certo" if ligado else "ic_errado", 22, tema.PRETO)
        surf.blit(marca, marca.get_rect(center=(cx, trilho.centery)))

    def desenhar_dialogo(self, surf):
        desenho.rect(surf, tema.BRANCO, self.rect, border_radius=34)
        c.texto(surf, "Definições", (self.rect.x + 36, self.rect.y + 54),
                tema.FREDOKA_BOLD, 36, tema.PRETO, ancora="midleft")
        d = self.app.definicoes
        for nome, icone, rotulo in (("som", "ic_ouvir", "Som"),
                                    ("musica", "ic_musica", "Música"),
                                    ("ecra_inteiro", None, "Ecrã inteiro (F11)")):
            self._linha(surf, self.linhas[nome], icone, rotulo)
            self._interruptor(surf, self.linhas[nome], d[nome])
        r = self.linhas["qualidade"]
        self._linha(surf, r, None, "Imagem")
        chip = pygame.Rect(r.right - 18 - 150, r.centery - 22, 150, 44)
        desenho.rect(surf, tema.PRETO, chip, border_radius=22)
        c.texto(surf, _QUALIDADE[d["qualidade"]], chip.center, tema.FREDOKA_SEMI, 20,
                tema.BRANCO, ancora="center")


class Entrada(Modal):
    LARG = 660

    def __init__(self, app):
        self.rect = pygame.Rect((LARGURA - self.LARG) // 2, 110, self.LARG, 500)
        super().__init__(app)

    def construir(self):
        y = self.rect.bottom - 34 - 60
        larg = (self.LARG - 72 - 14) // 2
        px = self.rect.x + 36
        self.botoes = [
            c.Botao((px, y, larg, 60), "Escolher outro caminho",
                    self.app.fechar_modal, fundo=tema.BRANCO, cor_texto=tema.PRETO,
                    borda=tema.PRETO, esp_borda=3, raio=32, tamanho=21),
            c.Botao((px + larg + 14, y, larg, 60), "Começar desafio",
                    self.app.viajar, fundo=tema.VERMELHO,
                    cor_texto=tema.BRANCO, raio=32, tamanho=21),
        ]

    def desenhar_dialogo(self, surf):
        no = self.app.alvo
        reg = self.app.mapa.regiao(no)
        info = tema.REGIOES[reg]
        custo = self.app.partida.mapa_jogador().custo(self.app.partida.pos, no) or 0

        desenho.rect(surf, tema.BRANCO, self.rect, border_radius=34)
        img = recursos.imagem_cobrir_arredondada(
            _PAISAGEM[reg] + ".png", self.LARG, 210, 0, cantos=(34, 34, 0, 0))
        surf.blit(img, self.rect.topleft)

        bx = self.rect.x + 36
        c.texto(surf, self.app.mapa.nome(no), (bx, self.rect.y + 222), tema.FREDOKA_BOLD,
                40, tema.PRETO)
        c.texto(surf, f"{info['nome']} · {desafios.nome(no)}", (bx, self.rect.y + 272),
                tema.NUNITO_BOLD, 25, tema.PRETO)

        facto = angola.PROVINCIAS[angola.REGIAO_PROVINCIA[reg]]["facto"]
        c.texto_multilinha(surf, facto, (bx, self.rect.y + 318), tema.NUNITO_BOLD, 18,
                           tema.CINZA, self.LARG - 72)

        # etiqueta de custo
        rotulo = _turnos(custo)
        lw = recursos.fonte(tema.FREDOKA_BOLD, 25).size(rotulo)[0]
        chip = pygame.Rect(0, 0, 24 + 28 + 10 + lw + 24, 58)
        chip.topright = (self.rect.right - 36, self.rect.y + 230)
        desenho.rect(surf, tema.AMARELO_SUAVE, chip, border_radius=29)
        ic = recursos.icone("ic_relogio", 28, tema.PRETO)
        surf.blit(ic, ic.get_rect(midleft=(chip.x + 24, chip.centery)))
        c.texto(surf, rotulo, (chip.x + 24 + 28 + 10, chip.centery),
                tema.FREDOKA_BOLD, 25, tema.PRETO, ancora="midleft")


def _balao(surf, rect, texto_str, tamanho=23):
    """Balão de fala do Kota (fundo preto com bico à esquerda).

    Cresce em altura se o texto precisar de mais linhas."""
    rect = pygame.Rect(rect)
    linhas = c.quebrar(texto_str, tema.NUNITO_BOLD, tamanho, rect.width - 48)
    rect.height = max(rect.height, 36 + len(linhas) * int(tamanho * 1.35))
    desenho.rect(surf, tema.PRETO, rect, border_radius=22)
    desenho.polygon(surf, tema.PRETO, [(rect.x + 1, rect.y + 18),
                                       (rect.x - 16, rect.y + 33),
                                       (rect.x + 1, rect.y + 42)])
    c.texto_multilinha(surf, texto_str, (rect.x + 24, rect.y + 18),
                       tema.NUNITO_BOLD, tamanho, tema.BRANCO, rect.width - 48,
                       entrelinha=1.35)
    return rect


def _linhas_palavras(surf, lista, x, y, larg):
    for a, b in lista:
        linha = pygame.Rect(x, y, larg, 54)
        desenho.rect(surf, tema.BEGE_CLARO, linha, border_radius=18)
        c.texto(surf, a, (linha.x + 24, linha.centery), tema.FREDOKA_BOLD, 34,
                tema.PRETO, ancora="midleft")
        c.texto(surf, b, (linha.right - 24, linha.centery), tema.NUNITO_BOLD, 25,
                tema.PRETO, ancora="midright")
        y += 54 + 12
    return y


class Licao(Modal):
    """O Kota ensina as palavras novas antes de as perguntar."""
    LARG = 640

    def __init__(self, app):
        self.lista = app.res["lista"]
        altura = 172 + len(self.lista) * 66 + 14 + 66 + 34
        self.rect = pygame.Rect((LARGURA - self.LARG) // 2, (ALTURA - altura) // 2,
                                self.LARG, altura)
        super().__init__(app)

    def construir(self):
        self.botoes = [c.Botao((self.rect.x + 36, self.rect.bottom - 34 - 66,
                                self.LARG - 72, 66), "Já sei, vamos ao desafio",
                               self.app.fechar_modal, raio=32, tamanho=24)]

    def desenhar_dialogo(self, surf):
        r = self.rect
        desenho.rect(surf, tema.BRANCO, r, border_radius=34)
        kota = recursos.figura("kota.png", (112, 112))
        surf.blit(kota, (r.x + 36, r.y + 30))
        n = len(self.lista)
        fala = ("Aprende esta palavra. Vais precisar dela!" if n == 1 else
                "Aprende estas palavras. Vais precisar delas!")
        _balao(surf, (r.x + 176, r.y + 38, r.width - 176 - 36, 92), fala, 23)
        _linhas_palavras(surf, self.lista, r.x + 36, r.y + 172, r.width - 72)


def _botoes_resposta(app, rect, rotulo, accao, **estilo) -> list[c.Botao]:
    """O botão principal e, no desafio do plural, o que mostra o raciocínio do Kota."""
    x, y, larg = rect.x + 36, rect.bottom - 34 - 66, rect.width - 72
    if not app.res.get("plural_de"):
        return [c.Botao((x, y, larg, 66), rotulo, accao, raio=32, tamanho=24, **estilo)]
    meio = (larg - 14) // 2
    return [c.Botao((x, y, meio, 66), "Como pensa o Kota", app.ver_raciocinio,
                    fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO, esp_borda=3,
                    raio=32, tamanho=22),
            c.Botao((x + meio + 14, y, meio, 66), rotulo, accao, raio=32, tamanho=24, **estilo)]


class RespostaCerta(Modal):
    LARG = 640

    def __init__(self, app):
        self.lista = app.res["lista"]
        self.nota = app.res["nota"]
        self.alt_nota = 0
        if self.nota:
            linhas = c.quebrar(self.nota, tema.NUNITO_BOLD, 20, self.LARG - 72 - 48)
            self.alt_nota = 28 + len(linhas) * 27 + 12
        altura = 134 + 28 + len(self.lista) * 66 + self.alt_nota + 14 + 66 + 34
        self.rect = pygame.Rect((LARGURA - self.LARG) // 2, (ALTURA - altura) // 2,
                                self.LARG, altura)
        super().__init__(app)

    def construir(self):
        self.botoes = _botoes_resposta(self.app, self.rect, "Continuar viagem",
                                       self.app.continuar_viagem)

    def escape(self):
        self.app.continuar_viagem()  # fechar só a janela deixava responder outra vez

    def desenhar_dialogo(self, surf):
        r = self.rect
        desenho.rect(surf, tema.BRANCO, r, border_radius=34)
        desenho.rect(surf, tema.VERDE, (r.x, r.y, r.width, 134),
                     border_top_left_radius=34, border_top_right_radius=34)
        selo = (r.x + 36 + 39, r.y + 67)
        desenho.circle(surf, tema.BRANCO, selo, 39)
        ic = recursos.icone("ic_certo", 50, tema.VERDE)
        surf.blit(ic, ic.get_rect(center=selo))
        c.texto(surf, "Muito bem!", (r.x + 36 + 78 + 22, r.y + 67), tema.FREDOKA_BOLD,
                44, tema.BRANCO, ancora="midleft")
        ganho = f"+{self.app.res['ganho']} pontos"
        gw = recursos.fonte(tema.FREDOKA_BOLD, 25).size(ganho)[0] + 40
        chip = pygame.Rect(r.right - 36 - gw, r.y + 67 - 23, gw, 46)
        desenho.rect(surf, tema.DOURADO, chip, border_radius=26)
        c.texto(surf, ganho, chip.center, tema.FREDOKA_BOLD, 25, tema.PRETO,
                ancora="center")
        y = _linhas_palavras(surf, self.lista, r.x + 36, r.y + 134 + 28, r.width - 72)
        if self.nota:
            caixa = pygame.Rect(r.x + 36, y, r.width - 72, self.alt_nota - 12)
            desenho.rect(surf, tema.VERDE_SUAVE, caixa, border_radius=18)
            c.texto_multilinha(surf, self.nota, (caixa.x + 24, caixa.y + 14),
                               tema.NUNITO_BOLD, 20, tema.VERDE_TEXTO, caixa.width - 48,
                               entrelinha=1.35)


class RespostaErrada(Modal):
    LARG = 680

    def __init__(self, app):
        self.rival = app.res.get("rival", False)
        self.msg = app.res["msg"]
        self.rect = pygame.Rect((LARGURA - self.LARG) // 2, 160, self.LARG, 400)
        super().__init__(app)

    def construir(self):
        self.botoes = _botoes_resposta(self.app, self.rect, "Tentar de novo",
                                       self.app.fechar_modal, fundo=tema.VERMELHO,
                                       cor_texto=tema.BRANCO)

    def desenhar_dialogo(self, surf):
        r = self.rect
        desenho.rect(surf, tema.BRANCO, r, border_radius=34)
        desenho.rect(surf, tema.ROSA_SUAVE, (r.x, r.y, r.width, 108),
                     border_top_left_radius=34, border_top_right_radius=34)
        selo = (r.x + 36 + 32, r.y + 54)
        desenho.circle(surf, tema.VERMELHO, selo, 32)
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
        kota = recursos.figura("kota.png", (124, 124))
        surf.blit(kota, (r.x + 36, r.y + 138))
        balao = pygame.Rect(r.x + 36 + 124 + 28 + 16, r.y + 130, r.width - 36 - 124 - 28 - 16 - 36, 110)
        _balao(surf, balao, self.msg)
