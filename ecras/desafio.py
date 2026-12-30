"""Ecrãs 6 a 9: os quatro desafios (Cartões, Forma a palavra, Palavras
cruzadas e Desafio do plural)."""

import random

import pygame

from ecras.base import Ecra
from jogo import desafios
from ui import componentes as c
from ui import desenho, recursos, tema
from ui.janelas import _balao

TECLAS = {getattr(pygame, f"K_{n}"): n - 1 for n in range(1, 5)}
TECLAS |= {getattr(pygame, f"K_KP{n}"): n - 1 for n in range(1, 5)}


class Desafio(Ecra):
    nav_ativo = "Mapa"

    def construir(self):
        # Tudo o que muda fica em ``desafio["extra"]``, que é gravado com a partida
        self.desafio = self.app.partida.desafio
        self.extra = self.desafio["extra"]
        self.no = self.desafio["no"]
        self.spec = self.desafio["spec"]
        self.tipo = self.spec["tipo"]
        self.botoes = []
        self.max_pistas = self.app.partida.regras["pistas"]
        getattr(self, f"_construir_{self.tipo}")()

    # ===================================================================
    # Correcção comum
    # ===================================================================
    def _acertar(self):
        self.app.responder_certo(self.no, self.desafio["tentativas"], self.desafio["pistas"])

    def _errar(self, palavras, mensagem):
        self.desafio["tentativas"] += 1
        self.app.responder_errado(self.no, palavras, mensagem)

    def _sem_mais_pistas(self):
        return self.max_pistas is not None and self.desafio["pistas"] >= self.max_pistas

    def _pista_btn(self, x, y, inativo):
        self.btn_pista = c.Botao((x, y, 200, 60), "Pista (−2)", self.pista, fundo=tema.BRANCO,
                       cor_texto=tema.PRETO, borda=tema.PRETO, esp_borda=3, raio=32,
                       icone="ic_pista", cor_icone=tema.PRETO, tamanho=21,
                       inativo=inativo, estilo_inativo="bt")
        return self.btn_pista

    def pista(self):
        if self._sem_mais_pistas():
            return
        antes = self.desafio["pistas"]
        getattr(self, f"_pista_{self.tipo}")()
        if self.desafio["pistas"] > antes:
            self.app.audio.tocar("pista")
            self.app.gravar()

    # ===================================================================
    # Cabeçalho
    # ===================================================================
    def _cabecalho(self, surf):
        c.texto(surf, desafios.nome(self.no), (28, 120), tema.FREDOKA_BOLD, 34,
                tema.PRETO, ancora="midleft")
        reg = tema.REGIOES[self.app.mapa.regiao(self.no)]
        nome = self.app.mapa.nome(self.no)
        rot = nome if nome == reg["nome"] else f"{nome} · {reg['nome']}"
        w = recursos.fonte(tema.NUNITO_XBOLD, 18).size(rot)[0] + 40
        chip = pygame.Rect(0, 0, w, 40)
        chip.midright = (1252, 120)
        desenho.rect(surf, reg["bg"], chip, border_radius=20)
        c.texto(surf, rot, chip.center, tema.NUNITO_XBOLD, 18, reg["fg"],
                ancora="center")

    def tratar_evento(self, ev, pos):
        getattr(self, f"_evento_{self.tipo}")(ev, pos)
        super().tratar_evento(ev, pos)

    def desenhar(self, surf):
        self._cabecalho(surf)
        if self._sem_mais_pistas():
            self.btn_pista.inativo = True
        getattr(self, f"_desenhar_{self.tipo}")(surf)
        for b in self.botoes:
            b.desenhar(surf)

    # ===================================================================
    # CARTÕES
    # ===================================================================
    def _baralhar(self):
        self.ordem = self.extra.setdefault(
            "ordem", random.sample(self.spec["opcoes"], len(self.spec["opcoes"])))
        self.errada = self.extra.setdefault("errada", [])

    def _opcao_escolhida(self, ev, pos):
        """Opção clicada ou escolhida com as teclas 1 a 4, se ainda contar."""
        i = None
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            i = next((i for i, r in enumerate(self.op_rects) if r.collidepoint(pos)), None)
        elif ev.type == pygame.KEYDOWN:
            i = TECLAS.get(ev.key)
        if i is None or i >= len(self.ordem):
            return None
        op = self.ordem[i]
        return None if op in self.errada or op in self.extra.get("fora", ()) else op

    def _construir_cartoes(self):
        self._baralhar()
        self.fora = self.extra.setdefault("fora", [])
        self.op_rects = []
        gx, gy = 520, 194
        cw, ch = (732 - 18) // 2, (616 - 194 - 18) // 2
        for i in range(4):
            r = pygame.Rect(gx + (i % 2) * (cw + 18), gy + (i // 2) * (ch + 18), cw, ch)
            self.op_rects.append(r)
        self.btn_ouvir = c.Botao((28 + 235 - 110, 0, 220, 64), "Ouvir",
                                 self._ouvir,
                                 fundo=tema.DOURADO, cor_texto=tema.PRETO,
                                 icone="ic_ouvir", cor_icone=tema.PRETO, raio=32,
                                 tamanho=23)
        self._reposicionar_ouvir()
        self.botoes = [self._pista_btn(1252 - 200, 634, self._sem_pista_cartoes())]
        if not self.spec.get("inverso"):  # ouvir a palavra dava a resposta
            self.botoes.insert(0, self.btn_ouvir)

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
        self.fora.append(random.choice(restantes))
        self.desafio["pistas"] += 1
        self.botoes[-1].inativo = self._sem_pista_cartoes()

    def _evento_cartoes(self, ev, pos):
        op = self._opcao_escolhida(ev, pos)
        if op is None:
            return
        if op == self.spec["certa"]:
            self._acertar()
        else:
            self.errada.append(op)
            self._errar([self.spec["palavra"]], desafios.mensagem_erro(self.spec, op))
            self.botoes[-1].inativo = self._sem_pista_cartoes()

    def _ouvir(self):
        """Toca a palavra; sem gravação, avisa que ainda não existe."""
        self.app.toast = not self.app.audio.tem_palavra(self.spec["palavra"])
        self.app.audio.falar(self.spec["palavra"])

    def _desenhar_cartoes(self, surf):
        painel = pygame.Rect(28, 160, 470, 534)
        desenho.rect(surf, tema.PRETO, painel, border_radius=30)
        cy = painel.centery
        pergunta = self.spec.get("pergunta", self.spec["palavra"])
        tam = c.tamanho_que_cabe(pergunta, tema.FREDOKA_BOLD, 84, painel.width - 50)
        c.texto(surf, pergunta, (painel.centerx, cy - 76),
                tema.FREDOKA_BOLD, tam, tema.BRANCO, ancora="center")
        if self.app.toast:
            c.texto(surf, "Som disponível em breve", (painel.centerx, cy + 104),
                    tema.NUNITO_BOLD, 20, tema.BRANCO, ancora="center")
        rotulo = "Em kimbundu" if self.spec.get("inverso") else "Significado"
        c.texto(surf, rotulo, (520, 160), tema.FREDOKA_SEMI, 24, tema.PRETO)
        for r, op in zip(self.op_rects, self.ordem):
            self._desenhar_opcao(surf, r, op, 32)

    def _desenhar_opcao(self, surf, r, op, tam):
        fora = self.extra.get("fora", ())
        if op in self.errada:
            bg, fg, bd = tema.ROSA_SUAVE, tema.VERMELHO_TEXTO, tema.VERMELHO
        elif op in fora:
            bg, fg, bd = tema.BEGE_LINHA, tema.CINZA_CLARO, tema.BEGE_BOTAO  # noqa: E501
        elif r.collidepoint(c.RATO):
            bg, fg, bd = c.escurecer(tema.BRANCO, 0.94), tema.PRETO, tema.PRETO
        else:
            bg, fg, bd = tema.BRANCO, tema.PRETO, tema.PRETO
        desenho.rect(surf, bg, r, border_radius=26)
        desenho.rect(surf, bd, r, width=4, border_radius=26)
        tam = c.tamanho_que_cabe(op, tema.FREDOKA_SEMI, tam, r.width - 70)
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
        self._baralhar()
        self.op_rects = []
        gx, gy = 520, 200
        cw = (732 - 2 * 18) // 3
        for i in range(3):
            self.op_rects.append(pygame.Rect(gx + i * (cw + 18), gy, cw, 150))
        self.botoes = [self._pista_btn(1252 - 200, 634, self.extra.get("dica", False))]

    def _pista_plural(self):
        if not self.extra.get("dica"):
            self.extra["dica"] = True
            self.desafio["pistas"] += 1
            self.botoes[-1].inativo = True

    def _evento_plural(self, ev, pos):
        op = self._opcao_escolhida(ev, pos)
        if op is None:
            return
        if op == self.spec["certa"]:
            self._acertar()
        else:
            self.errada.append(op)
            self._errar([self.spec["palavra"]], desafios.mensagem_erro(self.spec))

    def _desenhar_plural(self, surf):
        painel = pygame.Rect(28, 160, 470, 534)
        desenho.rect(surf, tema.PRETO, painel, border_radius=30)
        tam = c.tamanho_que_cabe(self.spec["palavra"], tema.FREDOKA_BOLD, 96, painel.width - 50)
        c.texto(surf, self.spec["palavra"], (painel.centerx, painel.centery - 20), tema.FREDOKA_BOLD,
                tam, tema.BRANCO, ancora="center")
        c.texto(surf, self.spec["significado"], (painel.centerx, painel.centery + 60), tema.NUNITO_BOLD,
                30, tema.BRANCO, ancora="center")
        c.texto(surf, "Qual é o plural?", (520, 160), tema.FREDOKA_SEMI, 30, tema.PRETO)
        for r, op in zip(self.op_rects, self.ordem):
            self._desenhar_opcao(surf, r, op, 38)
        # Kota + balão (dica)
        kx, ky = 520, 420
        kota = recursos.figura("kota.png", (132, 132))
        surf.blit(kota, (kx, ky))
        if self.extra.get("dica"):
            balao = pygame.Rect(kx + 132 + 28 + 16, ky + 24, 732 - 132 - 28 - 16, 86)
            _balao(surf, balao, self.spec["dica"], 25)

    # ===================================================================
    # FORMA A PALAVRA
    # ===================================================================
    def _construir_forma(self):
        self.letras_soltas = self.spec["soltas"]
        n = self.n = len(self.letras_soltas)
        self.slots = self.extra.setdefault("slots", [None] * n)
        self.preso = self.extra.setdefault("preso", [])
        self.painel = pygame.Rect(28, 160, 1224, 534)
        larg_slot, alt_slot = 92, 100
        nf = len(self.spec["fixas"])
        total = (n + nf) * larg_slot + (n + nf - 1) * 14
        x0 = self.painel.centerx - total // 2
        sy = self.painel.y + 200
        self.fixos_rects = [pygame.Rect(x0 + i * (larg_slot + 14), sy, larg_slot, alt_slot)
                            for i in range(nf)]
        self.slot_rects = [pygame.Rect(x0 + (i + nf) * (larg_slot + 14), sy, larg_slot, alt_slot)
                           for i in range(n)]
        sy2 = sy + alt_slot + 24
        total2 = n * 84 + (n - 1) * 14
        x2 = self.painel.centerx - total2 // 2
        self.solta_rects = [pygame.Rect(x2 + i * (84 + 14), sy2, 84, 88) for i in range(n)]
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
        self._actualizar_forma()

    def _forma_completo(self):
        return None not in self.slots

    def _pista_forma(self):
        if self._sem_pista_forma():
            return
        livre = next(i for i in range(self.n) if i not in self.preso)
        presas = {self.slots[i] for i in self.preso}
        t = next(t for t, letra in enumerate(self.letras_soltas)
                 if letra == self.spec["alvo"][livre] and t not in presas)
        if t in self.slots:
            self.slots[self.slots.index(t)] = None
        self.slots[livre] = t
        self.preso.append(livre)
        self.desafio["pistas"] += 1
        self._actualizar_forma()

    def _actualizar_forma(self):
        self.soltas_usadas = {s for s in self.slots if s is not None}
        self.btn_confirmar.inativo = not self._forma_completo()
        self.botoes[0].inativo = self._sem_pista_forma()

    def _sem_pista_forma(self):
        return self.n - len(self.preso) < 2  # nunca dá a palavra toda

    def _confirmar_forma(self):
        palavra = "".join(self.letras_soltas[i] for i in self.slots)
        if palavra == self.spec["alvo"]:
            self._acertar()
        else:
            self._errar([self.spec["palavra"]], desafios.mensagem_erro(self.spec))
            self.slots[:] = [s if i in self.preso else None for i, s in enumerate(self.slots)]
            self._actualizar_forma()

    def _evento_forma(self, ev, pos):
        if ev.type == pygame.KEYDOWN:
            self._tecla_forma(ev)
            return
        if ev.type != pygame.MOUSEBUTTONUP or ev.button != 1:
            return
        for i, r in enumerate(self.slot_rects):
            if r.collidepoint(pos) and i not in self.preso and self.slots[i] is not None:
                self.slots[i] = None
                self._actualizar_forma()
                return
        for t, r in enumerate(self.solta_rects):
            if r.collidepoint(pos) and t not in self.soltas_usadas:
                self._por_letra(t)
                return

    def _por_letra(self, t):
        if None in self.slots:
            self.slots[self.slots.index(None)] = t
            self._actualizar_forma()

    def _tecla_forma(self, ev):
        if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.foco.indice < 0:
                self.btn_confirmar.activar()
        elif ev.key == pygame.K_BACKSPACE:
            cheias = [i for i, s in enumerate(self.slots)
                      if s is not None and i not in self.preso]
            if cheias:
                self.slots[cheias[-1]] = None
                self._actualizar_forma()
        else:
            t = next((t for t, letra in enumerate(self.letras_soltas)
                      if letra == ev.unicode.upper() and t not in self.soltas_usadas), None)
            if t is not None:
                self._por_letra(t)

    def _tile(self, surf, r, letra, bg, fg, borda):
        desenho.rect(surf, bg, r, border_radius=20)
        if borda:
            desenho.rect(surf, borda, r, width=3, border_radius=20)
        if letra:
            c.texto(surf, letra, r.center, tema.FREDOKA_BOLD, 52, fg, ancora="center")

    def _desenhar_forma(self, surf):
        desenho.rect(surf, tema.BRANCO, self.painel, border_radius=26)
        # Kota + balão
        kota = recursos.figura("kota.png", (108, 108))
        kx = self.painel.centerx - 300
        surf.blit(kota, (kx, self.painel.y + 26))
        balao = pygame.Rect(kx + 108 + 28 + 16, self.painel.y + 44, 360, 72)
        _balao(surf, balao, f"Pista: {self.spec['significado']}", 26)
        # fixos M U
        for r, letra in zip(self.fixos_rects, self.spec["fixas"]):
            self._tile(surf, r, letra, tema.PRETO, tema.BRANCO, tema.PRETO)
        # slots
        for i, r in enumerate(self.slot_rects):
            t = self.slots[i]
            if i in self.preso:
                self._tile(surf, r, self.letras_soltas[t], tema.PRETO, tema.BRANCO, tema.PRETO)
            elif t is None:
                self._tile(surf, r, "", tema.BEGE_CLARO, tema.PRETO, tema.CINZA)
            else:
                self._tile(surf, r, self.letras_soltas[t], tema.DOURADO, tema.PRETO, tema.PRETO)
        # soltas
        for t, r in enumerate(self.solta_rects):
            usada = t in self.soltas_usadas
            cor = tema.DOURADO
            tile = desenho.Superficie(r.size)
            desenho.rect(tile, cor, (0, 0, r.width, r.height), border_radius=20)
            desenho.rect(tile, tema.DOURADO_ESCURO, (0, r.height - 7, r.width, 7),
                             border_bottom_left_radius=20, border_bottom_right_radius=20)
            if usada:
                tile.set_alpha(64)
            surf.blit(tile, r.topleft)
            if not usada:
                c.texto(surf, self.letras_soltas[t], r.center, tema.FREDOKA_BOLD, 44,
                        tema.PRETO, ancora="center")

    # ===================================================================
    # PALAVRAS CRUZADAS
    # ===================================================================
    def _construir_cruzadas(self):
        self.grelha = self.spec["grelha"]
        self.letras = self.extra.setdefault(
            "letras", {k: "" for k in self.grelha["celulas"]})
        self.lpreso = self.extra.setdefault("lpreso", [])
        self.mal = set()
        self.foco_cel = next((k for k in self.letras if not self.letras[k]), None)
        self.painel = pygame.Rect(28, 160, 1224, 534)
        tam, gap = 76, 5
        total = 6 * tam + 5 * gap
        self.gx = self.painel.right - 56 - total
        self.gy = self.painel.centery - total // 2
        by = self.painel.y + 534 - 60 - 90
        pista = self._pista_btn(self.painel.x + 40, by, False)
        self.btn_confirmar = c.Botao((self.painel.x + 40 + 200 + 16, by, 240, 60),
                                     "Confirmar", self._confirmar_cruzadas,
                                     fundo=tema.VERMELHO, cor_texto=tema.BRANCO,
                                     raio=32, icone="ic_certo", tamanho=21,
                                     inativo=True, estilo_inativo="bt")
        self.botoes = [pista, self.btn_confirmar]
        self._actualizar_cruz()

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
                self.lpreso.append(k)
                self.mal.discard(k)
                self.desafio["pistas"] += 1
                break
        self._actualizar_cruz()

    def _actualizar_cruz(self):
        self.btn_confirmar.inativo = self._cruz_incompleto()
        self.botoes[0].inativo = self._sem_pista_cruzadas()

    def _confirmar_cruzadas(self):
        mal = [k for k, info in self.grelha["celulas"].items()
               if self.letras[k] != info["sol"]]
        if not mal:
            self._acertar()
            return
        self.mal = set(mal)
        palavras = sorted({self.grelha["dona"][k] for k in mal})
        self._errar(palavras, desafios.mensagem_erro(self.spec))

    def _evento_cruzadas(self, ev, pos):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for k in self.letras:
                lin, col = map(int, k.split(","))
                if self._cel_rect(lin, col).collidepoint(pos) and k not in self.lpreso:
                    self.foco_cel = k
                    return
        elif ev.type == pygame.KEYDOWN and self.foco_cel:
            k = self.foco_cel
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.foco.indice < 0:
                    self.btn_confirmar.activar()
                return
            if ev.key == pygame.K_BACKSPACE:
                if k in self.lpreso:
                    self._mover_foco(-1)
                elif self.letras[k]:
                    self.letras[k] = ""
                else:
                    self._mover_foco(-1)
            elif ev.key == pygame.K_DOWN:
                self._mover_foco(1)
            elif ev.key == pygame.K_UP:
                self._mover_foco(-1)
            elif ev.unicode and ev.unicode.isalpha():
                if k not in self.lpreso:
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
        desenho.rect(surf, tema.BRANCO, self.painel, border_radius=26)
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
        # palavra já preenchida
        for k, letra in self.grelha["fixas"].items():
            r = self._cel_rect(*map(int, k.split(",")))
            desenho.rect(surf, tema.PRETO, r, border_radius=14)
            if k == self.grelha["fixas_inicio"]:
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
            desenho.rect(surf, bg, r, border_radius=14)
            desenho.rect(surf, bd, r, width=3, border_radius=14)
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
        desenho.rect(surf, tema.GRELHA_OURO, caixa, border_radius=12)
        c.texto(surf, str(num), caixa.center, tema.FREDOKA_BOLD, 21, tema.PRETO,
                ancora="center")
        c.texto(surf, txt, (x + 52, caixa.centery), tema.NUNITO_BOLD, 23, tema.PRETO,
                ancora="midleft")
