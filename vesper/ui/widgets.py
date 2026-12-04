"""Vocabulário visual compartilhado: painéis, botões, barras, etiquetas.

Uma única linguagem gráfica (painel escuro + borda de aço + colchetes âmbar
+ etiqueta monoespacada em caixa alta) mantém menu, sala, enigma e final
parecendo o mesmo produto.
"""
from __future__ import annotations

import math

import pygame

from ..config import CORES
from ..core import assets


# --------------------------------------------------------------------------- #
# primitivas
# --------------------------------------------------------------------------- #
def painel(alvo: pygame.Surface, rect: pygame.Rect, alfa: int = 205,
           cor=None, borda=None, colchetes: bool = True,
           tam_colchete: int | None = None, cor_colchete=None) -> None:
    cor = cor or CORES["vazio"]
    borda = borda or CORES["bruma"]
    cor_colchete = cor_colchete or CORES["ambar"]
    fundo = pygame.Surface(rect.size, pygame.SRCALPHA)
    fundo.fill((cor[0], cor[1], cor[2], alfa))
    alvo.blit(fundo, rect.topleft)
    pygame.draw.rect(alvo, borda, rect, 1)
    if colchetes:
        b = tam_colchete or max(12, min(rect.w, rect.h) // 12)
        for ex, ey, dx, dy in ((rect.left, rect.top, 1, 1),
                               (rect.right - 1, rect.top, -1, 1),
                               (rect.left, rect.bottom - 1, 1, -1),
                               (rect.right - 1, rect.bottom - 1, -1, -1)):
            pygame.draw.line(alvo, cor_colchete, (ex, ey), (ex + b * dx, ey), 2)
            pygame.draw.line(alvo, cor_colchete, (ex, ey), (ex, ey + b * dy), 2)


def etiqueta(alvo: pygame.Surface, texto: str, x: int, y: int,
             tamanho: int = 15, cor=None, espaco: int = 2,
             alinhamento: str = "esq", alfa: int = 255) -> pygame.Rect:
    """Texto técnico em caixa alta com espaçamento entre letras."""
    cor = cor or CORES["cinza"]
    f = assets.fonte("mono", tamanho)
    texto = texto.upper()
    larg = sum(f.size(c)[0] + espaco for c in texto) - espaco if texto else 0
    if alinhamento == "centro":
        x -= larg // 2
    elif alinhamento == "dir":
        x -= larg
    cx = x
    for ch in texto:
        img = f.render(ch, True, cor)
        if alfa < 255:
            img.set_alpha(alfa)
        alvo.blit(img, (cx, y))
        cx += img.get_width() + espaco
    return pygame.Rect(x, y, larg, f.get_height())


def largura_etiqueta(texto: str, tamanho: int = 15, espaco: int = 2) -> int:
    f = assets.fonte("mono", tamanho)
    texto = texto.upper()
    return sum(f.size(c)[0] + espaco for c in texto) - espaco if texto else 0


def regua(alvo: pygame.Surface, x: int, y: int, largura: int,
          cor=None, alfa: int = 120) -> None:
    cor = cor or CORES["bruma"]
    linha = pygame.Surface((largura, 1), pygame.SRCALPHA)
    linha.fill((cor[0], cor[1], cor[2], alfa))
    alvo.blit(linha, (x, y))


def barra(alvo: pygame.Surface, rect: pygame.Rect, valor: float,
          cor=None, fundo=None, segmentos: int = 0) -> None:
    """Barra horizontal 0..1. Com `segmentos` vira um medidor de blocos."""
    cor = cor or CORES["vesper"]
    fundo = fundo or CORES["aco"]
    pygame.draw.rect(alvo, fundo, rect)
    valor = max(0.0, min(1.0, valor))
    if segmentos > 0:
        vao = 2
        lb = (rect.w - vao * (segmentos - 1)) / segmentos
        acesos = valor * segmentos
        for i in range(segmentos):
            x = rect.x + i * (lb + vao)
            preenchido = min(1.0, max(0.0, acesos - i))
            if preenchido <= 0:
                continue
            r = pygame.Rect(int(x), rect.y, max(1, int(lb * preenchido)), rect.h)
            pygame.draw.rect(alvo, cor, r)
    elif valor > 0:
        pygame.draw.rect(alvo, cor, (rect.x, rect.y,
                                     int(rect.w * valor), rect.h))
    pygame.draw.rect(alvo, CORES["bruma"], rect, 1)


def brilho_retangulo(alvo: pygame.Surface, rect: pygame.Rect, cor,
                     forca: float = 1.0, camadas_n: int = 5) -> None:
    """Halo suave ao redor de um retângulo (destaque de hotspot/botão).

    BLEND_ADD soma o RGB e ignora o alfa, então a intensidade tem de estar
    pré-multiplicada na própria cor, sobre um fundo preto (preto soma zero).
    """
    if forca <= 0:
        return
    s = pygame.Surface((rect.w + camadas_n * 8, rect.h + camadas_n * 8))
    s.fill((0, 0, 0))
    for i in range(camadas_n, 0, -1):
        f = 26 * forca * (1 - i / (camadas_n + 1)) / 255.0
        premult = (int(cor[0] * f), int(cor[1] * f), int(cor[2] * f))
        r = pygame.Rect(camadas_n * 4 - i * 4, camadas_n * 4 - i * 4,
                        rect.w + i * 8, rect.h + i * 8)
        pygame.draw.rect(s, premult, r, border_radius=4)
    alvo.blit(s, (rect.x - camadas_n * 4, rect.y - camadas_n * 4),
              special_flags=pygame.BLEND_ADD)


def texto_brilhante(alvo: pygame.Surface, img: pygame.Surface, pos,
                    forca: float = 0.5, raio: int = 2) -> None:
    """Desenha um texto já renderizado com um halo suave em volta.

    Usa alfa normal de propósito: blitar texto com BLEND_ADD pinta também os
    pixels transparentes (que carregam a cor do texto no RGB) e o resultado
    é um retângulo sólido em cima do título.
    """
    if forca > 0.02:
        halo = img.copy()
        halo.set_alpha(int(max(0, min(255, 100 * forca))))
        for dx, dy in ((-raio, 0), (raio, 0), (0, -raio), (0, raio),
                       (-raio, -raio), (raio, raio)):
            alvo.blit(halo, (pos[0] + dx, pos[1] + dy))
    alvo.blit(img, pos)


# --------------------------------------------------------------------------- #
# botão
# --------------------------------------------------------------------------- #
class Botao:
    def __init__(self, rect, rotulo: str, detalhe: str = "",
                 estilo: str = "normal", ativo: bool = True,
                 dado=None) -> None:
        self.rect = pygame.Rect(rect)
        self.rotulo = rotulo
        self.detalhe = detalhe
        self.estilo = estilo          # normal | perigo | fantasma | primario
        self.ativo = ativo
        self.dado = dado
        self.hover = False
        self._hover_ant = False
        self.brilho = 0.0
        self.tempo = 0.0

    # ----------------------------------------------------------------- #
    def atualizar(self, dt: float, mouse, app=None) -> None:
        self.tempo += dt
        antes = self.hover
        self.hover = self.ativo and self.rect.collidepoint(mouse)
        if self.hover and not antes and app is not None:
            app.som("passar", 0.35)
        alvo = 1.0 if self.hover else 0.0
        self.brilho += (alvo - self.brilho) * min(1.0, dt * 12.0)

    def clicado(self, ev) -> bool:
        return (self.ativo and ev.type == pygame.MOUSEBUTTONDOWN
                and ev.button == 1 and self.rect.collidepoint(ev.pos))

    # ----------------------------------------------------------------- #
    def desenhar(self, alvo: pygame.Surface) -> None:
        cor_txt = CORES["osso"]
        cor_ac = CORES["ambar"]
        if self.estilo == "perigo":
            cor_ac = CORES["alerta"]
        elif self.estilo == "primario":
            cor_ac = CORES["vesper"]
        if not self.ativo:
            cor_txt = CORES["bruma"]
            cor_ac = CORES["bruma"]

        alfa_fundo = int(120 + 90 * self.brilho)
        fundo = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        fundo.fill((*CORES["vazio"], alfa_fundo))
        if self.brilho > 0.01:
            faixa = pygame.Surface(self.rect.size, pygame.SRCALPHA)
            faixa.fill((*cor_ac, int(26 * self.brilho)))
            fundo.blit(faixa, (0, 0))
        alvo.blit(fundo, self.rect.topleft)

        borda = cor_ac if self.brilho > 0.5 else CORES["bruma"]
        pygame.draw.rect(alvo, borda, self.rect, 1)

        # marcador deslizante à esquerda
        if self.brilho > 0.01:
            mh = int(self.rect.h * 0.62 * self.brilho)
            pygame.draw.rect(alvo, cor_ac,
                             (self.rect.x, self.rect.centery - mh // 2, 3, mh))

        deslize = int(8 * self.brilho)
        f = assets.fonte("ui", 24)
        img = f.render(self.rotulo, True,
                       cor_ac if self.brilho > 0.5 else cor_txt)
        y = self.rect.centery - img.get_height() // 2
        if self.detalhe:
            y = self.rect.y + int(self.rect.h * 0.24) - img.get_height() // 2
        alvo.blit(img, (self.rect.x + 20 + deslize, y))

        if self.detalhe:
            fd = assets.fonte("mono", 15)
            det = fd.render(self.detalhe, True, CORES["cinza"])
            alvo.blit(det, (self.rect.x + 20 + deslize,
                            self.rect.y + int(self.rect.h * 0.60)))

        if not self.ativo:
            tranca = assets.fonte("mono", 14).render("BLOQUEADO", True,
                                                     CORES["bruma"])
            alvo.blit(tranca, (self.rect.right - tranca.get_width() - 14,
                               self.rect.centery - tranca.get_height() // 2))


class BotaoIcone:
    """Botão compacto e quadrado para a barra de ferramentas."""

    def __init__(self, rect, glifo: str, dica: str, dado=None) -> None:
        self.rect = pygame.Rect(rect)
        self.glifo = glifo
        self.dica = dica
        self.dado = dado
        self.hover = False
        self.brilho = 0.0
        self.ativo = True
        self.aceso = False

    def atualizar(self, dt: float, mouse, app=None) -> None:
        antes = self.hover
        self.hover = self.ativo and self.rect.collidepoint(mouse)
        if self.hover and not antes and app is not None:
            app.som("passar", 0.3)
        alvo = 1.0 if self.hover else 0.0
        self.brilho += (alvo - self.brilho) * min(1.0, dt * 14.0)

    def clicado(self, ev) -> bool:
        return (self.ativo and ev.type == pygame.MOUSEBUTTONDOWN
                and ev.button == 1 and self.rect.collidepoint(ev.pos))

    def desenhar(self, alvo: pygame.Surface) -> None:
        cor = CORES["ambar"] if (self.brilho > 0.4 or self.aceso) else CORES["cinza"]
        fundo = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        fundo.fill((*CORES["vazio"], int(140 + 80 * self.brilho)))
        alvo.blit(fundo, self.rect.topleft)
        pygame.draw.rect(alvo, cor if self.brilho > 0.4 else CORES["bruma"],
                         self.rect, 1)
        f = assets.fonte("ui", 22)
        img = f.render(self.glifo, True, cor)
        alvo.blit(img, (self.rect.centerx - img.get_width() // 2,
                        self.rect.centery - img.get_height() // 2))


def dica_flutuante(alvo: pygame.Surface, texto: str, pos, largura_max=520) -> None:
    """Balão de dica ancorado no cursor, sempre dentro da tela."""
    if not texto:
        return
    f = assets.fonte("mono", 16)
    img = f.render(texto.upper(), True, CORES["papel"])
    pad = 10
    w = img.get_width() + pad * 2
    h = img.get_height() + pad
    x = min(pos[0] + 26, alvo.get_width() - w - 12)
    y = max(8, pos[1] - h - 18)
    r = pygame.Rect(x, y, w, h)
    fundo = pygame.Surface(r.size, pygame.SRCALPHA)
    fundo.fill((*CORES["vazio"], 225))
    alvo.blit(fundo, r.topleft)
    pygame.draw.rect(alvo, CORES["ambar"], r, 1)
    alvo.blit(img, (r.x + pad, r.y + pad // 2))


def relogio_texto(segundos: float) -> str:
    m, s = divmod(int(max(0, segundos)), 60)
    return "%02d:%02d" % (m, s)


def anel_progresso(alvo: pygame.Surface, centro, raio: int, valor: float,
                   cor=None, espessura: int = 3) -> None:
    cor = cor or CORES["vesper"]
    valor = max(0.0, min(1.0, valor))
    pygame.draw.circle(alvo, CORES["aco"], centro, raio, espessura)
    if valor <= 0:
        return
    passos = max(3, int(60 * valor))
    pontos = []
    for i in range(passos + 1):
        a = -math.pi / 2 + 2 * math.pi * valor * i / passos
        pontos.append((centro[0] + math.cos(a) * raio,
                       centro[1] + math.sin(a) * raio))
    if len(pontos) > 1:
        pygame.draw.lines(alvo, cor, False, pontos, espessura)
