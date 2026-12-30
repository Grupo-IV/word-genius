"""Satisfação de restrições (CSP): grelha das palavras cruzadas.

Variáveis: as posições da grelha. Domínios: as palavras do dicionário com o
comprimento certo. Restrições: letras iguais nos cruzamentos e nenhuma
palavra repetida. Resolve por retrocesso, começando pela posição com menos
opções (MRV) e com verificação antecipada.
"""

# nome, (linha, coluna) inicial, direcção, comprimento
POSICOES = {
    "H": ((2, 1), "h", 6),
    "V1": ((1, 4), "v", 4),
    "V2": ((1, 6), "v", 5),
    "V3": ((2, 1), "v", 5),
}
FIXA = "H"  # posição já preenchida quando o desafio começa


def celulas(posicao) -> list[tuple[int, int]]:
    (lin, col), direcao, n = posicao
    return [(lin, col + i) if direcao == "h" else (lin + i, col) for i in range(n)]


def _cruzamentos(posicoes) -> dict:
    """{(a, b): (i, j)}: a letra i de a tem de ser igual à letra j de b."""
    fora = {}
    for a in posicoes:
        for b in posicoes:
            if a != b:
                cb = celulas(posicoes[b])
                for i, cel in enumerate(celulas(posicoes[a])):
                    if cel in cb:
                        fora[a, b] = (i, cb.index(cel))
    return fora


def resolver(posicoes: dict, palavras: list[str]) -> dict[str, str] | None:
    cruz = _cruzamentos(posicoes)
    dominios = {v: [p for p in palavras if len(p) == pos[2]]
                for v, pos in posicoes.items()}

    def compativel(a, pa, b, pb):
        if pa == pb:
            return False
        if (a, b) in cruz:
            i, j = cruz[a, b]
            return pa[i] == pb[j]
        return True

    def retrocesso(feitas, doms):
        if len(feitas) == len(posicoes):
            return feitas
        var = min((v for v in posicoes if v not in feitas), key=lambda v: len(doms[v]))
        for palavra in doms[var]:
            novos = {v: ([palavra] if v == var else d if v in feitas else
                         [p for p in d if compativel(var, palavra, v, p)])
                     for v, d in doms.items()}
            if all(novos.values()):  # verificação antecipada
                solucao = retrocesso({**feitas, var: palavra}, novos)
                if solucao:
                    return solucao
        return None

    return retrocesso({}, dominios)


def grelha_cruzadas(significados: dict[str, str]) -> dict:
    """Resolve a grelha e devolve-a no formato usado pelo ecrã."""
    solucao = resolver(POSICOES, list(significados))
    if solucao is None:
        raise ValueError("Não há palavras que preencham a grelha")
    inicio_fixa = POSICOES[FIXA][0]
    fixas = {f"{lin},{col}": letra.upper() for (lin, col), letra
             in zip(celulas(POSICOES[FIXA]), solucao[FIXA])}
    # numeração por ordem de leitura do início de cada palavra
    inicios = sorted({pos[0] for pos in POSICOES.values()})
    numero = {ini: i + 1 for i, ini in enumerate(inicios)}
    cels, dona = {}, {}
    for v, pos in POSICOES.items():
        if v == FIXA:
            continue
        for (lin, col), letra in zip(celulas(pos), solucao[v]):
            k = f"{lin},{col}"
            if k not in fixas:
                cels[k] = {"num": numero.get((lin, col), 0), "sol": letra.upper()}
                dona[k] = solucao[v]
    verticais = sorted((numero[POSICOES[v][0]], significados[p])
                       for v, p in solucao.items() if v != FIXA)
    return {
        "fixas": fixas,
        "fixas_inicio": f"{inicio_fixa[0]},{inicio_fixa[1]}",
        "fixas_num": numero[inicio_fixa],
        "celulas": cels,
        "dona": dona,
        "pistas_horizontais": [(numero[inicio_fixa], significados[solucao[FIXA]])],
        "pistas_verticais": verticais,
        "palavras": list(solucao.values()),
    }
