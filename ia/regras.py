"""Agente lógico do Kota: descobre o plural por inferência e explica-o.

* Factos: pares (relação, valor), como ("começa por", "mu") ou ("é", "pessoa").
* Regras: SE todos os factos de ``se`` são conhecidos, ENTÃO junta os de ``entao``.
* Inferência: encadeamento para a frente. O que uma regra conclui pode disparar
  outra, até não haver nada de novo. A ordem das regras não muda as conclusões.

Para cada palavra a cadeia é: início e tipo -> classe -> começo a tirar e a
pôr -> tem plural. As regras descrevem só as palavras do dicionário do jogo e
não o kimbundu todo. As classes (ki-/i-, ji-, ka-/tu-) são as do «Dicionário
Kimbundu-Português» de A. de Assis Júnior.
"""

from dataclasses import dataclass

Facto = tuple[str, str]


@dataclass(frozen=True)
class Regra:
    se: tuple[Facto, ...]
    entao: tuple[Facto, ...]


# classe -> (começo que sai, começo que entra, explicação)
CLASSES = {
    "mu-/a-": ("mu", "a", "começa por mu- e é uma pessoa. As pessoas trocam mu- por a-."),
    "mu-/mi-": ("mu", "mi", "começa por mu- e é uma coisa. As coisas trocam mu- por mi-."),
    "ki-/i-": ("ki", "i", "começa por ki-. As palavras em ki- perdem o k."),
    "ka-/tu-": ("ka", "tu", "começa por ka- e é uma coisa ou pessoa pequena. "
                            "Essas palavras trocam ka- por tu-."),
    "i-/ji-": ("i", "ji", "começa por i-. No plural, esse i- passa a ji-."),
    "ji-": ("", "ji", "é do grupo de palavras que juntam ji- no início."),
}

REGRAS = [
    # do início e do tipo da palavra para a classe
    Regra((("começa por", "mu"), ("é", "pessoa")), (("classe", "mu-/a-"),)),
    Regra((("começa por", "mu"), ("é", "coisa")), (("classe", "mu-/mi-"),)),
    Regra((("começa por", "ki"),), (("classe", "ki-/i-"),)),
    Regra((("começa por", "ka"), ("é", "pequeno")), (("classe", "ka-/tu-"),)),
    Regra((("começa por", "i"), ("é", "ji")), (("classe", "i-/ji-"),)),
    Regra((("começa por", "outro"), ("é", "ji")), (("classe", "ji-"),)),
    # da classe para o que muda no início
    *(Regra((("classe", classe),), (("tira", sai), ("põe", entra)))
      for classe, (sai, entra, _) in CLASSES.items()),
    # quem sabe o que tirar e o que pôr sabe formar o plural
    *(Regra((("tira", sai), ("põe", entra)), (("tem", "plural"),))
      for sai, entra, _ in CLASSES.values()),
]
INICIOS = ("mu", "ki", "ka", "i")
SEM_PLURAL = "—"


def inferir(factos, regras=REGRAS) -> tuple[set[Facto], list[Regra]]:
    """Encadeamento para a frente. Devolve (factos conhecidos, regras disparadas)."""
    conhecidos, disparadas = set(factos), []
    mudou = True
    while mudou:
        mudou = False
        for regra in regras:
            if conhecidos.issuperset(regra.se) and not conhecidos.issuperset(regra.entao):
                conhecidos.update(regra.entao)
                disparadas.append(regra)
                mudou = True
    return conhecidos, disparadas


def factos_iniciais(palavra: str, tipo: str) -> list[Facto]:
    """O que o Kota percebe da palavra antes de aplicar as regras."""
    inicio = next((i for i in INICIOS if palavra.startswith(i)), "outro")
    return [("começa por", inicio), ("é", tipo)]


def _valor(factos, relacao: str) -> str | None:
    return next((v for r, v in factos if r == relacao), None)


def _concluir(palavra: str, tipo: str) -> set[Facto]:
    return inferir(factos_iniciais(palavra, tipo))[0]


def plural(palavra: str, tipo: str) -> tuple[str, str]:
    """Devolve (plural, explicação do Kota)."""
    factos = _concluir(palavra, tipo)
    if ("tem", "plural") not in factos:
        return SEM_PLURAL, ""
    forma = _valor(factos, "põe") + palavra[len(_valor(factos, "tira")):]
    return forma, f"«{palavra}» {CLASSES[_valor(factos, 'classe')][2]}"


_TIPOS = {"pessoa": "é uma pessoa", "coisa": "é uma coisa", "pequeno": "é pequeno",
          "ji": "é do grupo ji-", "verbo": "é uma acção"}


def em_texto(facto: Facto) -> str:
    """O facto em português, para o mostrar ao jogador."""
    relacao, valor = facto
    if relacao == "é":
        return _TIPOS.get(valor, f"é {valor}")
    if relacao == "começa por":
        return "não começa por mu-, ki-, ka- nem i-" if valor == "outro" else f"começa por {valor}-"
    if relacao == "classe":
        return f"é da classe {valor}"
    if relacao == "tira":
        return f"tira {valor}-" if valor else "não tira nada"
    return f"põe {valor}-" if relacao == "põe" else f"{relacao} {valor}"


def explicar(palavra: str, tipo: str) -> tuple[str, list[str], str]:
    """(factos, regras disparadas por ordem, conclusão), em texto."""
    iniciais = factos_iniciais(palavra, tipo)
    _, disparadas = inferir(iniciais)
    passos = [f"Se {' e '.join(map(em_texto, r.se))}, então "
              f"{' e '.join(map(em_texto, r.entao))}." for r in disparadas]
    forma, _ = plural(palavra, tipo)
    conclusao = (f"«{palavra}» não tem plural no jogo." if forma == SEM_PLURAL else
                 f"O plural de «{palavra}» é «{forma}».")
    return f"«{palavra}» " + " e ".join(map(em_texto, iniciais)) + ".", passos, conclusao


def dica(palavra: str, tipo: str = "") -> str:
    if tipo == "ji":
        return f"{palavra} ganha um começo novo. Qual?"
    if tipo == "pequeno":
        return f"{palavra} é pequeno. Que começo têm muitos pequenos?"
    if palavra.startswith("mu"):
        return f"{palavra} é uma pessoa ou uma coisa?"
    return f"Repara no início de {palavra}. O que muda?"


def opcoes(palavra: str, tipo: str) -> list[str]:
    """O plural certo e dois plurais feitos com regras que não se aplicam."""
    certa, _ = plural(palavra, tipo)
    raiz = palavra[len(_valor(_concluir(palavra, tipo), "tira")):]
    fora = [certa]
    for errado in ("a" + raiz, "mi" + raiz, "i" + palavra, "a" + palavra, "ma" + palavra):
        if errado not in fora:
            fora.append(errado)
    return fora[:3]
