"""Mapa interactivo de Angola: câmara (aproximar e arrastar), províncias e nomes."""

import math
from functools import lru_cache

import pygame

from jogo import angola
from ui import componentes as c
from ui import desenho, tema

# Tons claros da paleta do jogo
MAR = (207, 224, 222)
TERRA = (234, 224, 203)          # resto de África
COSTA = (219, 207, 183)
FRONTEIRA = (255, 250, 240)      # entre províncias: linha clara e discreta
CONTORNO = (94, 74, 56)          # à volta de Angola
AZUL_MAR = (110, 146, 150)
NEUTRO = (240, 230, 210)         # para onde as cores desbotam na viagem

COS = math.cos(math.radians(12))  # encurta a longitude à latitude de Angola
ZOOM_MIN, ZOOM_MAX = 36, 520      # píxeis lógicos por grau

NA_VIAGEM = set(angola.REGIAO_PROVINCIA.values())

LIMITES = (4.0, -23.0, 32.0, 1.0)  # zona com dados: oeste, sul, leste, norte
ATLAS_ZOOM = 90                    # píxeis por grau da imagem usada em movimento
ESPERA_NITIDO = 0.1                # segundos parado até redesenhar em alta definição

VISTA_ANGOLA = (17.6, -11.35, 41.5)
VISTA_VIAGEM = (14.8, -9.42, 170)


@lru_cache(maxsize=400)
def _simplificar(codigo, indice, nivel):
    """Pontos de um anel sem os que ficam a menos de um píxel do anterior.

    ``nivel`` é o expoente de 2 da escala (píxeis por grau). ``codigo`` None
    indica os países vizinhos.
    """
    anel = (angola.DADOS["terra"] if codigo is None
            else angola.PROVINCIAS[codigo]["aneis"])[indice]
    passo = 0.8 / 2 ** nivel
    fora = [anel[0]]
    for p in anel[1:]:
        if abs(p[0] - fora[-1][0]) >= passo or abs(p[1] - fora[-1][1]) >= passo:
            fora.append(p)
    return fora if len(fora) > 2 else anel


def _cortar(pts, w, h):
    """Corta o polígono pelo quadro (Sutherland-Hodgman), com uma margem para
    os contornos do corte ficarem fora da vista."""
    m = 20
    for eixo, limite, sinal in ((0, -m, 1), (0, w + m, -1), (1, -m, 1), (1, h + m, -1)):
        if all(sinal * p[eixo] >= sinal * limite for p in pts):
            continue
        fora = []
        a = pts[-1]
        a_dentro = sinal * a[eixo] >= sinal * limite
        for b in pts:
            b_dentro = sinal * b[eixo] >= sinal * limite
            if a_dentro != b_dentro:
                t = (limite - a[eixo]) / (b[eixo] - a[eixo])
                fora.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if b_dentro:
                fora.append(b)
            a, a_dentro = b, b_dentro
        pts = fora
        if len(pts) < 3:
            return []
    return pts


def cor_provincia(codigo, viagem) -> tuple:
    """Na viagem as cores desbotam, e ainda mais fora das cinco regiões, para o
    trajecto se destacar."""
    k = 0.0 if not viagem else 0.35 if codigo in NA_VIAGEM else 0.8
    return tuple(round(a + (b - a) * k)
                 for a, b in zip(angola.PROVINCIAS[codigo]["cor"], NEUTRO))


@lru_cache(maxsize=2)
def atlas(viagem=False) -> pygame.Surface:
    """O mapa inteiro pintado uma vez, para mover e aproximar sem demora."""
    oeste, sul, leste, norte = LIMITES
    kx = COS * ATLAS_ZOOM
    s = pygame.Surface((int((leste - oeste) * kx), int((norte - sul) * ATLAS_ZOOM)))
    s.fill(MAR)

    def pontos(anel):
        return [((x - oeste) * kx, (norte - y) * ATLAS_ZOOM) for x, y in anel]
    nivel = math.ceil(math.log2(ATLAS_ZOOM))
    for i in range(len(angola.DADOS["terra"])):
        pts = pontos(_simplificar(None, i, nivel))
        pygame.draw.polygon(s, TERRA, pts)
        pygame.draw.lines(s, COSTA, True, pts, 1)
    _pintar_angola(s, [(codigo, pontos(_simplificar(codigo, i, nivel)))
                       for codigo, prov in angola.PROVINCIAS.items()
                       for i in range(len(prov["aneis"]))], 2, 5, viagem)
    return s.convert()


