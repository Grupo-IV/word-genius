"""Gera ``dados/angola.json`` (fronteiras das províncias e dos países vizinhos).

As fronteiras vêm do Natural Earth (domínio público, naturalearthdata.com):

    python ferramentas/gerar_mapa.py <admin_1.geojson> <admin_0.geojson>

Só é preciso correr para gerar outra vez o ficheiro; não faz parte do jogo.
Os textos das províncias estão em ``dados/provincias.json``.
"""

import json
import sys
from pathlib import Path

DESTINO = Path(__file__).resolve().parent.parent / "dados" / "angola.json"
VIZINHOS = {"COD", "COG", "GAB", "ZMB", "NAM", "BWA", "ZWE"}
CAIXA = (4.0, -23.0, 32.0, 1.0)  # oeste, sul, leste, norte


def aneis(geometria):
    partes = geometria["coordinates"]
    if geometria["type"] == "Polygon":
        partes = [partes]
    return [p[0] for p in partes]


def cortar(pontos, eixo, limite, maior):
    """Corta um polígono por uma recta (Sutherland-Hodgman)."""
    def dentro(p):
        return p[eixo] >= limite if maior else p[eixo] <= limite
    fora = []
    for i, b in enumerate(pontos):
        a = pontos[i - 1]
        if dentro(a) != dentro(b):
            t = (limite - a[eixo]) / (b[eixo] - a[eixo])
            fora.append([a[k] + (b[k] - a[k]) * t for k in (0, 1)])
        if dentro(b):
            fora.append(b)
    return fora


def arredondar(pontos):
    saida = []
    for x, y in pontos:
        p = [round(x, 3), round(y, 3)]
        if not saida or saida[-1] != p:
            saida.append(p)
    return saida


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        adm1 = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        adm0 = json.load(f)
    provincias, vizinhos = {}, []
    for f in adm1["features"]:
        if f["properties"].get("adm0_a3") == "AGO":
            codigo = f["properties"]["iso_3166_2"][-3:]
            provincias[codigo] = [arredondar(a) for a in aneis(f["geometry"])]
    oeste, sul, leste, norte = CAIXA
    for f in adm0["features"]:
        if f["properties"]["ADM0_A3"] in VIZINHOS:
            for anel in aneis(f["geometry"]):
                for eixo, lim, maior in ((0, oeste, True), (0, leste, False),
                                         (1, sul, True), (1, norte, False)):
                    anel = cortar(anel, eixo, lim, maior) if anel else anel
                if len(anel) > 3:
                    vizinhos.append(arredondar(anel))
    if len(provincias) != 18:
        raise SystemExit(f"Esperava 18 províncias, encontrei {len(provincias)}")
    dados = {"_fonte": "Natural Earth 1:10m (domínio público)",
             "provincias": provincias, "vizinhos": vizinhos}
    DESTINO.write_text(json.dumps(dados, separators=(",", ":"), ensure_ascii=False),
                       encoding="utf-8")
    print(DESTINO, DESTINO.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
