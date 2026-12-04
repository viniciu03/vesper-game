"""Tela de final: desfecho narrado, epílogo e relatório da fuga."""
from __future__ import annotations

import math

import pygame

from ..config import (ALTURA, COR_DIFICULDADE, CORES, LARGURA,
                      ROTULO_DIFICULDADE, ROTULO_ESTAGIO, TOTAL_FASES)
from ..content import cenarios as mod_cenarios
from ..content import finais as mod_finais
from ..core import assets, estado as mod_estado
from ..core.cena import Cena
from ..fx import camadas
from ..fx import texto as fxt
from ..ui import widgets


class CenaFinal(Cena):
    ambiente = "amb_menu"

    def __init__(self, app, ident: str) -> None:
        super().__init__(app)
        self.final = mod_finais.final(ident)
        self.idx = 0
        self.maq = fxt.Maquina("", 32.0)
        self.etapa = "titulo"        # título | texto | epílogo | relatório
        self.t_etapa = 0.0
        self.recorde = False
        self.btns: list[widgets.Botao] = []

    # ------------------------------------------------------------------ #
    def entrar(self):
        e = self.app.estado
        self.recorde = self.app.perfil.registrar(
            e.cenario, e.decorrido, e.lucidez, e.erros_totais())
        mod_estado.salvar_perfil(self.app.perfil)
        mod_estado.apagar_partida()
        self.app.som("impacto", 0.7)

        cx = LARGURA // 2
        self.btns = [
            widgets.Botao((cx - 310, ALTURA - 112, 300, 58), "OUTRO CENÁRIO",
                          "voltar ao menu", estilo="primario", dado="menu"),
            widgets.Botao((cx + 10, ALTURA - 112, 300, 58), "JOGAR DE NOVO",
                          "mesmo cenário, do início", dado="repetir"),
        ]

    def intensidade(self):
        return 0.14 * (0.6 + 0.4 * math.sin(self.tempo * 0.7))

    # ------------------------------------------------------------------ #
    def evento(self, ev):
        if self.etapa == "relatorio":
            for b in self.btns:
                if not b.clicado(ev):
                    continue
                self.app.som("clique", 0.8)
                if b.dado == "repetir":
                    self._repetir()
                else:
                    from .menu import CenaMenu
                    self.app.ir_para(CenaMenu(self.app), "fade", 0.9)
                return
            return

        avanca = ((ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1) or
                  (ev.type == pygame.KEYDOWN and
                   ev.key in (pygame.K_SPACE, pygame.K_RETURN)))
        if not avanca:
            return
        if self.etapa == "titulo":
            if self.t_etapa > 1.2:
                self._proxima_etapa()
        elif not self.maq.completo:
            self.maq.pular()
        else:
            self._proxima_etapa()

    def _repetir(self):
        from .ambiente import CenaAmbiente
        numero = self.app.estado.cenario
        novo = mod_estado.Estado()
        novo.cenario = numero
        novo.sala = mod_cenarios.inicial(numero)
        self.app.estado = novo
        self.app.ir_para(CenaAmbiente(self.app, novo.sala), "cortina", 1.1)

    def _proxima_etapa(self):
        if self.etapa == "titulo":
            self.etapa = "texto"
            self.idx = 0
            self.maq.definir(self.final.paragrafos[0], 34.0)
        elif self.etapa == "texto":
            self.idx += 1
            if self.idx < len(self.final.paragrafos):
                self.maq.definir(self.final.paragrafos[self.idx], 34.0)
            else:
                self.etapa = "epilogo"
                self.maq.definir(self.final.epilogo, 26.0)
                self.app.som("revelar", 0.6)
        elif self.etapa == "epilogo":
            self.etapa = "relatorio"
            self.t_etapa = 0.0
            self.app.som("revelar", 0.8)

    def atualizar(self, dt):
        super().atualizar(dt)
        self.t_etapa += dt
        if self.etapa in ("texto", "epilogo"):
            for _ in range(self.maq.atualizar(dt)):
                self.app.som("tecla", 0.11)
        if self.etapa == "relatorio":
            for b in self.btns:
                b.atualizar(dt, self.app.mouse, self.app)
            self.app.cursor = ("mao" if any(b.hover for b in self.btns)
                               else "seta")
        else:
            self.app.cursor = "seta"

    # ------------------------------------------------------------------ #
    def desenhar(self, tela):
        tela.blit(assets.imagem(self.final.imagem, (LARGURA, ALTURA),
                                self.final.titulo, cartela=False), (0, 0))
        camadas.escurecer(tela, 182)
        cor = CORES[self.final.cor]

        if self.etapa == "titulo":
            self._titulo(tela, cor)
        elif self.etapa in ("texto", "epilogo"):
            self._corpo(tela, cor)
        else:
            self._relatorio(tela, cor)

    def _titulo(self, tela, cor):
        t = min(1.0, self.t_etapa / 1.6)
        camadas.escurecer(tela, int(150 * (1 - t)))

        widgets.etiqueta(tela, self.final.epigrafe, LARGURA // 2,
                         ALTURA // 2 - 96, 15, CORES["cinza"],
                         alinhamento="centro", alfa=int(255 * t))

        img = assets.fonte("titulo", 88).render(self.final.titulo, True, cor)
        img.set_alpha(int(255 * t))
        x = LARGURA // 2 - img.get_width() // 2
        y = ALTURA // 2 - 46
        respiro = 0.5 + 0.5 * math.sin(self.tempo * 1.6)
        widgets.texto_brilhante(tela, img, (x, y), 0.42 * t * respiro, 3)
        widgets.regua(tela, LARGURA // 2 - 220, y + 112, 440, cor,
                      int(200 * t))

        if self.recorde and t > 0.9:
            widgets.etiqueta(tela, "novo recorde neste cenário", LARGURA // 2,
                             y + 134, 14, CORES["ambar"], alinhamento="centro")

        if self.t_etapa > 1.4:
            a = int(90 + 90 * (0.5 + 0.5 * math.sin(self.tempo * 3)))
            widgets.etiqueta(tela, "clique para continuar", LARGURA // 2,
                             ALTURA - 96, 12, CORES["cinza"],
                             alinhamento="centro", alfa=a)

    def _corpo(self, tela, cor):
        widgets.etiqueta(tela, self.final.titulo, 70, 62, 20, cor)
        widgets.etiqueta(tela, self.final.epigrafe, 70, 92, 12, CORES["cinza"])
        widgets.regua(tela, 70, 118, LARGURA - 140, cor, 140)

        epilogo = self.etapa == "epilogo"
        f = assets.fonte("corpo", 32 if not epilogo else 27)
        largura = int(LARGURA * 0.66)
        x = (LARGURA - largura) // 2

        if epilogo:
            widgets.etiqueta(tela, "epílogo", LARGURA // 2, ALTURA // 2 - 130,
                             14, CORES["ambar"], alinhamento="centro")

        alt = fxt.altura_paragrafo(self.maq.texto, f, largura, 1.55)
        fxt.desenhar_paragrafo(tela, self.maq.texto, f,
                               CORES["papel"] if not epilogo else CORES["osso"],
                               x, ALTURA // 2 - alt // 2, largura,
                               entrelinha=1.55,
                               alinhamento="centro" if epilogo else "esq",
                               limite_chars=self.maq.revelados)

        if self.etapa == "texto":
            widgets.etiqueta(tela, "%d / %d" % (self.idx + 1,
                                                len(self.final.paragrafos)),
                             LARGURA - 70, ALTURA - 78, 13, CORES["bruma"],
                             alinhamento="dir")

    def _relatorio(self, tela, cor):
        t = min(1.0, self.t_etapa * 1.6)
        e = self.app.estado

        # altura colada no conteúdo: o painel antigo sobrava meia tela
        alt = 200 + max(6 * 34, len(e.registros) * 50)
        r = pygame.Rect(LARGURA // 2 - 480, 132, 960, alt)
        widgets.painel(tela, r, int(240 * t), CORES["tinta"], borda=cor)
        if t < 0.5:
            return

        _, local, _ = mod_cenarios.CENARIOS[e.cenario - 1]
        widgets.etiqueta(tela, "relatório da fuga", r.centerx, r.y + 28, 15,
                         CORES["ambar"], alinhamento="centro")
        img = assets.fonte("titulo", 38).render(local.nome.upper(), True, cor)
        tela.blit(img, (r.centerx - img.get_width() // 2, r.y + 52))
        widgets.regua(tela, r.x + 60, r.y + 108, r.w - 120, cor, 180)

        # coluna esquerda: números da partida
        x, y = r.x + 60, r.y + 134
        melhor = self.app.perfil.melhor_de(e.cenario) or {}
        linhas = [
            ("tempo total", widgets.relogio_texto(e.decorrido)),
            ("melhor tempo neste cenário",
             widgets.relogio_texto(melhor.get("tempo", e.decorrido))),
            ("lucidez restante", "%d%%  (%s)" % (int(e.lucidez),
                                                 ROTULO_ESTAGIO[e.estagio()])),
            ("pistas encontradas", "%d" % len(e.pistas)),
            ("tentativas erradas", "%d" % e.erros_totais()),
            ("fases concluídas", "%d de %d" % (TOTAL_FASES, TOTAL_FASES)),
        ]
        for rot, val in linhas:
            widgets.etiqueta(tela, rot, x, y, 15, CORES["cinza"])
            widgets.etiqueta(tela, val, x + 420, y, 16, CORES["osso"],
                             alinhamento="dir")
            y += 34

        # coluna direita: dificuldades enfrentadas, agora reveladas
        xd, yd = r.x + 560, r.y + 134
        widgets.etiqueta(tela, "portas vencidas", xd, yd, 14, CORES["vesper"])
        yd += 30
        for reg in e.registros:
            nome = reg.enigma[:24]
            im = assets.fonte("mono", 15).render(nome, True, CORES["osso"])
            tela.blit(im, (xd, yd))
            widgets.etiqueta(tela, ROTULO_DIFICULDADE[reg.dificuldade],
                             r.right - 60, yd, 13,
                             COR_DIFICULDADE[reg.dificuldade],
                             alinhamento="dir")
            yd += 26
            det = "%s   %d erro(s)%s" % (widgets.relogio_texto(reg.segundos),
                                         reg.erros,
                                         "   com pista" if reg.usou_dica else "")
            widgets.etiqueta(tela, det, xd + 8, yd, 11, CORES["bruma"])
            yd += 24

        if self.recorde:
            widgets.etiqueta(tela, "novo recorde", r.centerx, r.bottom - 40,
                             14, CORES["ambar"], alinhamento="centro")

        for b in self.btns:
            b.desenhar(tela)
