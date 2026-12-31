"""Ecrã 4: Mapa interactivo de Angola.

Tem dois modos: «Viagem» (escolher a paragem seguinte) e «Explorar»
(conhecer as províncias e jogar «Onde fica?»). Em ambos se pode aproximar
com a roda do rato, arrastar o mapa e passar o rato por cima das províncias.
"""

import math

import pygame

from ecras.base import Ecra
from ecras.quem import avatar
from jogo import angola, config, desafios
from ui import componentes as c
from ui import desenho, recursos, tema
from ui.mapa_angola import VISTA_ANGOLA, VISTA_VIAGEM, MapaAngola

QUADRO = pygame.Rect(28, 92, 862, 602)
PAINEL = pygame.Rect(908, 92, 344, 602)
DUR_VIAGEM = 1.1   # segundos da animação entre paragens


def _turnos(n):
    return f"{n} turno" if n == 1 else f"{n} turnos"


class CartaoParagem(c.Botao):
    """Cartão de uma paragem aberta, no painel do lado."""

    def __init__(self, rect, app, no, ao_clicar):
        super().__init__(rect, "", ao_clicar, fundo=tema.BEGE_CLARO, raio=22, nome=no)
        self.app, self.no = app, no

    def _desenhar_conteudo(self, surf, _cor):
        r, mapa = self.rect, self.app.mapa
        reg = tema.REGIOES[mapa.regiao(self.no)]
        centro = (r.x + 38, r.centery)
        desenho.circle(surf, reg["bg"], centro, 24)
        ic = recursos.icone(reg["icone"], 28, reg["fg"])
        surf.blit(ic, ic.get_rect(center=centro))
        c.texto(surf, mapa.nome(self.no), (r.x + 74, r.y + 24), tema.FREDOKA_SEMI, 21,
                tema.PRETO, ancora="midleft")
        c.texto(surf, desafios.nome(self.no), (r.x + 74, r.y + 48), tema.NUNITO_BOLD, 16,
                tema.CINZA, ancora="midleft")
        custo = self.app.partida.mapa_jogador().custo(self.app.partida.pos, self.no)
        c.texto(surf, _turnos(custo), (r.x + 74, r.y + 70), tema.NUNITO_XBOLD, 16,
                tema.VERMELHO_ESCURO, ancora="midleft")


