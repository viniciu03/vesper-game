"""Cursor diegético: um retículo que muda de glifo conforme o alvo."""
from __future__ import annotations

import math

import pygame

from ..config import CORES

_cache: dict[tuple, pygame.Surface] = {}

TAM = 46


def _desenhar_glifo(s: pygame.Surface, tipo: str, cor) -> None:
    c = TAM // 2
    if tipo == "mao":                      # pegar / usar
        pygame.draw.circle(s, cor, (c, c), 4)
    elif tipo == "olho":                   # examinar
        pygame.draw.ellipse(s, cor, (c - 8, c - 5, 16, 10), 1)
        pygame.draw.circle(s, cor, (c, c), 2)
    elif tipo == "porta":                  # ir para outro lugar
        pygame.draw.polygon(s, cor, [(c - 5, c - 7), (c + 6, c - 3),
                                     (c + 6, c + 7), (c - 5, c + 7)], 1)
        pygame.draw.circle(s, cor, (c + 3, c + 1), 1)
    elif tipo == "engrenagem":             # mecanismo / enigma
        for i in range(6):
            a = i * math.pi / 3
            x1, y1 = c + math.cos(a) * 4, c + math.sin(a) * 4
            x2, y2 = c + math.cos(a) * 8, c + math.sin(a) * 8
            pygame.draw.line(s, cor, (x1, y1), (x2, y2), 2)
        pygame.draw.circle(s, cor, (c, c), 4, 1)
    elif tipo == "bloqueado":
        pygame.draw.line(s, cor, (c - 6, c - 6), (c + 6, c + 6), 2)
        pygame.draw.line(s, cor, (c + 6, c - 6), (c - 6, c + 6), 2)
    elif tipo == "falar":
        pygame.draw.circle(s, cor, (c - 5, c), 2)
        pygame.draw.circle(s, cor, (c, c), 2)
        pygame.draw.circle(s, cor, (c + 5, c), 2)


def _construir(tipo: str, ativo: bool) -> pygame.Surface:
    chave = (tipo, ativo)
    if chave in _cache:
        return _cache[chave]

    s = pygame.Surface((TAM, TAM), pygame.SRCALPHA)
    c = TAM // 2
    cor = CORES["ambar"] if ativo else CORES["osso"]

    if tipo == "seta":
        pygame.draw.line(s, cor, (c, c - 9), (c, c - 3), 1)
        pygame.draw.line(s, cor, (c, c + 3), (c, c + 9), 1)
        pygame.draw.line(s, cor, (c - 9, c), (c - 3, c), 1)
        pygame.draw.line(s, cor, (c + 3, c), (c + 9, c), 1)
        pygame.draw.circle(s, cor, (c, c), 1)
    else:
        _desenhar_glifo(s, tipo, cor)

    _cache[chave] = s
    return s


def desenhar(alvo: pygame.Surface, pos: tuple[int, int], tipo: str = "seta",
             tempo: float = 0.0) -> None:
    """Desenha o cursor. Sobre alvos interativos o anel gira e pulsa."""
    ativo = tipo not in ("seta", "bloqueado")
    base = _construir(tipo, ativo)
    alvo.blit(base, (pos[0] - TAM // 2, pos[1] - TAM // 2))

    if not ativo:
        return

    anel = pygame.Surface((TAM, TAM), pygame.SRCALPHA)
    c = TAM // 2
    raio = 15 + math.sin(tempo * 4.0) * 1.6
    passos = 4
    for i in range(passos):
        a0 = tempo * 1.7 + i * (2 * math.pi / passos)
        a1 = a0 + 0.85
        pontos = [(c + math.cos(a0 + (a1 - a0) * k / 8) * raio,
                   c + math.sin(a0 + (a1 - a0) * k / 8) * raio)
                  for k in range(9)]
        pygame.draw.lines(anel, (*CORES["ambar"], 220), False, pontos, 2)
    alvo.blit(anel, (pos[0] - c, pos[1] - c))
