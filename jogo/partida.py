"""Regras da partida: mapa, turnos, pontos, pistas e vitória/derrota.

Não importa o Pygame, para poder ser testado sem abrir a janela do jogo.
"""

import json
import random

from ia import adversario, aprendizagem, astar
from ia.rival import Kandengue
from jogo import config


# ---------------------------------------------------------------------------
# Mapa
# ---------------------------------------------------------------------------
class Mapa:
    def __init__(self, dados: dict):
        self.paragens = dados["paragens"]
        self.ligacoes = dados["ligacoes"]
        self.partida = dados["partida"]
        self.chegada = dados["chegada"]
        self.curvas = dados.get("curvas", {})

    def custo(self, a: str, b: str) -> int | None:
        return self.ligacoes.get(a, {}).get(b)

    def vizinhos(self, a: str) -> dict:
        return self.ligacoes.get(a, {})

    def com_custos(self, extras: dict[str, int]) -> "Mapa":
        """O mesmo mapa com turnos a mais em algumas ligações ({"AB": 1})."""
        return Mapa({"paragens": self.paragens, "partida": self.partida,
                     "chegada": self.chegada, "curvas": self.curvas,
                     "ligacoes": {a: {b: c + extras.get(a + b, 0) for b, c in viz.items()}
                                  for a, viz in self.ligacoes.items()}})

    def regiao(self, paragem: str) -> str:
        return self.paragens[paragem]["regiao"]

    def nome(self, paragem: str) -> str:
        return self.paragens[paragem]["nome"]

    def pos(self, paragem: str) -> tuple[float, float]:
        """Longitude e latitude da paragem."""
        lon, lat = self.paragens[paragem]["pos"]
        return (lon, lat)


def carregar_mapa() -> Mapa:
    with open(config.MAPA_JSON, encoding="utf-8") as f:
        return Mapa(json.load(f))


# ---------------------------------------------------------------------------
# Histórico de cada jogador
# ---------------------------------------------------------------------------
class Historico:
    def __init__(self):
        self.palavras: dict[str, dict[str, int]] = {}
        self.jogos: list[int] = []
        self.vistas: list[str] = []  # palavras que o Kota já ensinou
        self.recorde_mapa = 0        # melhor resultado em «Onde fica?»
        self.escolhas: dict[str, int] = {}  # {"AB": vezes que foi de A para B}
        self.nivel_max = 1           # nível mais alto já desbloqueado

    def _palavra(self, p: str) -> dict:
        return self.palavras.setdefault(p, {"ok": 0, "mal": 0})

    def registar_acerto(self, p: str):
        self._palavra(p)["ok"] += 1

    def registar_erro(self, p: str):
        self._palavra(p)["mal"] += 1

    def registar_escolha(self, a: str, b: str):
        self.escolhas[a + b] = self.escolhas.get(a + b, 0) + 1

    def registar_vitoria(self, nivel: int) -> bool:
        """Desbloqueia o nível seguinte. Devolve True se era novo."""
        seguinte = nivel + 1
        if seguinte not in config.NIVEIS or seguinte <= self.nivel_max:
            return False
        self.nivel_max = seguinte
        return True

    def registar_jogo(self, certas: int):
        self.jogos.append(certas)

    def dominadas(self) -> list[str]:
        return [p for p, v in self.palavras.items() if v["ok"] > v["mal"]]

    def dificeis(self) -> list[str]:
        return [p for p, v in self.palavras.items() if v["mal"] > 0 and v["ok"] <= v["mal"]]

    def descoberta(self, p: str) -> bool:
        return self.palavras.get(p, {}).get("ok", 0) > 0

    def por_ensinar(self, palavras) -> list[str]:
        return [p for p in palavras if p not in self.vistas and not self.descoberta(p)]

    def para_dict(self) -> dict:
        return dict(vars(self))

    @classmethod
    def de_dict(cls, d: dict) -> "Historico":
        h = cls()
        h.palavras = {str(p): {"ok": int(v["ok"]), "mal": int(v["mal"])}
                      for p, v in d["palavras"].items()}
        h.jogos = [int(n) for n in d["jogos"]]
        h.vistas = [str(p) for p in d.get("vistas", [])]
        h.recorde_mapa = int(d.get("recorde_mapa", 0))
        h.escolhas = {str(k): int(n) for k, n in d.get("escolhas", {}).items()}
        h.nivel_max = max(1, min(max(config.NIVEIS), int(d.get("nivel_max", 1))))
        return h


# ---------------------------------------------------------------------------
# Partida
# ---------------------------------------------------------------------------
_CAMPOS = ("jogador", "avanco", "pos", "caminho", "turnos", "pontos", "perdidos",
           "seguidas", "erros", "certas", "rival_primeiro", "fim", "ganhou",
           "aprendidas", "rever", "usadas", "desafio")