def _contornar(s, cor, pts, largura):
    """Contorno grosso contínuo: os círculos tapam as falhas entre segmentos,
    que faziam a linha parecer tracejada."""
    pygame.draw.lines(s, cor, True, pts, largura)
    if largura > 2:
        for p in pts:
            pygame.draw.circle(s, cor, p, largura / 2)


def _pintar_angola(s, aneis, fino, grosso, viagem):
    """Contorno escuro só à volta do país; linhas claras entre as províncias.

    O contorno é desenhado primeiro e o interior tapa-lhe a metade de dentro.
    """
    for _, pts in aneis:
        _contornar(s, CONTORNO, pts, grosso)
    for codigo, pts in aneis:
        pygame.draw.polygon(s, cor_provincia(codigo, viagem), pts)
    for _, pts in aneis:
        pygame.draw.lines(s, FRONTEIRA, True, pts, fino)


class MapaAngola:
    def __init__(self, rect, vista=VISTA_ANGOLA):
        self.rect = pygame.Rect(rect)
        self.lon, self.lat, self.zoom = vista
        self.alvo = vista
        self.nomes = True
        self.viagem = False      # cores desbotadas e só o essencial
        self._camada = None
        self._chave = None
        self.quieto = 0.0        # há quanto tempo a câmara está parada
        self._anterior = None
        self._realces = {}
        self._camara_realces = None

    # -- câmara --
    def ecra(self, lon, lat) -> tuple[float, float]:
        return (self.rect.centerx + (lon - self.lon) * COS * self.zoom,
                self.rect.centery - (lat - self.lat) * self.zoom)

    def mundo(self, pos) -> tuple[float, float]:
        return (self.lon + (pos[0] - self.rect.centerx) / (COS * self.zoom),
                self.lat - (pos[1] - self.rect.centery) / self.zoom)

    def ir_para(self, vista):
        self.alvo = vista

    def aproximar(self, fator, pos=None):
        """Aproxima mantendo parado o ponto que está debaixo de ``pos``."""
        pos = pos or self.rect.center
        lon0, lat0, z0 = self.alvo
        z = max(ZOOM_MIN, min(ZOOM_MAX, z0 * fator))
        dx, dy = pos[0] - self.rect.centerx, pos[1] - self.rect.centery
        self.alvo = self._limitar(lon0 + dx / COS * (1 / z0 - 1 / z),
                                  lat0 - dy * (1 / z0 - 1 / z), z)

    def arrastar(self, dx, dy):
        self.lon, self.lat, self.zoom = self.alvo = self._limitar(
            self.lon - dx / (COS * self.zoom), self.lat + dy / self.zoom, self.zoom)

    @staticmethod
    def _limitar(lon, lat, z):
        return max(11.5, min(24.0, lon)), max(-18.0, min(-4.4, lat)), z

    def em_movimento(self) -> bool:
        return (self.lon, self.lat, self.zoom) != self.alvo

    def actualizar(self, dt):
        self._mover(dt)
        camara = (self.lon, self.lat, self.zoom)
        self.quieto = self.quieto + dt if camara == self._anterior else 0.0
        self._anterior = camara

    def _mover(self, dt):
        if not self.em_movimento():
            return
        k = 1 - math.exp(-7 * dt)
        lon, lat, z = self.alvo
        self.lon += (lon - self.lon) * k
        self.lat += (lat - self.lat) * k
        self.zoom *= (z / self.zoom) ** k
        if (abs(lon - self.lon) + abs(lat - self.lat)) * z < 0.6 and abs(z / self.zoom - 1) < 0.002:
            self.lon, self.lat, self.zoom = self.alvo

    # -- interacção --
    def provincia_em(self, pos) -> str | None:
        return angola.provincia_em(*self.mundo(pos)) if self.rect.collidepoint(pos) else None

    # -- desenho --
    def _aneis(self, codigo, escala):
        """Anéis visíveis de uma província (None: vizinhos), em píxeis do quadro."""
        lista = (angola.DADOS["terra"] if codigo is None
                 else angola.PROVINCIAS[codigo]["aneis"])
        nivel = math.ceil(math.log2(self.zoom * escala))
        w, h = self.rect.width * escala, self.rect.height * escala
        for i in range(len(lista)):
            pts = _cortar(self._pontos(_simplificar(codigo, i, nivel), escala), w, h)
            if pts:
                yield pts

    def _pontos(self, anel, escala):
        """Pontos do anel em píxeis reais da camada."""
        kx, ky = COS * self.zoom * escala, self.zoom * escala
        mx = self.rect.width * escala / 2 - self.lon * kx
        my = self.rect.height * escala / 2 + self.lat * ky
        return [(x * kx + mx, my - y * ky) for x, y in anel]

    def _pintar(self, escala):
        s = pygame.Surface((round(self.rect.width * escala), round(self.rect.height * escala)))
        s.fill(MAR)
        fino, grosso = max(1, round(1.4 * escala)), max(2, round(5 * escala))
        for pts in self._aneis(None, escala):
            pygame.draw.polygon(s, TERRA, pts)
            pygame.draw.lines(s, COSTA, True, pts, fino)
        _pintar_angola(s, [(codigo, pts) for codigo in angola.PROVINCIAS
                           for pts in self._aneis(codigo, escala)],
                       fino, grosso, self.viagem)
        return s

    def _camara(self):
        return self.lon, self.lat, self.zoom, desenho.escala(), self.viagem

    def desenhar_base(self, surf):
        camara = self._camara()
        if self._chave == camara:
            surf.blit(self._camada, self.rect.topleft)
        elif self._camada is None or self.quieto >= ESPERA_NITIDO:
            # parado: desenha ao dobro e reduz, para suavizar as fronteiras
            e = desenho.escala()
            fis = pygame.transform.smoothscale(
                self._pintar(e * 2),
                (round(self.rect.width * e), round(self.rect.height * e))).convert()
            self._camada = desenho.Superficie(self.rect.size, fis=fis)
            self._chave = camara
            surf.blit(self._camada, self.rect.topleft)
        else:
            self._desenhar_rapido(surf)

    def _desenhar_rapido(self, surf):
        """Com a câmara a mexer: amplia o atlas e, se só se arrastou o mapa,
        põe por cima a última imagem nítida deslocada."""
        oeste, _, _, norte = LIMITES
        a = atlas(self.viagem)
        area = desenho._rect(self.rect)
        lon0, lat0 = self.mundo(self.rect.topleft)
        k = ATLAS_ZOOM / self.zoom
        origem = pygame.Rect(round((lon0 - oeste) * COS * ATLAS_ZOOM),
                             round((norte - lat0) * ATLAS_ZOOM),
                             max(1, round(self.rect.width * k)),
                             max(1, round(self.rect.height * k)))
        origem.clamp_ip(a.get_rect())
        surf.fis.blit(pygame.transform.scale(a.subsurface(origem.clip(a.get_rect())),
                                             area.size), area)
        lon, lat, *resto = self._chave
        zoom = self.zoom
        if resto == [zoom, desenho.escala(), self.viagem]:
            surf.blit(self._camada, (self.rect.x + (lon - self.lon) * COS * zoom,
                                     self.rect.y - (lat - self.lat) * zoom))

    def realcar(self, surf, codigo, cor, alfa=90, contorno=tema.PRETO, esp=4):
        """Pinta uma província por cima do mapa e reforça o contorno."""
        e = desenho.escala()
        camara = self._camara()
        if camara != self._camara_realces:
            self._realces, self._camara_realces = {}, camara
        chave = (codigo, cor, alfa, contorno, esp)
        if chave not in self._realces:
            self._realces[chave] = self._peca(codigo, cor, alfa, contorno, esp, e)
        peca = self._realces[chave]
        if peca is not None:
            fis, (x, y) = peca
            surf.fis.blit(fis, (desenho.px(self.rect.x) + x, desenho.px(self.rect.y) + y))

    def _peca(self, codigo, cor, alfa, contorno, esp, e):
        """Imagem da província realçada e a sua posição no quadro (píxeis reais)."""
        k = 2 if self._chave == self._camara() else 1  # parado: ao dobro e reduzida
        aneis = list(self._aneis(codigo, e * k))
        if not aneis:
            return None
        largura = max(1, round(esp * e * k))
        xs = [p[0] for a in aneis for p in a]
        ys = [p[1] for a in aneis for p in a]
        caixa = pygame.Rect(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
        caixa = caixa.inflate(4 * largura, 4 * largura).clip(
            (0, 0, self.rect.width * e * k, self.rect.height * e * k))
        x, y, w, h = (v // k for v in caixa)
        if w <= 0 or h <= 0:
            return None
        folha = pygame.Surface((w * k, h * k), pygame.SRCALPHA)
        folha.fill((*contorno, 0))
        for anel in aneis:
            pts = [(px - x * k, py - y * k) for px, py in anel]
            pygame.draw.polygon(folha, (*cor, alfa), pts)
            _contornar(folha, contorno, pts, largura)
        if k > 1:
            folha = pygame.transform.smoothscale(folha, (w, h))
        return folha, (x, y)

    def desenhar_nomes(self, surf):
        z = self.zoom
        mar = angola.DADOS["mar"]
        c.texto(surf, mar["nome"], self.ecra(*mar["pos"]), tema.NUNITO_XBOLD, 15, AZUL_MAR,
                ancora="center")
        if not self.nomes:
            return
        tam = 15 if z < 60 else 18
        for codigo, prov in angola.PROVINCIAS.items():
            if self.viagem and codigo not in NA_VIAGEM:
                continue
            sitio = prov.get("rotulo_viagem", prov["rotulo"]) if z >= 120 else prov["rotulo"]
            if sitio is None:  # a paragem já tem este nome
                continue
            x, y = self.ecra(*sitio)
            # as províncias estreitas levam o nome em duas linhas
            estreita = z < 60 and codigo in ("CNO", "CUS")
            linhas = prov["nome"].upper().split("-") if estreita else [prov["nome"].upper()]
            for i, linha in enumerate(linhas):
                c.texto(surf, linha, (x, y + (i - (len(linhas) - 1) / 2) * tam),
                        tema.FREDOKA_SEMI, tam, CONTORNO, ancora="center")
        if self.viagem:
            return
        for cid in angola.DADOS["cidades"]:
            if z < 62 and not cid.get("capital"):
                continue
            self._cidade(surf, cid)

    def _cidade(self, surf, cid):
        x, y = self.ecra(*cid["pos"])
        if not self.rect.inflate(60, 60).collidepoint(x, y):
            return
        if cid["nome"] == "Luanda":      # capital do país: quadrado vermelho
            desenho.rect(surf, tema.BRANCO, (x - 7, y - 7, 14, 14))
            desenho.rect(surf, tema.VERMELHO, (x - 7, y - 7, 14, 14), width=2)
            desenho.rect(surf, tema.VERMELHO, (x - 3, y - 3, 6, 6))
        elif cid.get("capital"):
            desenho.rect(surf, tema.BRANCO, (x - 4, y - 4, 9, 9))
            desenho.rect(surf, tema.PRETO, (x - 4, y - 4, 9, 9), width=1.5)
        else:
            desenho.circle(surf, tema.PRETO, (x, y), 3)
        if self.zoom >= 62:
            c.texto(surf, cid["nome"], (x + 10, y),
                    tema.NUNITO_XBOLD if cid.get("capital") else tema.NUNITO_BOLD,
                    15, tema.PRETO, ancora="midleft")

    def desenhar_moldura(self, surf):
        desenho.cantos(surf, self.rect, 30, tema.FUNDO)
