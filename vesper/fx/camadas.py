"""Pós-processamento: scanlines, grão, aberração cromática, glitch, tremor.

A intensidade de quase tudo aqui é dirigida pela lucidez do jogador: quanto
mais ele erra, mais o Instituto "respira" errado.
"""
from __future__ import annotations

import math
import random

import pygame

from ..config import CORES
from ..core import assets

_cache_scan: dict[tuple, pygame.Surface] = {}
_cache_ponto: dict[int, pygame.Surface] = {}


def scanlines(w: int, h: int, passo: int = 3) -> pygame.Surface:
    """Máscara de linhas em alfa cheio; module a força com `set_alpha`."""
    chave = (w, h, passo)
    if chave in _cache_scan:
        return _cache_scan[chave]
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    linha = pygame.Surface((w, 1), pygame.SRCALPHA)
    linha.fill((0, 0, 0, 255))
    for y in range(0, h, passo):
        surf.blit(linha, (0, y))
    _cache_scan[chave] = surf
    return surf


def aplicar_scanlines(alvo: pygame.Surface, forca: int = 26) -> None:
    m = scanlines(alvo.get_width(), alvo.get_height())
    m.set_alpha(max(0, min(255, forca)))
    alvo.blit(m, (0, 0))


def aplicar_grao(alvo: pygame.Surface, amplitude: int, quadro: int,
                 desloc: tuple[int, int] = (0, 0)) -> None:
    """Ladrilha o grão de filme sobre a tela com blit aditivo."""
    if amplitude <= 0:
        return
    tile = assets.grao_tile(quadro, amplitude)
    t = tile.get_width()
    ox = -(desloc[0] % t)
    oy = -(desloc[1] % t)
    w, h = alvo.get_size()
    y = oy
    while y < h:
        x = ox
        while x < w:
            alvo.blit(tile, (x, y), special_flags=pygame.BLEND_ADD)
            x += t
        y += t


def letterbox(alvo: pygame.Surface, altura: int, alfa: int = 255) -> None:
    if altura <= 0:
        return
    w, h = alvo.get_size()
    barra = pygame.Surface((w, int(altura)), pygame.SRCALPHA)
    barra.fill((0, 0, 0, alfa))
    alvo.blit(barra, (0, 0))
    alvo.blit(barra, (0, h - int(altura)))


def escurecer(alvo: pygame.Surface, alfa: int, cor=(0, 0, 0)) -> None:
    if alfa <= 0:
        return
    veu = pygame.Surface(alvo.get_size(), pygame.SRCALPHA)
    veu.fill((cor[0], cor[1], cor[2], min(255, int(alfa))))
    alvo.blit(veu, (0, 0))


