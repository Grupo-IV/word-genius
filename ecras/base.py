"""Base dos ecrãs. Cada ecrã desenha a sua zona (abaixo da barra superior)
e trata os seus eventos. A barra e os modais são tratados pelo App."""

from ui import componentes as c


class Ecra:
    nav_ativo = None   # "Início" | "Mapa" | "Dicionário" | "Progresso" | None
    sem_barra = False  # True: ocupa o ecrã todo, sem a barra superior

    def __init__(self, app):
        self.app = app
        self.botoes: list[c.Botao] = []
        self.foco = c.GestorFoco()
        self.construir()
        self.foco.definir(self.focaveis())

    def construir(self):
        """Cria os botões e o estado do ecrã."""

    def partida_visivel(self):
        """Partida cujos turnos e pontos aparecem na barra."""
        return self.app.partida

    def focaveis(self):
        return list(self.botoes)

    def actualizar_foco(self):
        self.foco.definir(self.focaveis())

    def actualizar(self, dt):
        """Avança as animações (``dt`` em segundos)."""

    def tratar_evento(self, ev, pos):
        if self.foco.tratar_evento(ev):
            return
        for b in list(self.botoes):
            if b.clicado(ev, pos):
                return

    def desenhar(self, surf):
        for b in self.botoes:
            b.desenhar(surf)
