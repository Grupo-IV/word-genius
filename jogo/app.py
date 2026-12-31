"""O App: estado do jogo, troca de ecrãs e acções de alto nível.

Guarda o ecrã actual, a janela aberta, os jogadores, a partida, o histórico
e as definições. Os ecrãs chamam os métodos daqui. Com um ``ficheiro``, tudo
fica gravado depois de cada resposta e ao sair.
"""

import importlib

from ia import aprendizagem
from jogo import config, desafios, gravacao, partida as mod_partida
from jogo.partida import Historico, Partida
from ui import barra as barra_mod
from ui import componentes, desenho, tema
from ui.audio import Audio

_ECRAS = {
    "abertura": ("ecras.abertura", "Abertura"),
    "inicio": ("ecras.inicio", "Inicio"),
    "quem": ("ecras.quem", "Quem"),
    "como": ("ecras.como", "Como"),
    "mapa": ("ecras.mapa", "Mapa"),
    "desafio": ("ecras.desafio", "Desafio"),
    "fim": ("ecras.fim", "Fim"),
    "resultado": ("ecras.resultado", "Resultado"),
    "dicionario": ("ecras.dicionario", "Dicionario"),
    "progresso": ("ecras.progresso", "Progresso"),
    "nivel": ("ecras.nivel", "Nivel"),
    "demo": ("ecras.demo", "Demo"),
}

_MODAIS = {
    "entrada": ("ui.janelas", "Entrada"),
    "licao": ("ui.janelas", "Licao"),
    "certo": ("ui.janelas", "RespostaCerta"),
    "errado": ("ui.janelas", "RespostaErrada"),
    "pausa": ("ui.janelas", "Pausa"),
    "pensar": ("ui.pensar", "Pensar"),
    "pensar_kota": ("ui.pensar", "PensarKota"),
}

DEFINICOES = {"som": True, "musica": True, "ecra_inteiro": False, "qualidade": "auto"}
QUALIDADES = ("auto", "alta", "leve")
JOGADORES = ["Jogador 1", "Jogador 2", "Jogador 3"]
DUR_TRANSICAO = 0.22


def _carregar(registo, nome):
    modulo, classe = registo[nome]
    return getattr(importlib.import_module(modulo), classe)


