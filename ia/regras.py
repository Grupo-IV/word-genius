"""Sistema de regras do Kota: plural das palavras e explicação.

As regras são avaliadas por ordem, com o prefixo e o tipo da palavra; a
primeira que se aplica decide. Descrevem só as palavras do dicionário do
jogo e não o kimbundu todo. As classes (ki-/i-, ji-, ka-/tu-) são as do
«Dicionário Kimbundu-Português» de A. de Assis Júnior.
"""

# (prefixo, tipo ou None, prefixo do plural, explicação)
REGRAS = [
    ("mu", "pessoa", "a", "começa por mu- e é uma pessoa. As pessoas trocam mu- por a-."),
    ("mu", "coisa", "mi", "começa por mu- e é uma coisa. As coisas trocam mu- por mi-."),
    ("ki", None, "i", "começa por ki-. As palavras em ki- perdem o k."),
    ("ka", "pequeno", "tu", "começa por ka- e é uma coisa ou pessoa pequena. "
                            "Essas palavras trocam ka- por tu-."),
    ("i", "ji", "ji", "começa por i-. No plural, esse i- passa a ji-."),
    ("", "ji", "ji", "é do grupo de palavras que juntam ji- no início."),
]
SEM_PLURAL = "—"


def _regra(palavra: str, tipo: str):
    for prefixo, tipo_regra, novo, texto in REGRAS:
        if palavra.startswith(prefixo) and tipo_regra in (None, tipo):
            return prefixo, novo, texto
    return None


def plural(palavra: str, tipo: str) -> tuple[str, str]:
    """Devolve (plural, explicação do Kota)."""
    regra = _regra(palavra, tipo)
    if regra is None:
        return SEM_PLURAL, ""
    prefixo, novo, texto = regra
    return novo + palavra[len(prefixo):], f"«{palavra}» {texto}"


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
    prefixo, _, _ = _regra(palavra, tipo)
    raiz = palavra[len(prefixo):]
    fora = [certa]
    for errado in ("a" + raiz, "mi" + raiz, "i" + palavra, "a" + palavra, "ma" + palavra):
        if errado not in fora:
            fora.append(errado)
    return fora[:3]
