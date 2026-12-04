"""Menu principal: escolha do cenário por miniatura."""
from __future__ import annotations

import math
import random

import pygame

from ..config import (ALTURA, CORES, CURSO, INSTITUICAO, LARGURA, SUBTITULO,
                      TOTAL_FASES)
from ..content import cenarios as mod_cenarios
from ..core import assets, estado as mod_estado
from ..core.cena import Cena
from ..fx import camadas
from ..fx import texto as fxt
from ..ui import widgets


class CartaoCenario:
    """Miniatura clicável de um dos cinco cenários."""

    LARG, ALT = 272, 372
    # o nome ocupa um bloco de altura fixa (cabem duas linhas de 32 px), para
    # que a frase de isca comece sempre na mesma altura em todos os cartões
    ALT_NOME = 70

    def __init__(self, numero: int, local, isca: str, x: int, y: int) -> None:
        self.numero = numero
        self.local = local
        self.isca = isca
        self.base = pygame.Rect(x, y, self.LARG, self.ALT)
        self.hover = False
        self.brilho = 0.0

    @property
    def rect(self) -> pygame.Rect:
        """O cartão sobe alguns pixels quando o mouse encosta."""
        return self.base.move(0, int(-10 * self.brilho))

    def atualizar(self, dt: float, mouse, app=None) -> None:
        antes = self.hover
        self.hover = self.base.collidepoint(mouse)
        if self.hover and not antes and app is not None:
            app.som("passar", 0.4)
        alvo = 1.0 if self.hover else 0.0
        self.brilho += (alvo - self.brilho) * min(1.0, dt * 12.0)

    def clicado(self, ev) -> bool:
        return (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1
                and self.base.collidepoint(ev.pos))

    def desenhar(self, alvo: pygame.Surface, melhor: dict | None) -> None:
        r = self.rect
        cor = CORES["ambar"] if self.brilho > 0.35 else CORES["bruma"]

        if self.brilho > 0.02:
            widgets.brilho_retangulo(alvo, r, CORES["ambar"], self.brilho)
        widgets.painel(alvo, r, int(200 + 40 * self.brilho), CORES["tinta"],
                       borda=cor, colchetes=self.brilho > 0.35)

        # miniatura
        jan = pygame.Rect(r.x + 12, r.y + 12, r.w - 24, 150)
        alvo.blit(assets.imagem(self.local.imagem, jan.size, self.local.nome,
                                cartela=False), jan.topleft)
        camadas.escurecer(alvo.subsurface(jan), int(96 - 46 * self.brilho))
        pygame.draw.rect(alvo, CORES["aco"], jan, 1)

        # número do cenário, canto da miniatura
        selo = pygame.Rect(jan.x, jan.y, 46, 34)
        s = pygame.Surface(selo.size, pygame.SRCALPHA)
        s.fill((*CORES["vazio"], 220))
        alvo.blit(s, selo.topleft)
        num = assets.fonte("titulo", 24).render("%02d" % self.numero, True,
                                                CORES["ambar"])
        alvo.blit(num, (selo.centerx - num.get_width() // 2,
                        selo.centery - num.get_height() // 2))

        y = jan.bottom + 14
        fxt.desenhar_paragrafo(alvo, self.local.nome, assets.fonte("ui", 22),
                               CORES["papel"] if self.brilho > 0.35
                               else CORES["osso"],
                               r.x + 16, y, r.w - 32, entrelinha=1.15)
        fxt.desenhar_paragrafo(alvo, self.isca, assets.fonte("corpo", 16),
                               CORES["cinza"], r.x + 16, y + self.ALT_NOME,
                               r.w - 32, entrelinha=1.26)

        widgets.regua(alvo, r.x + 16, r.bottom - 44, r.w - 32)
        if melhor:
            widgets.etiqueta(alvo, "melhor", r.x + 16, r.bottom - 34, 11,
                             CORES["cinza"])
            widgets.etiqueta(alvo, widgets.relogio_texto(melhor["tempo"]),
                             r.right - 16, r.bottom - 34, 14, CORES["vesper"],
                             alinhamento="dir")
        else:
            widgets.etiqueta(alvo, "não concluído", r.x + 16, r.bottom - 34,
                             11, CORES["bruma"])


class CenaMenu(Cena):
    ambiente = "amb_menu"

    def __init__(self, app) -> None:
        super().__init__(app)
        self.cartoes: list[CartaoCenario] = []
        self.btns: list[widgets.Botao] = []
        self.poeira = camadas.Poeira(LARGURA, ALTURA, 40)
        self.rnd = random.Random(11)
        self.falha = 0.0
        self.entrada = 0.0
        self.ajuda_aberta = False

    # ------------------------------------------------------------------ #
    def entrar(self):
        vao = 18
        total = 5 * CartaoCenario.LARG + 4 * vao
        x0 = (LARGURA - total) // 2
        y0 = 384
        self.cartoes = [
            CartaoCenario(n, local, isca,
                          x0 + i * (CartaoCenario.LARG + vao), y0)
            for i, (n, local, isca) in enumerate(mod_cenarios.CENARIOS)
        ]

        self.btns = []
        y = ALTURA - 96
        if mod_estado.existe_partida():
            self.btns.append(widgets.Botao((x0, y, 300, 56), "CONTINUAR",
                                           "retomar a tentativa anterior",
                                           estilo="primario", dado="continuar"))
        self.btns.append(widgets.Botao((LARGURA - x0 - 470, y, 230, 56),
                                       "COMO SE JOGA", "regras em 30 s",
                                       dado="como"))
        self.btns.append(widgets.Botao((LARGURA - x0 - 220, y, 220, 56),
                                       "ENCERRAR", "", estilo="fantasma",
                                       dado="sair"))
        self.ajuda_aberta = False

    def intensidade(self):
        return 0.16 + 0.05 * math.sin(self.tempo * 0.5)

    # ------------------------------------------------------------------ #
    def evento(self, ev):
        if self.ajuda_aberta:
            if ev.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self.ajuda_aberta = False
            return

        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                self.app.sair()
                return
            # 1 a 5 também escolhem o cenário
            if ev.unicode in "12345" and ev.unicode:
                self._comecar(int(ev.unicode))
                return

        for c in self.cartoes:
            if c.clicado(ev):
                self._comecar(c.numero)
                return

        for b in self.btns:
            if not b.clicado(ev):
                continue
            self.app.som("clique", 0.9)
            if b.dado == "continuar":
                self._continuar()
            elif b.dado == "como":
                self.ajuda_aberta = True
            else:
                self.app.sair()
            return

    def _comecar(self, numero: int):
        from .ambiente import CenaAmbiente
        self.app.som("porta", 0.8)
        self.app.piscada.forcar(demorada=True)
        estado = mod_estado.Estado()
        estado.cenario = numero
        estado.sala = mod_cenarios.inicial(numero)
        self.app.estado = estado
        mod_estado.apagar_partida()
        self.app.ir_para(CenaAmbiente(self.app, estado.sala), "cortina", 1.2)

    def _continuar(self):
        salvo = mod_estado.carregar_partida()
        if salvo is None:
            self.falha = 2.0
            return
        from .ambiente import CenaAmbiente
        self.app.estado = salvo
        self.app.ir_para(CenaAmbiente(self.app, salvo.sala, retomando=True),
                         "cortina", 1.2)

    def atualizar(self, dt):
        super().atualizar(dt)
        self.entrada = min(1.0, self.entrada + dt * 0.9)
        self.poeira.atualizar(dt, 0.1)
        self.falha = max(0.0, self.falha - dt)

        if self.ajuda_aberta:
            self.app.cursor = "seta"
            return
        for c in self.cartoes:
            c.atualizar(dt, self.app.mouse, self.app)
        for b in self.btns:
            b.atualizar(dt, self.app.mouse, self.app)
        sobre = any(c.hover for c in self.cartoes) or any(b.hover for b in self.btns)
        self.app.cursor = "mao" if sobre else "seta"

    # ------------------------------------------------------------------ #
    def desenhar(self, tela):
        tela.blit(assets.imagem("cenarios/corredor.jpeg", (LARGURA, ALTURA),
                                "Fundo do menu", cartela=False), (0, 0))
        camadas.escurecer(tela, 188)
        self.poeira.desenhar(tela, 0.8)

        self._marca(tela)

        widgets.etiqueta(tela, "escolha por onde você acordou",
                         LARGURA // 2, 344, 14, CORES["ambar"],
                         alinhamento="centro")

        for c in self.cartoes:
            c.desenhar(tela, self.app.perfil.melhor_de(c.numero))
        for b in self.btns:
            b.desenhar(tela)

        concluidos = self.app.perfil.concluidos
        if concluidos:
            widgets.etiqueta(tela, "%d fugas registradas" % concluidos,
                             LARGURA // 2, ALTURA - 40, 12, CORES["bruma"],
                             alinhamento="centro")

        if self.ajuda_aberta:
            self._ajuda(tela)

    def _marca(self, tela):
        t = min(1.0, self.entrada * 1.4)
        cx = LARGURA // 2

        widgets.etiqueta(tela, INSTITUICAO, cx, 96, 17, CORES["cinza"],
                         espaco=9, alinhamento="centro", alfa=int(255 * t))

        f = assets.fonte("titulo", 132)
        img = f.render("VESPER", True, CORES["papel"])
        img.set_alpha(int(255 * t))
        respiro = 0.5 + 0.5 * math.sin(self.tempo * 1.1)
        widgets.texto_brilhante(tela, img, (cx - img.get_width() // 2, 128),
                                0.30 * t * respiro, 3)

        widgets.regua(tela, cx - 260, 278, 520, CORES["ambar"], int(220 * t))
        widgets.etiqueta(tela, SUBTITULO, cx, 292, 14, CORES["ambar"],
                         alinhamento="centro", alfa=int(255 * t))

    def _ajuda(self, tela):
        camadas.escurecer(tela, 234)
        r = pygame.Rect(240, 110, LARGURA - 480, ALTURA - 220)
        widgets.painel(tela, r, 246, CORES["tinta"])
        widgets.etiqueta(tela, "como se joga", r.x + 44, r.y + 32, 18,
                         CORES["ambar"])
        widgets.regua(tela, r.x + 44, r.y + 60, r.w - 88)

        blocos = [
            ("O OBJETIVO",
             "Você dormiu no prédio e acordou depois do fechamento. São %d "
             "fases: a sala que você escolher, o corredor e a saída. "
             "De 5 a 10 minutos." % TOTAL_FASES),
            ("EXPLORAR",
             "Clique nos objetos do cenário: cada um guarda uma pista. "
             "Segure TAB para ver tudo o que é clicável."),
            ("AS PORTAS",
             "Toda porta pede uma resposta. A da sala é uma charada montada "
             "com as pistas que você achou; a do corredor é uma questão de "
             "%s; a catraca pede quatro números primos." % CURSO),
            ("LUCIDEZ",
             "Errar consome lucidez, e o prédio responde: a imagem distorce, "
             "aparecem objetos que não existem e os rótulos passam a mentir. "
             "Você nunca perde de vez - mas sai mais assustado."),
            ("ATALHOS",
             "1 a 5 escolhem o cenário    ESC pausa    J mostra as pistas    "
             "ESPAÇO avança    F11 tela cheia"),
        ]
        y = r.y + 84
        for titulo, corpo in blocos:
            widgets.etiqueta(tela, titulo, r.x + 44, y, 15, CORES["vesper"])
            y += 24
            y += fxt.desenhar_paragrafo(tela, corpo, assets.fonte("corpo", 21),
                                        CORES["osso"], r.x + 44, y, r.w - 88,
                                        entrelinha=1.32) + 18

        widgets.etiqueta(tela, "clique para fechar", r.centerx, r.bottom - 40,
                         13, CORES["cinza"], alinhamento="centro")
