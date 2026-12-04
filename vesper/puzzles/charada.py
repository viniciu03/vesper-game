"""Terminal de validação do VESPER: responda a charada do ambiente.

O painel mostra, ao lado da pergunta, as pistas que o jogador já recolheu
clicando nos objetos da sala. É o que fecha o circuito do design: olhar as
coisas do cenário é literalmente o que destranca a porta.
"""
from __future__ import annotations

import math
import unicodedata

import pygame

from ..config import CORES
from ..core import assets
from ..fx import texto as fxt
from ..ui import widgets
from .base import Enigma, placa, visor


def normalizar(s: str) -> str:
    """Compara respostas ignorando acento, caixa, espaços e pontuação."""
    s = unicodedata.normalize("NFD", s.upper().strip())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "".join(c for c in s if c.isalnum())


class Charada(Enigma):
    titulo = "TERMINAL DE VALIDAÇÃO"
    tamanho = (1180, 600)

    def __init__(self, app, estado, pergunta: str = "",
                 respostas=None, dificuldade: str = "medio",
                 titulo: str | None = None, instrucao: str = "",
                 dica: str = "", subtitulo: str = "", maximo: int = 14,
                 unidade: str = "") -> None:
        super().__init__(app, estado)
        self.titulo = titulo or Charada.titulo
        self.subtitulo = subtitulo
        self.dificuldade = dificuldade
        self.pergunta = pergunta
        self.unidade = unidade
        self.respostas = [normalizar(r) for r in (respostas or [])]
        self.maximo = maximo
        self.instrucao = instrucao or ("Digite a resposta e pressione ENTER. "
                                       "As pistas ficam à esquerda.")
        self.dica = dica or "Releia as pistas na ordem em que você as achou."

        self.texto = ""
        self.cursor_t = 0.0
        self.sacudida = 0.0

    # ------------------------------------------------------------------ #
    def evento(self, ev, area):
        if self.resolvido:
            return
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._conferir()
            elif ev.key == pygame.K_BACKSPACE:
                if self.texto:
                    self.texto = self.texto[:-1]
                    self.app.som("clique", 0.45)
            elif ev.unicode and (ev.unicode.isalnum() or ev.unicode in " ,.-"):
                if len(self.texto) < self.maximo:
                    self.texto += ev.unicode.upper()
                    self.app.som("tecla", 0.7)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self._rect_confirmar(area).collidepoint(ev.pos):
                self._conferir()

    def _rect_confirmar(self, area):
        return pygame.Rect(area.centerx + int(area.w * 0.10) - 110,
                           area.bottom - 74, 220, 46)

    def _conferir(self):
        alvo = normalizar(self.texto)
        if not alvo:
            return
        if alvo in self.respostas:
            self.avisar("VÍNCULO VALIDADO", CORES["vesper"])
            self.acertar()
        else:
            self.sacudida = 0.5
            self.app.pos.sacudir(8)
            self.errar("RESPOSTA REJEITADA")
            self.texto = ""

    def atualizar(self, dt, area):
        super().atualizar(dt, area)
        self.cursor_t += dt
        if self.sacudida > 0:
            self.sacudida = max(0.0, self.sacudida - dt * 2.0)

    def cursor_em(self, pos, area):
        return "mao" if self._rect_confirmar(area).collidepoint(pos) else "seta"

    # ------------------------------------------------------------------ #
    def desenhar(self, tela, area):
        self._pistas(tela, area)
        self._terminal(tela, area)

    def _pistas(self, tela, area):
        r = pygame.Rect(area.x + 14, area.y + 20,
                        int(area.w * 0.34), area.h - 46)
        widgets.painel(tela, r, 200, CORES["tinta"])
        widgets.etiqueta(tela, "pistas recolhidas", r.x + 20, r.y + 18, 13,
                         CORES["ambar"])
        widgets.regua(tela, r.x + 20, r.y + 42, r.w - 40)

        f = assets.fonte("corpo", 19)
        y = r.y + 58
        if not self.estado.pistas:
            fxt.desenhar_paragrafo(
                tela, "Você não examinou nada ainda. Feche este terminal e "
                      "olhe os objetos da sala: eles guardam os números.",
                f, CORES["bruma"], r.x + 20, y, r.w - 40, entrelinha=1.35)
            return

        for i, pista in enumerate(self.estado.pistas):
            marca = assets.fonte("mono", 15).render("%d." % (i + 1), True,
                                                    CORES["vesper"])
            tela.blit(marca, (r.x + 20, y + 2))
            y += fxt.desenhar_paragrafo(tela, pista, f, CORES["osso"],
                                        r.x + 44, y, r.w - 64,
                                        entrelinha=1.3) + 14
            if y > r.bottom - 40:
                break

    def _terminal(self, tela, area):
        r = pygame.Rect(area.x + int(area.w * 0.38), area.y + 20,
                        int(area.w * 0.60), area.h - 46)
        placa(tela, r, "vesper  -  ponto de validação")

        pad = 34
        y = r.y + 44
        widgets.etiqueta(tela, "consulta", r.x + pad, y, 13, CORES["cinza"])
        y += 26

        y += fxt.desenhar_paragrafo(tela, self.pergunta,
                                    assets.fonte("corpo", 25), CORES["papel"],
                                    r.x + pad, y, r.w - pad * 2,
                                    entrelinha=1.42) + 26

        # linha de entrada
        dx = int(math.sin(self.sacudida * 42) * self.sacudida * 12)
        campo = pygame.Rect(r.x + pad + dx, min(y, r.bottom - 150),
                            r.w - pad * 2, 66)
        mostrado = self.texto
        if math.sin(self.cursor_t * 4.0) > 0 and not self.resolvido:
            mostrado += "_"
        visor(tela, campo, mostrado or " ",
              CORES["alerta"] if self.sacudida > 0 else CORES["vesper"],
              tamanho=34, alinhamento="esq")

        if self.unidade:
            widgets.etiqueta(tela, self.unidade, campo.right - 14,
                             campo.bottom + 10, 13, CORES["cinza"],
                             alinhamento="dir")

        self._botao(tela, area)

    def _botao(self, tela, area):
        r = self._rect_confirmar(area)
        hover = r.collidepoint(self.app.mouse)
        fundo = pygame.Surface(r.size, pygame.SRCALPHA)
        fundo.fill((*CORES["vazio"], 210 if hover else 160))
        tela.blit(fundo, r.topleft)
        cor = CORES["ambar"] if hover else CORES["vesper"]
        pygame.draw.rect(tela, cor, r, 1)
        widgets.etiqueta(tela, "validar", r.centerx, r.centery - 9, 16, cor,
                         alinhamento="centro")
