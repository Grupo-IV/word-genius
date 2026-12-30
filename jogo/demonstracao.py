"""Modo demonstração: dois agentes, o Viajante e o Kandengue, jogam entre si.

Usa as regras normais da partida, com um histórico próprio: não mexe na
viagem nem no progresso dos jogadores. Não importa o Pygame.
"""

from ia import aprendizagem
from ia.viajante import Plano, Viajante
from jogo import config, desafios
from jogo.partida import Historico, Partida


def _turnos(n) -> str:
    n = f"{n:.1f}".replace(".", ",").removesuffix(",0")
    return f"{n} turno" if n == "1" else f"{n} turnos"


class Demonstracao:
    def __init__(self, mapa, nivel: int = 1, historico: Historico | None = None,
                 erro: float = config.DEMO_ERRO, **viajante):
        self.mapa = mapa
        self.hist = Historico() if historico is None else historico
        avanco = config.NIVEIS[nivel]["avanco"] + aprendizagem.ajuste_avanco(self.hist)
        self.partida = Partida(mapa, avanco=avanco, nivel=nivel, escolhas=self.hist.escolhas)
        self.viajante = Viajante(erro, **viajante)
        self.plano: Plano | None = None
        self.desafio = ""          # como correu o último desafio
        self.planear()

    # -- jogadas --
    def planear(self) -> Plano:
        self.plano = self.viajante.decidir(self.partida.mapa_jogador(), self.partida.pos)
        return self.plano

    def avancar(self):
        """O Viajante segue o plano; o Kandengue anda e decide a armadilha."""
        p, no = self.partida, self.plano.destino
        self.hist.registar_escolha(p.pos, no)
        p.avancar(no)

    def responder(self):
        """O Viajante responde ao desafio da paragem onde está."""
        p, no = self.partida, self.partida.pos
        if desafios.tipo(no) == "cruzadas":
            palavras = list(desafios.grelha_nova(self.hist, p.usadas, p.nivel)["palavras"])
        else:
            palavras = [desafios.escolher_palavra(no, self.hist, p.usadas, p.nivel)]
        p.usadas += palavras
        falhas = self.viajante.responder()
        for _ in range(falhas):
            p.errar(palavras)
            for w in palavras:
                self.hist.registar_erro(w)
        ganho = p.acertar(palavras, falhas, 0)
        for w in palavras:
            self.hist.registar_acerto(w)
        embalo = p.contar_embalo(falhas)
        como = ("acertou à primeira" if falhas == 0 else
                f"falhou {falhas} {'vez' if falhas == 1 else 'vezes'} e acertou")
        self.desafio = f"{desafios.nome(no)}: {como} (+{ganho} pontos)."
        if embalo:
            self.desafio += " O Kandengue perde 1 turno."
        if p.terminar():
            self.hist.registar_jogo(p.certas)

    def jogar(self) -> bool:
        """Joga a viagem até ao fim. Devolve True se o Viajante ganhou."""
        while not self.partida.fim:
            self.planear()
            self.avancar()
            self.responder()
        return self.partida.ganhou

    # -- o que cada agente está a pensar --
    def texto_viajante(self) -> str:
        nome, plano = self.mapa.nome, self.plano
        return (f"De {nome(self.partida.pos)}, escolhe {nome(plano.destino)}. Conta gastar "
                f"{_turnos(plano.falta)} até Malanje. Analisou {plano.expandidas} paragens.")

    def texto_kandengue(self) -> str:
        p, nome = self.partida, self.mapa.nome
        if p.rival.pos == self.mapa.chegada:
            return "Já chegou a Malanje."
        caminho, falta, exp = p.rival.plano(p.mapa_rival())
        espera = f"Parte depois de {_turnos(p.avanco_restante())}. " if p.avanco_restante() else ""
        return (f"{espera}Vai para {nome(caminho[1])}. Faltam-lhe {_turnos(falta)}. "
                f"Analisou {exp} paragens.")

    def texto_armadilha(self) -> str:
        p, d, nome = self.partida, self.partida.decisao, self.mapa.nome
        total = p.regras["armadilhas"]
        if total == 0:
            return "Neste nível não usa armadilhas."
        if d is None:
            return ("Já usou todas as armadilhas." if len(p.armadilhas) >= total else
                    "Ainda não decidiu nenhuma armadilha.")
        texto = f"Analisou {d['nos']} posições"
        if not p.regras["aprende"]:
            texto += f" e cortou {d['cortes']} ramos"
        if not d["ligacao"]:
            return texto + ". Guardou a armadilha para mais à frente."
        a, b = d["ligacao"]
        return (f"{texto}. Pôs uma armadilha entre {nome(a)} e {nome(b)}: espera "
                f"{_turnos(d['valor'])} do Viajante, em vez de {_turnos(d['base'])}.")

    def texto_previsao(self) -> str:
        """O que o Kandengue aprendeu sobre a próxima escolha do Viajante (nível 3)."""
        p = self.partida
        probs = aprendizagem.probabilidades_escolha(p.escolhas, self.mapa, p.pos)
        if not p.regras["aprende"] or not probs:
            return ""
        return "Prevê: " + " ou ".join(
            f"{self.mapa.nome(b)} ({round(100 * v)}%)" for b, v in probs.items()) + "."
