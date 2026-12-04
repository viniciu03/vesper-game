"""Transições de cena em duas fases: cobre a tela, troca, revela."""
from __future__ import annotations

import math
import random
from typing import Callable

import pygame

from ..config import CORES
from . import camadas


class Transicao:
    """Cobre -> executa o callback -> revela. Nada mais desenha durante isso."""

    def __init__(self, largura: int, altura: int) -> None:
        self.w, self.h = largura, altura
        self.ativa = False
        self.tipo = "fade"
        self.fase = "cobrindo"
        self.t = 0.0
        self.dur_cobre = 0.35
        self.dur_revela = 0.45
        self.cor = CORES["vazio"]
        self._ao_meio: Callable[[], None] | None = None
        self._rnd = random.Random(4)
        self._blocos: list[tuple[int, int, int, int]] = []

    # ------------------------------------------------------------------ #
    def iniciar(self, ao_meio: Callable[[], None] | None = None,
                tipo: str = "fade", duracao: float = 0.8,
                cor=None) -> None:
        if self.ativa:
            return
        self.ativa = True
        self.tipo = tipo
        self.fase = "cobrindo"
        self.t = 0.0
        self.dur_cobre = duracao * 0.42
        self.dur_revela = duracao * 0.58
        self.cor = cor or CORES["vazio"]
        self._ao_meio = ao_meio
        if tipo == "blocos":
            self._sortear_blocos()

    def _sortear_blocos(self) -> None:
        self._blocos = []
        cols, rows = 16, 9
        bw, bh = self.w // cols, self.h // rows
        for i in range(cols):
            for j in range(rows):
                self._blocos.append((i * bw, j * bh, bw + 1, bh + 1))
        self._rnd.shuffle(self._blocos)

    # ------------------------------------------------------------------ #
    def atualizar(self, dt: float) -> None:
        if not self.ativa:
            return
        self.t += dt
        if self.fase == "cobrindo" and self.t >= self.dur_cobre:
            if self._ao_meio:
                self._ao_meio()
                self._ao_meio = None
            self.fase = "revelando"
            self.t = 0.0
        elif self.fase == "revelando" and self.t >= self.dur_revela:
            self.ativa = False

    @property
    def progresso(self) -> float:
        """0 = tela limpa, 1 = tela totalmente coberta."""
        if not self.ativa:
            return 0.0
        if self.fase == "cobrindo":
            return min(1.0, self.t / max(0.01, self.dur_cobre))
        return 1.0 - min(1.0, self.t / max(0.01, self.dur_revela))

    def bloqueando(self) -> bool:
        """True quando a tela está coberta o bastante para não aceitar cliques."""
        return self.ativa

    # ------------------------------------------------------------------ #
    def desenhar(self, alvo: pygame.Surface) -> None:
        if not self.ativa:
            return
        p = self.progresso
        if p <= 0.0:
            return

        if self.tipo == "fade":
            camadas.escurecer(alvo, int(255 * p), self.cor)

        elif self.tipo == "flash":
            camadas.brilho(alvo, CORES["papel"], int(255 * p))

        elif self.tipo == "cortina":
            altura = int(self.h * 0.5 * p)
            camadas.letterbox(alvo, altura, 255)
            camadas.escurecer(alvo, int(90 * p), self.cor)

        elif self.tipo == "blocos":
            n = int(len(self._blocos) * p)
            veu = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
            for x, y, w, h in self._blocos[:n]:
                veu.fill((*self.cor, 255), pygame.Rect(x, y, w, h))
            alvo.blit(veu, (0, 0))

        elif self.tipo == "glitch":
            camadas.escurecer(alvo, int(255 * (p ** 1.8)), self.cor)
            if 0.08 < p < 0.98:
                for _ in range(int(10 * p) + 2):
                    fh = self._rnd.randint(6, 60)
                    fy = self._rnd.randint(0, max(1, self.h - fh))
                    dx = self._rnd.randint(-90, 90)
                    faixa = alvo.subsurface(
                        pygame.Rect(0, fy, self.w, fh)).copy()
                    alvo.blit(faixa, (dx, fy))

        elif self.tipo == "sonho":
            # ondas concentricas escuras, para entradas/saídas oniricas
            camadas.escurecer(alvo, int(230 * p), CORES["sonho"])
            veu = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
            cx, cy = self.w // 2, self.h // 2
            for i in range(9):
                raio = int((1.0 - p) * max(self.w, self.h) * (0.16 * i + 0.1))
                if raio > 2:
                    pygame.draw.circle(veu, (*CORES["vazio"], 190), (cx, cy),
                                       raio, max(1, int(26 * p)))
            alvo.blit(veu, (0, 0))
        else:
            camadas.escurecer(alvo, int(255 * p), self.cor)


class Pulsante:
    """Oscilador reutilizável para brilhos e respiros de interface."""

    def __init__(self, periodo: float = 2.0, minimo: float = 0.35,
                 maximo: float = 1.0, fase: float = 0.0) -> None:
        self.periodo = periodo
        self.min = minimo
        self.max = maximo
        self.t = fase

    def atualizar(self, dt: float) -> None:
        self.t += dt

    @property
    def valor(self) -> float:
        s = math.sin(self.t * 2 * math.pi / max(0.01, self.periodo)) * 0.5 + 0.5
        return self.min + (self.max - self.min) * s
