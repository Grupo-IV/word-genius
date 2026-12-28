"""Ecrãs 6 a 9: os quatro desafios (Cartões, Forma a palavra, Palavras
cruzadas e Desafio do plural)."""

import random

import pygame

from ecras.base import Ecra
from ia import csp
from jogo import desafios
from ui import componentes as c
from ui import recursos, tema

LETRAS_FORMA = ["A", "X", "M", "I"]   # índices das letras soltas
FORMA_CERTA = [1, 3, 2, 0]            # ordem correcta (X, I, M, A)


class Desafio(Ecra):
    nav_ativo = "Mapa"

    def construir(self):
        self.no = self.app.partida.pos
        self.tipo = desafios.tipo(self.no)
        self.spec = desafios.spec(self.no)
        self.tentativas = 0
        self.pistas = 0
        self.botoes = []
        getattr(self, f"_construir_{self.tipo}")()

    # ===================================================================
    # Correcção comum
    # ===================================================================
    def _acertar(self):
        self.app.responder_certo(self.no, self.tentativas, self.pistas)

    def _errar(self, palavras, mensagem):
        self.tentativas += 1
        self.app.responder_errado(self.no, palavras, mensagem)

    def _pista_btn(self, x, y, inativo):
        return c.Botao((x, y, 200, 60), "Pista (−2)", self.pista, fundo=tema.BRANCO,
                       cor_texto=tema.PRETO, borda=tema.PRETO, esp_borda=3, raio=32,
                       icone="ic_pista", cor_icone=tema.PRETO, tamanho=21,
                       inativo=inativo, estilo_inativo="bt")

    def pista(self):
        getattr(self, f"_pista_{self.tipo}")()

    # ===================================================================
    # Cabeçalho
    # ===================================================================
    def _cabecalho(self, surf):
        c.texto(surf, desafios.nome(self.no), (28, 120), tema.FREDOKA_BOLD, 34,
                tema.PRETO, ancora="midleft")
        reg = tema.REGIOES[self.app.mapa.regiao(self.no)]
        rot = reg["nome"]
        w = recursos.fonte(tema.NUNITO_XBOLD, 18).size(rot)[0] + 40
        chip = pygame.Rect(0, 0, w, 40)
        chip.midright = (1252, 120)
        pygame.draw.rect(surf, reg["bg"], chip, border_radius=20)
        c.texto(surf, rot, chip.center, tema.NUNITO_XBOLD, 18, reg["fg"],
                ancora="center")

    def tratar_evento(self, ev, pos):
        getattr(self, f"_evento_{self.tipo}")(ev, pos)
        super().tratar_evento(ev, pos)

    def desenhar(self, surf):
        self._cabecalho(surf)
        getattr(self, f"_desenhar_{self.tipo}")(surf)
        for b in self.botoes:
            b.desenhar(surf)

    # ===================================================================
    # CARTÕES
    # ===================================================================
    def _construir_cartoes(self):
        self.ordem = list(self.spec["opcoes"])
        random.shuffle(self.ordem)
        self.fora = set()
        self.errada = set()
        self.op_rects = []
        gx, gy = 520, 194
        cw, ch = (732 - 18) // 2, (616 - 194 - 18) // 2
        for i in range(4):
            r = pygame.Rect(gx + (i % 2) * (cw + 18), gy + (i // 2) * (ch + 18), cw, ch)
            self.op_rects.append(r)
        self.btn_ouvir = c.Botao((28 + 235 - 110, 0, 220, 64), "Ouvir",
                                 lambda: setattr(self.app, "toast", True),
                                 fundo=tema.DOURADO, cor_texto=tema.PRETO,
                                 icone="ic_ouvir", cor_icone=tema.PRETO, raio=32,
                                 tamanho=23)
        self._reposicionar_ouvir()
        self.botoes = [self.btn_ouvir, self._pista_btn(1252 - 200, 634,
                                                       self._sem_pista_cartoes())]

    def _reposicionar_ouvir(self):
        self.btn_ouvir.rect.center = (28 + 235, 427 + 28)

    def _sem_pista_cartoes(self):
        restantes = [o for o in self.spec["opcoes"]
                     if o != self.spec["certa"] and o not in self.fora
                     and o not in self.errada]
        return len(restantes) < 2

    def _pista_cartoes(self):
        restantes = [o for o in self.spec["opcoes"]
                     if o != self.spec["certa"] and o not in self.fora
                     and o not in self.errada]
        if len(restantes) < 2:
            return
        self.fora.add(restantes[-1])
        self.pistas += 1
        self.botoes[-1].inativo = self._sem_pista_cartoes()

    def _evento_cartoes(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            for r, op in zip(self.op_rects, self.ordem):
                if r.collidepoint(pos) and op not in self.fora and op not in self.errada:
                    self._responder_opcao(op)

    def _responder_opcao(self, op):
        if op == self.spec["certa"]:
            self._acertar()
        else:
            self.errada.add(op)
            self._errar([self.spec["palavra"]], desafios.mensagem_erro(self.no, op))
            self.botoes[-1].inativo = self._sem_pista_cartoes()

    def _desenhar_cartoes(self, surf):
        painel = pygame.Rect(28, 160, 470, 534)
        pygame.draw.rect(surf, tema.PRETO, painel, border_radius=30)
        cy = painel.centery
        c.texto(surf, self.spec["palavra"], (painel.centerx, cy - 76),
                tema.FREDOKA_BOLD, 84, tema.BRANCO, ancora="center")
        if self.app.toast:
            c.texto(surf, "Som disponível em breve", (painel.centerx, cy + 104),
                    tema.NUNITO_BOLD, 20, tema.BRANCO, ancora="center")
        c.texto(surf, "Significado", (520, 160), tema.FREDOKA_SEMI, 24, tema.PRETO)
        for r, op in zip(self.op_rects, self.ordem):
            self._desenhar_opcao(surf, r, op, 32)

    def _desenhar_opcao(self, surf, r, op, tam):
        fora = getattr(self, "fora", set())
        if op in self.errada:
            bg, fg, bd = tema.ROSA_SUAVE, tema.VERMELHO_TEXTO, tema.VERMELHO
        elif op in fora:
            bg, fg, bd = tema.BEGE_LINHA, tema.CINZA_CLARO, tema.BEGE_BOTAO  # noqa: E501
        elif r.collidepoint(c.RATO):
            bg, fg, bd = c.escurecer(tema.BRANCO, 0.94), tema.PRETO, tema.PRETO
        else:
            bg, fg, bd = tema.BRANCO, tema.PRETO, tema.PRETO
        pygame.draw.rect(surf, bg, r, border_radius=26)
        pygame.draw.rect(surf, bd, r, width=4, border_radius=26)
        fonte = recursos.fonte(tema.FREDOKA_SEMI, tam)
        img = fonte.render(op, True, fg)
        larg = img.get_width()
        x = r.centerx - larg // 2
        if op in self.errada:
            ic = recursos.icone("ic_errado", 30, fg)
            x -= 21
            surf.blit(ic, ic.get_rect(midright=(x + 0, r.centery)))
            x += 12
        surf.blit(img, img.get_rect(midleft=(x, r.centery)))

    # ===================================================================
    # PLURAL
    # ===================================================================
    def _construir_plural(self):
        self.ordem = list(self.spec["opcoes"])
        random.shuffle(self.ordem)
        self.errada = set()
        self.dica = False
        self.op_rects = []
        gx, gy = 520, 200
        cw = (732 - 2 * 18) // 3
        for i in range(3):
            self.op_rects.append(pygame.Rect(gx + i * (cw + 18), gy, cw, 150))
        self.botoes = [self._pista_btn(1252 - 200, 634, False)]

    def _sem_pista_plural(self):
        return self.dica

    def _pista_plural(self):
        if not self.dica:
            self.dica = True
            self.pistas += 1
            self.botoes[-1].inativo = True

    def _evento_plural(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            for r, op in zip(self.op_rects, self.ordem):
                if r.collidepoint(pos) and op not in self.errada:
                    if op == self.spec["certa"]:
                        self._acertar()
                    else:
                        self.errada.add(op)
                        self._errar([self.spec["palavra"]],
                                    desafios.mensagem_erro(self.no))

    def _desenhar_plural(self, surf):
        painel = pygame.Rect(28, 160, 470, 534)
        pygame.draw.rect(surf, tema.PRETO, painel, border_radius=30)
        c.texto(surf, "mutu", (painel.centerx, painel.centery - 20), tema.FREDOKA_BOLD,
                96, tema.BRANCO, ancora="center")
        c.texto(surf, "pessoa", (painel.centerx, painel.centery + 60), tema.NUNITO_BOLD,
                30, tema.BRANCO, ancora="center")
        c.texto(surf, "Qual é o plural?", (520, 160), tema.FREDOKA_SEMI, 30, tema.PRETO)
        for r, op in zip(self.op_rects, self.ordem):
            self._desenhar_opcao(surf, r, op, 38)
        # Kota + balão (dica)
        kx, ky = 520, 420
        kota = pygame.transform.smoothscale(recursos.imagem("kota.png"), (132, 132))
        surf.blit(kota, (kx, ky))
        if self.dica:
            from ui.janelas import _balao
            balao = pygame.Rect(kx + 132 + 28 + 16, ky + 24, 732 - 132 - 28 - 16, 86)
            _balao(surf, balao, self.spec["dica"], 25)

    # ===================================================================
    # FORMA A PALAVRA
    # ===================================================================
    def _construir_forma(self):
        self.slots = [None, None, None, None]
        self.preso = set()
        self.soltas_usadas = set()
        self.painel = pygame.Rect(28, 160, 1224, 534)
        larg_slot, alt_slot = 92, 100
        total = 6 * larg_slot + 5 * 14
        x0 = self.painel.centerx - total // 2
        sy = self.painel.y + 200
        self.fixos_rects = [pygame.Rect(x0 + i * (larg_slot + 14), sy, larg_slot, alt_slot)
                            for i in range(2)]
        self.slot_rects = [pygame.Rect(x0 + (i + 2) * (larg_slot + 14), sy, larg_slot, alt_slot)
                           for i in range(4)]
        sy2 = sy + alt_slot + 24
        total2 = 4 * 84 + 3 * 14
        x2 = self.painel.centerx - total2 // 2
        self.solta_rects = [pygame.Rect(x2 + i * (84 + 14), sy2, 84, 88) for i in range(4)]
        by = self.painel.bottom - 30 - 60
        self.btn_confirmar = c.Botao((0, by, 300, 60), "Confirmar", self._confirmar_forma,
                                     fundo=tema.VERMELHO, cor_texto=tema.BRANCO, raio=32,
                                     icone="ic_certo", tamanho=21, inativo=True,
                                     estilo_inativo="bt")
        pista = self._pista_btn(0, by, False)
        total_b = 200 + 16 + 300
        bx = self.painel.centerx - total_b // 2
        pista.rect.x = bx
        self.btn_confirmar.rect.x = bx + 200 + 16
        self.botoes = [pista, self.btn_confirmar]

    def _forma_completo(self):
        return None not in self.slots

    def _pista_forma(self):
        livre = next((i for i in range(4) if i not in self.preso), None)
        if livre is None or len(self.preso) > 2:
            return
        t = FORMA_CERTA[livre]
        for i in range(4):
            if self.slots[i] == t:
                self.slots[i] = None
        self.slots[livre] = t
        self.preso.add(livre)
        self.pistas += 1
        self._actualizar_forma()

    def _actualizar_forma(self):
        self.soltas_usadas = {s for s in self.slots if s is not None}
        self.btn_confirmar.inativo = not self._forma_completo()

    def _confirmar_forma(self):
        palavra = "".join(LETRAS_FORMA[i] for i in self.slots)
        if palavra == self.spec["alvo"]:
            self._acertar()
        else:
            self._errar(["muxima"], desafios.mensagem_erro(self.no))
            self.slots = [s if i in self.preso else None for i, s in enumerate(self.slots)]
            self._actualizar_forma()

    def _evento_forma(self, ev, pos):
        if ev.type != pygame.MOUSEBUTTONUP or ev.button != 1:
            return
        for i, r in enumerate(self.slot_rects):
            if r.collidepoint(pos) and i not in self.preso and self.slots[i] is not None:
                self.slots[i] = None
                self._actualizar_forma()
                return
        for t, r in enumerate(self.solta_rects):
            if r.collidepoint(pos) and t not in self.soltas_usadas:
                livre = next((i for i in range(4) if self.slots[i] is None), None)
                if livre is not None:
                    self.slots[livre] = t
                    self._actualizar_forma()
                return

    def _tile(self, surf, r, letra, bg, fg, borda, tracejado=False):
        pygame.draw.rect(surf, bg, r, border_radius=20)
        if borda:
            pygame.draw.rect(surf, borda, r, width=3, border_radius=20)
        if letra:
            c.texto(surf, letra, r.center, tema.FREDOKA_BOLD, 52, fg, ancora="center")

    def _desenhar_forma(self, surf):
        pygame.draw.rect(surf, tema.BRANCO, self.painel, border_radius=26)
        # Kota + balão
        kota = pygame.transform.smoothscale(recursos.imagem("kota.png"), (108, 108))
        kx = self.painel.centerx - 300
        surf.blit(kota, (kx, self.painel.y + 26))
        from ui.janelas import _balao
        balao = pygame.Rect(kx + 108 + 28 + 16, self.painel.y + 44, 360, 72)
        _balao(surf, balao, f"Pista: {self.spec['pista_texto']}", 26)
        # fixos M U
        for r, letra in zip(self.fixos_rects, "MU"):
            self._tile(surf, r, letra, tema.PRETO, tema.BRANCO, tema.PRETO)
        # slots
        for i, r in enumerate(self.slot_rects):
            t = self.slots[i]
            if i in self.preso:
                self._tile(surf, r, LETRAS_FORMA[t], tema.PRETO, tema.BRANCO, tema.PRETO)
            elif t is None:
                self._tile(surf, r, "", tema.BEGE_CLARO, tema.PRETO, tema.CINZA)
            else:
                self._tile(surf, r, LETRAS_FORMA[t], tema.DOURADO, tema.PRETO, tema.PRETO)
        # soltas
        for t, r in enumerate(self.solta_rects):
            usada = t in self.soltas_usadas
            cor = tema.DOURADO
            tile = pygame.Surface(r.size, pygame.SRCALPHA)
            pygame.draw.rect(tile, cor, (0, 0, r.width, r.height), border_radius=20)
            pygame.draw.rect(tile, tema.DOURADO_ESCURO, (0, r.height - 7, r.width, 7),
                             border_bottom_left_radius=20, border_bottom_right_radius=20)
            if usada:
                tile.set_alpha(64)
            surf.blit(tile, r.topleft)
            if not usada:
                c.texto(surf, LETRAS_FORMA[t], r.center, tema.FREDOKA_BOLD, 44,
                        tema.PRETO, ancora="center")

    # ===================================================================
    # PALAVRAS CRUZADAS
    # ===================================================================
    def _construir_cruzadas(self):
        self.grelha = csp.grelha_cruzadas()
        self.letras = {k: "" for k in self.grelha["celulas"]}
        self.lpreso = set()
        self.mal = set()
        self.foco_cel = None
        self.painel = pygame.Rect(28, 160, 1224, 534)
        tam, gap = 76, 5
        total = 6 * tam + 5 * gap
        self.gx = self.painel.right - 56 - total
        self.gy = self.painel.centery - total // 2
        by = self.painel.y + 534 - 60 - 90
        pista = self._pista_btn(self.painel.x + 40, by, self._sem_pista_cruzadas())
        self.btn_confirmar = c.Botao((self.painel.x + 40 + 200 + 16, by, 240, 60),
                                     "Confirmar", self._confirmar_cruzadas,
                                     fundo=tema.VERMELHO, cor_texto=tema.BRANCO,
                                     raio=32, icone="ic_certo", tamanho=21,
                                     inativo=True, estilo_inativo="bt")
        self.botoes = [pista, self.btn_confirmar]

    def _cel_rect(self, lin, col):
        return pygame.Rect(self.gx + (col - 1) * 81, self.gy + (lin - 1) * 81, 76, 76)

    def _cruz_incompleto(self):
        return any(not self.letras[k] for k in self.letras)

    def _sem_pista_cruzadas(self):
        erradas = [k for k in self.letras if self.letras[k] != self.grelha["celulas"][k]["sol"]]
        return len(erradas) < 2

    def _pista_cruzadas(self):
        for k, info in self.grelha["celulas"].items():
            if k not in self.lpreso and self.letras[k] != info["sol"]:
                self.letras[k] = info["sol"]
                self.lpreso.add(k)
                self.mal.discard(k)
                self.pistas += 1
                break
        self.botoes[0].inativo = self._sem_pista_cruzadas()
        self._actualizar_cruz()

    def _actualizar_cruz(self):
        self.btn_confirmar.inativo = self._cruz_incompleto()

    def _confirmar_cruzadas(self):
        mal = [k for k, info in self.grelha["celulas"].items()
               if self.letras[k] != info["sol"]]
        if not mal:
            self._acertar()
            return
        self.mal = set(mal)
        colp = self.grelha["coluna_palavra"]
        palavras = list({colp[k.split(",")[1]] for k in mal})
        self._errar(palavras, desafios.mensagem_erro(self.no))

    def _evento_cruzadas(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for k in self.letras:
                lin, col = map(int, k.split(","))
                if self._cel_rect(lin, col).collidepoint(pos) and k not in self.lpreso:
                    self.foco_cel = k
                    return
        elif ev.type == pygame.KEYDOWN and self.foco_cel:
            k = self.foco_cel
            if ev.key == pygame.K_BACKSPACE:
                if self.letras[k]:
                    self.letras[k] = ""
                else:
                    self._mover_foco(-1)
            elif ev.key == pygame.K_DOWN:
                self._mover_foco(1)
            elif ev.key == pygame.K_UP:
                self._mover_foco(-1)
            elif ev.unicode and ev.unicode.isalpha():
                self.letras[k] = ev.unicode.upper()[-1]
                self.mal.discard(k)
                self._mover_foco(1)
            self._actualizar_cruz()

    def _mover_foco(self, direcao):
        if not self.foco_cel:
            return
        lin, col = map(int, self.foco_cel.split(","))
        for _ in range(6):
            lin += direcao
            k = f"{lin},{col}"
            if k in self.letras and k not in self.lpreso:
                self.foco_cel = k
                return

    def _desenhar_cruzadas(self, surf):
        pygame.draw.rect(surf, tema.BRANCO, self.painel, border_radius=26)
        # pistas
        x = self.painel.x + 40
        y = self.painel.y + 24
        c.texto(surf, "Horizontal", (x, y), tema.FREDOKA_SEMI, 25, tema.PRETO)
        y += 44
        for num, txt in self.grelha["pistas_horizontais"]:
            self._pista_linha(surf, x, y, num, txt)
            y += 48
        y += 10
        c.texto(surf, "Vertical", (x, y), tema.FREDOKA_SEMI, 25, tema.PRETO)
        y += 44
        for num, txt in self.grelha["pistas_verticais"]:
            self._pista_linha(surf, x, y, num, txt)
            y += 48
        # grelha fixa (MUXIMA) na linha 2
        for i, letra in enumerate(self.grelha["fixas_palavra"]):
            r = self._cel_rect(self.grelha["fixas_linha"], i + 1)
            pygame.draw.rect(surf, tema.PRETO, r, border_radius=14)
            if i == 0:
                c.texto(surf, str(self.grelha["fixas_num"]), (r.x + 9, r.y + 6),
                        tema.FREDOKA_BOLD, 17, tema.BRANCO)
            c.texto(surf, letra, r.center, tema.FREDOKA_BOLD, 38, tema.BRANCO,
                    ancora="center")
        # células editáveis
        for k, info in self.grelha["celulas"].items():
            lin, col = map(int, k.split(","))
            r = self._cel_rect(lin, col)
            mal = k in self.mal
            if mal:
                bg, bd = tema.ROSA_SUAVE, tema.VERMELHO
            elif k in self.lpreso:
                bg, bd = tema.GRELHA_OURO, tema.PRETO
            else:
                bg, bd = tema.BRANCO, tema.PRETO
            if k == self.foco_cel:
                bd = tema.FOCO
            pygame.draw.rect(surf, bg, r, border_radius=14)
            pygame.draw.rect(surf, bd, r, width=3, border_radius=14)
            if info["num"]:
                c.texto(surf, str(info["num"]), (r.x + 10, r.y + 6), tema.FREDOKA_BOLD,
                        17, tema.PRETO)
            if mal:
                ic = recursos.icone("ic_errado", 20, tema.VERMELHO)
                surf.blit(ic, ic.get_rect(topright=(r.right - 5, r.y + 5)))
            if self.letras[k]:
                c.texto(surf, self.letras[k], r.center, tema.FREDOKA_BOLD, 38,
                        tema.PRETO, ancora="center")

    def _pista_linha(self, surf, x, y, num, txt):
        caixa = pygame.Rect(x, y, 38, 38)
        pygame.draw.rect(surf, tema.GRELHA_OURO, caixa, border_radius=12)
        c.texto(surf, str(num), caixa.center, tema.FREDOKA_BOLD, 21, tema.PRETO,
                ancora="center")
        c.texto(surf, txt, (x + 52, caixa.centery), tema.NUNITO_BOLD, 23, tema.PRETO,
                ancora="midleft")
