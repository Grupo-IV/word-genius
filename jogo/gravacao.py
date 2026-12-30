"""Guarda e lê jogadores, partida, progresso e definições num ficheiro JSON.

Se o ficheiro não existir ou estiver estragado, o jogo começa com dados
vazios, sem parar. A escrita é feita num ficheiro temporário que substitui o
anterior, para uma falha a meio não estragar a gravação.
"""

import json
import os
from pathlib import Path


def caminho_predefinido() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    pasta = Path(base) if base else Path.home() / ".local" / "share"
    return pasta / "WordGeniusAngola" / "gravacao.json"


def ler(caminho: Path) -> dict:
    try:
        dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return dados if isinstance(dados, dict) else {}


def gravar(caminho: Path, dados: dict) -> bool:
    caminho = Path(caminho)
    temp = caminho.with_suffix(".tmp")
    try:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        temp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(temp, caminho)
    except OSError:
        return False
    return True
