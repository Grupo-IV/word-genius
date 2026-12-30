"""Sistema de regras do Kota: plural das palavras e explicação.

As regras são avaliadas por ordem, com o prefixo e o tipo da palavra; a
primeira que se aplica decide. Descrevem só as palavras do dicionário do
jogo e não o kimbundu todo.
"""

# (prefixo, tipo ou None, prefixo do plural, explicação)
REGRAS = [
    ("mu", "pessoa", "a", "começa por mu- e é uma pessoa. As pessoas trocam mu- por a-."),
    ("mu", "coisa", "mi", "começa por mu- e é uma coisa. As coisas trocam mu- por mi-."),
    ("ki", None, "i", "começa por ki-. As palavras em ki- perdem o k."),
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


def dica(palavra: str) -> str:
    if palavra.startswith("mu"):
        return f"{palavra} é uma pessoa ou uma coisa?"
    return f"Repara no início de {palavra}. O que muda?"


def opcoes(palavra: str, tipo: str) -> list[str]:
    """O plural certo e dois plurais feitos com regras que não se aplicam."""
    certa, _ = plural(palavra, tipo)
    prefixo, _, _ = _regra(palavra, tipo)
    raiz = palavra[len(prefixo):]
    fora = [certa]
    for errado in ("a" + raiz, "mi" + raiz, "i" + palavra, "a" + palavra):
        if errado not in fora:
            fora.append(errado)
    return fora[:3]