class Mapa(Ecra):
    nav_ativo = "Mapa"
    NOME_JOGADOR = "Tu"
    ETIQUETA_AO_LADO = False   # nomes compridos tapavam o nome da paragem

    @property
    def kand_visto(self):
        """Posição animada do Kandengue: fica na App para continuar entre ecrãs."""
        return self.app.kand_visto

    @kand_visto.setter
    def kand_visto(self, valor):
        self.app.kand_visto = valor

    def construir(self):
        self.partida = self.partida_visivel()
        self.em_viagem = self.partida is not None and not self.partida.fim
        self.modo = "viagem" if self.em_viagem else "explorar"
        self.estradas = self.partida.mapa_jogador() if self.em_viagem else self.app.mapa
        self.falta = self.partida.falta_kandengue() if self.em_viagem else 0
        self.mapa = MapaAngola(QUADRO, VISTA_ANGOLA)
        self.mapa.viagem = self.em_viagem
        self._rotas_fis = None   # (chave, imagem) dos trajectos
        if self.em_viagem:
            self.mapa.ir_para(VISTA_VIAGEM)
        self.sel = None          # província escolhida em «Explorar»
        self.quiz = None
        self.sobre = None        # província debaixo do rato
        self._rato = None
        self.viagem = None       # [destino, tempo, função no fim]
        self._arrasto = None     # [posição inicial, última posição, já arrastou]
        self.t = 0.0
        if self.em_viagem and self.kand_visto is None:
            self.kand_visto = float(self.partida.progresso_kandengue())
        self._botoes()

    # ===================================================================
    # Botões (dependem do modo)
    # ===================================================================
    def _botoes_mapa(self):
        """Aproximar, afastar e escolher a vista."""
        x, y = QUADRO.right - 18 - 96, QUADRO.bottom - 18 - 148
        claro = dict(fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                     esp_borda=2, raio=22)
        return [
            c.Botao((x, y, 44, 44), "+", lambda: self.mapa.aproximar(1.6), tamanho=28, **claro),
            c.Botao((x + 52, y, 44, 44), "−", lambda: self.mapa.aproximar(1 / 1.6),
                    tamanho=28, **claro),
            c.Botao((x, y + 52, 96, 44), "Angola", lambda: self.mapa.ir_para(VISTA_ANGOLA),
                    tamanho=18, **claro),
            c.Botao((x, y + 104, 96, 44), "Viagem", lambda: self.mapa.ir_para(VISTA_VIAGEM),
                    tamanho=18, **claro)]

    def _botoes(self):
        self.botoes = self._botoes_mapa()
        px, larg = PAINEL.x + 20, PAINEL.width - 40
        if self.em_viagem:
            meio = (larg - 8) // 2
            for i, (modo, rot) in enumerate((("viagem", "Viagem"), ("explorar", "Explorar"))):
                ativo = modo == self.modo
                self.botoes.append(c.Botao(
                    (px + i * (meio + 8), PAINEL.y + 18, meio, 44), rot,
                    lambda m=modo: self._mudar_modo(m),
                    fundo=tema.PRETO if ativo else tema.BEGE_CLARO,
                    cor_texto=tema.BRANCO if ativo else tema.PRETO, raio=22, tamanho=19))

        base = PAINEL.bottom - 20 - 56
        if self.modo == "viagem":
            self.botoes.append(c.Botao(
                (PAINEL.right - 20 - 44, PAINEL.y + 340, 44, 44), "IA",
                lambda: self.app.abrir_modal("pensar"), fundo=tema.DOURADO,
                cor_texto=tema.PRETO, raio=22, tamanho=19))
            if self.viagem is None:
                y = PAINEL.y + 122
                for no in self._abertos():
                    self.botoes.append(CartaoParagem(
                        (px, y, larg, 92), self.app, no,
                        lambda n=no: self.app.entrar_paragem(n)))
                    y += 102
        elif self.quiz is None:
            self.botoes.append(c.Botao((px, base, larg, 56), "Jogar «Onde fica?»",
                                       self._comecar_quiz, raio=28, tamanho=21))
        elif self.quiz.fim:
            self.botoes += [
                c.Botao((px, base - 66, larg, 56), "Jogar outra vez", self._comecar_quiz,
                        raio=28, tamanho=21),
                c.Botao((px, base, larg, 56), "Voltar ao mapa", self._sair_quiz,
                        fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO,
                        esp_borda=3, raio=28, tamanho=21)]
        else:
            if self.quiz.respondida:
                self.botoes.append(c.Botao((px, base - 66, larg, 56), "Seguinte",
                                           self._seguinte, raio=28, tamanho=21))
            self.botoes.append(c.Botao((px, base, larg, 56), "Desistir", self._sair_quiz,
                                       fundo=tema.BRANCO, cor_texto=tema.PRETO,
                                       borda=tema.PRETO, esp_borda=3, raio=28, tamanho=21))
        self.actualizar_foco()

    def _mudar_modo(self, modo):
        if self.viagem is not None:
            return
        self.modo, self.quiz, self.sel = modo, None, None
        self.mapa.nomes = True
        self.mapa.viagem = modo == "viagem"
        self.mapa.ir_para(VISTA_VIAGEM if modo == "viagem" else VISTA_ANGOLA)
        self._botoes()

    # ===================================================================
    # «Onde fica?»
    # ===================================================================
    def _comecar_quiz(self):
        self.quiz = angola.OndeFica()
        self.sel = None
        self.mapa.nomes = False
        self.mapa.ir_para(VISTA_ANGOLA)
        self._botoes()

    def _seguinte(self):
        self.quiz.seguinte()
        if self.quiz.fim:
            self.app.terminar_quiz(self.quiz.pontos)
            self.mapa.nomes = True
        self.mapa.ir_para(VISTA_ANGOLA)
        self._botoes()

    def _sair_quiz(self):
        self.quiz = None
        self.mapa.nomes = True
        self._botoes()

    # ===================================================================
    # Viagem
    # ===================================================================
    def _abertos(self):
        return self.app.mapa.vizinhos(self.partida.pos) if self.em_viagem else {}

    def _tela(self, no):
        return self.mapa.ecra(*self.app.mapa.pos(no))

    def _raio(self):
        return round(max(8, min(26, 21 * self.mapa.zoom / VISTA_VIAGEM[2])))

    def viajar(self, destino, no_fim):
        """Anima a deslocação até à paragem e chama ``no_fim``."""
        self.viagem = [destino, 0.0, no_fim]
        self.mapa.ir_para(VISTA_VIAGEM)
        self._botoes()

    def actualizar(self, dt):
        self.t += dt
        self.mapa.actualizar(dt)
        if self.em_viagem:
            alvo = self.partida.progresso_kandengue()
            falta = alvo - self.kand_visto
            passo = 2.4 * dt
            self.kand_visto += max(-passo, min(passo, falta))
        if self.viagem is not None:
            self.viagem[1] += dt
            if self.viagem[1] >= DUR_VIAGEM:
                no_fim = self.viagem[2]
                self.viagem = None
                no_fim()

    # ===================================================================
    # Eventos
    # ===================================================================
    def tratar_evento(self, ev, pos):
        sobre_botao = any(b.rect.collidepoint(pos) for b in self.botoes)
        if ev.type == pygame.MOUSEWHEEL and QUADRO.collidepoint(pos):
            self.mapa.aproximar(1.22 ** ev.y, pos)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if QUADRO.collidepoint(pos) and not sobre_botao:
                self._arrasto = [pos, pos, False]
        elif ev.type == pygame.MOUSEMOTION and self._arrasto:
            inicio, ultima, arrastou = self._arrasto
            if arrastou or math.dist(inicio, pos) > 6:
                self.mapa.arrastar(pos[0] - ultima[0], pos[1] - ultima[1])
                self._arrasto = [inicio, pos, True]
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self._arrasto:
            arrastou = self._arrasto[2]
            self._arrasto = None
            if not arrastou:
                self._clique_mapa(pos)
                return
        super().tratar_evento(ev, pos)

    def _clique_mapa(self, pos):
        if self.viagem is not None:
            return
        if self.modo == "viagem":
            perto = min(self._abertos(), key=lambda n: math.dist(pos, self._tela(n)),
                        default=None)
            if perto and math.dist(pos, self._tela(perto)) <= self._raio() + 10:
                self.app.audio.tocar("clique")
                self.app.entrar_paragem(perto)
            return
        codigo = self.mapa.provincia_em(pos)
        if codigo is None:
            return
        if self.quiz is None or self.quiz.fim:
            self.sel = codigo
            self.app.audio.tocar("clique")
            return
        certo = self.quiz.responder(codigo)
        if certo is not None:
            self.app.audio.tocar("certo" if certo else "errado")
            self._botoes()

    # ===================================================================
    # Desenho
    # ===================================================================
    def desenhar(self, surf):
        surf.set_clip(QUADRO)
        self.mapa.desenhar_base(surf)
        self._realces(surf)
        if self.modo == "viagem":
            self.mapa.desenhar_nomes(surf)
            self._rotas(surf)
            self._paragens(surf)
            self._marcadores(surf)
            self._legenda(surf)
        else:
            self.mapa.desenhar_nomes(surf)
        self._etiqueta_rato(surf)
        surf.set_clip(None)
        self.mapa.desenhar_moldura(surf)

        desenho.rect(surf, tema.BRANCO, PAINEL, border_radius=30)
        if self.modo == "viagem":
            self._painel_viagem(surf)
        elif self.quiz is not None:
            self._painel_quiz(surf)
        else:
            self._painel_explorar(surf)
        for b in self.botoes:
            b.desenhar(surf)

    # -- mapa --
    def _realces(self, surf):
        chave = (c.RATO, self.modo, self.mapa.lon, self.mapa.lat, self.mapa.zoom)
        if chave != self._rato:
            self._rato = chave
            livre = not any(b.rect.collidepoint(c.RATO) for b in self.botoes)
            livre = livre and self.modo == "explorar"
            self.sobre = self.mapa.provincia_em(c.RATO) if livre else None
        q = self.quiz if self.quiz is not None and not self.quiz.fim else None
        if self.sobre and self.mapa.quieto > 0 and not (q and q.respondida):
            self.mapa.realcar(surf, self.sobre, tema.BRANCO, 100, tema.PRETO, 3)
        if self.sel:
            self.mapa.realcar(surf, self.sel, tema.BRANCO, 60, tema.VERMELHO, 5)
        if q:
            for cod in q.erradas:
                self.mapa.realcar(surf, cod, tema.VERMELHO, 170, tema.VERMELHO_ESCURO, 3)
            if q.respondida:
                pisca = 150 + 15 * round(6 * math.sin(self.t * 6))
                self.mapa.realcar(surf, q.alvo, tema.VERDE, pisca, tema.PRETO, 4)

    def _etiqueta_rato(self, surf):
        if (not self.sobre or self.mapa.quieto == 0 or self._arrasto
                or (self.quiz is not None and not self.quiz.fim)):
            return
        prov = angola.PROVINCIAS[self.sobre]
        s = f"{prov['nome']}  ·  capital: {prov['capital']}"
        larg, _ = recursos.fonte(tema.NUNITO_XBOLD, 16).size(s)
        r = pygame.Rect(0, 0, larg + 28, 34)
        r.midbottom = (c.RATO[0], c.RATO[1] - 14)
        r.clamp_ip(QUADRO.inflate(-16, -16))
        desenho.rect(surf, tema.PRETO, r, border_radius=17)
        c.texto(surf, s, r.center, tema.NUNITO_XBOLD, 16, tema.BRANCO, ancora="center")

    def _curva(self, a, b, n=20):
        """Pontos (lógicos) do trajecto entre duas paragens: uma curva suave."""
        (ax, ay), (bx, by) = self._tela(a), self._tela(b)
        curva = 2 * self.app.mapa.curvas.get(a + b, 0)  # o meio fica a metade do controlo
        mx = (ax + bx) / 2 - (by - ay) * curva
        my = (ay + by) / 2 + (bx - ax) * curva
        return [((1 - t) ** 2 * ax + 2 * t * (1 - t) * mx + t * t * bx,
                 (1 - t) ** 2 * ay + 2 * t * (1 - t) * my + t * t * by)
                for t in (i / n for i in range(n + 1))]

    def _na_curva(self, a, b, t):
        """Ponto do trajecto a uma fracção ``t`` do caminho."""
        pts = self._curva(a, b)
        i = min(len(pts) - 2, int(t * (len(pts) - 1)))
        f = t * (len(pts) - 1) - i
        return tuple(p + (q - p) * f for p, q in zip(pts[i], pts[i + 1]))

    def _ligacoes(self):
        """(a, b, custo, estado), das menos para as mais importantes."""
        cam = self.partida.caminho
        feitas = set(zip(cam, cam[1:]))
        ordem = {"futura": 0, "feita": 1, "aberta": 2}
        lista = []
        for a, viz in self.estradas.ligacoes.items():
            for b, custo in viz.items():
                estado = ("feita" if (a, b) in feitas else
                          "aberta" if a == self.partida.pos else "futura")
                lista.append((a, b, custo, estado))
        return sorted(lista, key=lambda x: ordem[x[3]])

    def _pintar_rotas(self, fis, ox, oy, e, ligacoes):
        k = self._raio() / 21
        estilos = {"futura": (6, 3, (170, 152, 126)), "feita": (11, 6.5, tema.VERMELHO),
                   "aberta": (12, 7, tema.PRETO)}
        for a, b, _, estado in ligacoes:
            fora, dentro, cor = estilos[estado]
            pts = [((x - ox) * e, (y - oy) * e) for x, y in self._curva(a, b)]
            desenho.fita(fis, tema.CREME, pts, max(1.5, fora * k * e))
            desenho.fita(fis, cor, pts, max(1, dentro * k * e))

    def _rotas(self, surf):
        ligacoes = self._ligacoes()
        e = desenho.escala()
        if self.mapa.quieto > 0:
            # câmara parada: pinta uma vez ao dobro, reduz e reaproveita
            chave = (self.mapa._camara(), tuple(self.partida.caminho))
            if self._rotas_fis is None or self._rotas_fis[0] != chave:
                w, h = round(QUADRO.width * e), round(QUADRO.height * e)
                grande = pygame.Surface((w * 2, h * 2), pygame.SRCALPHA)
                grande.fill((*tema.CREME, 0))
                self._pintar_rotas(grande, QUADRO.x, QUADRO.y, e * 2, ligacoes)
                fis = pygame.transform.smoothscale(grande, (w, h))
                area = fis.get_bounding_rect()
                self._rotas_fis = (chave, fis.subsurface(area).copy(), area.topleft)
            _, fis, (x, y) = self._rotas_fis
            surf.fis.blit(fis, (desenho.px(QUADRO.x) + x, desenho.px(QUADRO.y) + y))
        else:
            self._pintar_rotas(surf.fis, 0, 0, e, ligacoes)
        if self._raio() < 13:
            return
        for a, b, custo, estado in ligacoes:
            meio = self._na_curva(a, b, 0.5)
            if estado == "aberta":
                desenho.circle(surf, tema.PRETO, meio, 15)
                desenho.circle(surf, tema.DOURADO, meio, 12.5)
                c.texto(surf, custo, meio, tema.FREDOKA_BOLD, 17, tema.PRETO, ancora="center")
            elif estado == "futura" and not self._sinal(a + b):
                desenho.circle(surf, tema.CREME, meio, 10)
                c.texto(surf, custo, meio, tema.FREDOKA_SEMI, 15, tema.CINZA, ancora="center")
            if estado != "feita" and self._sinal(a + b):
                desenho.circle(surf, tema.CREME, meio, 16)
                desenho.circle(surf, self._sinal(a + b), meio, 13.5)
                c.texto(surf, custo, meio, tema.FREDOKA_BOLD, 17, tema.BRANCO, ancora="center")

    def _sinal(self, lig):
        """Cor do custo numa ligação com armadilha ou chuva; None se não tiver."""
        if lig in self.partida.armadilhas:
            return tema.VERMELHO
        return tema.AZUL if lig in self.partida.chuva else None

    def _legenda(self, surf):
        if self.partida.nivel == 1:
            return
        x, y = QUADRO.x + 18, QUADRO.bottom - 18 - 66
        desenho.rect(surf, tema.BRANCO, (x, y, 164, 66), border_radius=18)
        for i, (cor, s) in enumerate((
                (tema.AZUL, f"Chuva: +{config.CHUVA_CUSTA}"),
                (tema.VERMELHO, f"Armadilha: +{config.ARMADILHA_CUSTA}"))):
            desenho.circle(surf, cor, (x + 20, y + 20 + i * 26), 8)
            c.texto(surf, s, (x + 36, y + 20 + i * 26), tema.NUNITO_XBOLD, 16, tema.PRETO,
                    ancora="midleft")

    def _paragens(self, surf):
        abertos = self._abertos() if self.viagem is None else {}
        raio = self._raio()
        for no, p in self.app.mapa.paragens.items():
            x, y = centro = self._tela(no)
            reg = tema.REGIOES[p["regiao"]]
            if no in abertos:
                pulso = raio + 6 + round(3 * (math.sin(self.t * 4) + 1))
                desenho.circle(surf, tema.PRETO, centro, pulso)
            desenho.circle(surf, tema.BRANCO, centro, raio + 3)
            desenho.circle(surf, reg["bg"], centro, raio)
            ic = recursos.icone(reg["icone"], round(raio * 1.15), reg["fg"])
            surf.blit(ic, ic.get_rect(center=(round(x), round(y))))
            if raio < 15:
                continue
            if no in self.partida.caminho and no != self.partida.pos:
                selo = (x - raio * 0.75, y - raio * 0.75)
                desenho.circle(surf, tema.BRANCO, selo, 11)
                chk = recursos.icone("ic_certo", 16, tema.VERDE)
                surf.blit(chk, chk.get_rect(center=(round(selo[0]), round(selo[1]))))
            self._nome_paragem(surf, no, x, y, raio)

    def _nome_paragem(self, surf, no, x, y, raio):
        nome = self.app.mapa.nome(no)
        chegada = no == self.app.mapa.chegada
        larg, _ = recursos.fonte(tema.NUNITO_XBOLD, 15).size(nome)
        r = pygame.Rect(0, 0, larg + 16, 22)
        if self.app.mapa.paragens[no].get("nome_em_cima"):
            r.midbottom = (round(x), round(y - raio - 6))
        else:
            r.midtop = (round(x), round(y + raio + 6))
        desenho.rect(surf, tema.DOURADO if chegada else tema.BRANCO, r, border_radius=11)
        c.texto(surf, nome, r.center, tema.NUNITO_XBOLD, 15, tema.PRETO, ancora="center")

    def _pos_tu(self):
        x, y = self._tela(self.partida.pos)
        if self.viagem is not None:
            k = min(1.0, self.viagem[1] / DUR_VIAGEM)
            k = k * k * (3 - 2 * k)
            x, y = self._na_curva(self.partida.pos, self.viagem[0], k)
            y -= 6 * abs(math.sin(k * math.pi * 4))
        return x, y

    def _pos_kandengue(self):
        e = self.kand_visto
        for a, b, custo in self.partida.rival.trocos:
            if e < custo:
                return self._na_curva(a, b, e / custo)
            e -= custo
        return self._tela(self.partida.rival.pos)

    def _marcadores(self, surf):
        raio = self._raio()
        kx, ky = self._pos_kandengue()
        tx, ty = self._pos_tu()
        # ficam à esquerda da paragem; perto de Malanje passam para a direita
        lado = raio + 34
        fim = self._tela(self.app.mapa.chegada)[0]

        def ao_lado(x):
            return x - lado + 2 * lado * max(0.0, 1 - (fim - x) / 40)
        paragens = self.app.mapa.paragens
        perto = min(paragens, key=lambda n: math.dist((kx, ky), self._tela(n)))
        tx, kx = ao_lado(tx), ao_lado(kx)
        junto = max(0.0, 1 - math.dist((tx, ty), (kx, ky)) / 90)
        kx += 26 * junto * (-1 if kx < fim else 1)
        ky += 48 * junto
        # a etiqueta do Kandengue fica do lado contrário ao nome da paragem
        em_baixo = junto > 0.2 or paragens[perto].get("nome_em_cima", False)
        for nome, img, cor, cx, cy in (
                ("Kandengue", "kandengue.png", tema.PRETO, kx, ky),
                (self.NOME_JOGADOR, avatar(self.partida.jogador), tema.VERMELHO, tx, ty)):
            desenho.circle(surf, cor, (cx, cy), 24)
            fig = recursos.figura(img, (42, 42))
            surf.blit(fig, fig.get_rect(center=(round(cx), round(cy))))
            larg, _ = recursos.fonte(tema.NUNITO_XBOLD, 15).size(nome)
            pil = pygame.Rect(0, 0, larg + 16, 22)
            if nome == self.NOME_JOGADOR and self.ETIQUETA_AO_LADO:
                if cx < fim:
                    pil.midright = (round(cx - 20), round(cy))
                else:
                    pil.midleft = (round(cx + 20), round(cy))
            elif nome == self.NOME_JOGADOR or not em_baixo:
                pil.midbottom = (round(cx), round(cy - 22))
            else:
                pil.midtop = (round(cx), round(cy + 22))
            desenho.rect(surf, cor, pil, border_radius=11)
            c.texto(surf, nome, pil.center, tema.NUNITO_XBOLD, 15, tema.BRANCO,
                    ancora="center")

    # -- painéis --
    def _painel_viagem(self, surf):
        x, larg = PAINEL.x + 20, PAINEL.width - 40
        c.texto(surf, "Escolhe o caminho" if self.viagem is None else "A caminho…",
                (x, PAINEL.y + 94), tema.FREDOKA_BOLD, 25, tema.PRETO, ancora="midleft")
        # corrida
        p = self.partida
        y = PAINEL.y + 340
        fig = recursos.figura("kandengue.png", (44, 44))
        surf.blit(fig, (x, y))
        falta = self.falta
        espera = p.avanco_restante()
        if p.rival_primeiro:
            estado = "Já chegou a Malanje"
        elif falta == 0:
            estado = "Está quase a chegar!"
        elif p.progresso_kandengue() == 0:
            estado = f"Parte depois de {_turnos(espera)}" if espera else "Vai partir"
        else:
            estado = f"Chega daqui a {_turnos(falta)}"
        c.texto(surf, "Kandengue", (x + 56, y + 11), tema.FREDOKA_SEMI, 19, tema.PRETO,
                ancora="midleft")
        c.texto(surf, estado, (x + 56, y + 33), tema.NUNITO_BOLD, 16, tema.CINZA,
                ancora="midleft")
        trilho = pygame.Rect(x, y + 56, larg, 14)
        desenho.rect(surf, tema.BEGE, trilho, border_radius=7)
        feito = self.kand_visto / max(1, p.progresso_kandengue() + falta)
        if feito > 0:
            desenho.rect(surf, tema.PRETO, (x, trilho.y, max(14, larg * feito), 14),
                         border_radius=7)
        # curiosidade da província onde está
        prov = angola.PROVINCIAS[angola.REGIAO_PROVINCIA[self.app.mapa.regiao(p.pos)]]
        caixa = pygame.Rect(x, y + 86, larg, PAINEL.bottom - 20 - (y + 86))
        nova = p.decisao["ligacao"] if p.decisao else None
        if nova:
            desenho.rect(surf, tema.ROSA_SUAVE, caixa, border_radius=20)
            c.texto(surf, "Cuidado, armadilha!", (caixa.x + 16, caixa.y + 22),
                    tema.FREDOKA_SEMI, 18, tema.VERMELHO_TEXTO, ancora="midleft")
            de, para = (self.app.mapa.nome(n) for n in nova)
            c.texto_multilinha(
                surf, f"O Kandengue pôs uma armadilha entre {de} e {para}. Se passares "
                f"por lá, gastas mais {config.ARMADILHA_CUSTA} turnos.",
                (caixa.x + 16, caixa.y + 38), tema.NUNITO_BOLD, 16, tema.PRETO,
                caixa.width - 32, entrelinha=1.28)
            return
        desenho.rect(surf, tema.AMARELO_SUAVE, caixa, border_radius=20)
        c.texto(surf, f"Estás em {prov['nome']}", (caixa.x + 16, caixa.y + 22),
                tema.FREDOKA_SEMI, 18, tema.PRETO, ancora="midleft")
        c.texto_multilinha(surf, prov["facto"], (caixa.x + 16, caixa.y + 38),
                           tema.NUNITO_BOLD, 16, tema.PRETO, caixa.width - 32,
                           entrelinha=1.28)

    def _topo_painel(self):
        return PAINEL.y + (84 if self.em_viagem else 24)

    def _painel_explorar(self, surf):
        x, larg, y = PAINEL.x + 20, PAINEL.width - 40, self._topo_painel()
        if self.sel is None:
            y = c.texto_multilinha(surf, "Explora Angola", (x, y), tema.FREDOKA_BOLD, 30,
                                   tema.PRETO, larg)
            y = c.texto_multilinha(surf, "Clica numa província para a conhecer.",
                                   (x, y + 8), tema.NUNITO_BOLD, 19, tema.PRETO, larg)
            c.texto_multilinha(surf, "Usa a roda do rato para aproximar e arrasta para "
                               "mover o mapa.", (x, y + 8), tema.NUNITO_BOLD, 17,
                               tema.CINZA, larg)
        else:
            self._ficha(surf, self.sel, x, y, larg)
        c.texto(surf, f"O teu recorde: {self.app.hist().recorde_mapa} em "
                f"{angola.OndeFica.PERGUNTAS}", (PAINEL.centerx, PAINEL.bottom - 96),
                tema.NUNITO_BOLD, 17, tema.CINZA, ancora="center")

    def _ficha(self, surf, codigo, x, y, larg):
        prov = angola.PROVINCIAS[codigo]
        topo = pygame.Rect(x, y, larg, 62)
        desenho.rect(surf, tuple(prov["cor"]), topo, border_radius=20)
        c.texto(surf, prov["nome"], (x + 18, topo.centery), tema.FREDOKA_BOLD, 27,
                tema.PRETO, ancora="midleft")
        c.texto(surf, "Capital", (x, y + 84), tema.NUNITO_BOLD, 16, tema.CINZA,
                ancora="midleft")
        c.texto(surf, prov["capital"], (x, y + 108), tema.FREDOKA_SEMI, 23, tema.PRETO,
                ancora="midleft")
        c.texto(surf, "Sabias que…", (x, y + 146), tema.NUNITO_BOLD, 16, tema.CINZA,
                ancora="midleft")
        return c.texto_multilinha(surf, prov["facto"], (x, y + 160), tema.NUNITO_BOLD, 18,
                                  tema.PRETO, larg)

    def _painel_quiz(self, surf):
        x, larg, y = PAINEL.x + 20, PAINEL.width - 40, self._topo_painel()
        q = self.quiz
        if q.fim:
            c.texto(surf, "Resultado", (x, y + 14), tema.FREDOKA_BOLD, 30, tema.PRETO,
                    ancora="midleft")
            c.texto(surf, f"{q.pontos} em {len(q.perguntas)}", (PAINEL.centerx, y + 100),
                    tema.FREDOKA_BOLD, 60, tema.VERMELHO, ancora="center")
            c.texto_multilinha(surf, "certas à primeira", (PAINEL.centerx, y + 138),
                               tema.NUNITO_BOLD, 19, tema.CINZA, larg, centrado=True)
            c.texto(surf, f"O teu recorde: {self.app.hist().recorde_mapa}",
                    (PAINEL.centerx, y + 200), tema.FREDOKA_SEMI, 21, tema.PRETO,
                    ancora="center")
            return
        c.texto(surf, f"Pergunta {q.indice + 1} de {len(q.perguntas)}", (x, y + 10),
                tema.NUNITO_BOLD, 17, tema.CINZA, ancora="midleft")
        c.texto(surf, f"{q.pontos} certas" if q.pontos != 1 else "1 certa",
                (x + larg, y + 10), tema.NUNITO_XBOLD, 17, tema.VERDE_TEXTO,
                ancora="midright")
        if q.respondida:
            certo = q.acertou
            c.texto(surf, "Muito bem!" if certo else "Fica aqui, a verde.", (x, y + 46),
                    tema.FREDOKA_SEMI, 23, tema.VERDE_TEXTO if certo else tema.VERMELHO_ESCURO,
                    ancora="midleft")
            self._ficha(surf, q.alvo, x, y + 72, larg)
            return
        c.texto(surf, "Onde fica", (x, y + 56), tema.FREDOKA_SEMI, 24, tema.PRETO,
                ancora="midleft")
        prov = angola.PROVINCIAS[q.alvo]
        y = c.texto_multilinha(surf, prov["nome"] + "?", (x, y + 74), tema.FREDOKA_BOLD, 34,
                               tema.VERMELHO, larg, entrelinha=1.1)
        c.texto_multilinha(surf, f"A capital é {prov['capital']}.", (x, y + 8),
                           tema.NUNITO_BOLD, 18, tema.PRETO, larg)
        if q.erradas:
            nome = angola.PROVINCIAS[q.erradas[-1]]["nome"]
            caixa = pygame.Rect(x, y + 60, larg, 84)
            desenho.rect(surf, tema.ROSA_SUAVE, caixa, border_radius=20)
            c.texto_multilinha(surf, f"Essa é {nome}. Tenta outra vez.",
                               (caixa.x + 16, caixa.y + 16), tema.NUNITO_XBOLD, 18,
                               tema.VERMELHO_TEXTO, larg - 32)
