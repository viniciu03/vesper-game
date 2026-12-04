"""Cena cinemática: quadros com imagem, texto datilografado e letterbox."""
from __future__ import annotations

import math

import pygame

from ..config import ALTURA, CORES, LARGURA
from ..core import assets
from ..core.cena import Cena
from ..fx import camadas
from ..fx import texto as fxt
from ..ui import widgets


class CenaCinema(Cena):
    def __init__(self, app, quadros, ao_terminar=None,
                 sobreposto: bool = False, cena_seguinte=None) -> None:
        super().__init__(app)
        self.quadros = list(quadros)
        self.ao_terminar = ao_terminar
        self.sobreposto = sobreposto
        self.cena_seguinte = cena_seguinte

        self.idx = -1
        self.maq = fxt.Maquina("", 34.0)
        self.fade = 0.0
        self.imagem_atual: str | None = None
        self.imagem_anterior: str | None = None
        self.troca = 1.0
        self.letter = 0.0
        self.encerrando = False
        self.intensidade_extra = 0.0

    # ------------------------------------------------------------------ #
    def entrar(self):
        self._avancar()

    def intensidade(self):
        return min(1.0, self.app.estado.intensidade() * 0.5
                   + self.intensidade_extra)

    def _avancar(self):
        self.idx += 1
        if self.idx >= len(self.quadros):
            self._terminar()
            return

        q = self.quadros[self.idx]
        self.maq.definir(q.texto, 22.0 if q.lento else 36.0)

        if q.imagem and q.imagem != self.imagem_atual:
            self.imagem_anterior = self.imagem_atual
            self.imagem_atual = q.imagem
            self.troca = 0.0
        if q.ambiente:
            self.app.audio.ambiente(q.ambiente)

        if q.efeito == "tremor":
            self.app.pos.sacudir(11)
        elif q.efeito == "surto":
            self.app.pos.surtar(1.0)
            self.intensidade_extra = 0.55
        elif q.efeito == "impacto":
            self.app.som("impacto", 0.9)
            self.app.pos.sacudir(18)
            self.app.pos.surtar(0.8)
        elif q.efeito == "flash":
            self.app.som("revelar", 0.8)

    def _terminar(self):
        if self.encerrando:
            return
        self.encerrando = True
        if self.sobreposto:
            self.app.desempilhar()
            if self.ao_terminar:
                self.ao_terminar()
        elif self.cena_seguinte is not None:
            self.app.ir_para(self.cena_seguinte, "fade", 1.4)
        elif self.ao_terminar:
            self.ao_terminar()

    # ------------------------------------------------------------------ #
    def evento(self, ev):
        if self.encerrando:
            return
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self._terminar()
            return
        avanca = ((ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1) or
                  (ev.type == pygame.KEYDOWN and
                   ev.key in (pygame.K_SPACE, pygame.K_RETURN)))
        if not avanca:
            return
        if not self.maq.completo:
            self.maq.pular()
        else:
            self._avancar()

    def atualizar(self, dt):
        super().atualizar(dt)
        self.letter = min(1.0, self.letter + dt * 2.4)
        self.troca = min(1.0, self.troca + dt * 1.3)
        self.intensidade_extra = max(0.0, self.intensidade_extra - dt * 0.5)
        blips = self.maq.atualizar(dt)
        for _ in range(blips):
            self.app.som("tecla", 0.13)
        self.app.cursor = "seta"

    # ------------------------------------------------------------------ #
    def desenhar(self, tela):
        tela.fill(CORES["vazio"])
        self._fundo(tela)

        camadas.letterbox(tela, int(ALTURA * 0.13 * self.letter))

        q = self.quadros[self.idx] if 0 <= self.idx < len(self.quadros) else None
        if q is None:
            return

        largura = int(LARGURA * 0.62)
        x = (LARGURA - largura) // 2
        base_y = int(ALTURA * 0.70)

        if q.quem:
            widgets.etiqueta(tela, q.quem, LARGURA // 2, base_y - 44, 16,
                             CORES["ambar"], alinhamento="centro")

        f = assets.fonte("corpo", 30 if not q.quem else 29)
        cor = CORES["papel"] if not q.quem else CORES["osso"]
        fxt.desenhar_paragrafo(tela, q.texto, f, cor, x, base_y, largura,
                               entrelinha=1.5, alinhamento="centro",
                               limite_chars=self.maq.revelados)

        # progresso dos quadros
        n = len(self.quadros)
        pw = 10
        total = n * pw + (n - 1) * 6
        px = LARGURA // 2 - total // 2
        py = ALTURA - int(ALTURA * 0.075)
        for i in range(n):
            cor_p = CORES["ambar"] if i <= self.idx else CORES["aco"]
            pygame.draw.rect(tela, cor_p, (px + i * (pw + 6), py, pw, 3))

        if self.maq.completo:
            a = int(90 + 90 * (0.5 + 0.5 * math.sin(self.tempo * 3.4)))
            widgets.etiqueta(tela, "clique para continuar   -   esc pula",
                             LARGURA // 2, py + 16, 12, CORES["cinza"],
                             alinhamento="centro", alfa=a)

    def _fundo(self, tela):
        tam = (LARGURA, ALTURA)
        if self.imagem_anterior and self.troca < 1.0:
            tela.blit(assets.imagem(self.imagem_anterior, tam,
                                    cartela=False), (0, 0))
        if self.imagem_atual:
            # o alfa e ajustado na superfície em cache e restaurado depois,
            # para não copiar 5 MB por quadro durante a transição
            img = assets.imagem(self.imagem_atual, tam, cartela=False)
            if self.troca < 1.0:
                img.set_alpha(int(255 * self.troca))
                tela.blit(img, (0, 0))
                img.set_alpha(255)
            else:
                tela.blit(img, (0, 0))
        camadas.escurecer(tela, 96)
