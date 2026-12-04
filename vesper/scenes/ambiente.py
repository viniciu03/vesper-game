"""Cena de ambiente: interpreta o roteiro, desenha o cenário e a interface.

É aqui que a lucidez vira apresentação. Abaixo de 50 o prédio começa a
inventar coisas: aparecem objetos que não existem e, no colapso, os rótulos
dos objetos reais passam a mentir.
"""
from __future__ import annotations

import math
import random
from collections import deque

import pygame

from ..config import ALTURA, CORES, LARGURA, ROTULO_ESTAGIO, TOTAL_FASES
from ..content import cenarios as mod_cenarios
from ..content import cinemas as mod_cinemas
from ..content import enigmas as mod_enigmas
from ..content.roteiro import Ambiente
from ..core import assets, estado as mod_estado
from ..core.cena import Cena
from ..fx import camadas
from ..fx import texto as fxt
from ..fx.transicao import Pulsante
from ..ui import widgets
from .enigma import CenaEnigma

ROTULOS_FANTASMA = [
    "Alguém parado no canto", "Uma porta a mais", "O seu nome na parede",
    "Um telefone tocando", "Uma mão sob a porta", "O corredor continua",
]

FALAS_FANTASMA = [
    "Você estende a mão e encontra parede lisa. Não havia nada ali.",
    "O que quer que fosse, deixou o ar mais frio no formato de si mesmo.",
    "Você pisca e o objeto já não está. A memória dele demora mais que ele.",
]


