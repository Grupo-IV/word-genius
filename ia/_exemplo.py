"""Leitura dos dados de exemplo da FASE 1 (partilhado pela pasta ia/)."""

import json
from functools import lru_cache

from jogo import config


@lru_cache(maxsize=1)
def dados() -> dict:
    with open(config.EXEMPLO_JSON, encoding="utf-8") as f:
        return json.load(f)