def brilho(alvo: pygame.Surface, cor, alfa: int) -> None:
    """Clareia aditivamente a tela inteira (flashes, raios, revelações)."""
    if alfa <= 0:
        return
    a = min(255, int(alfa))
    veu = pygame.Surface(alvo.get_size())
    veu.fill((cor[0] * a // 255, cor[1] * a // 255, cor[2] * a // 255))
    alvo.blit(veu, (0, 0), special_flags=pygame.BLEND_ADD)


class PosProcessamento:
    """Aplica a pilha de efeitos sobre o quadro lógico já desenhado.

    Mantém superfícies de rascunho reutilizadas para não alocar por quadro.
    """

    def __init__(self, largura: int, altura: int) -> None:
        self.w, self.h = largura, altura
        self._r = pygame.Surface((largura, altura))
        self._b = pygame.Surface((largura, altura))
        self._saida = pygame.Surface((largura, altura))
        self._tempo = 0.0
        self._rnd = random.Random(1337)
        self.tremor = 0.0
        self._surto = 0.0

    # -- controle ---------------------------------------------------------- #
    def sacudir(self, forca: float = 8.0) -> None:
        self.tremor = max(self.tremor, forca)

    def surtar(self, forca: float = 1.0) -> None:
        """Pico momentâneo de glitch (sustos e revelações)."""
        self._surto = max(self._surto, forca)

    def atualizar(self, dt: float) -> None:
        self._tempo += dt
        self.tremor = max(0.0, self.tremor - dt * 26.0)
        self._surto = max(0.0, self._surto - dt * 1.8)

    def deslocamento(self) -> tuple[int, int]:
        if self.tremor <= 0.05:
            return (0, 0)
        f = self.tremor
        return (int(self._rnd.uniform(-f, f)), int(self._rnd.uniform(-f, f)))

    # -- aplicação --------------------------------------------------------- #
    def aplicar(self, quadro: pygame.Surface, intensidade: float,
                grao: bool = True) -> pygame.Surface:
        """Devolve o quadro processado. `intensidade` 0..1 vem da lucidez."""
        inten = max(0.0, min(1.0, intensidade)) + self._surto * 0.6
        inten = min(1.4, inten)

        saida = quadro
        if inten > 0.28:
            saida = self._aberracao(quadro, inten)
        if inten > 0.45 or self._surto > 0.05:
            self._fatias(saida, inten)

        if grao:
            quadro_grao = int(self._tempo * 18) % assets.QUADROS_GRAO
            desl = (self._rnd.randrange(0, 256), self._rnd.randrange(0, 256))
            aplicar_grao(saida, int(12 + 30 * inten), quadro_grao, desl)

        aplicar_scanlines(saida, 22 + int(20 * inten))
        assets.aplicar_vinheta(saida, 205 + int(45 * inten),
                               aperto=min(0.75, inten * 0.8))

        # pulso avermelhado no colapso
        if inten > 0.72:
            pulso = (math.sin(self._tempo * 5.0) * 0.5 + 0.5) * (inten - 0.72) / 0.28
            escurecer(saida, int(40 * pulso), CORES["sangue"])

        return saida

    # -- internos ---------------------------------------------------------- #
    def _aberracao(self, quadro: pygame.Surface, inten: float) -> pygame.Surface:
        # calibrado para assustar sem tornar o HUD ilegivel no colapso
        desloc = int(1 + 5 * inten + math.sin(self._tempo * 3.1) * 1.5 * inten)
        if desloc <= 0:
            return quadro

        self._saida.blit(quadro, (0, 0))
        self._saida.fill((0, 255, 0), special_flags=pygame.BLEND_MULT)

        self._r.blit(quadro, (0, 0))
        self._r.fill((255, 0, 0), special_flags=pygame.BLEND_MULT)
        self._b.blit(quadro, (0, 0))
        self._b.fill((0, 0, 255), special_flags=pygame.BLEND_MULT)

        self._saida.blit(self._r, (-desloc, 0), special_flags=pygame.BLEND_ADD)
        self._saida.blit(self._b, (desloc, 0), special_flags=pygame.BLEND_ADD)
        return self._saida

    def _fatias(self, alvo: pygame.Surface, inten: float) -> None:
        """Desloca faixas horizontais, como fita magnética danificada."""
        quantidade = int(1 + 4 * inten + 5 * self._surto)
        for _ in range(quantidade):
            if self._rnd.random() > 0.30 + 0.45 * inten:
                continue
            fh = self._rnd.randint(4, max(6, int(self.h * 0.05)))
            fy = self._rnd.randint(0, max(1, self.h - fh))
            dx = self._rnd.randint(-int(20 * inten) - 4, int(20 * inten) + 4)
            faixa = alvo.subsurface(pygame.Rect(0, fy, self.w, fh)).copy()
            alvo.blit(faixa, (dx, fy))


class Piscada:
    """Pálpebras: a tela é o olho do personagem, e o olho pisca.

    O fechamento é rápido e a abertura mais lenta, como numa piscada real -
    simétrico fica parecendo um obturador de câmera. Conforme a lucidez cai,
    as piscadas ficam mais frequentes e as demoradas aparecem sozinhas.
    """

    FECHANDO, FECHADO, ABRINDO = 0.085, 0.045, 0.145

    def __init__(self, largura: int, altura: int) -> None:
        self.w, self.h = largura, altura
        self.rnd = random.Random(91)
        self.fase = "aberto"
        self.t = 0.0
        self.espera = self.rnd.uniform(2.0, 4.5)
        self.demorada = False

    # ------------------------------------------------------------------ #
    def forcar(self, demorada: bool = False) -> None:
        if self.fase != "aberto":
            return
        self.fase = "fechando"
        self.t = 0.0
        self.demorada = demorada

    def atualizar(self, dt: float, intensidade: float = 0.0) -> None:
        self.t += dt
        if self.fase == "aberto":
            if self.t >= self.espera:
                # com pouca lucidez, de vez em quando o olho custa a abrir
                self.forcar(demorada=self.rnd.random() < 0.12 + intensidade * 0.35)
                self._reagendar(intensidade)
            return

        dur = self._duracao_fase()
        if self.t >= dur:
            self.t = 0.0
            if self.fase == "fechando":
                self.fase = "fechado"
            elif self.fase == "fechado":
                self.fase = "abrindo"
            else:
                self.fase = "aberto"
                self.demorada = False

    def _reagendar(self, intensidade: float) -> None:
        base = 5.6 - 2.6 * intensidade
        self.espera = self.rnd.uniform(base * 0.55, base * 1.45)

    def _duracao_fase(self) -> float:
        if self.fase == "fechando":
            return self.FECHANDO
        if self.fase == "fechado":
            return self.FECHADO * (7.0 if self.demorada else 1.0)
        return self.ABRINDO

    @property
    def fechamento(self) -> float:
        """0 = olho aberto, 1 = totalmente fechado."""
        if self.fase == "aberto":
            return 0.0
        if self.fase == "fechado":
            return 1.0
        p = min(1.0, self.t / self._duracao_fase())
        if self.fase == "fechando":
            return p * p                      # acelera ao fechar
        return 1.0 - (1.0 - (1.0 - p) ** 2)   # desacelera ao abrir

    # ------------------------------------------------------------------ #
    def desenhar(self, alvo: pygame.Surface) -> None:
        p = self.fechamento
        if p <= 0.001:
            return
        w, h = alvo.get_size()
        alt = h * 0.52 * p
        if alt < 1:
            return

        preto = (0, 0, 0)
        # palpebra superior, com a borda curva de uma palpebra de verdade
        pygame.draw.rect(alvo, preto, (0, 0, w, int(alt)))
        pygame.draw.ellipse(alvo, preto,
                            (-w * 0.08, alt - h * 0.055, w * 1.16, h * 0.11))
        # inferior
        pygame.draw.rect(alvo, preto, (0, int(h - alt), w, int(alt) + 2))
        pygame.draw.ellipse(alvo, preto,
                            (-w * 0.08, h - alt - h * 0.055, w * 1.16, h * 0.11))

        # o resto da imagem escurece junto, como quando apertamos os olhos
        if p > 0.12:
            escurecer(alvo, int(150 * (p - 0.12) / 0.88))


def _ponto(raio: int) -> pygame.Surface:
    """Disco esbranquiçado com borda suave, para as partículas de poeira."""
    if raio in _cache_ponto:
        return _cache_ponto[raio]
    d = raio * 2 + 2
    s = pygame.Surface((d, d), pygame.SRCALPHA)
    for i in range(raio, 0, -1):
        a = int(255 * (1 - (i / (raio + 1)) ** 2))
        pygame.draw.circle(s, (236, 234, 226, a), (d // 2, d // 2), i)
    _cache_ponto[raio] = s
    return s


class Poeira:
    """Partículas suspensas na luz -- dão vida a fotos estáticas.

    Desenhadas com alfa normal, não com BLEND_ADD: o blend aditivo ignora o
    canal alfa e transformaria cada grão num ponto branco sólido -- um céu
    estrelado dentro de um prédio fechado.
    """

    def __init__(self, largura: int, altura: int, quantidade: int = 34) -> None:
        self.w, self.h = largura, altura
        self.rnd = random.Random(7)
        self.p = [self._nova(True) for _ in range(quantidade)]

    def _nova(self, espalhar: bool = False) -> list:
        return [
            self.rnd.uniform(0, self.w),
            self.rnd.uniform(0, self.h) if espalhar else self.h + 10,
            self.rnd.uniform(-7, 7),            # velocidade x
            self.rnd.uniform(-22, -5),          # velocidade y
            self.rnd.randint(1, 2),             # raio
            self.rnd.uniform(0.10, 0.34),       # alfa base
            self.rnd.uniform(0, 6.28),          # fase da cintilacao
        ]

    def atualizar(self, dt: float, vento: float = 0.0) -> None:
        for p in self.p:
            p[0] += (p[2] + vento * 30) * dt
            p[1] += p[3] * dt
            p[6] += dt * 2.2
            if p[1] < -12 or p[0] < -20 or p[0] > self.w + 20:
                p[:] = self._nova()

    def desenhar(self, alvo: pygame.Surface, ganho: float = 1.0) -> None:
        for x, y, _, _, raio, base, fase in self.p:
            a = base * (0.55 + 0.45 * math.sin(fase)) * ganho
            if a <= 0.02:
                continue
            img = _ponto(int(raio))
            img.set_alpha(int(min(150, a * 150)))
            alvo.blit(img, (int(x), int(y)))
