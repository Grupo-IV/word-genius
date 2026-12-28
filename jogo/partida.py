"""Regras da partida: mapa, turnos, pontos, pistas e vitória/derrota.

Não importa o Pygame, para poder ser testado sem abrir a janela do jogo.
"""

import json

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

    def custo(self, a: str, b: str) -> int | None:
        return self.ligacoes.get(a, {}).get(b)

    def vizinhos(self, a: str) -> dict:
        return self.ligacoes.get(a, {})

    def regiao(self, paragem: str) -> str:
        return self.paragens[paragem]["regiao"]

    def pos(self, paragem: str) -> tuple[int, int]:
        x, y = self.paragens[paragem]["pos"]
        return (x, y)


def carregar_mapa() -> Mapa:
    with open(config.MAPA_JSON, encoding="utf-8") as f:
        return Mapa(json.load(f))


# ---------------------------------------------------------------------------
# Histórico de cada jogador (em memória; a gravação é FASE 2)
# ---------------------------------------------------------------------------
class Historico:
    def __init__(self):
        self.palavras: dict[str, dict[str, int]] = {}
        self.jogos: list[int] = []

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


# ---------------------------------------------------------------------------
# Partida
# ---------------------------------------------------------------------------
class Partida:
    def __init__(self, mapa: Mapa, jogador: int = 0, avanco: int = config.AVANCO_JOGADOR):
        self.mapa = mapa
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

    # -- turnos --
    def gastar(self, n: int):
        self.turnos += n
        if (self.turnos - self.perdidos) > config.CUSTO_MELHOR_CAMINHO + self.avanco:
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
        return sum(self.mapa.custo(self.caminho[i], self.caminho[i + 1])
                   for i in range(len(self.caminho) - 1))

    def aprendidas_finais(self) -> list[str]:
        """Palavras aprendidas que não ficaram por rever."""
        return [p for p in self.aprendidas if p not in self.rever]

    def progresso_kandengue(self) -> int:
        """Quantos passos (0..7) o Kandengue já deu no seu caminho."""
        if self.rival_primeiro:
            return config.CUSTO_MELHOR_CAMINHO
        gastos = self.turnos - self.perdidos - self.avanco
        return max(0, min(config.CUSTO_MELHOR_CAMINHO, gastos))
