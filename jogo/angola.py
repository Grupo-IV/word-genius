"""Dados das províncias de Angola e o jogo «Onde fica?» (sem Pygame)."""

import json
import random

from jogo import config

# Região da viagem (tema) -> código da província
REGIAO_PROVINCIA = {"L": "LUA", "B": "BGO", "N": "CNO", "S": "CUS", "M": "MAL"}


def carregar() -> dict:
    """Textos das províncias, cidades e fronteiras num só dicionário."""
    with open(config.PROVINCIAS_JSON, encoding="utf-8") as f:
        dados = json.load(f)
    with open(config.ANGOLA_JSON, encoding="utf-8") as f:
        fronteiras = json.load(f)
    for codigo, prov in dados["provincias"].items():
        prov["aneis"] = fronteiras["provincias"][codigo]
    dados["terra"] = fronteiras["vizinhos"]
    return dados


DADOS = carregar()
PROVINCIAS = DADOS["provincias"]


def dentro(lon: float, lat: float, anel) -> bool:
    """Um ponto está dentro do polígono? (número de cruzamentos ímpar)"""
    resultado = False
    x1, y1 = anel[-1]
    for x2, y2 in anel:
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            resultado = not resultado
        x1, y1 = x2, y2
    return resultado


def provincia_em(lon: float, lat: float) -> str | None:
    for codigo, prov in PROVINCIAS.items():
        if any(dentro(lon, lat, anel) for anel in prov["aneis"]):
            return codigo
    return None


class OndeFica:
    """Dez perguntas: encontrar no mapa a província pedida.

    Acertar à primeira vale 1 ponto. Ao segundo erro o jogo mostra a resposta.
    """

    PERGUNTAS = 10
    MAX_ERROS = 2

    def __init__(self, sorteio=random):
        self.perguntas = sorteio.sample(list(PROVINCIAS), self.PERGUNTAS)
        self.indice = 0
        self.pontos = 0
        self.erradas: list[str] = []
        self.respondida = False
        self.acertou = False
        self.fim = False

    @property
    def alvo(self) -> str:
        return self.perguntas[self.indice]

    def responder(self, codigo: str) -> bool | None:
        """True se acertou, False se errou, None se a resposta não conta."""
        if self.fim or self.respondida or codigo in self.erradas:
            return None
        if codigo == self.alvo:
            self.pontos += not self.erradas
            self.respondida = self.acertou = True
            return True
        self.erradas.append(codigo)
        self.respondida = len(self.erradas) >= self.MAX_ERROS
        return False

    def seguinte(self):
        if not self.respondida:
            return
        if self.indice + 1 >= len(self.perguntas):
            self.fim = True
            return
        self.indice += 1
        self.erradas = []
        self.respondida = self.acertou = False
