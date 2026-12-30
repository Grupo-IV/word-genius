"""Os quatro desafios: criação, correcção e mensagens do Kota.

Não importa o Pygame. A interacção das pistas (eliminar resposta, revelar
letra, etc.) é feita no ecrã do desafio, que usa estas definições.

Cada paragem tem sempre o mesmo tipo de desafio. A palavra começa por ser a
do guia; quando o jogador já a conhece, o jogo escolhe a palavra que prevê
que ele pode errar, para a treinar.
"""

import json
import random

from ia import csp, previsao, regras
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


# Paragem -> (tipo de desafio, palavra do guia)
POR_NO = {
    "B": ("cartoes", "muxima"), "C": ("cartoes", "muxima"), "F": ("cartoes", "menya"),
    "D": ("forma", "muxima"), "E": ("forma", "muxima"),
    "G": ("cruzadas", None), "I": ("cruzadas", None),
    "H": ("plural", "mutu"), "J": ("plural", "mutu"),
    "K": ("cartoes", "kima"),
}
# Respostas erradas do guia para a palavra de cada cartão
_ERRADAS = {
    "muxima": ["caminho", "água", "pessoa"],
    "menya": ["coração", "coisa", "amigo"],
    "kima": ["pessoa", "água", "coração"],
}


def tipo(no: str) -> str:
    return POR_NO[no][0]


def nome(no: str) -> str:
    return NOMES[tipo(no)]


def candidatas(t: str) -> list[str]:
    """Palavras que servem para um tipo de desafio."""
    if t == "forma":  # menos de 3 letras soltas seria fácil de mais
        return [p for p in PALAVRAS if len(p) >= 5]
    if t == "plural":
        return [p for p, d in PALAVRAS.items()
                if regras.plural(p, d["tipo"])[0] != regras.SEM_PLURAL]
    return list(PALAVRAS)


def escolher_palavra(no: str, historico=None, usadas=()) -> str:
    t, do_guia = POR_NO[no]
    if historico is None or not historico.descoberta(do_guia):
        return do_guia
    lista = [p for p in candidatas(t) if p not in usadas] or candidatas(t)
    random.shuffle(lista)  # desempate ao acaso
    return max(lista, key=lambda p: previsao.probabilidade_erro(historico, p))


# ---------------------------------------------------------------------------
# Definição de cada desafio
# ---------------------------------------------------------------------------
def spec(no: str, palavra: str | None = None) -> dict:
    """Definição do desafio de uma paragem (só dados simples, para se poder gravar)."""
    t, do_guia = POR_NO[no]
    palavra = palavra or do_guia
    if t == "cruzadas":
        return {"tipo": t, "grelha": csp.grelha_cruzadas(
            {p: d["significado"] for p, d in PALAVRAS.items()})}
    dados = PALAVRAS[palavra]
    base = {"tipo": t, "palavra": palavra, "significado": dados["significado"]}
    if t == "cartoes":
        erradas = _ERRADAS.get(palavra)
        if erradas is None:
            outras = [d["significado"] for p, d in PALAVRAS.items() if p != palavra]
            erradas = random.sample(outras, 3)
        base["certa"] = dados["significado"]
        base["opcoes"] = [base["certa"], *erradas]
    elif t == "forma":
        alvo = palavra[2:].upper()
        soltas = list(alvo)
        while "".join(soltas) == alvo:
            random.shuffle(soltas)
        base.update(fixas=palavra[:2].upper(), alvo=alvo, soltas=soltas)
    else:
        certa, explicacao = regras.plural(palavra, dados["tipo"])
        base.update(certa=certa, opcoes=regras.opcoes(palavra, dados["tipo"]),
                    dica=regras.dica(palavra), explicacao=explicacao)
    return base


# ---------------------------------------------------------------------------
# Correcção e mensagens
# ---------------------------------------------------------------------------
def palavras_do_desafio(s: dict) -> list[str]:
    """Palavras do dicionário descobertas quando se acerta neste desafio."""
    return list(s["grelha"]["palavras"]) if s["tipo"] == "cruzadas" else [s["palavra"]]


def lista_acerto(s: dict) -> list[tuple[str, str]]:
    """Linhas (palavra, significado) mostradas na resposta certa."""
    linhas = [(p, significado(p)) for p in palavras_do_desafio(s)]
    if s["tipo"] == "plural":
        linhas.append((s["certa"], "plural"))
    return linhas


def nota_acerto(s: dict) -> str:
    """O que o Kota acrescenta depois de uma resposta certa."""
    if s["tipo"] == "plural":
        return s["explicacao"]
    if s["tipo"] == "cruzadas":
        return ""
    dados = PALAVRAS[s["palavra"]]
    pl, _ = regras.plural(s["palavra"], dados["tipo"])
    return f"O plural de «{s['palavra']}» é «{pl}»." if pl != regras.SEM_PLURAL else ""


def mensagem_erro(s: dict, opcao: str | None = None) -> str:
    if s["tipo"] == "plural":
        return f"Quase! {s['explicacao']} O plural é {s['certa']}."
    if s["tipo"] == "cartoes":
        dona = next((p for p, d in PALAVRAS.items() if d["significado"] == opcao), None)
        extra = f" «{opcao}» diz-se «{dona}»." if dona else ""
        return f"Quase! «{s['palavra']}» não é {opcao}.{extra}"
    if s["tipo"] == "forma":
        return "Quase! As letras não estão por esta ordem."
    return "Quase! Vê outra vez as letras assinaladas."
