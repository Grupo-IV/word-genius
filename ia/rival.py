"""O Kandengue: agente que percebe o estado das estradas, planeia e age.

Em cada paragem volta a procurar o melhor caminho com A*, com os custos desse
momento. A meio de uma ligação não muda de ideias, e o custo dela fica fixo
quando parte.
"""

from ia import astar


class Kandengue:
    def __init__(self, partida: str, peso: float = 1):
        self.pos = partida
        self.peso = peso               # peso da heurística do A*
        self.trocos: list[list] = []   # [de, para, custo], por ordem
        self.andado = 0                # turnos já gastos no troço actual

    def para_dict(self) -> dict:
        return {"pos": self.pos, "trocos": self.trocos, "andado": self.andado}

    @classmethod
    def de_dict(cls, mapa, d: dict, peso: float = 1) -> "Kandengue":
        k = cls(d["pos"], peso)
        k.trocos = [[a, b, int(c)] for a, b, c in d["trocos"]]
        k.andado = int(d["andado"])
        ligado = all(mapa.custo(a, b) for a, b, _ in k.trocos)
        if k.pos not in mapa.paragens or not ligado:
            raise ValueError("rival gravado inválido")
        return k

    @property
    def a_meio(self) -> bool:
        return self.andado > 0

    def agir(self, mapa) -> bool:
        """Gasta um turno. Devolve True se chegou agora à Chegada."""
        if self.pos == mapa.chegada:
            return False
        if not self.a_meio:
            destino = astar.procurar(mapa, self.pos, self.peso)[0][1]
            self.trocos.append([self.pos, destino, mapa.custo(self.pos, destino)])
        self.andado += 1
        _, destino, custo = self.trocos[-1]
        if self.andado < custo:
            return False
        self.pos, self.andado = destino, 0
        return destino == mapa.chegada

    def turnos_andados(self) -> int:
        feitos = sum(c for _, _, c in self.trocos)
        return feitos - (self.trocos[-1][2] - self.andado if self.a_meio else 0)

    def plano(self, mapa) -> tuple[list[str], int, int]:
        """(caminho que tenciona seguir, turnos que faltam, paragens expandidas)."""
        if not self.a_meio:
            return astar.procurar(mapa, self.pos, self.peso)
        _, destino, custo = self.trocos[-1]
        caminho, resto, exp = astar.procurar(mapa, destino, self.peso)
        return [self.pos, *caminho], resto + custo - self.andado, exp
