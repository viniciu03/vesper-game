"""Aplicação: janela, pilha de cenas e pipeline de renderização."""
from __future__ import annotations

import datetime
import sys

import pygame

from ..config import ALTURA, CAPTURAS, CORES, FPS, LARGURA, TITULO
from ..fx import camadas
from ..fx.transicao import Transicao
from ..ui import cursor as ui_cursor
from . import estado as mod_estado
from .audio import Audio
from .cena import Cena


class App:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITULO)

        # SCALED deixa a GPU escalar de 1600x900 para a janela/tela cheia e
        # já converte as coordenadas do mouse para o espaço lógico.
        try:
            self.tela = pygame.display.set_mode(
                (LARGURA, ALTURA), pygame.SCALED | pygame.RESIZABLE, vsync=1)
        except pygame.error:
            self.tela = pygame.display.set_mode(
                (LARGURA, ALTURA), pygame.SCALED | pygame.RESIZABLE)

        self.quadro = pygame.Surface((LARGURA, ALTURA)).convert()
        self.relogio = pygame.time.Clock()
        self.rodando = True
        self.tempo = 0.0
        self.mostrar_fps = False
        self.depurar = False

        self.audio = Audio()
        self.perfil = mod_estado.carregar_perfil()
        self.estado = mod_estado.Estado()
        self.pos = camadas.PosProcessamento(LARGURA, ALTURA)
        self.piscada = camadas.Piscada(LARGURA, ALTURA)
        self.transicao = Transicao(LARGURA, ALTURA)

        self.pilha: list[Cena] = []
        self._pendentes: list[tuple] = []
        self.cursor = "seta"
        self._mouse = (0, 0)
        self._bat = 0.0

        pygame.mouse.set_visible(False)

    # ------------------------------------------------------------------ #
    # pilha de cenas
    # ------------------------------------------------------------------ #
    @property
    def cena(self) -> Cena | None:
        return self.pilha[-1] if self.pilha else None

    def empilhar(self, cena: Cena) -> None:
        self._pendentes.append(("empilhar", cena))

    def desempilhar(self) -> None:
        self._pendentes.append(("desempilhar", None))

    def trocar(self, cena: Cena) -> None:
        self._pendentes.append(("trocar", cena))

    def ir_para(self, cena: Cena, tipo: str = "fade", duracao: float = 0.85,
                cor=None) -> None:
        """Troca de cena com transição; a troca ocorre com a tela coberta."""
        self.transicao.iniciar(lambda: self.trocar(cena), tipo, duracao, cor)

    def _aplicar_pendentes(self) -> None:
        while self._pendentes:
            acao, cena = self._pendentes.pop(0)
            if acao == "empilhar":
                self.pilha.append(cena)
                cena.app = self
                cena.entrar()
                self._sincronizar_ambiente()
            elif acao == "desempilhar":
                if self.pilha:
                    saindo = self.pilha.pop()
                    saindo.sair()
                if self.pilha:
                    self.pilha[-1].retomar()
                    self._sincronizar_ambiente()
            elif acao == "trocar":
                while self.pilha:
                    self.pilha.pop().sair()
                self.pilha.append(cena)
                cena.app = self
                cena.entrar()
                self._sincronizar_ambiente()

    def _sincronizar_ambiente(self) -> None:
        for c in reversed(self.pilha):
            if c.ambiente is not None:
                self.audio.ambiente(c.ambiente)
                return

    # ------------------------------------------------------------------ #
    # utilidades
    # ------------------------------------------------------------------ #
    @property
    def mouse(self) -> tuple[int, int]:
        return self._mouse

    def som(self, nome: str, volume: float = 1.0) -> None:
        self.audio.tocar(nome, volume)

    def capturar(self) -> str:
        CAPTURAS.mkdir(parents=True, exist_ok=True)
        carimbo = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        caminho = CAPTURAS / ("vesper-%s.png" % carimbo)
        pygame.image.save(self.tela, str(caminho))
        return str(caminho)

    def sair(self) -> None:
        self.rodando = False

    # ------------------------------------------------------------------ #
    # laco principal
    # ------------------------------------------------------------------ #
    def executar(self, cena_inicial: Cena) -> None:
        self.empilhar(cena_inicial)
        self._aplicar_pendentes()

        while self.rodando:
            dt = min(0.05, self.relogio.tick(FPS) / 1000.0)
            self.tempo += dt
            self._mouse = pygame.mouse.get_pos()

            self._processar_eventos()
            self._atualizar(dt)
            self._desenhar()
            self._aplicar_pendentes()

        self._encerrar()

    def _processar_eventos(self) -> None:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.rodando = False
                continue
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                    continue
                if ev.key == pygame.K_F12:
                    self.capturar()
                    self.som("clique", 0.5)
                    continue
                if ev.key == pygame.K_F3:
                    self.mostrar_fps = not self.mostrar_fps
                    continue
                if ev.key == pygame.K_F1:
                    self.depurar = not self.depurar
                    continue
                if ev.key == pygame.K_m and (ev.mod & pygame.KMOD_CTRL):
                    self.audio.alternar_mudo()
                    continue

            if self.transicao.bloqueando() and ev.type in (
                    pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP,
                    pygame.KEYDOWN, pygame.KEYUP):
                continue

            if self.pilha:
                self.pilha[-1].evento(ev)

    def _atualizar(self, dt: float) -> None:
        self.transicao.atualizar(dt)
        self.pos.atualizar(dt)
        self.piscada.atualizar(dt, self.estado.intensidade())

        if self.pilha:
            topo = self.pilha[-1]
            topo.atualizar(dt)
            if topo.atualiza_abaixo and len(self.pilha) > 1:
                self.pilha[-2].atualizar(dt)

        # o coração acelera conforme a lucidez cai
        inten = self.estado.intensidade()
        if inten > 0.45:
            self._bat -= dt
            if self._bat <= 0:
                self.audio.batida(inten)
                self._bat = max(0.55, 1.9 - inten * 1.3)

    def _desenhar(self) -> None:
        self.quadro.fill(CORES["vazio"])

        # desenha da base visível para o topo
        base = len(self.pilha) - 1
        while base > 0 and self.pilha[base].desenha_abaixo:
            base -= 1
        for cena in self.pilha[base:]:
            cena.desenhar(self.quadro)

        inten = self.pilha[-1].intensidade() if self.pilha else 0.0
        final = self.pos.aplicar(self.quadro, inten)

        # a piscada vem depois do pós-processamento e antes do cursor:
        # e a palpebra do personagem, então cobre a imagem inteira
        self.piscada.desenhar(final)
        self.transicao.desenhar(final)

        tipo = self.cursor if not self.transicao.bloqueando() else "seta"
        ui_cursor.desenhar(final, self._mouse, tipo, self.tempo)

        dx, dy = self.pos.deslocamento()
        self.tela.fill(CORES["vazio"])
        self.tela.blit(final, (dx, dy))

        if self.mostrar_fps:
            self._hud_debug()

        pygame.display.flip()

    def _hud_debug(self) -> None:
        from . import assets
        f = assets.fonte("mono", 18)
        cena = type(self.pilha[-1]).__name__ if self.pilha else "-"
        linhas = [
            "%.0f fps" % self.relogio.get_fps(),
            "cena: %s (%d)" % (cena, len(self.pilha)),
            "ambiente: %s  (fase %d)" % (self.estado.sala, self.estado.fase),
            "lucidez: %.1f (%s)" % (self.estado.lucidez,
                                    self.estado.estagio()),
            "pistas: %d" % len(self.estado.pistas),
        ]
        for i, ln in enumerate(linhas):
            img = f.render(ln, True, CORES["vesper"])
            self.tela.blit(img, (12, 12 + i * 20))

    def _encerrar(self) -> None:
        try:
            mod_estado.salvar_perfil(self.perfil)
        except Exception:
            pass
        self.audio.parar_tudo()
        pygame.quit()
        sys.exit(0)