class CenaAmbiente(Cena):
    def __init__(self, app, ident: str | None = None,
                 retomando: bool = False) -> None:
        super().__init__(app)
        self.local: Ambiente | None = None
        self.fila: deque = deque()
        self.bloqueado = False
        self.retomando = retomando
        self._inicial = ident or mod_cenarios.inicial(1)

        self.dialogo = None
        self.pausado = False
        self.notas_abertas = False

        self.aviso = ""
        self.aviso_t = 0.0
        self.flutuantes: list[list] = []      # [texto, x, y, t, cor]
        self.cadeado = 0.0

        self.hover = None
        self.revelar = 0.0
        self.fantasmas: list[tuple] = []
        self.rnd = random.Random()
        self.pulso = Pulsante(2.6, 0.30, 1.0)
        self.poeira = camadas.Poeira(LARGURA, ALTURA, 34)
        self.deriva = 0.0

        self.btn_notas = widgets.BotaoIcone((0, 0, 46, 46), "P", "Pistas (J)")
        self.btn_menu = widgets.BotaoIcone((0, 0, 46, 46), "=", "Pausa (ESC)")
        self.btns_pausa: list[widgets.Botao] = []

    # ------------------------------------------------------------------ #
    # ciclo de vida
    # ------------------------------------------------------------------ #
    def entrar(self):
        self.definir_local(self._inicial, primeira_carga=True)

    def retomar(self):
        """Volta de um enigma ou cinemática empilhada por cima."""
        self._sincronizar_trilha()

    @property
    def estado(self):
        return self.app.estado

    def _sincronizar_trilha(self):
        if self.local:
            self.ambiente = self.local.trilha
            self.app.audio.ambiente(self.local.trilha)

    def definir_local(self, ident: str, primeira_carga: bool = False):
        novo = mod_cenarios.ambiente(ident)
        primeira_visita = ident not in self.estado.visitadas

        self.local = novo
        self.estado.sala = ident
        self.estado.fase = novo.fase
        self.estado.visitadas.add(ident)
        self.fila.clear()
        self.bloqueado = False
        self.dialogo = None
        self.hover = None
        self.deriva = 0.0
        self._sincronizar_trilha()
        self._gerar_fantasmas()

        if not (primeira_carga and self.retomando):
            if primeira_visita and novo.ao_entrar is not None:
                self.enfileirar(novo.ao_entrar)
            elif not primeira_visita and novo.ao_voltar is not None:
                self.enfileirar(novo.ao_voltar)
        self.retomando = False

        mod_estado.salvar_partida(self.estado)
        self.processar()

    # ------------------------------------------------------------------ #
    # fila de ações  (contexto do roteiro)
    # ------------------------------------------------------------------ #
    def enfileirar(self, acao):
        self.fila.append(acao)

    def enfileirar_no_topo(self, acao):
        self.fila.appendleft(acao)

    def processar(self):
        guarda = 0
        while self.fila and not self.bloqueado:
            guarda += 1
            if guarda > 400:
                break
            if not self.fila.popleft().executar(self):
                self.bloqueado = True

    def _desbloquear(self):
        self.bloqueado = False
        self.processar()

    # -- servicos usados pelas ações ------------------------------------- #
    def mostrar_texto(self, texto: str, quem: str | None = None,
                      lento: bool = False, pista: str = ""):
        self.dialogo = {"texto": texto, "quem": quem, "pista": pista,
                        "maq": fxt.Maquina(texto, 26.0 if lento else 52.0)}
        if pista:
            self.app.som("revelar", 0.5)

    def abrir_enigma(self, ident: str, ao_resolver):
        enigma = mod_enigmas.criar(ident, self.app, self.estado)

        def fechou(resolvido: bool):
            if resolvido and ao_resolver is not None:
                self.enfileirar_no_topo(ao_resolver)
            self._desbloquear()
            mod_estado.salvar_partida(self.estado)

        self.app.empilhar(CenaEnigma(self.app, enigma, fechou))

    def abrir_cinema(self, ident: str):
        from .cinema import CenaCinema
        self.app.empilhar(CenaCinema(self.app, mod_cinemas.cinema(ident),
                                     ao_terminar=self._desbloquear,
                                     sobreposto=True))

    def ir_para_sala(self, ident: str, tipo: str = "fade"):
        self.fila.clear()
        self.bloqueado = True
        self.app.som("porta", 0.55)
        self.app.transicao.iniciar(lambda: self.definir_local(ident), tipo, 1.0)

    def porta_trancada(self, texto: str, custo: float = 2.0):
        self.cadeado = 1.6
        self.app.pos.sacudir(16)
        self.app.pos.surtar(0.45)
        self.app.som("erro", 0.8)
        if custo:
            self.aplicar_lucidez(-custo)
        self.mostrar_texto(texto, None)

    def aplicar_lucidez(self, delta: float, motivo: str = ""):
        real = self.estado.ajustar_lucidez(delta)
        if abs(real) < 0.5:
            return
        cor = CORES["vesper"] if real > 0 else CORES["alerta"]
        self.flutuantes.append(["%+.0f" % real, LARGURA - 386, 96, 2.2, cor])

    def avisar(self, texto: str):
        self.aviso = texto
        self.aviso_t = 2.4

    def disparar_final(self, ident: str):
        from .final import CenaFinal
        self.estado.final = ident
        self.fila.clear()
        mod_estado.apagar_partida()
        self.app.ir_para(CenaFinal(self.app, ident), "fade", 1.5)

    # ------------------------------------------------------------------ #
    # hotspots
    # ------------------------------------------------------------------ #
    def _visiveis(self):
        if not self.local:
            return []
        return [h for h in self.local.hotspots if h.visivel.ok(self.estado)]

    # a foto respira (Ken Burns). As áreas clicáveis são tiradas da própria
    # foto, então precisam respirar junto -- senao a maçaneta escapa do
    # hotspot nos extremos da deriva.
    MARGEM = 1.06

    def _desvio(self) -> tuple[float, float]:
        """Deslocamento do fundo, medido a partir da posição central."""
        folga_x = int(LARGURA * self.MARGEM) - LARGURA
        folga_y = int(ALTURA * self.MARGEM) - ALTURA
        dx = -folga_x * (0.5 + 0.5 * math.sin(self.deriva * 0.08))
        dy = -folga_y * (0.5 + 0.5 * math.sin(self.deriva * 0.061 + 1.2))
        return dx + folga_x / 2.0, dy + folga_y / 2.0

    def _rect(self, h) -> pygame.Rect:
        x, y, w, hh = h.rect
        ox, oy = self._desvio()
        return pygame.Rect(int(x * LARGURA + ox), int(y * ALTURA + oy),
                           int(w * LARGURA), int(hh * ALTURA))

    def _gerar_fantasmas(self):
        """O prédio inventa objetos quando a lucidez cai."""
        self.fantasmas = []
        if self.estado.estagio() not in ("fraturado", "colapso"):
            return
        quantidade = 1 if self.estado.estagio() == "fraturado" else 2
        rnd = random.Random(hash((self.estado.sala, int(self.estado.lucidez))))
        for _ in range(quantidade):
            x, y = rnd.uniform(0.05, 0.80), rnd.uniform(0.20, 0.66)
            w, h = rnd.uniform(0.08, 0.16), rnd.uniform(0.12, 0.24)
            self.fantasmas.append((
                pygame.Rect(int(x * LARGURA), int(y * ALTURA),
                            int(w * LARGURA), int(h * ALTURA)),
                rnd.choice(ROTULOS_FANTASMA), rnd.choice(FALAS_FANTASMA)))

    def _rotulo_de(self, h) -> str:
        """No colapso, os rótulos dos objetos reais passam a mentir."""
        if self.estado.estagio() != "colapso":
            return h.rotulo
        visiveis = self._visiveis()
        if len(visiveis) < 2:
            return h.rotulo
        semente = int(self.tempo / 3.0) * 31 + hash(h.ident) % 97
        return visiveis[semente % len(visiveis)].rotulo if semente % 10 < 4 \
            else h.rotulo

    # ------------------------------------------------------------------ #
    # eventos
    # ------------------------------------------------------------------ #
    def evento(self, ev):
        if self.pausado:
            self._evento_pausa(ev)
            return
        if self.notas_abertas:
            if ev.type == pygame.MOUSEBUTTONDOWN or (
                    ev.type == pygame.KEYDOWN and
                    ev.key in (pygame.K_ESCAPE, pygame.K_j)):
                self.notas_abertas = False
            return

        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                self._abrir_pausa()
                return
            if ev.key == pygame.K_j and not self.bloqueado:
                self.notas_abertas = True
                return

        if self.dialogo is not None:
            self._evento_dialogo(ev)
            return
        if self.bloqueado:
            return

        if self.btn_notas.clicado(ev):
            self.notas_abertas = True
            return
        if self.btn_menu.clicado(ev):
            self._abrir_pausa()
            return
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self._clique_mundo(ev.pos)

    def _clique_mundo(self, pos):
        for fantasma in list(self.fantasmas):
            if fantasma[0].collidepoint(pos):
                self.fantasmas.remove(fantasma)
                self.app.som("sussurro", 0.6)
                self.app.pos.surtar(0.6)
                self.app.piscada.forcar()
                self.aplicar_lucidez(-2.0)
                self.mostrar_texto(fantasma[2])
                self.bloqueado = True
                return
        for h in reversed(self._visiveis()):
            if self._rect(h).collidepoint(pos):
                self.app.som("clique", 0.6)
                self.enfileirar(h.acao)
                self.processar()
                return

    def _evento_dialogo(self, ev):
        avanca = ((ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1) or
                  (ev.type == pygame.KEYDOWN and
                   ev.key in (pygame.K_SPACE, pygame.K_RETURN)))
        if not avanca:
            return
        maq = self.dialogo["maq"]
        if not maq.completo:
            maq.pular()
        else:
            self.dialogo = None
            self._desbloquear()

    # -- pausa ------------------------------------------------------------ #
    def _abrir_pausa(self):
        self.pausado = True
        self.app.som("clique", 0.5)
        cx = LARGURA // 2 - 210
        self.btns_pausa = [
            widgets.Botao((cx, 400, 420, 60), "RETOMAR", "voltar ao prédio",
                          estilo="primario", dado="voltar"),
            widgets.Botao((cx, 472, 420, 60), "PISTAS", "o que você já achou",
                          dado="notas"),
            widgets.Botao((cx, 544, 420, 60), "SAIR PARA O MENU",
                          "abandona esta tentativa", estilo="perigo",
                          dado="menu"),
        ]

    def _evento_pausa(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self.pausado = False
            return
        for b in self.btns_pausa:
            if not b.clicado(ev):
                continue
            self.app.som("clique", 0.8)
            if b.dado == "voltar":
                self.pausado = False
            elif b.dado == "notas":
                self.pausado = False
                self.notas_abertas = True
            else:
                mod_estado.apagar_partida()
                from .menu import CenaMenu
                self.app.ir_para(CenaMenu(self.app), "fade", 0.9)
            return

    # ------------------------------------------------------------------ #
    # atualizacao
    # ------------------------------------------------------------------ #
    def atualizar(self, dt):
        super().atualizar(dt)
        self.pulso.atualizar(dt)
        self.deriva += dt
        self.estado.decorrido += dt
        self.poeira.atualizar(dt, math.sin(self.tempo * 0.2) * 0.2)

        if self.aviso_t > 0:
            self.aviso_t = max(0.0, self.aviso_t - dt)
        if self.cadeado > 0:
            self.cadeado = max(0.0, self.cadeado - dt)
        for f in self.flutuantes:
            f[2] -= dt * 22
            f[3] -= dt
        self.flutuantes = [f for f in self.flutuantes if f[3] > 0]

        teclas = pygame.key.get_pressed()
        quer = teclas[pygame.K_TAB] or teclas[pygame.K_LSHIFT]
        self.revelar += ((1.0 if quer else 0.0) - self.revelar) * min(1.0, dt * 9)

        self.btn_notas.rect.topright = (LARGURA - 24, 24)
        self.btn_menu.rect.topright = (LARGURA - 78, 24)

        if self.pausado:
            for b in self.btns_pausa:
                b.atualizar(dt, self.app.mouse, self.app)
            self.app.cursor = ("mao" if any(b.hover for b in self.btns_pausa)
                               else "seta")
            return

        if self.notas_abertas:
            self.app.cursor = "seta"
            return

        if self.dialogo is not None:
            for _ in range(self.dialogo["maq"].atualizar(dt)):
                self.app.som("tecla", 0.14)
            self.app.cursor = "seta"
            return

        self.btn_notas.atualizar(dt, self.app.mouse, self.app)
        self.btn_menu.atualizar(dt, self.app.mouse, self.app)
        self._atualizar_hover()

    def _atualizar_hover(self):
        if self.bloqueado:
            self.app.cursor = "seta"
            return
        if self.btn_notas.hover or self.btn_menu.hover:
            self.hover = None
            self.app.cursor = "mao"
            return

        pos = self.app.mouse
        self.hover = None
        for r, rotulo, _ in self.fantasmas:
            if r.collidepoint(pos):
                self.hover = ("fantasma", r, rotulo)
                self.app.cursor = "olho"
                return
        for h in reversed(self._visiveis()):
            if self._rect(h).collidepoint(pos):
                self.hover = ("real", self._rect(h), self._rotulo_de(h))
                self.app.cursor = h.cursor
                return
        self.app.cursor = "seta"

    # ------------------------------------------------------------------ #
    # desenho
    # ------------------------------------------------------------------ #
    def desenhar(self, tela):
        self._cenario(tela)
        self._hotspots(tela)
        self.poeira.desenhar(tela, 0.7)
        self._hud(tela)

        if self.cadeado > 0:
            self._icone_cadeado(tela)
        if self.dialogo is not None:
            self._caixa_dialogo(tela)
        if self.notas_abertas:
            self._painel_notas(tela)
        if self.pausado:
            self._painel_pausa(tela)

    def _cenario(self, tela):
        if self.local is None:
            return
        tam = (int(LARGURA * self.MARGEM), int(ALTURA * self.MARGEM))
        img = assets.imagem(self.local.imagem, tam, self.local.nome)

        # deriva lenta (Ken Burns) para a foto parada nunca parecer morta
        ox, oy = self._desvio()
        tela.blit(img, (int(ox - (tam[0] - LARGURA) / 2.0),
                        int(oy - (tam[1] - ALTURA) / 2.0)))

        cor = CORES.get(self.local.cor_luz, CORES["osso"])
        veu = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        veu.fill((cor[0], cor[1], cor[2], 16))
        tela.blit(veu, (0, 0))

    def _hotspots(self, tela):
        rev = self.revelar
        for h in self._visiveis():
            r = self._rect(h)
            destacado = (self.hover and self.hover[0] == "real"
                         and self.hover[1] == r)
            if rev > 0.02 or destacado:
                self._moldura(tela, r, CORES["ambar"],
                              max(rev * 0.55, 1.0 if destacado else 0.0))

        cintila = 0.35 + 0.35 * math.sin(self.tempo * 3.3)
        for r, _, _ in self.fantasmas:
            destacado = (self.hover and self.hover[0] == "fantasma"
                         and self.hover[1] == r)
            self._moldura(tela, r, CORES["sonho"],
                          max(rev * 0.5, cintila * 0.5,
                              1.0 if destacado else 0.0))

        if self.hover is not None and not self.bloqueado:
            widgets.dica_flutuante(tela, self.hover[2], self.app.mouse)

    def _moldura(self, tela, r, cor, forca):
        if forca <= 0.02:
            return
        forca = min(1.0, forca)
        widgets.brilho_retangulo(tela, r, cor, forca * 0.9)
        s = pygame.Surface(r.size, pygame.SRCALPHA)
        s.fill((cor[0], cor[1], cor[2], int(16 * forca)))
        tela.blit(s, r.topleft)
        b = max(10, min(r.w, r.h) // 5)
        for ex, ey, dx, dy in ((r.left, r.top, 1, 1), (r.right, r.top, -1, 1),
                               (r.left, r.bottom, 1, -1),
                               (r.right, r.bottom, -1, -1)):
            pygame.draw.line(tela, cor, (ex, ey), (ex + b * dx, ey), 2)
            pygame.draw.line(tela, cor, (ex, ey), (ex, ey + b * dy), 2)

    # -- hud -------------------------------------------------------------- #
    def _hud(self, tela):
        if self.local is None:
            return
        img = assets.fonte("titulo", 30).render(self.local.nome.upper(), True,
                                                CORES["papel"])
        img.set_alpha(225)
        tela.blit(img, (30, 22))
        widgets.etiqueta(tela, self.local.legenda, 32, 68, 13, CORES["cinza"])

        self._trilha_fases(tela)
        self._medidor(tela)

        self.btn_notas.aceso = bool(self.estado.pistas)
        self.btn_notas.desenhar(tela)
        self.btn_menu.desenhar(tela)

        if self.aviso_t > 0:
            a = int(255 * min(1.0, self.aviso_t / 0.5))
            im = assets.fonte("mono", 18).render(self.aviso.upper(), True,
                                                 CORES["vesper"])
            im.set_alpha(a)
            tela.blit(im, (LARGURA // 2 - im.get_width() // 2, ALTURA - 168))

        for txt, x, y, t, cor in self.flutuantes:
            im = assets.fonte("mono", 30).render(txt, True, cor)
            im.set_alpha(int(255 * min(1.0, t / 0.8)))
            tela.blit(im, (x, int(y)))

        if self.local.rodape and not self.bloqueado:
            im = assets.fonte("corpo", 19).render(self.local.rodape, True,
                                                  CORES["cinza"])
            im.set_alpha(int(90 + 40 * self.pulso.valor))
            tela.blit(im, (LARGURA // 2 - im.get_width() // 2, ALTURA - 52))

        if self.revelar < 0.05 and not self.bloqueado:
            widgets.etiqueta(tela, "segure TAB para examinar o ambiente", 30,
                             ALTURA - 40, 12, CORES["bruma"])

    def _trilha_fases(self, tela):
        """Três marcas no topo: onde o jogador está dentro da fuga."""
        x, y = 32, 96
        for i in range(1, TOTAL_FASES + 1):
            feita = i < self.estado.fase
            atual = i == self.estado.fase
            cor = (CORES["vesper"] if feita else
                   CORES["ambar"] if atual else CORES["aco"])
            r = pygame.Rect(x + (i - 1) * 46, y, 36, 5)
            pygame.draw.rect(tela, cor, r)
            if atual:
                widgets.brilho_retangulo(tela, r, cor, self.pulso.valor)
        widgets.etiqueta(tela, "fase %d de %d" % (self.estado.fase,
                                                  TOTAL_FASES),
                         x, y + 16, 12, CORES["cinza"])

    def _medidor(self, tela):
        x, y, w = LARGURA - 320, 96, 250
        estagio = self.estado.estagio()
        cores = {"estavel": CORES["vesper"], "tenso": CORES["ambar"],
                 "fraturado": CORES["alerta"], "colapso": CORES["sangue"]}
        cor = cores[estagio]

        widgets.etiqueta(tela, "lucidez", x, y - 24, 13, CORES["cinza"])
        widgets.etiqueta(tela, ROTULO_ESTAGIO[estagio], x + w, y - 24, 13, cor,
                         alinhamento="dir")
        r = pygame.Rect(x, y, w, 14)
        widgets.barra(tela, r, self.estado.lucidez / 100.0, cor, segmentos=20)
        if estagio != "estavel":
            widgets.brilho_retangulo(tela, r, cor, self.pulso.valor * 0.8)

        widgets.etiqueta(tela, "%3d%%" % int(self.estado.lucidez), x + w,
                         y + 22, 15, CORES["osso"], alinhamento="dir")
        widgets.etiqueta(tela, "%d pistas" % len(self.estado.pistas), x,
                         y + 22, 13, CORES["vesper"])

    def _icone_cadeado(self, tela):
        """Cadeado grande no centro quando a porta não abre.

        Vai sobre uma chapa escura porque, com a foto por trás, um contorno
        vermelho sozinho some no cenário.
        """
        t = min(1.0, self.cadeado / 0.35)
        cx, cy = LARGURA // 2, ALTURA // 2 - 70
        cor = CORES["alerta"]
        lado = 150

        chapa = pygame.Rect(cx - 170, cy - 96, 340, 320)
        s = pygame.Surface(chapa.size, pygame.SRCALPHA)
        s.fill((*CORES["vazio"], int(215 * t)))
        tela.blit(s, chapa.topleft)
        pygame.draw.rect(tela, cor, chapa, 1)

        corpo = pygame.Rect(cx - lado // 2, cy, lado, int(lado * 0.76))
        # arco do gancho, acima do corpo
        pygame.draw.arc(tela, cor, (cx - 48, cy - 74, 96, 148), 0, math.pi, 9)
        pygame.draw.rect(tela, cor, corpo, 7, border_radius=12)
        pygame.draw.circle(tela, cor, (cx, corpo.centery - 6), 12)
        pygame.draw.line(tela, cor, (cx, corpo.centery - 2),
                         (cx, corpo.centery + 30), 7)
        widgets.brilho_retangulo(tela, corpo, cor, t)

        widgets.etiqueta(tela, "trancada", cx, chapa.bottom - 52, 22, cor,
                         alinhamento="centro", alfa=int(255 * t))
        widgets.etiqueta(tela, "esta não é a porta", cx, chapa.bottom - 26, 12,
                         CORES["cinza"], alinhamento="centro",
                         alfa=int(200 * t))

    # -- caixas ----------------------------------------------------------- #
    def _caixa_dialogo(self, tela):
        d = self.dialogo
        alt = 214
        r = pygame.Rect(120, ALTURA - alt - 34, LARGURA - 240, alt)
        camadas.escurecer(tela, 70)
        widgets.painel(tela, r, 232, CORES["vazio"])

        pad = 34
        y = r.y + 26
        if d["quem"]:
            widgets.etiqueta(tela, d["quem"], r.x + pad, y, 16, CORES["vesper"])
            widgets.regua(tela, r.x + pad, y + 24,
                          widgets.largura_etiqueta(d["quem"], 16),
                          CORES["vesper"], 200)
            y += 42
        else:
            y += 6

        fxt.desenhar_paragrafo(tela, d["texto"], assets.fonte("corpo", 26),
                               CORES["papel"], r.x + pad, y, r.w - pad * 2,
                               entrelinha=1.44,
                               limite_chars=d["maq"].revelados)

        if d.get("pista") and d["maq"].completo:
            widgets.etiqueta(tela, "+ pista anotada", r.x + pad,
                             r.bottom - 32, 13, CORES["vesper"])

        if d["maq"].completo:
            seta = 0.5 + 0.5 * math.sin(self.tempo * 4)
            widgets.etiqueta(tela, "clique para continuar", r.right - pad,
                             r.bottom - 30, 12, CORES["cinza"],
                             alinhamento="dir", alfa=int(120 + 110 * seta))

    def _painel_notas(self, tela):
        camadas.escurecer(tela, 232)
        r = pygame.Rect(280, 110, LARGURA - 560, ALTURA - 220)
        widgets.painel(tela, r, 244, CORES["tinta"])

        widgets.etiqueta(tela, "pistas recolhidas", r.x + 40, r.y + 32, 16,
                         CORES["ambar"])
        widgets.regua(tela, r.x + 40, r.y + 58, r.w - 80)

        f = assets.fonte("corpo", 22)
        y = r.y + 84
        if not self.estado.pistas:
            fxt.desenhar_paragrafo(
                tela, "Nada ainda. Clique nos objetos do ambiente - eles "
                      "guardam os números que a porta pede.",
                f, CORES["bruma"], r.x + 40, y, r.w - 80, entrelinha=1.35)
        for i, pista in enumerate(self.estado.pistas):
            marca = assets.fonte("mono", 17).render("%d." % (i + 1), True,
                                                    CORES["vesper"])
            tela.blit(marca, (r.x + 40, y + 2))
            y += fxt.desenhar_paragrafo(tela, pista, f, CORES["osso"],
                                        r.x + 68, y, r.w - 108,
                                        entrelinha=1.32) + 16

        widgets.etiqueta(tela, "clique para fechar", r.centerx, r.bottom - 40,
                         13, CORES["cinza"], alinhamento="centro")

    def _painel_pausa(self, tela):
        camadas.escurecer(tela, 218)
        img = assets.fonte("titulo", 56).render("PAUSA", True, CORES["papel"])
        tela.blit(img, (LARGURA // 2 - img.get_width() // 2, 268))
        widgets.etiqueta(tela, "tempo  %s   -   fase %d de %d"
                         % (widgets.relogio_texto(self.estado.decorrido),
                            self.estado.fase, TOTAL_FASES),
                         LARGURA // 2, 336, 14, CORES["cinza"],
                         alinhamento="centro")
        for b in self.btns_pausa:
            b.desenhar(tela)
        widgets.etiqueta(tela, "F11 tela cheia    F12 captura    CTRL+M mudo",
                         LARGURA // 2, ALTURA - 70, 12, CORES["bruma"],
                         alinhamento="centro")
