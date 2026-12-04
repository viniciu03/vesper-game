"""Questão de múltipla escolha -- a porta do corredor.

Sorteia uma pergunta de um conjunto a cada partida, para que quem está na
fila do estande não decore a resposta de quem jogou antes.
"""
from __future__ import annotations

import random

import pygame

from ..config import CORES
from ..core import assets
from ..fx import texto as fxt
from ..ui import widgets
from .base import Enigma, placa

LETRAS = "ABCD"


class Quiz(Enigma):
    titulo = "QUESTÃO DE VALIDAÇÃO"
    tamanho = (1120, 620)

    def __init__(self, app, estado, questoes=None, dificuldade: str = "medio",
                 titulo: str | None = None, instrucao: str = "",
                 dica: str = "", subtitulo: str = "") -> None:
        super().__init__(app, estado)
        self.titulo = titulo or Quiz.titulo
        self.subtitulo = subtitulo
        self.dificuldade = dificuldade
        self.instrucao = instrucao or "Escolha uma alternativa."

        # questões: [{"pergunta":..., "alternativas":[...], "correta": i,
        #             "dica":...}]
        self.questoes = list(questoes or [])
        self.q = random.choice(self.questoes) if self.questoes else {
            "pergunta": "?", "alternativas": ["-"], "correta": 0}
        self.dica = dica or self.q.get("dica", "Elimine as absurdas primeiro.")

        self.escolhida: int | None = None
        self.erradas: set[int] = set()
        self.hover: int | None = None

    # ------------------------------------------------------------------ #
    def _rects(self, area):
        alts = self.q["alternativas"]
        larg = int(area.w * 0.82)
        x = area.centerx - larg // 2
        alt = 62
        vao = 12
        total = len(alts) * alt + (len(alts) - 1) * vao
        y0 = area.bottom - total - 46
        return [pygame.Rect(x, y0 + i * (alt + vao), larg, alt)
                for i in range(len(alts))]

    def evento(self, ev, area):
        if self.resolvido:
            return
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, r in enumerate(self._rects(area)):
                if i in self.erradas or not r.collidepoint(ev.pos):
                    continue
                self._responder(i)
                return
        elif ev.type == pygame.KEYDOWN:
            for i, letra in enumerate(LETRAS[:len(self.q["alternativas"])]):
                if ev.unicode.upper() == letra and i not in self.erradas:
                    self._responder(i)
                    return

    def _responder(self, i: int):
        self.escolhida = i
        if i == self.q["correta"]:
            self.avisar("VÍNCULO VALIDADO", CORES["vesper"])
            self.acertar()
        else:
            self.erradas.add(i)
            self.app.pos.sacudir(7)
            self.errar("ALTERNATIVA INCORRETA")

    def atualizar(self, dt, area):
        super().atualizar(dt, area)
        self.hover = None
        for i, r in enumerate(self._rects(area)):
            if i not in self.erradas and r.collidepoint(self.app.mouse):
                self.hover = i
                break

    def cursor_em(self, pos, area):
        for i, r in enumerate(self._rects(area)):
            if i not in self.erradas and r.collidepoint(pos):
                return "mao"
        return "seta"

    # ------------------------------------------------------------------ #
    def desenhar(self, tela, area):
        cab = pygame.Rect(area.x + 40, area.y + 18, area.w - 80,
                          int(area.h * 0.34))
        placa(tela, cab, "consulta do sistema")
        widgets.etiqueta(tela, "responda para liberar a porta",
                         cab.x + 26, cab.y + 26, 13, CORES["ambar"])
        fxt.desenhar_paragrafo(tela, self.q["pergunta"],
                               assets.fonte("corpo", 26), CORES["papel"],
                               cab.x + 26, cab.y + 54, cab.w - 52,
                               entrelinha=1.42)

        for i, r in enumerate(self._rects(area)):
            self._alternativa(tela, r, i)

    def _alternativa(self, tela, r, i):
        errada = i in self.erradas
        certa = self.resolvido and i == self.q["correta"]
        ativa = self.hover == i

        cor = CORES["cinza"]
        borda = CORES["bruma"]
        if certa:
            cor = borda = CORES["vesper"]
        elif errada:
            cor = borda = CORES["alerta"]
        elif ativa:
            cor = borda = CORES["ambar"]

        fundo = pygame.Surface(r.size, pygame.SRCALPHA)
        alfa = 90 if errada else (200 if ativa else 150)
        fundo.fill((*CORES["vazio"], alfa))
        tela.blit(fundo, r.topleft)
        if ativa and not errada:
            widgets.brilho_retangulo(tela, r, CORES["ambar"], 0.8)
        pygame.draw.rect(tela, borda, r, 2 if (ativa or certa) else 1)

        # marcador da letra
        quad = pygame.Rect(r.x + 12, r.centery - 17, 34, 34)
        pygame.draw.rect(tela, borda, quad, 1)
        letra = assets.fonte("mono", 20).render(LETRAS[i], True, cor)
        tela.blit(letra, (quad.centerx - letra.get_width() // 2,
                          quad.centery - letra.get_height() // 2))

        texto = self.q["alternativas"][i]
        f = assets.fonte("ui", 21)
        cor_txt = CORES["papel"] if not errada else CORES["bruma"]
        if certa:
            cor_txt = CORES["vesper"]
        alt_txt = fxt.altura_paragrafo(texto, f, r.w - 84, 1.2)
        fxt.desenhar_paragrafo(tela, texto, f, cor_txt, r.x + 62,
                               r.centery - alt_txt // 2, r.w - 84,
                               entrelinha=1.2)

        if errada:
            pygame.draw.line(tela, CORES["alerta"], (r.x + 62, r.centery),
                             (r.right - 20, r.centery), 1)
