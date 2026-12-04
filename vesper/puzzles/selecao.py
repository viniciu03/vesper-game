"""Catraca da saída: marque os quatro números primos.

O painel sorteia os números a cada partida, mas sempre com exatamente a
quantidade pedida de primos -- a resposta é única e nunca ambígua.
"""
from __future__ import annotations

import math
import random

import pygame

from ..config import CORES
from ..core import assets
from ..fx import texto as fxt
from ..ui import widgets
from .base import Enigma, led, placa, tecla

PRIMOS = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
COMPOSTOS = [4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24, 25,
             26, 27, 28, 32, 33, 34, 35, 36, 38, 39, 40, 42, 44, 45,
             46, 48, 49, 51, 55, 57]


def eh_primo(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(math.isqrt(n)) + 1):
        if n % d == 0:
            return False
    return True


class Selecao(Enigma):
    titulo = "CATRACA DE SAÍDA"
    tamanho = (1100, 600)

    def __init__(self, app, estado, quantidade: int = 4, colunas: int = 6,
                 linhas: int = 2, dificuldade: str = "medio",
                 titulo: str | None = None, instrucao: str = "",
                 dica: str = "", subtitulo: str = "",
                 enunciado: str = "") -> None:
        super().__init__(app, estado)
        self.titulo = titulo or Selecao.titulo
        self.subtitulo = subtitulo
        self.dificuldade = dificuldade
        self.quantidade = quantidade
        self.colunas = colunas
        self.linhas = linhas
        self.enunciado = enunciado or (
            "A catraca só libera com quatro números primos. "
            "Marque exatamente quatro.")
        self.instrucao = instrucao or ("Clique nos números e confirme. "
                                       "Marque de novo para desmarcar.")
        self.dica = dica or ("Primo é o número maior que 1 divisível apenas "
                             "por 1 e por ele mesmo. O 1 não é primo, e 2 é "
                             "o único primo par.")

        rnd = random.Random()
        total = colunas * linhas
        escolhidos = (rnd.sample(PRIMOS, quantidade)
                      + rnd.sample(COMPOSTOS, total - quantidade))
        rnd.shuffle(escolhidos)
        self.numeros = escolhidos
        self.marcados: set[int] = set()
        self.pressionada: int | None = None
        self.press_t = 0.0

    # ------------------------------------------------------------------ #
    def _rects(self, area):
        vao = 16
        larg = min(132, (int(area.w * 0.92) - vao * (self.colunas - 1))
                   // self.colunas)
        alt = min(104, larg)
        tw = self.colunas * larg + (self.colunas - 1) * vao
        th = self.linhas * alt + (self.linhas - 1) * vao
        x0 = area.centerx - tw // 2
        y0 = area.centery - th // 2 + 14
        return [pygame.Rect(x0 + (i % self.colunas) * (larg + vao),
                            y0 + (i // self.colunas) * (alt + vao),
                            larg, alt)
                for i in range(len(self.numeros))]

    def _rect_confirmar(self, area):
        return pygame.Rect(area.centerx - 120, area.bottom - 66, 240, 46)

    # ------------------------------------------------------------------ #
    def evento(self, ev, area):
        if self.resolvido:
            return
        if ev.type != pygame.MOUSEBUTTONDOWN or ev.button != 1:
            return
        if self._rect_confirmar(area).collidepoint(ev.pos):
            self._conferir()
            return
        for i, r in enumerate(self._rects(area)):
            if not r.collidepoint(ev.pos):
                continue
            self.pressionada = i
            self.press_t = 0.12
            if i in self.marcados:
                self.marcados.discard(i)
                self.app.som("clique", 0.5)
            elif len(self.marcados) >= self.quantidade:
                self.avisar("JÁ HÁ %d MARCADOS" % self.quantidade,
                            CORES["ambar"])
                self.app.som("erro", 0.35)
            else:
                self.marcados.add(i)
                self.app.som("clique", 0.8)
            return

    def _conferir(self):
        if len(self.marcados) != self.quantidade:
            self.avisar("MARQUE EXATAMENTE %d" % self.quantidade,
                        CORES["ambar"])
            return
        errados = [self.numeros[i] for i in self.marcados
                   if not eh_primo(self.numeros[i])]
        if not errados:
            self.avisar("CATRACA LIBERADA", CORES["vesper"])
            self.acertar()
        else:
            self.app.pos.sacudir(9)
            plural = "NÃO SÃO PRIMOS" if len(errados) > 1 else "NÃO E PRIMO"
            self.errar("%s %s" % (", ".join(str(n) for n in errados), plural))
            self.marcados = {i for i in self.marcados
                             if eh_primo(self.numeros[i])}

    def atualizar(self, dt, area):
        super().atualizar(dt, area)
        if self.press_t > 0:
            self.press_t -= dt
            if self.press_t <= 0:
                self.pressionada = None

    def cursor_em(self, pos, area):
        if self._rect_confirmar(area).collidepoint(pos):
            return "mao"
        return "mao" if any(r.collidepoint(pos)
                            for r in self._rects(area)) else "seta"

    # ------------------------------------------------------------------ #
    def desenhar(self, tela, area):
        cab = pygame.Rect(area.x + 40, area.y + 14, area.w - 80, 74)
        placa(tela, cab, "leitor de credencial")
        fxt.desenhar_paragrafo(tela, self.enunciado,
                               assets.fonte("corpo", 23), CORES["papel"],
                               cab.x + 26, cab.y + 26, cab.w - 52,
                               entrelinha=1.3)

        mouse = self.app.mouse
        for i, r in enumerate(self._rects(area)):
            marcado = i in self.marcados
            hover = r.collidepoint(mouse)
            tecla(tela, r, str(self.numeros[i]),
                  pressionada=(self.pressionada == i),
                  hover=hover or marcado,
                  cor=CORES["vesper"] if marcado else CORES["osso"],
                  tamanho=int(r.h * 0.44))
            if marcado:
                pygame.draw.rect(tela, CORES["vesper"], r, 2, border_radius=3)
                led(tela, (r.right - 12, r.y + 12), 4, True, CORES["vesper"])

        # contador de marcados
        y = self._rects(area)[-1].bottom + 22
        for i in range(self.quantidade):
            cx = area.centerx - (self.quantidade * 22) // 2 + i * 22
            led(tela, (cx, y), 6, i < len(self.marcados),
                CORES["vesper"] if self.resolvido else CORES["ambar"])
        widgets.etiqueta(tela, "%d de %d" % (len(self.marcados),
                                             self.quantidade),
                         area.centerx, y + 16, 12, CORES["cinza"],
                         alinhamento="centro")

        self._botao(tela, area)

    def _botao(self, tela, area):
        r = self._rect_confirmar(area)
        hover = r.collidepoint(self.app.mouse)
        completo = len(self.marcados) == self.quantidade
        fundo = pygame.Surface(r.size, pygame.SRCALPHA)
        fundo.fill((*CORES["vazio"], 210 if hover else 160))
        tela.blit(fundo, r.topleft)
        cor = (CORES["ambar"] if hover else
               (CORES["vesper"] if completo else CORES["bruma"]))
        pygame.draw.rect(tela, cor, r, 1)
        widgets.etiqueta(tela, "liberar catraca", r.centerx, r.centery - 9,
                         15, cor, alinhamento="centro")
