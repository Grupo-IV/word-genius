"""Ecrã do modo demonstração: o Viajante e o Kandengue jogam sozinhos no mapa.

Repete três fases em cada paragem: «pensar» (mostra o plano do Viajante),
«viajar» (animação do mapa) e «resposta» (mostra como correu o desafio e o que
o Kandengue decidiu). Mudar de nível começa outra viagem, mas mantém o que o
Kandengue já aprendeu. Sair do ecrã apaga tudo: nada fica gravado.
"""

from ecras.mapa import PAINEL, Mapa
from jogo import config
from jogo.demonstracao import Demonstracao
from jogo.partida import Historico
from ui import componentes as c
from ui import desenho, tema

DURACAO = 3.0             # segundos para ler cada fase
VELOCIDADES = (1, 2, 4)
LETRA, ENTRELINHA = 15, 1.27
TOPO, FUNDO = PAINEL.y + 74, PAINEL.bottom - 128   # zona dos blocos de texto


class Demo(Mapa):
    nav_ativo = None
    NOME_JOGADOR = "Viajante"
    ETIQUETA_AO_LADO = True
    kand_visto = 0.0      # só deste ecrã: não mexe na animação da viagem do jogador

    def construir(self):
        self.hist = Historico()
        self.vitorias = [0, 0]    # do Viajante e do Kandengue
        self.velocidade = 1
        self.pausa = False
        self._nova_viagem(self.app.nivel)

    def partida_visivel(self):
        return self.demo.partida

    def _nova_viagem(self, nivel):
        self.demo = Demonstracao(self.app.mapa, nivel, self.hist)
        self.fase, self.espera = "pensar", 0.0
        self.kand_visto = 0.0
        super().construir()

    # -- fases --
    def _avancar_fase(self):
        self.espera = 0.0
        if self.fase == "pensar":
            self.fase = "viajar"
            self.viajar(self.demo.plano.destino, self._chegar)
        elif self.fase == "resposta":
            self.demo.planear()
            self.fase = "pensar"

    def _chegar(self):
        self.demo.avancar()
        self.demo.responder()
        p = self.demo.partida
        self.estradas, self._rotas_fis = p.mapa_jogador(), None
        self.fase = "fim" if p.fim else "resposta"
        if p.fim:
            self.vitorias[0 if p.ganhou else 1] += 1
        self._botoes()

    def actualizar(self, dt):
        dt *= self.velocidade
        super().actualizar(dt)
        if not self.pausa and self.fase in ("pensar", "resposta"):
            self.espera += dt
            if self.espera >= DURACAO:
                self._avancar_fase()

    # -- botões --
    def _botoes(self):
        self.botoes = self._botoes_mapa()
        x, larg = PAINEL.x + 20, PAINEL.width - 40
        meio, base = (larg - 8) // 2, PAINEL.bottom - 20 - 44
        claro = dict(fundo=tema.BRANCO, cor_texto=tema.PRETO, borda=tema.PRETO, esp_borda=2,
                     raio=22, tamanho=18)
        for i, n in enumerate(config.NIVEIS):
            ativo = n == self.partida.nivel
            self.botoes.append(c.Botao(
                (x + i * 102, PAINEL.y + 18, 100, 44), f"Nível {n}",
                lambda n=n: self._nova_viagem(n), raio=22, tamanho=18,
                fundo=tema.PRETO if ativo else tema.BEGE_CLARO,
                cor_texto=tema.BRANCO if ativo else tema.PRETO))
        if self.fase == "fim":
            self.botoes.append(c.Botao((x, base - 52, larg, 44), "Outra viagem",
                                       lambda: self._nova_viagem(self.partida.nivel),
                                       raio=22, tamanho=18))
        else:
            self.botoes += [
                c.Botao((x, base - 52, meio, 44), "Continuar" if self.pausa else "Pausar",
                        self._pausar, raio=22, tamanho=18),
                c.Botao((x + meio + 8, base - 52, meio, 44), "Passo", self._passo, **claro)]
        self.botoes += [
            c.Botao((x, base, meio, 44), f"Velocidade ×{self.velocidade}", self._acelerar,
                    **{**claro, "tamanho": 16}),
            c.Botao((x + meio + 8, base, meio, 44), "Sair", lambda: self.app.ir("nivel"),
                    **claro)]
        self.actualizar_foco()

    def _pausar(self):
        self.pausa = not self.pausa
        self._botoes()

    def _passo(self):
        """Pára e avança só uma fase; a viagem em curso acaba primeiro."""
        self.pausa = True
        self._avancar_fase()
        self._botoes()

    def _acelerar(self):
        i = VELOCIDADES.index(self.velocidade)
        self.velocidade = VELOCIDADES[(i + 1) % len(VELOCIDADES)]
        self._botoes()

    def _clique_mapa(self, pos):
        """Aqui quem escolhe o caminho é o Viajante."""

    # -- painel --
    def blocos(self) -> list[tuple[str, str, list[str], tuple]]:
        """(agente, técnica, parágrafos, cor de fundo) do que se mostra agora."""
        d, p = self.demo, self.demo.partida
        if self.fase == "fim":
            quem = "O Viajante chegou primeiro!" if p.ganhou else "O Kandengue chegou primeiro!"
            v, k = self.vitorias
            return [("Resultado", "", [quem, f"Turnos do Viajante: {p.turnos}. "
                                       f"Pontos: {p.pontos}. Erros: {p.erros}."],
                     tema.AMARELO_SUAVE),
                    ("Último desafio", "", [d.desafio], tema.BEGE_CLARO),
                    ("Viagens ganhas", "", [f"Viajante: {v}. Kandengue: {k}."],
                     tema.BEGE_CLARO)]
        viajante = [d.desafio] if self.fase == "resposta" else [d.texto_viajante()]
        nova = p.decisao and p.decisao["ligacao"]
        tecnica = {0: "A*"}.get(p.regras["armadilhas"],
                                "A* e Expectimax" if p.regras["aprende"] else "A* e Minimax")
        kandengue = [t for t in (d.texto_kandengue(), d.texto_armadilha(), d.texto_previsao())
                     if t]
        return [("Viajante", "A*" if self.fase != "resposta" else "Desafio", viajante,
                 tema.AMARELO_SUAVE),
                ("Kandengue", tecnica, kandengue, tema.ROSA_SUAVE if nova else tema.BEGE_CLARO)]

    @staticmethod
    def altura_bloco(paragrafos) -> int:
        linhas = sum(len(c.quebrar(t, tema.NUNITO_BOLD, LETRA, PAINEL.width - 72))
                     for t in paragrafos)
        return 40 + linhas * int(LETRA * ENTRELINHA) + 5 * (len(paragrafos) - 1) + 12

    def _painel_viagem(self, surf):
        x, larg, y = PAINEL.x + 20, PAINEL.width - 40, TOPO
        for titulo, tecnica, paragrafos, cor in self.blocos():
            altura = self.altura_bloco(paragrafos)
            desenho.rect(surf, cor, (x, y, larg, altura), border_radius=20)
            c.texto(surf, titulo, (x + 16, y + 21), tema.FREDOKA_SEMI, 19, tema.PRETO,
                    ancora="midleft")
            c.texto(surf, tecnica, (x + larg - 16, y + 21), tema.NUNITO_XBOLD, 14,
                    tema.VERMELHO_ESCURO, ancora="midright")
            ty = y + 40
            for texto in paragrafos:
                ty = 5 + c.texto_multilinha(surf, texto, (x + 16, ty), tema.NUNITO_BOLD, LETRA,
                                            tema.PRETO, larg - 32, entrelinha=ENTRELINHA)
            y += altura + 8
