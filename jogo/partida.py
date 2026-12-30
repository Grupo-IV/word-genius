"""Regras da partida: mapa, turnos, pontos, pistas e vitória/derrota.

Não importa o Pygame, para poder ser testado sem abrir a janela do jogo.
"""

import json

from ia import astar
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

    def _palavra(self, p: str) -> dict:
        return self.palavras.setdefault(p, {"ok": 0, "mal": 0})

    def registar_acerto(self, p: str):
        self._palavra(p)["ok"] += 1

    def registar_erro(self, p: str):
        self._palavra(p)["mal"] += 1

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
        return h


# ---------------------------------------------------------------------------
# Partida
# ---------------------------------------------------------------------------
_CAMPOS = ("jogador", "avanco", "pos", "caminho", "turnos", "pontos", "perdidos",
           "seguidas", "erros", "certas", "rival_primeiro", "fim", "ganhou",
           "aprendidas", "rever", "usadas", "desafio")


class Partida:
    def __init__(self, mapa: Mapa, jogador: int = 0, avanco: int = config.AVANCO_JOGADOR):
        self.mapa = mapa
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

    # -- gravação --
    def para_dict(self) -> dict:
        return {k: getattr(self, k) for k in _CAMPOS}

    @classmethod
    def de_dict(cls, mapa: Mapa, d: dict) -> "Partida":
        p = cls(mapa)
        for k in _CAMPOS:
            setattr(p, k, d[k])
        ligado = all(mapa.custo(a, b) for a, b in zip(p.caminho, p.caminho[1:]))
        if (not p.caminho or p.caminho[0] != mapa.partida or p.caminho[-1] != p.pos
                or not ligado):
            raise ValueError("caminho gravado inválido")
        return p

    # -- turnos --
    def gastar(self, n: int):
        self.turnos += n
        if (self.turnos - self.perdidos) > self.custo_melhor + self.avanco:
            self.rival_primeiro = True

    def avancar(self, destino: str) -> int:
        """Move o jogador para uma paragem ligada e gasta os turnos. Devolve o custo."""
        custo = self.mapa.custo(self.pos, destino)
        if custo is None:
            raise ValueError(f"{destino} não está ligado a {self.pos}")
        self.pos = destino
        self.caminho.append(destino)
        self.gastar(custo)
        return custo

    # -- respostas --
    def errar(self, palavras) -> bool:
        """Regista um erro. Devolve True se o Kandengue perdeu 1 turno."""
        self.erros += 1
        self.seguidas += 1
        rival = False
        if self.seguidas >= config.ERROS_SEGUIDOS_PARA_RIVAL:
            self.perdidos += config.RIVAL_PERDE_TURNOS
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
        return sum(self.mapa.custo(a, b) for a, b in zip(self.caminho, self.caminho[1:]))

    def aprendidas_finais(self) -> list[str]:
        """Palavras aprendidas que não ficaram por rever."""
        return [p for p in self.aprendidas if p not in self.rever]

    def avanco_restante(self) -> int:
        """Turnos que ainda faltam para o Kandengue sair de Luanda."""
        return max(0, self.avanco - (self.turnos - self.perdidos))

    def progresso_kandengue(self) -> int:
        """Quantos turnos o Kandengue já andou no seu caminho."""
        if self.rival_primeiro:
            return self.custo_melhor
        gastos = self.turnos - self.perdidos - self.avanco
        return max(0, min(self.custo_melhor, gastos))