_CAMPOS_IA = ("nivel", "custos", "chuva", "armadilhas", "parado", "chegou_em", "decisao",
              "embalo")


class Partida:
    def __init__(self, mapa: Mapa, jogador: int = 0, avanco: int | None = None,
                 nivel: int = 1, escolhas: dict | None = None):
        self.mapa = mapa
        self.nivel = nivel
        self.regras = config.NIVEIS[nivel]
        if avanco is None:
            avanco = self.regras["avanco"]
        self.escolhas = {} if escolhas is None else escolhas  # do histórico do jogador
        self.rival = Kandengue(mapa.partida, config.PESO_HEURISTICA)
        self.parado = 0                    # turnos que o Kandengue ainda vai perder
        self.chegou_em: int | None = None  # turno em que o Kandengue chegou
        self.custos: list[int] = []        # turnos gastos em cada ligação do caminho
        self.chuva: list[str] = []         # ligações com chuva
        self.armadilhas: list[str] = []    # ligações com armadilha
        self.embalo = 0                    # acertos seguidos à primeira
        self.decisao: dict | None = None   # última decisão do Kandengue, para a mostrar
        self.custo_melhor = astar.custo_melhor(mapa)
        self.jogador = jogador
        self.avanco = avanco
        self.pos = mapa.partida
        self.caminho = [mapa.partida]
        self.turnos = 0
        self.pontos = 0
        self.perdidos = 0        # turnos que o Kandengue perdeu
        self.seguidas = 0        # erros seguidos
        self.erros = 0
        self.certas = 0
        self.rival_primeiro = False
        self.fim = False
        self.ganhou = False
        self.aprendidas: list[str] = []
        self.rever: list[str] = []
        self.usadas: list[str] = []        # palavras que já saíram em desafios
        self.desafio: dict | None = None   # desafio em curso (ver ecras/desafio.py)
        self._mudar_chuva()

    # -- gravação --
    def para_dict(self) -> dict:
        return {**{k: getattr(self, k) for k in _CAMPOS + _CAMPOS_IA},
                "rival": self.rival.para_dict()}

    @classmethod
    def de_dict(cls, mapa: Mapa, d: dict) -> "Partida":
        antiga = "rival" not in d  # gravada antes de haver níveis
        p = cls(mapa, nivel=1 if antiga else d["nivel"])
        for k in _CAMPOS if antiga else _CAMPOS + _CAMPOS_IA:
            setattr(p, k, d[k])
        if antiga:
            p._refazer_antiga()
        else:
            p.rival = Kandengue.de_dict(mapa, d["rival"], config.PESO_HEURISTICA)
        ligado = all(mapa.custo(a, b) for a, b in zip(p.caminho, p.caminho[1:]))
        if (not p.caminho or p.caminho[0] != mapa.partida or p.caminho[-1] != p.pos
                or not ligado):
            raise ValueError("caminho gravado inválido")
        if len(p.custos) != len(p.caminho) - 1 or not all(
                mapa.custo(*lig) for lig in p.chuva + p.armadilhas):
            raise ValueError("estradas gravadas inválidas")
        return p

    def _refazer_antiga(self):
        """Põe o Kandengue onde estaria numa partida gravada sem o seu estado."""
        self.custos = [self.mapa.custo(a, b) or 0
                       for a, b in zip(self.caminho, self.caminho[1:])]
        for i in range(max(0, self.turnos - self.perdidos - self.avanco)):
            if self.rival.agir(self.mapa):
                self.chegou_em = self.avanco + self.perdidos + i + 1
        self.parado = max(0, self.perdidos - max(0, self.turnos - self.avanco))

    # -- turnos --
    def gastar(self, n: int):
        """O jogador gasta turnos e, em cada um, o Kandengue também age."""
        mapa = self.mapa_rival()
        for _ in range(n):
            self.turnos += 1
            if self.chegou_em is not None:
                self.rival_primeiro = self.rival_primeiro or self.turnos > self.chegou_em
            elif self.turnos <= self.avanco:
                continue
            elif self.parado:
                self.parado -= 1
            elif self.rival.agir(mapa):
                self.chegou_em = self.turnos

    # -- estradas --
    def mapa_rival(self) -> Mapa:
        """Custos para o Kandengue: conta a chuva, mas não as armadilhas dele."""
        return self.mapa.com_custos(dict.fromkeys(self.chuva, config.CHUVA_CUSTA))

    def mapa_jogador(self) -> Mapa:
        """Custos para o jogador: chuva e armadilhas."""
        extras = dict.fromkeys(self.chuva, config.CHUVA_CUSTA)
        for lig in self.armadilhas:
            extras[lig] = extras.get(lig, 0) + config.ARMADILHA_CUSTA
        return self.mapa.com_custos(extras)

    def _mudar_chuva(self):
        todas = [a + b for a, viz in self.mapa.ligacoes.items() for b in viz]
        self.chuva = random.sample(todas, min(self.regras["chuva"], len(todas)))

    def _kandengue_decide(self):
        """O Kandengue decide se usa uma armadilha contra o jogador."""
        restam = self.regras["armadilhas"] - len(self.armadilhas)
        self.decisao = None
        if restam <= 0 or self.turnos < self.avanco or self.chegou():
            return
        modelo = None
        if self.regras["aprende"]:
            def modelo(no):
                return aprendizagem.probabilidades_escolha(self.escolhas, self.mapa, no)
        d = adversario.decidir(self.mapa_rival(), self.pos, restam, config.ARMADILHA_CUSTA,
                               [(a, b) for a, b in self.armadilhas], modelo)
        self.decisao = {"ligacao": "".join(d.ligacao) if d.ligacao else None,
                        "valor": d.valor, "base": d.base, "nos": d.nos, "cortes": d.cortes}
        if d.ligacao:
            self.armadilhas.append("".join(d.ligacao))

    def avancar(self, destino: str) -> int:
        """Move o jogador para uma paragem ligada e gasta os turnos. Devolve o custo."""
        custo = self.mapa_jogador().custo(self.pos, destino)
        if custo is None:
            raise ValueError(f"{destino} não está ligado a {self.pos}")
        self.pos = destino
        self.caminho.append(destino)
        self.custos.append(custo)
        self.gastar(custo)
        self._mudar_chuva()
        self._kandengue_decide()
        return custo

    # -- respostas --
    def _atrasar_rival(self):
        self.perdidos += config.RIVAL_PERDE_TURNOS
        if self.chegou_em is None:
            self.parado += config.RIVAL_PERDE_TURNOS
        else:  # estava a chegar no mesmo turno: chega um depois
            self.chegou_em += config.RIVAL_PERDE_TURNOS

    def contar_embalo(self, tentativas: int) -> bool:
        """Conta um acerto para o embalo. Devolve True se atrasou o Kandengue."""
        meta = self.regras["embalo"]
        self.embalo = self.embalo + 1 if tentativas == 0 else 0
        if meta is None or self.embalo < meta or self.rival_primeiro:
            return False
        self.embalo = 0
        self._atrasar_rival()
        return True

    def errar(self, palavras) -> bool:
        """Regista um erro. Devolve True se o Kandengue perdeu 1 turno."""
        self.erros += 1
        self.seguidas += 1
        rival = False
        if self.seguidas >= config.ERROS_SEGUIDOS_PARA_RIVAL:
            self._atrasar_rival()
            self.seguidas = 0
            rival = True
        self.gastar(config.ERRO_CUSTA_TURNOS)
        for p in palavras:
            if p not in self.rever:
                self.rever.append(p)
        return rival

    def acertar(self, palavras, tentativas: int, pistas: int) -> int:
        """Regista um acerto e devolve os pontos ganhos no desafio."""
        base = (config.PONTOS_PRIMEIRA if tentativas == 0
                else config.PONTOS_SEGUNDA if tentativas == 1
                else config.PONTOS_DEPOIS)
        ganho = max(0, base - config.PISTA_PENALIZACAO * pistas)
        self.pontos += ganho
        self.certas += 1
        self.seguidas = 0
        for p in palavras:
            if p not in self.aprendidas:
                self.aprendidas.append(p)
        return ganho

    # -- fim --
    def chegou(self) -> bool:
        return self.pos == self.mapa.chegada

    def terminar(self) -> bool:
        """Fecha a viagem ao chegar à Chegada. Devolve True se terminou."""
        if not self.chegou():
            return False
        self.fim = True
        self.ganhou = not self.rival_primeiro
        if self.ganhou:
            self.pontos += config.BONUS_CHEGADA
        return True

    # -- ajudas de leitura --
    def custo_caminho(self) -> int:
        return sum(self.custos)

    def aprendidas_finais(self) -> list[str]:
        """Palavras aprendidas que não ficaram por rever."""
        return [p for p in self.aprendidas if p not in self.rever]

    def avanco_restante(self) -> int:
        """Turnos que ainda faltam para o Kandengue sair de Luanda."""
        if self.rival.trocos:
            return 0
        return max(0, self.avanco - self.turnos) + self.parado

    def progresso_kandengue(self) -> int:
        """Quantos turnos o Kandengue já andou no seu caminho."""
        return self.rival.turnos_andados()

    def falta_kandengue(self) -> int:
        """Turnos que faltam ao Kandengue, com as estradas como estão agora."""
        return self.rival.plano(self.mapa_rival())[1]
