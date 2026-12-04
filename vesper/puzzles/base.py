"""Contrato dos enigmas e utilitários de desenho compartilhados.

A dificuldade é declarada no enigma mas fica escondida do jogador até ele
resolver -- ele clica sem saber no que está se metendo, que é exatamente a
tensão que queremos.
"""
from __future__ import annotations

import math

import pygame

from ..config import CORES
from ..core import assets

DIFICULDADES = ("facil", "medio", "dificil", "pesadelo")


class Enigma:
    """Base de todos os mecanismos.

    Subclasses implementam `evento`, `atualizar` e `desenhar`, recebendo
    sempre a `área` útil (um Rect já posicionado pelo hospedeiro).
    """

    titulo = "MECANISMO"
    subtitulo = ""
    dificuldade = "medio"
    instrucao = ""
    dica = "Não há nada óbvio aqui."
    tamanho = (980, 560)
    permite_sair = True

    def __init__(self, app, estado) -> None:
        self.app = app
        self.estado = estado
        self.host = None
        self.resolvido = False
        self.erros = 0
        self.tempo = 0.0
        self.mensagem = ""
        self.mensagem_t = 0.0
        self.mensagem_cor = CORES["osso"]

    # ciclo de vida ------------------------------------------------------- #
    def entrar(self) -> None:
        pass

    def evento(self, ev: pygame.event.Event, area: pygame.Rect) -> None:
        pass

    def atualizar(self, dt: float, area: pygame.Rect) -> None:
        self.tempo += dt
        if self.mensagem_t > 0:
            self.mensagem_t = max(0.0, self.mensagem_t - dt)

    def desenhar(self, tela: pygame.Surface, area: pygame.Rect) -> None:
        pass

    # feedback ------------------------------------------------------------ #
    def avisar(self, texto: str, cor=None, dur: float = 2.6) -> None:
        self.mensagem = texto
        self.mensagem_t = dur
        self.mensagem_cor = cor or CORES["osso"]

    def acertar(self) -> None:
        if self.resolvido:
            return
        self.resolvido = True
        if self.host:
            self.host.ao_resolver()

    def errar(self, texto: str = "") -> None:
        self.erros += 1
        if texto:
            self.avisar(texto, CORES["alerta"])
        if self.host:
            self.host.ao_errar()

    def cursor_em(self, pos, area: pygame.Rect) -> str:
        """Permite ao enigma trocar o cursor conforme o que está sob o mouse."""
        return "seta"


# --------------------------------------------------------------------------- #
# utilitários de desenho reaproveitados pelos enigmas
# --------------------------------------------------------------------------- #
def visor(alvo: pygame.Surface, rect: pygame.Rect, texto: str,
          cor=None, tamanho: int | None = None, alinhamento: str = "centro",
          piscando: bool = False, tempo: float = 0.0) -> None:
    """Display de sete segmentos estilizado (fundo fosco + texto brilhante)."""
    cor = cor or CORES["vesper"]
    fundo = pygame.Surface(rect.size, pygame.SRCALPHA)
    fundo.fill((6, 12, 12, 235))
    alvo.blit(fundo, rect.topleft)
    pygame.draw.rect(alvo, CORES["aco"], rect, 2)

    # reflexo diagonal do vidro
    reflexo = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.polygon(reflexo, (255, 255, 255, 12),
                        [(0, rect.h), (rect.w * 0.42, 0),
                         (rect.w * 0.62, 0), (rect.w * 0.2, rect.h)])
    alvo.blit(reflexo, rect.topleft)

    if piscando and math.sin(tempo * 6.0) < -0.2:
        return

    tam = tamanho or int(rect.h * 0.58)
    f = assets.fonte("mono", tam)
    img = f.render(texto, True, cor)
    if alinhamento == "centro":
        x = rect.centerx - img.get_width() // 2
    elif alinhamento == "dir":
        x = rect.right - img.get_width() - 14
    else:
        x = rect.x + 14
    y = rect.centery - img.get_height() // 2

    from ..ui.widgets import texto_brilhante
    texto_brilhante(alvo, img, (x, y), 0.7, 2)


