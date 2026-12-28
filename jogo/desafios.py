"""Os quatro desafios: definições, correcção e mensagens do Kota.

Não importa o Pygame. A interacção das pistas (eliminar resposta, revelar
letra, etc.) é feita nos ecrãs dos desafios, que usam estas definições.
"""

import json

from jogo import config

NOMES = {
    "cartoes": "Cartões",
    "forma": "Forma a palavra",
    "cruzadas": "Palavras cruzadas",
    "plural": "Desafio do plural",
}


def carregar_palavras() -> list[dict]:
    with open(config.PALAVRAS_JSON, encoding="utf-8") as f:
        return json.load(f)


PALAVRAS = {p["palavra"]: p for p in carregar_palavras()}


def significado(palavra: str) -> str:
    return PALAVRAS[palavra]["significado"]


# ---------------------------------------------------------------------------
# Definições dos desafios
# ---------------------------------------------------------------------------
_CARTAO_MUXIMA = {"tipo": "cartoes", "palavra": "muxima",
                  "opcoes": ["coração", "caminho", "água", "pessoa"], "certa": "coração"}
_CARTAO_MENYA = {"tipo": "cartoes", "palavra": "menya",
                 "opcoes": ["água", "coração", "coisa", "amigo"], "certa": "água"}
_CARTAO_KIMA = {"tipo": "cartoes", "palavra": "kima",
                "opcoes": ["coisa", "pessoa", "água", "coração"], "certa": "coisa"}
_FORMA = {"tipo": "forma", "palavra": "muxima", "fixas": "MU",
          "alvo": "XIMA", "soltas": ["A", "X", "M", "I"], "pista_texto": "coração"}
_CRUZADAS = {"tipo": "cruzadas"}
_PLURAL = {"tipo": "plural", "palavra": "mutu",
           "opcoes": ["atu", "mitu", "imutu"], "certa": "atu",
           "dica": "mutu é uma pessoa ou uma coisa?",
           "explicacao": ("Quase! «mutu» começa por mu- e é uma pessoa. "
                          "As pessoas trocam mu- por a-. O plural é atu.")}

POR_NO = {
    "B": _CARTAO_MUXIMA, "C": _CARTAO_MUXIMA, "F": _CARTAO_MENYA,
    "D": _FORMA, "E": _FORMA,
    "G": _CRUZADAS, "I": _CRUZADAS,
    "H": _PLURAL, "J": _PLURAL,
    "K": _CARTAO_KIMA,
}


def spec(no: str) -> dict:
    return POR_NO[no]


def tipo(no: str) -> str:
    return POR_NO[no]["tipo"]


def nome(no: str) -> str:
    return NOMES[tipo(no)]


# ---------------------------------------------------------------------------
# Correcção e mensagens
# ---------------------------------------------------------------------------
def palavras_do_no(no: str) -> list[str]:
    """Palavras do dicionário descobertas quando se acerta neste desafio."""
    t = tipo(no)
    if t == "cartoes":
        return [spec(no)["palavra"]]
    if t == "forma":
        return ["muxima"]
    if t == "plural":
        return ["mutu"]
    return ["muxima", "menya", "kima", "kamba"]


def lista_acerto(no: str) -> list[tuple[str, str]]:
    """Linhas (palavra, significado) mostradas no ecrã de resposta certa."""
    t = tipo(no)
    if t == "cartoes":
        s = spec(no)
        return [(s["palavra"], s["certa"])]
    if t == "forma":
        return [("muxima", "coração")]
    if t == "plural":
        return [("mutu", "pessoa"), ("atu", "plural")]
    return [(p, significado(p)) for p in ("muxima", "menya", "kima", "kamba")]


def mensagem_erro(no: str, opcao: str | None = None) -> str:
    t = tipo(no)
    if t == "plural":
        return spec(no)["explicacao"]
    if t == "cartoes":
        return f"Quase! «{spec(no)['palavra']}» não é {opcao}."
    if t == "forma":
        return "Quase! As letras não estão por esta ordem."
    return "Quase! Vê outra vez as letras assinaladas."