class App:
    def __init__(self, ficheiro=None, abertura=False):
        self.ficheiro = ficheiro
        self.a_correr = True
        self.mapa = mod_partida.carregar_mapa()
        self.jogadores = list(JOGADORES)
        self.sel = 0
        self.novo = False
        self.alcunha = ""
        self.partida: Partida | None = None
        self.historico: dict[int, Historico] = {}
        self.anterior = None
        self.definicoes = dict(DEFINICOES)
        self.q = ""
        self.tema = None         # tema escolhido no Dicionário
        self.toast = False
        self.alvo = None
        self.nivel = 1           # nível escolhido para a próxima viagem
        self.desbloqueou = False # a última vitória abriu um nível novo
        self.res = None          # resultado da última resposta
        self.kand_visto = None   # posição animada do Kandengue no mapa
        self.transicao = 0.0
        self.audio = Audio()
        componentes.AO_CLICAR = lambda: self.audio.tocar("clique")

        self.barra = barra_mod.Barra({
            "inicio": lambda: self.ir("inicio"),
            "mapa": self.abrir_mapa,
            "dicionario": lambda: self.ir("dicionario"),
            "progresso": lambda: self.ir("progresso"),
            "definicoes": self.abrir_pausa,
        })
        self.modal = None
        self.modal_anterior = None  # janela a que se volta depois da do Kota
        self.ecra = None
        self.ecra_desafio = None
        self._fundo = None       # (modal, ecrã escurecido) enquanto há uma janela
        self._ler()
        self._aplicar_som(musica=not abertura)
        self.ir("abertura" if abertura else "inicio")

    # -- gravação --
    @staticmethod
    def definicoes_de(dados: dict) -> dict:
        """Definições gravadas, ignorando valores estragados."""
        lidas = dados.get("definicoes")
        lidas = lidas if isinstance(lidas, dict) else {}
        fora = dict(DEFINICOES)
        for k in ("som", "musica", "ecra_inteiro"):
            if isinstance(lidas.get(k), bool):
                fora[k] = lidas[k]
        if lidas.get("qualidade") in QUALIDADES:
            fora["qualidade"] = lidas["qualidade"]
        return fora

    def _ler(self):
        dados = gravacao.ler(self.ficheiro) if self.ficheiro else {}
        self.definicoes = self.definicoes_de(dados)
        try:
            jogadores = [str(n) for n in dados["jogadores"]]
            sel = int(dados["sel"])
            historico = {int(j): Historico.de_dict(h)
                         for j, h in dados["historico"].items()}
            if not 0 <= sel < len(jogadores):
                raise ValueError("jogador inválido")
        except (KeyError, TypeError, ValueError, AttributeError):
            return
        self.jogadores, self.sel, self.historico = jogadores, sel, historico
        try:
            if dados.get("partida"):
                p = Partida.de_dict(self.mapa, dados["partida"])
                if not 0 <= p.jogador < len(jogadores):
                    raise ValueError("jogador inválido")
                self.partida = p
                p.escolhas = self.hist().escolhas
        except (KeyError, TypeError, ValueError, AttributeError):
            self.partida = None
        # saiu depois de acertar, antes de «Continuar viagem»
        if self.partida and self.partida.desafio and self.partida.desafio["resolvido"]:
            self._fechar_desafio()

    def gravar(self):
        if self.ficheiro is None:
            return
        gravacao.gravar(self.ficheiro, {
            "versao": 1,
            "jogadores": self.jogadores,
            "sel": self.sel,
            "definicoes": self.definicoes,
            "historico": {str(j): h.para_dict() for j, h in self.historico.items()},
            "partida": self.partida.para_dict() if self.partida else None,
        })

    def sair(self):
        self.gravar()
        self.a_correr = False

    # -- histórico --
    def hist(self, jogador=None) -> Historico:
        j = self.sel if jogador is None else jogador
        if self.partida and jogador is None:
            j = self.partida.jogador
        return self.historico.setdefault(j, Historico())

    # -- navegação --
    @property
    def em_curso(self) -> bool:
        return self.partida is not None and not self.partida.fim

    @property
    def desafio_ativo(self) -> bool:
        return self.em_curso and self.partida.desafio is not None

    def ir(self, nome):
        self.modal = self.modal_anterior = None
        self.novo = False
        self.ecra = _carregar(_ECRAS, nome)(self)
        self.transicao = DUR_TRANSICAO

    def abrir_mapa(self):
        """Mapa: retoma a viagem ou, sem partida, abre o modo «Explorar»."""
        if self.em_curso:
            self.retomar()
        else:
            self.ir("mapa")

    def retomar(self):
        if not self.em_curso:
            return
        if not self.desafio_ativo:
            self.ir("mapa")
            return
        self.modal = None
        if self.ecra_desafio is None:
            self.ecra_desafio = _carregar(_ECRAS, "desafio")(self)
        self.ecra = self.ecra_desafio
        self.transicao = DUR_TRANSICAO

    def abrir_pausa(self):
        self.abrir_modal("pausa")

    def escape(self):
        """Tecla Esc: salta a abertura, fecha a janela aberta ou abre a pausa."""
        if self.modal is not None:
            self.modal.escape()
        elif self.ecra.sem_barra:
            self.ecra.saltar()
        else:
            self.abrir_pausa()

    def como_se_joga(self):
        if isinstance(self.ecra, _carregar(_ECRAS, "como")):
            self.modal = None
        else:
            self.anterior = self._nome_ecra()
            self.ir("como")

    def fechar_como(self):
        if self.anterior == "desafio" and self.desafio_ativo:
            self.retomar()
        else:
            self.ir(self.anterior or "inicio")

    def _nome_ecra(self):
        for nome, (_, classe) in _ECRAS.items():
            if type(self.ecra).__name__ == classe:
                return nome
        return "inicio"

    # -- modais --
    def abrir_modal(self, nome):
        self.modal = _carregar(_MODAIS, nome)(self)

    def fechar_modal(self):
        self.modal, self.modal_anterior = self.modal_anterior, None

    def ver_raciocinio(self):
        """Mostra a inferência do Kota por cima da resposta e depois volta a ela."""
        anterior = self.modal
        self.abrir_modal("pensar_kota")
        self.modal_anterior = anterior

    @staticmethod
    def _plural_de(s):
        return s["palavra"] if s["tipo"] == "plural" else None

    # -- jogadores --
    def escolher_jogador(self, i):
        self.sel = i
        self.novo = False
        self.ecra.construir()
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
        self.gravar()

    # -- partida --
    def escolher_nivel(self):
        """Depois de escolher o jogador: propõe o nível mais alto que já abriu."""
        self.nivel = self.historico.setdefault(self.sel, Historico()).nivel_max
        self.ir("nivel")

    def novo_jogo(self, nivel=1):
        h = self.historico.setdefault(self.sel, Historico())
        self.nivel = nivel
        self.desbloqueou = False
        avanco = config.NIVEIS[nivel]["avanco"] + aprendizagem.ajuste_avanco(h)
        self.partida = Partida(self.mapa, jogador=self.sel, avanco=avanco, nivel=nivel,
                               escolhas=h.escolhas)
        self.toast = False
        self.ecra_desafio = None
        self.kand_visto = None
        self.ir("mapa")
        self.gravar()

    def comecar_viagem(self):
        """«Começar»: quem joga pela primeira vez vê antes «Como se joga»."""
        self.novo_jogo(self.nivel)
        h = self.hist()
        if not h.jogos and not h.vistas:
            self.anterior = "mapa"
            self.ir("como")

    def comecar_outra(self, nivel=None):
        self.sel = self.partida.jogador
        self.novo_jogo(nivel or self.partida.nivel)

    def entrar_paragem(self, no):
        self.alvo = no
        self.abrir_modal("entrada")

    def viajar(self):
        """Fecha a janela e mostra a viagem no mapa antes do desafio."""
        self.modal = None
        self.audio.tocar("viagem")
        self.ecra.viajar(self.alvo, self.comecar_desafio)

    def comecar_desafio(self):
        if self.alvo is None:
            return
        no, self.alvo = self.alvo, None
        p, h = self.partida, self.hist()
        h.registar_escolha(p.pos, no)
        p.avancar(no)
        if desafios.tipo(no) == "cruzadas":
            s = desafios.spec(no, grelha=desafios.grelha_nova(h, p.usadas, p.nivel))
        else:
            palavra = desafios.escolher_palavra(no, h, p.usadas, p.nivel)
            s = desafios.spec(no, palavra, p.nivel)
        p.usadas += desafios.palavras_do_desafio(s)
        p.desafio = {"no": no, "spec": s, "tentativas": 0, "pistas": 0,
                     "resolvido": False, "extra": {}}
        self.toast = False
        self.ecra_desafio = None
        self.retomar()
        novas = h.por_ensinar(desafios.palavras_do_desafio(s))
        if novas:
            h.vistas += novas
            self.res = {"lista": [(w, desafios.significado(w)) for w in novas]}
            self.abrir_modal("licao")
        self.gravar()

    def responder_certo(self, no, tentativas, pistas):
        s = self.partida.desafio["spec"]
        palavras = desafios.palavras_do_desafio(s)
        ganho = self.partida.acertar(palavras, tentativas, pistas)
        embalo = self.partida.contar_embalo(tentativas)
        for p in palavras:
            self.hist().registar_acerto(p)
        self.partida.desafio["resolvido"] = True
        self.res = {"certo": True, "ganho": ganho, "lista": desafios.lista_acerto(s),
                    "nota": desafios.nota_acerto(s), "plural_de": self._plural_de(s)}
        if embalo:
            self.res["nota"] = ("Vais embalado! O Kandengue perde 1 turno. "
                                + self.res["nota"]).strip()
        self.audio.tocar("certo")
        self.abrir_modal("certo")
        self.gravar()

    def responder_errado(self, no, palavras, mensagem):
        rival = self.partida.errar(palavras)
        for p in palavras:
            self.hist().registar_erro(p)
        self.res = {"certo": False, "msg": mensagem, "rival": rival,
                    "plural_de": self._plural_de(self.partida.desafio["spec"])}
        self.audio.tocar("errado")
        self.abrir_modal("errado")
        self.gravar()

    def _fechar_desafio(self) -> bool:
        """Arruma o desafio resolvido. Devolve True se a viagem acabou."""
        self.res = None
        self.toast = False
        self.partida.desafio = None
        self.ecra_desafio = None
        if not self.partida.terminar():
            return False
        self.hist().registar_jogo(self.partida.certas)
        self.desbloqueou = (self.partida.ganhou
                            and self.hist().registar_vitoria(self.partida.nivel))
        return True

    def continuar_viagem(self):
        acabou = self._fechar_desafio()
        self.ir("fim" if acabou else "mapa")
        if acabou:
            self.audio.tocar("vitoria" if self.partida.ganhou else "derrota")
        self.gravar()

    def terminar_quiz(self, pontos):
        h = self.hist()
        h.recorde_mapa = max(h.recorde_mapa, pontos)
        self.audio.tocar("vitoria")
        self.gravar()

    # -- definições --
    def _aplicar_som(self, musica=True):
        self.audio.som = self.definicoes["som"]
        self.audio.musica = self.definicoes["musica"]
        if musica:
            self.audio.actualizar_musica()

    def alternar(self, nome):
        """Muda uma definição: liga/desliga ou passa à qualidade seguinte."""
        if nome == "qualidade":
            i = QUALIDADES.index(self.definicoes[nome])
            self.definicoes[nome] = QUALIDADES[(i + 1) % len(QUALIDADES)]
        else:
            self.definicoes[nome] = not self.definicoes[nome]
        self._aplicar_som(musica=not self.ecra.sem_barra)
        self.gravar()

    # -- ciclo --
    def actualizar(self, dt):
        self.transicao = max(0.0, self.transicao - dt)
        if self.modal is None:
            self.ecra.actualizar(dt)

    def tratar_evento(self, ev, pos):
        if self.modal is not None:
            self.modal.tratar_evento(ev, pos)
            return
        if not self.ecra.sem_barra and self.barra.tratar_evento(ev, pos):
            return
        self.ecra.tratar_evento(ev, pos)

    def desenhar(self, surf):
        if self.modal is None:
            self._fundo = None
            self._desenhar_ecra(surf)
        else:
            # o ecrã por trás está parado: desenha-se uma vez e reaproveita-se
            chave = (self.modal, surf.fis.get_size())
            if self._fundo is None or self._fundo[0] != chave:
                self._desenhar_ecra(surf)
                desenho.veu(surf, tema.PRETO, tema.MODAL_VEU[3])
                self._fundo = (chave, surf.fis.copy())
            else:
                surf.fis.blit(self._fundo[1], (0, 0))
            self.modal.desenhar(surf)
        if self.transicao > 0:
            desenho.veu(surf, tema.FUNDO, int(255 * self.transicao / DUR_TRANSICAO))

    def _desenhar_ecra(self, surf):
        surf.fill(tema.FUNDO)
        self.ecra.desenhar(surf)
        if not self.ecra.sem_barra:
            p = self.ecra.partida_visivel()
            self.barra.desenhar(surf, self.ecra.nav_ativo, p is not None,
                                p.turnos if p else 0, p.pontos if p else 0)