def tecla(alvo: pygame.Surface, rect: pygame.Rect, rotulo: str,
          pressionada: bool = False, hover: bool = False,
          cor=None, tamanho: int | None = None) -> None:
    """Botão físico com chanfro -- usado em teclados e painéis."""
    cor = cor or CORES["osso"]
    base = CORES["aco"] if not pressionada else CORES["tinta"]
    desloc = 2 if pressionada else 0

    sombra = pygame.Rect(rect.x + 3, rect.y + 4, rect.w, rect.h)
    s = pygame.Surface(sombra.size, pygame.SRCALPHA)
    s.fill((0, 0, 0, 140))
    alvo.blit(s, sombra.topleft)

    corpo = pygame.Rect(rect.x, rect.y + desloc, rect.w, rect.h)
    pygame.draw.rect(alvo, base, corpo, border_radius=3)
    topo = pygame.Rect(corpo.x + 2, corpo.y + 2, corpo.w - 4, corpo.h // 3)
    luz = pygame.Surface(topo.size, pygame.SRCALPHA)
    luz.fill((255, 255, 255, 14 if not pressionada else 6))
    alvo.blit(luz, topo.topleft)
    pygame.draw.rect(alvo, CORES["ambar"] if hover else CORES["bruma"],
                     corpo, 1, border_radius=3)

    f = assets.fonte("mono", tamanho or int(rect.h * 0.5))
    img = f.render(rotulo, True, CORES["ambar"] if hover else cor)
    alvo.blit(img, (corpo.centerx - img.get_width() // 2,
                    corpo.centery - img.get_height() // 2))


def placa(alvo: pygame.Surface, rect: pygame.Rect, titulo: str = "") -> None:
    """Chapa metálica com parafusos, moldura padrão dos mecanismos."""
    pygame.draw.rect(alvo, (24, 29, 35), rect, border_radius=4)
    grad = pygame.Surface(rect.size, pygame.SRCALPHA)
    for i in range(rect.h):
        a = int(18 * (1 - i / max(1, rect.h)))
        pygame.draw.line(grad, (255, 255, 255, a), (0, i), (rect.w, i))
    alvo.blit(grad, rect.topleft)
    pygame.draw.rect(alvo, CORES["bruma"], rect, 1, border_radius=4)

    for px, py in ((rect.x + 10, rect.y + 10), (rect.right - 10, rect.y + 10),
                   (rect.x + 10, rect.bottom - 10),
                   (rect.right - 10, rect.bottom - 10)):
        pygame.draw.circle(alvo, (46, 54, 63), (px, py), 4)
        pygame.draw.circle(alvo, (14, 18, 22), (px, py), 4, 1)
        pygame.draw.line(alvo, (14, 18, 22), (px - 2, py), (px + 2, py), 1)

    if titulo:
        f = assets.fonte("mono", 14)
        img = f.render(titulo.upper(), True, CORES["cinza"])
        alvo.blit(img, (rect.centerx - img.get_width() // 2, rect.y + 6))


def fio(alvo: pygame.Surface, p1, p2, cor, espessura: int = 5,
        barriga: float = 0.0) -> None:
    """Cabo com catenária suave, bem mais orgânico que uma reta."""
    if barriga <= 0:
        pygame.draw.line(alvo, cor, p1, p2, espessura)
        return
    pontos = []
    for i in range(19):
        t = i / 18
        x = p1[0] + (p2[0] - p1[0]) * t
        y = p1[1] + (p2[1] - p1[1]) * t + math.sin(math.pi * t) * barriga
        pontos.append((x, y))
    pygame.draw.lines(alvo, (0, 0, 0), False,
                      [(x + 2, y + 3) for x, y in pontos], espessura)
    pygame.draw.lines(alvo, cor, False, pontos, espessura)


def led(alvo: pygame.Surface, centro, raio: int, aceso: bool, cor=None) -> None:
    cor = cor or CORES["vesper"]
    if aceso:
        # intensidade pre-multiplicada sobre preto, para o BLEND_ADD somar
        # só o halo e não um disco sólido
        halo = pygame.Surface((raio * 6, raio * 6))
        halo.fill((0, 0, 0))
        for i in range(4, 0, -1):
            f = 26 / 255.0
            pygame.draw.circle(halo, (int(cor[0] * f), int(cor[1] * f),
                                      int(cor[2] * f)),
                               (raio * 3, raio * 3), raio * i)
        alvo.blit(halo, (centro[0] - raio * 3, centro[1] - raio * 3),
                  special_flags=pygame.BLEND_ADD)
        pygame.draw.circle(alvo, cor, centro, raio)
    else:
        escura = tuple(c // 5 for c in cor)
        pygame.draw.circle(alvo, escura, centro, raio)
    pygame.draw.circle(alvo, CORES["tinta"], centro, raio, 1)
