"""O App: estado do jogo, troca de ecrãs e acções de alto nível.

Segue o comportamento do protótipo: ecrã actual, modal, jogadores, partida,
histórico e definições. Os ecrãs chamam os métodos daqui.
"""

import importlib

from jogo import config, desafios, partida as mod_partida
from jogo.partida import Historico
from ui import barra as barra_mod

_ECRAS = {
    "inicio": ("ecras.inicio", "Inicio"),
    "quem": ("ecras.quem", "Quem"),
    "como": ("ecras.como", "Como"),
    "mapa": ("ecras.mapa", "Mapa"),
    "desafio": ("ecras.desafio", "Desafio"),
    "fim": ("ecras.fim", "Fim"),
    "resultado": ("ecras.resultado", "Resultado"),
    "dicionario": ("ecras.dicionario", "Dicionario"),
    "progresso": ("ecras.progresso", "Progresso"),
}

_MODAIS = {
    "entrada": ("ui.janelas", "Entrada"),
    "certo": ("ui.janelas", "RespostaCerta"),
    "errado": ("ui.janelas", "RespostaErrada"),
    "pausa": ("ui.janelas", "Pausa"),
}


def _carregar(registo, nome):
    modulo, classe = registo[nome]
    return getattr(importlib.import_module(modulo), classe)


class App:
    def __init__(self):
        self.mapa = mod_partida.carregar_mapa()
        self.jogadores = ["Jogador 1", "Jogador 2", "Jogador 3"]
        self.sel = 0
        self.novo = False
        self.alcunha = ""
        self.partida: mod_partida.Partida | None = None
        self.historico: dict[int, Historico] = {}
        self.anterior = None
        self.som = True
        self.musica = True
        self.q = ""
        self.reg = None
        self.toast = False
        self.alvo = None
        self.res = None  # resultado da última resposta

        self.barra = barra_mod.Barra({
            "inicio": lambda: self.ir("inicio"),
            "mapa": self.retomar,
            "dicionario": lambda: self.ir("dicionario"),
            "progresso": lambda: self.ir("progresso"),
            "definicoes": self.abrir_pausa,
        })
        self.modal = None
        self.ecra = None
        self.ecra_desafio = None
        self.desafio_ativo = False
        self.ir("inicio")

    # -- histórico --
    def hist(self, jogador=None) -> Historico:
        j = self.sel if jogador is None else jogador
        if self.partida and jogador is None:
            j = self.partida.jogador
        return self.historico.setdefault(j, Historico())

    # -- navegação --
    def ir(self, nome):
        self.modal = None
        self.novo = False
        self.ecra = _carregar(_ECRAS, nome)(self)

    def retomar(self):
        if not (self.partida and not self.partida.fim):
            return
        if self.desafio_ativo and self.ecra_desafio is not None:
            self.modal = None
            self.ecra = self.ecra_desafio
        else:
            self.ir("mapa")

    def abrir_pausa(self):
        self.abrir_modal("pausa")

    def como_se_joga(self):
        if isinstance(self.ecra, _carregar(_ECRAS, "como")):
            self.modal = None
        else:
            self.anterior = self._nome_ecra()
            self.ir("como")

    def _nome_ecra(self):
        for nome, (_, classe) in _ECRAS.items():
            if type(self.ecra).__name__ == classe:
                return nome
        return "inicio"

    # -- modais --
    def abrir_modal(self, nome):
        self.modal = _carregar(_MODAIS, nome)(self)

    def fechar_modal(self):
        self.modal = None

    # -- jogadores --
    def escolher_jogador(self, i):
        self.sel = i
        self.novo = False
        self.ecra.actualizar_foco()

    def abrir_novo_jogador(self):
        self.novo = True
        self.alcunha = ""
        self.ecra.actualizar_foco()

    def criar_jogador(self):
        nome = self.alcunha.strip()
        if not nome:
            return
        self.jogadores.append(nome)
        self.sel = len(self.jogadores) - 1
        self.novo = False
        self.alcunha = ""
        self.ecra.construir()
        self.ecra.actualizar_foco()

    # -- partida --
    def novo_jogo(self):
        self.partida = mod_partida.Partida(self.mapa, jogador=self.sel)
        self.toast = False
        self.desafio_ativo = False
        self.ecra_desafio = None
        self.ir("mapa")

    def comecar_outra(self):
        self.novo_jogo()

    def entrar_paragem(self, no):
        self.alvo = no
        self.abrir_modal("entrada")

    def comecar_desafio(self):
        if self.alvo is None:
            return
        self.partida.avancar(self.alvo)
        self.alvo = None
        self.toast = False
        self.desafio_ativo = True
        self.modal = None
        self.novo = False
        self.ecra_desafio = _carregar(_ECRAS, "desafio")(self)
        self.ecra = self.ecra_desafio

    def responder_certo(self, no, tentativas, pistas):
        palavras = desafios.palavras_do_no(no)
        ganho = self.partida.acertar(palavras, tentativas, pistas)
        for p in palavras:
            self.hist().registar_acerto(p)
        self.res = {"certo": True, "ganho": ganho, "lista": desafios.lista_acerto(no)}
        self.abrir_modal("certo")

    def responder_errado(self, no, palavras, mensagem):
        rival = self.partida.errar(palavras)
        for p in palavras:
            self.hist().registar_erro(p)
        self.res = {"certo": False, "msg": mensagem, "rival": rival}
        self.abrir_modal("errado")

    def continuar_viagem(self):
        self.modal = None
        self.res = None
        self.desafio_ativo = False
        self.ecra_desafio = None
        if self.partida.chegou():
            self.partida.terminar()
            self.hist().registar_jogo(self.partida.certas)
            self.toast = False
            self.ir("fim")
        else:
            self.toast = False
            self.ir("mapa")

    # -- definições --
    def alternar_som(self):
        self.som = not self.som

    def alternar_musica(self):
        self.musica = not self.musica

    # -- estado para a barra --
    def _contexto_barra(self):
        tem = self.partida is not None
        em_curso = tem and not self.partida.fim
        turnos = self.partida.turnos if tem else 0
        pontos = self.partida.pontos if tem else 0
        return self.ecra.nav_ativo, tem, turnos, pontos, em_curso

    # -- ciclo --
    def tratar_evento(self, ev, pos):
        if self.modal is not None:
            self.modal.tratar_evento(ev, pos)
            return
        if self.barra.tratar_evento(ev, pos):
            return
        self.ecra.tratar_evento(ev, pos)

    def desenhar(self, surf):
        from ui import tema
        surf.fill(tema.FUNDO)
        self.ecra.desenhar(surf)
        ativo, tem, turnos, pontos, em_curso = self._contexto_barra()
        self.barra.desenhar(surf, ativo, tem, turnos, pontos, mapa_ok=em_curso)
        if self.modal is not None:
            self.modal.desenhar(surf)
