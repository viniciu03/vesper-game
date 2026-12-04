"""Cena hospedeira dos enigmas.

Ela cuida da moldura, do custo em lucidez e -- o ponto central do design --
de esconder a dificuldade até o jogador terminar. O jogador clica num objeto
sem saber se cai num enigma trivial ou num pesadelo; só o relatório final
revela o que ele acabou de enfrentar.
"""
from __future__ import annotations

import math

import pygame

from ..config import (COR_DIFICULDADE, CORES, CUSTO_DICA, CUSTO_ERRO,
                      LARGURA, ALTURA, PREMIO_ACERTO, ROTULO_DIFICULDADE)
from ..core import assets
from ..core.cena import Cena
from ..core.estado import RegistroEnigma
from ..fx import camadas
from ..fx import texto as fxt
from ..ui import widgets


class CenaEnigma(Cena):
    desenha_abaixo = True
    atualiza_abaixo = False

    def __init__(self, app, enigma, ao_fechar=None) -> None:
        super().__init__(app)
        self.enigma = enigma
        self.enigma.host = self
        self.ao_fechar = ao_fechar

        self.abertura = 0.0
        self.fechando = False
        self.saida = 0.0
        self.dica_aberta = False
        self.usou_dica = False
        self.decorrido = 0.0
        self.ganho_lucidez = 0.0
        self.perda_lucidez = 0.0

        self.revelando = 0.0
        self.mostrou_relatorio = False
        self.flash = 0.0

        self.btn_dica = widgets.Botao((0, 0, 210, 44), "PISTA", "custo em lucidez")
        self.btn_sair = widgets.Botao((0, 0, 190, 44), "RECUAR", "sem penalidade")
        self.btn_seguir = widgets.Botao((0, 0, 260, 52), "PROSSEGUIR", "",
                                        estilo="primario")

    # ------------------------------------------------------------------ #
    def entrar(self):
        self.app.som("revelar", 0.4)
        self.enigma.entrar()

    # geometria ---------------------------------------------------------- #
    def _painel(self) -> pygame.Rect:
        lw, lh = self.enigma.tamanho
        w = min(LARGURA - 120, lw)
        h = min(ALTURA - 70, lh + 92 + 108)
        return pygame.Rect((LARGURA - w) // 2, (ALTURA - h) // 2, w, h)

    def _area(self) -> pygame.Rect:
        p = self._painel()
        return pygame.Rect(p.x, p.y + 92, p.w, p.h - 92 - 108)

    def _rect_relatorio(self) -> pygame.Rect:
        p = self._painel()
        w = min(820, p.w - 60)
        h = min(500, p.h - 60)
        return pygame.Rect(p.centerx - w // 2, p.centery - h // 2, w, h)

    # ganchos chamados pelo enigma --------------------------------------- #
    def ao_errar(self) -> None:
        custo = CUSTO_ERRO.get(self.enigma.dificuldade, 5.0)
        self.perda_lucidez += -self.app.estado.ajustar_lucidez(-custo)
        self.app.som("erro", 0.9)
        self.app.pos.sacudir(9)
        self.app.pos.surtar(0.5)
        self.flash = 0.4

    def ao_resolver(self) -> None:
        premio = PREMIO_ACERTO.get(self.enigma.dificuldade, 6.0)
        if self.usou_dica:
            premio *= 0.5
        self.ganho_lucidez = self.app.estado.ajustar_lucidez(premio)
        self.app.som("acerto", 0.9)
        self.app.pos.surtar(0.35)
        self.revelando = 0.001

        self.app.estado.resolvidos.add(getattr(self.enigma, "ident", "") or
                                       self.enigma.titulo)
        self.app.estado.registros.append(RegistroEnigma(
            enigma=self.enigma.titulo,
            dificuldade=self.enigma.dificuldade,
            erros=self.enigma.erros,
            segundos=self.decorrido,
            usou_dica=self.usou_dica,
        ))

    # ------------------------------------------------------------------ #
    def _pedir_dica(self):
        if self.usou_dica or self.enigma.resolvido:
            return
        custo = CUSTO_DICA.get(self.enigma.dificuldade, 5.0)
        self.usou_dica = True
        self.dica_aberta = True
        self.perda_lucidez += -self.app.estado.ajustar_lucidez(-custo)
        self.app.som("sussurro", 0.7)

    def _fechar(self, resolvido: bool):
        if self.fechando:
            return
        self.fechando = True
        self.app.som("porta", 0.4)
        self.app.desempilhar()
        if self.ao_fechar:
            self.ao_fechar(resolvido)

    # ------------------------------------------------------------------ #
    def evento(self, ev):
        if self.fechando:
            return

        if self.revelando > 0:
            if self.btn_seguir.clicado(ev) or (
                    ev.type == pygame.KEYDOWN and ev.key in
                    (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE)):
                self._fechar(True)
            return

        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            if self.dica_aberta:
                self.dica_aberta = False
            elif self.enigma.permite_sair:
                self._fechar(False)
            return

        if self.dica_aberta:
            if ev.type == pygame.MOUSEBUTTONDOWN:
                self.dica_aberta = False
            return

        if self.btn_dica.clicado(ev):
            self._pedir_dica()
            return
        if self.btn_sair.clicado(ev) and self.enigma.permite_sair:
            self._fechar(False)
            return

        self.enigma.evento(ev, self._area())

    # ------------------------------------------------------------------ #
    def atualizar(self, dt):
        super().atualizar(dt)
        self.abertura = min(1.0, self.abertura + dt * 4.5)
        if self.flash > 0:
            self.flash = max(0.0, self.flash - dt * 2.2)

        if self.revelando > 0:
            self.revelando = min(1.0, self.revelando + dt * 1.9)
            r = self._rect_relatorio()
            self.btn_seguir.rect.center = (r.centerx, r.bottom - 52)
            self.btn_seguir.atualizar(dt, self.app.mouse, self.app)
            self.app.cursor = "mao" if self.btn_seguir.hover else "seta"
            return

        if not self.enigma.resolvido:
            self.decorrido += dt

        area = self._area()
        self.enigma.atualizar(dt, area)

        p = self._painel()
        self.btn_dica.rect.topleft = (p.x + 24, p.bottom - 66)
        self.btn_sair.rect.topright = (p.right - 24, p.bottom - 66)
        self.btn_dica.ativo = not self.usou_dica and not self.enigma.resolvido
        self.btn_sair.ativo = self.enigma.permite_sair
        self.btn_dica.atualizar(dt, self.app.mouse, self.app)
        self.btn_sair.atualizar(dt, self.app.mouse, self.app)

        if self.btn_dica.hover or self.btn_sair.hover:
            self.app.cursor = "mao"
        elif self.dica_aberta:
            self.app.cursor = "seta"
        else:
            self.app.cursor = self.enigma.cursor_em(self.app.mouse, area)

    # ------------------------------------------------------------------ #
    def desenhar(self, tela):
        ent = self._suave(self.abertura)
        camadas.escurecer(tela, int(215 * ent))

        p = self._painel()
        if ent < 1.0:
            # o painel "abre" verticalmente, como uma persiana
            h = max(2, int(p.h * ent))
            p = pygame.Rect(p.x, p.centery - h // 2, p.w, h)
            widgets.painel(tela, p, int(235 * ent))
            return

        widgets.painel(tela, p, 238)
        self._cabecalho(tela, p)

        self.enigma.desenhar(tela, self._area())
        self._rodape(tela, p)

        if self.flash > 0:
            camadas.escurecer(tela, int(70 * self.flash), CORES["sangue"])

        if self.dica_aberta:
            self._caixa_dica(tela, p)

        if self.revelando > 0:
            self._relatorio(tela, p)

    # ------------------------------------------------------------------ #
    def _cabecalho(self, tela, p):
        widgets.regua(tela, p.x + 24, p.y + 84, p.w - 48, CORES["bruma"], 160)

        f = assets.fonte("titulo", 34)
        img = f.render(self.enigma.titulo.upper(), True, CORES["papel"])
        tela.blit(img, (p.x + 26, p.y + 22))

        if self.enigma.subtitulo:
            widgets.etiqueta(tela, self.enigma.subtitulo, p.x + 28,
                             p.y + 62, 14, CORES["cinza"])

        # a dificuldade permanece um enigma dentro do enigma
        cx = p.right - 26
        if self.enigma.resolvido:
            rot = ROTULO_DIFICULDADE[self.enigma.dificuldade]
            cor = COR_DIFICULDADE[self.enigma.dificuldade]
        else:
            rot = "? ? ?"
            cor = CORES["bruma"]
        widgets.etiqueta(tela, "classificação", cx, p.y + 24, 13,
                         CORES["cinza"], alinhamento="dir")
        widgets.etiqueta(tela, rot, cx, p.y + 44, 22, cor, alinhamento="dir")

        # cronometro e erros
        widgets.etiqueta(tela,
                         "%s   erros %02d" % (widgets.relogio_texto(self.decorrido),
                                              self.enigma.erros),
                         cx, p.y + 70, 13, CORES["cinza"], alinhamento="dir")

    def _rodape(self, tela, p):
        y = p.bottom - 108
        widgets.regua(tela, p.x + 24, y, p.w - 48, CORES["bruma"], 160)

        msg = self.enigma.mensagem if self.enigma.mensagem_t > 0 else ""
        if msg:
            alfa = int(255 * min(1.0, self.enigma.mensagem_t / 0.6))
            img = assets.fonte("mono", 20).render(msg, True,
                                                  self.enigma.mensagem_cor)
            img.set_alpha(alfa)
            tela.blit(img, (p.centerx - img.get_width() // 2, y + 14))
        else:
            fxt.desenhar_paragrafo(tela, self.enigma.instrucao,
                                   assets.fonte("corpo", 19), CORES["cinza"],
                                   p.x + 250, y + 12, p.w - 500,
                                   alinhamento="centro", entrelinha=1.25)

        self.btn_dica.desenhar(tela)
        self.btn_sair.desenhar(tela)

    def _caixa_dica(self, tela, p):
        camadas.escurecer(tela, 170)
        r = pygame.Rect(p.centerx - 430, p.centery - 150, 860, 300)
        widgets.painel(tela, r, 245, CORES["tinta"])
        widgets.etiqueta(tela, "fragmento de intuição", r.x + 30, r.y + 26, 15,
                         CORES["ambar"])
        widgets.regua(tela, r.x + 30, r.y + 52, r.w - 60)
        fxt.desenhar_paragrafo(tela, self.enigma.dica,
                               assets.fonte("corpo", 25), CORES["papel"],
                               r.x + 30, r.y + 76, r.w - 60, entrelinha=1.45)
        widgets.etiqueta(tela, "clique para voltar", r.centerx, r.bottom - 36,
                         13, CORES["cinza"], alinhamento="centro")

    def _relatorio(self, tela, p):
        t = self._suave(min(1.0, self.revelando))
        camadas.escurecer(tela, int(232 * t))

        r = self._rect_relatorio()
        if t < 1.0:
            aberto = pygame.Rect(r)
            aberto.h = max(2, int(r.h * t))
            aberto.centery = r.centery
            widgets.painel(tela, aberto, int(250 * t), CORES["tinta"])
        else:
            widgets.painel(tela, r, 250, CORES["tinta"])
        if t < 0.6:
            return

        dif = self.enigma.dificuldade
        cor = COR_DIFICULDADE[dif]

        widgets.etiqueta(tela, "mecanismo vencido", r.centerx, r.y + 30, 14,
                         CORES["cinza"], alinhamento="centro")

        f = assets.fonte("titulo", 58)
        img = f.render(ROTULO_DIFICULDADE[dif], True, cor)
        pulso = 0.5 + 0.5 * math.sin(self.tempo * 3)
        widgets.texto_brilhante(tela, img,
                                (r.centerx - img.get_width() // 2, r.y + 58),
                                0.5 * pulso, 3)

        widgets.etiqueta(tela, "classificação revelada", r.centerx, r.y + 126,
                         12, CORES["bruma"], alinhamento="centro")
        widgets.regua(tela, r.x + 60, r.y + 152, r.w - 120)

        linhas = [
            ("tempo", widgets.relogio_texto(self.decorrido), CORES["osso"]),
            ("tentativas falhas", "%02d" % self.enigma.erros,
             CORES["alerta"] if self.enigma.erros else CORES["osso"]),
            ("pista consultada", "sim" if self.usou_dica else "nao",
             CORES["ambar"] if self.usou_dica else CORES["osso"]),
            ("lucidez recuperada", "+%.0f" % self.ganho_lucidez, CORES["vesper"]),
            ("lucidez perdida",
             ("-%.0f" % self.perda_lucidez) if self.perda_lucidez >= 0.5 else "0",
             CORES["alerta"] if self.perda_lucidez >= 0.5 else CORES["cinza"]),
        ]
        y = r.y + 172
        for rot, val, cval in linhas:
            widgets.etiqueta(tela, rot, r.x + 60, y, 15, CORES["cinza"])
            widgets.etiqueta(tela, val, r.right - 60, y, 17, cval,
                             alinhamento="dir")
            y += 34

        # carimbo diagonal, abaixo da última linha da tabela
        carimbo = assets.fonte("titulo", 30).render("ARQUIVADO", True, cor)
        carimbo = pygame.transform.rotate(carimbo, 14)
        carimbo.set_alpha(70)
        tela.blit(carimbo, (r.right - carimbo.get_width() - 54, y + 6))

        self.btn_seguir.desenhar(tela)

    @staticmethod
    def _suave(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)
