"""Janelas que mostram o raciocínio verdadeiro da IA: a do Kandengue e a do Kota."""

import pygame

from ia import aprendizagem, regras
from jogo import config, desafios
from ui import componentes as c
from ui import desenho, recursos, tema
from ui.janelas import Modal


def _num(v) -> str:
    return f"{v:.1f}".replace(".", ",").removesuffix(",0")


def _plural(n, um, varios) -> str:
    return f"{n} {um if n == 1 else varios}"


def explicar(app) -> list[tuple[str, str, str]]:
    """(título, técnica, texto) de cada parte do raciocínio, para o estado actual."""
    p, nome = app.partida, app.mapa.nome
    caminho, falta, exp = p.rival.plano(p.mapa_rival())
    if p.rival.pos == app.mapa.chegada:
        plano = "Já chegou a Malanje."
    else:
        plano = ("Caminho: " + ", ".join(nome(n) for n in caminho) + f". Falta-lhe gastar "
                 f"{_plural(falta, 'turno', 'turnos')}. Analisou {_plural(exp, 'paragem', 'paragens')}"
                 " e volta a calcular sempre que chega a uma.")
    d, total = p.decisao, p.regras["armadilhas"]
    tecnica = "Expectimax" if p.regras["aprende"] else "Minimax com alfa-beta"
    if total == 0:
        decisao = "Neste nível não usa armadilhas. Começa a usá-las no nível 2."
    elif d is None:
        decisao = ("Já usou todas as armadilhas." if len(p.armadilhas) >= total else
                   "Ainda não partiu. Decide quando chegares à próxima paragem.")
    else:
        decisao = (f"Analisou {_plural(d['nos'], 'posição', 'posições')} e cortou "
                   f"{_plural(d['cortes'], 'ramo', 'ramos')}. " if not p.regras["aprende"] else
                   f"Analisou {_plural(d['nos'], 'posição', 'posições')}. ")
        if d["ligacao"]:
            a, b = d["ligacao"]
            decisao += (f"Pôs a armadilha entre {nome(a)} e {nome(b)}: espera que gastes "
                        f"{_num(d['valor'])} turnos até ao fim, em vez de {_num(d['base'])}.")
        else:
            decisao += "Guardou a armadilha: mais à frente atrasa-te tanto ou mais."
    probs = aprendizagem.probabilidades_escolha(p.escolhas, app.mapa, p.pos)
    taxa = round(100 * aprendizagem.taxa_erro(app.hist()))
    if probs:
        aprende = f"De {nome(p.pos)}, prevê que vais para " + " ou ".join(
            f"{nome(b)} ({round(100 * v)}%)" for b, v in probs.items()) + ". "
        aqui = sum(p.escolhas.get(p.pos + b, 0) for b in probs)
        aprende += (f"Aprendeu com {_plural(sum(p.escolhas.values()), 'escolha tua', 'escolhas tuas')}"
                    f", {aqui} nesta paragem. ")
    else:
        aprende = ""
    aprende += f"Estima em {taxa}% a tua probabilidade de errar a próxima resposta."
    if p.avanco > p.regras["avanco"]:
        aprende += " Por isso, deu-te mais 1 turno de avanço."
    if not p.regras["aprende"]:
        aprende += " Só usa a previsão do caminho no nível 3."
    peso = _num(p.rival.peso)
    return [("Planeia", f"Procura A* (peso {peso})", plano), ("Decide", tecnica, decisao),
            ("Aprende contigo", "Probabilidades", aprende)]


class Pensar(Modal):
    LARG = 860
    TITULO, FIGURA = "Como pensa o Kandengue", "kandengue.png"

    def __init__(self, app):
        self.partes = self.explicar(app)
        self.alturas = [54 + 27 * len(c.quebrar(t, tema.NUNITO_BOLD, 19, self.LARG - 72 - 40))
                        for _, _, t in self.partes]
        altura = 122 + sum(h + 12 for h in self.alturas) + 10 + 60 + 28
        self.rect = pygame.Rect((config.LARGURA - self.LARG) // 2,
                                (config.ALTURA - altura) // 2, self.LARG, altura)
        super().__init__(app)

    def explicar(self, app):
        return explicar(app)

    def construir(self):
        self.botoes = [c.Botao((self.rect.centerx - 150, self.rect.bottom - 28 - 60, 300, 60),
                               "Entendi", self.app.fechar_modal, raio=30, tamanho=22)]

    def desenhar_dialogo(self, surf):
        r = self.rect
        desenho.rect(surf, tema.BRANCO, r, border_radius=34)
        fig = recursos.figura(self.FIGURA, (80, 80))
        surf.blit(fig, (r.x + 36, r.y + 24))
        c.texto(surf, self.TITULO, (r.x + 136, r.y + 64), tema.FREDOKA_BOLD, 34,
                tema.PRETO, ancora="midleft")
        y = r.y + 122
        for (titulo, tecnica, texto), h in zip(self.partes, self.alturas):
            caixa = pygame.Rect(r.x + 36, y, r.width - 72, h)
            desenho.rect(surf, tema.BEGE_CLARO, caixa, border_radius=20)
            c.texto(surf, titulo, (caixa.x + 20, y + 24), tema.FREDOKA_SEMI, 22, tema.PRETO,
                    ancora="midleft")
            c.texto(surf, tecnica, (caixa.right - 20, y + 24), tema.NUNITO_XBOLD, 17,
                    tema.VERMELHO_ESCURO, ancora="midright")
            c.texto_multilinha(surf, texto, (caixa.x + 20, y + 40), tema.NUNITO_BOLD, 19,
                               tema.PRETO, caixa.width - 40, entrelinha=1.35)
            y += h + 12


class PensarKota(Pensar):
    """Os factos, as regras disparadas e a conclusão do desafio do plural."""
    TITULO, FIGURA = "Como pensa o Kota", "kota.png"

    def explicar(self, app):
        palavra = app.res["plural_de"]
        factos, passos, conclusao = regras.explicar(palavra, desafios.PALAVRAS[palavra]["tipo"])
        return [("Factos", "O que sabe da palavra", factos),
                *((f"Regra {i}", "Encadeamento para a frente", p)
                  for i, p in enumerate(passos, 1)),
                ("Conclusão", "Inferência", conclusao)]
