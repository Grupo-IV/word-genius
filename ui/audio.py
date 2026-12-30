"""Som e música. Se o computador não tiver áudio, o jogo continua em silêncio."""

import pygame

from jogo import config


class Audio:
    def __init__(self):
        self.som = True
        self.musica = True
        self._sons: dict[str, pygame.mixer.Sound | None] = {}
        self._a_tocar = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 2, 1024)
            self.disponivel = True
        except pygame.error:
            self.disponivel = False

    def _som(self, caminho):
        chave = str(caminho)
        if chave not in self._sons:
            try:
                self._sons[chave] = pygame.mixer.Sound(chave) if caminho.exists() else None
            except pygame.error:
                self._sons[chave] = None
        return self._sons[chave]

    def tocar(self, nome: str, volume: float = 0.6) -> bool:
        if not (self.disponivel and self.som):
            return False
        som = self._som(config.SONS / f"{nome}.wav")
        if som is None:
            return False
        som.set_volume(volume)
        som.play()
        return True

    def tem_palavra(self, palavra: str) -> bool:
        return any((config.SONS / "palavras" / f"{palavra}{ext}").exists()
                   for ext in (".ogg", ".wav"))

    def falar(self, palavra: str) -> None:
        """Toca a gravação da palavra, feita por um falante de kimbundu."""
        if not (self.disponivel and self.som):
            return
        for ext in (".ogg", ".wav"):
            som = self._som(config.SONS / "palavras" / f"{palavra}{ext}")
            if som is not None:
                som.play()
                return

    def actualizar_musica(self) -> None:
        """Liga ou desliga a música conforme a definição."""
        if not self.disponivel or self.musica == self._a_tocar:
            return
        if self.musica:
            try:
                pygame.mixer.music.load(str(config.SONS / "musica.wav"))
            except (pygame.error, OSError):
                return
            pygame.mixer.music.set_volume(0.22)
            pygame.mixer.music.play(-1, fade_ms=1500)
        else:
            pygame.mixer.music.fadeout(400)
        self._a_tocar = self.musica
