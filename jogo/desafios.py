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


GUIA = ("muxima", "mutu", "kima", "menya", "kamba")  # as primeiras a aprender
TEMAS = {"animais": "Animais", "natureza": "Natureza", "casa": "Casa e comida",
         "pessoas": "Pessoas", "accoes": "Acções", "vida": "Vida"}


def significado(palavra: str) -> str:
    return PALAVRAS[palavra]["significado"]


def _dona(sig: str) -> str | None:
    """Palavra do dicionário com este significado."""
    return next((p for p, d in PALAVRAS.items() if d["significado"] == sig), None)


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


def candidatas(t: str, nivel: int = 3) -> list[str]:
    """Palavras até ao ``nivel`` que servem para um tipo de desafio."""
    todas = [p for p, d in PALAVRAS.items() if d["nivel"] <= nivel]
    if t == "forma":  # menos de 3 letras soltas seria fácil de mais
        return [p for p in todas if len(p) >= 5]
    if t == "plural":
        return [p for p in todas
                if regras.plural(p, PALAVRAS[p]["tipo"])[0] != regras.SEM_PLURAL]
    return todas


def _por_dificuldade(historico, lista, usadas=()) -> list[str]:
    """Primeiro as que o jogador ainda não viu nesta viagem e, dessas, as que a IA
    prevê que tem mais probabilidade de errar. Desempata ao acaso."""
    lista = random.sample(lista, len(lista))
    return sorted(lista, key=lambda p: (p in usadas,
                                        -previsao.probabilidade_erro(historico, p)))


def escolher_palavra(no: str, historico=None, usadas=(), nivel: int = 3) -> str:
    t, do_guia = POR_NO[no]
    if historico is None or not historico.descoberta(do_guia):
        return do_guia
    return _por_dificuldade(historico, candidatas(t, nivel), usadas)[0]


def grelha_nova(historico, usadas=(), nivel: int = 3) -> dict:
    """Grelha das palavras cruzadas: a do guia na primeira vez, depois sempre outra."""
    ordem = list(GUIA)
    if all(historico.descoberta(p) for p in ("muxima", "menya", "kima", "kamba")):
        ordem = _por_dificuldade(historico, candidatas("cruzadas", nivel), usadas)
    return csp.grelha_cruzadas({p: significado(p) for p in ordem})


def _outras(palavra: str, nivel: int) -> list[str]:
    """Três palavras para as respostas erradas; a partir do nível 2, do mesmo tema."""
    todas = [p for p in candidatas("cartoes", nivel) if p != palavra]
    if nivel > 1:
        tema = [p for p in todas if PALAVRAS[p]["tema"] == PALAVRAS[palavra]["tema"]]
        todas = tema if len(tema) >= 3 else todas
    return random.sample(todas, 3)


# ---------------------------------------------------------------------------
# Definição de cada desafio
# ---------------------------------------------------------------------------
def spec(no: str, palavra: str | None = None, nivel: int = 1,
         grelha: dict | None = None) -> dict:
    """Definição do desafio de uma paragem (só dados simples, para se poder gravar)."""
    t, do_guia = POR_NO[no]
    palavra = palavra or do_guia
    if t == "cruzadas":
        return {"tipo": t, "grelha": grelha or csp.grelha_cruzadas(
            {p: significado(p) for p in GUIA})}
    dados = PALAVRAS[palavra]
    base = {"tipo": t, "palavra": palavra, "significado": dados["significado"]}
    if t == "cartoes":
        outras = _outras(palavra, nivel)
        erradas = _ERRADAS.get(palavra) if nivel == 1 else None
        if erradas is None:
            erradas = [significado(p) for p in outras]
        base["certa"] = dados["significado"]
        base["opcoes"] = [base["certa"], *erradas]
        base["pergunta"] = palavra
        if config.NIVEIS[nivel]["inverso"]:
            base.update(inverso=True, pergunta=dados["significado"], certa=palavra)
            base["opcoes"] = [palavra, *outras]
    elif t == "forma":
        n = config.NIVEIS[nivel]["fixas"]
        alvo = palavra[n:].upper()
        soltas = list(alvo)
        while "".join(soltas) == alvo:
            random.shuffle(soltas)
        base.update(fixas=palavra[:n].upper(), alvo=alvo, soltas=soltas)
    else:
        certa, explicacao = regras.plural(palavra, dados["tipo"])
        base.update(certa=certa, opcoes=regras.opcoes(palavra, dados["tipo"]),
                    dica=regras.dica(palavra, dados["tipo"]), explicacao=explicacao)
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
        if s.get("inverso"):
            return f"Quase! «{opcao}» quer dizer {significado(opcao)}."
        dona = _dona(opcao)
        extra = f" «{opcao}» diz-se «{dona}»." if dona else ""
        return f"Quase! «{s['palavra']}» não é {opcao}.{extra}"
    if s["tipo"] == "forma":
        return "Quase! As letras não estão por esta ordem."
    return "Quase! Vê outra vez as letras assinaladas."
