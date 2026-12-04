"""Carregamento de imagens/fontes com cache e placeholders procedurais.

Se uma foto ainda não existe, geramos no lugar uma tela de "registro
corrompido" que combina com a estética do jogo. O jogo roda inteiro sem
nenhum asset externo.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import pygame

from ..config import (ALTURA, CORES, FONTES, FONTES_EXTERNAS, IMAGENS,
                      IMAGENS_EXTERNAS, LARGURA)

_cache_img: dict[tuple, pygame.Surface] = {}
_cache_fonte: dict[tuple, pygame.font.Font] = {}
_cache_ruido: dict[tuple, pygame.Surface] = {}

EXTENSOES = (".png", ".jpg", ".jpeg", ".webp", ".bmp")

CANDIDATOS_FONTE = {
    "titulo": ["bahnschrift", "impact", "franklingothicmedium", "arialblack", "dejavusans"],
    "corpo": ["georgia", "constantia", "cambria", "timesnewroman", "dejavuserif"],
    "mono": ["consolas", "cascadiamono", "lucidaconsole", "couriernew", "dejavusansmono"],
    "ui": ["segoeui", "calibri", "tahoma", "arial", "dejavusans"],
}


# --------------------------------------------------------------------------- #
# fontes
# --------------------------------------------------------------------------- #
def fonte(papel: str, tamanho: int, negrito: bool = False) -> pygame.font.Font:
    chave = (papel, tamanho, negrito)
    if chave in _cache_fonte:
        return _cache_fonte[chave]

    f = None
    for pasta in (FONTES_EXTERNAS, FONTES):
        arquivo = pasta / (papel + ".ttf")
        if arquivo.exists():
            f = pygame.font.Font(str(arquivo), tamanho)
            break
    if f is None:
        nomes = ",".join(CANDIDATOS_FONTE.get(papel, ["arial"]))
        f = pygame.font.SysFont(nomes, tamanho, bold=negrito)
    _cache_fonte[chave] = f
    return f


# --------------------------------------------------------------------------- #
# ruído
# --------------------------------------------------------------------------- #
def ruido_suave(largura: int, altura: int, semente: int = 0,
                alfa: int = 26) -> pygame.Surface:
    """Névoa granulada, borrada. Sem cache: usada uma vez por placeholder.

    Guardar superfícies de tela cheia em cache custaria centenas de MB, então
    quem precisa disso todo quadro usa `grao_tile` no lugar.
    """
    rnd = random.Random(semente)
    peq = pygame.Surface((max(2, largura // 6), max(2, altura // 6)), pygame.SRCALPHA)
    for y in range(peq.get_height()):
        for x in range(peq.get_width()):
            v = rnd.randint(0, 255)
            peq.set_at((x, y), (v, v, v, alfa))
    return pygame.transform.smoothscale(peq, (largura, altura))


TAM_GRAO = 256


QUADROS_GRAO = 6


def _grao_base(quadro: int) -> pygame.Surface:
    """Ladrilho de ruído 0..255 construído de uma vez a partir de bytes."""
    chave = ("base", quadro)
    if chave in _cache_ruido:
        return _cache_ruido[chave]
    rnd = random.Random(1000 + quadro * 977)
    dados = rnd.randbytes(TAM_GRAO * TAM_GRAO * 3)
    tile = pygame.image.frombytes(dados, (TAM_GRAO, TAM_GRAO), "RGB").convert()
    _cache_ruido[chave] = tile
    return tile


def grao_tile(semente: int = 0, amplitude: int = 24) -> pygame.Surface:
    """Ladrilho de grão de filme para blit aditivo, repetido pela tela.

    Os valores ficam no RGB (não no alfa) porque BLEND_ADD ignora o alfa.
    A amplitude é quantizada para manter o cache pequeno.
    """
    amplitude = max(6, min(96, (amplitude // 8) * 8))
    quadro = semente % QUADROS_GRAO
    chave = (quadro, amplitude)
    if chave in _cache_ruido:
        return _cache_ruido[chave]
    tile = _grao_base(quadro).copy()
    tile.fill((amplitude, amplitude, amplitude), special_flags=pygame.BLEND_MULT)
    _cache_ruido[chave] = tile
    return tile


# --------------------------------------------------------------------------- #
# imagens
# --------------------------------------------------------------------------- #
def _resolver(caminho: str) -> Path | None:
    """Procura primeiro nas imagens externas, depois nas embutidas.

    A ordem importa: quem recebe o jogo empacotado pode soltar as fotos numa
    pasta `assets/imagens/` ao lado do executável e elas passam na frente das
    que vieram no pacote, sem reempacotar nada.
    """
    for base in (IMAGENS_EXTERNAS, IMAGENS):
        p = base / caminho
        if p.exists() and p.is_file():
            return p
        for ext in EXTENSOES:
            alt = p.with_suffix(ext)
            if alt.exists():
                return alt
    return None


def existe(caminho: str) -> bool:
    return _resolver(caminho) is not None


def imagem(caminho: str, tamanho: tuple[int, int] | None = None,
           rotulo: str | None = None, cartela: bool = True) -> pygame.Surface:
    """Devolve a imagem em assets/imagens/<caminho>; se faltar, um placeholder.

    `cartela=False` gera um placeholder liso, sem a ficha central de "registro
    indisponível" -- use nos fundos que já têm título grande por cima.
    """
    chave = (caminho, tamanho, cartela)
    if chave in _cache_img:
        return _cache_img[chave]

    arquivo = _resolver(caminho)
    surf = None
    if arquivo is not None:
        try:
            surf = pygame.image.load(str(arquivo)).convert_alpha()
            if tamanho:
                surf = cobrir(surf, tamanho)
        except pygame.error:
            surf = None
    if surf is None:
        surf = placeholder(caminho, tamanho or (LARGURA, ALTURA), rotulo,
                           cartela)

    _cache_img[chave] = surf
    return surf


def cobrir(surf: pygame.Surface, tamanho: tuple[int, int]) -> pygame.Surface:
    """Escala preservando proporção e cortando o excedente (estilo CSS cover)."""
    lw, lh = tamanho
    sw, sh = surf.get_size()
    if sw == 0 or sh == 0:
        return pygame.Surface(tamanho, pygame.SRCALPHA)
    escala = max(lw / sw, lh / sh)
    novo = (max(1, int(sw * escala + 0.5)), max(1, int(sh * escala + 0.5)))
    escalada = pygame.transform.smoothscale(surf, novo)
    destino = pygame.Surface(tamanho, pygame.SRCALPHA)
    destino.blit(escalada, ((lw - novo[0]) // 2, (lh - novo[1]) // 2))
    return destino


def conter(surf: pygame.Surface, tamanho: tuple[int, int]) -> pygame.Surface:
    """Escala para caber inteira dentro de `tamanho` (estilo CSS contain)."""
    lw, lh = tamanho
    sw, sh = surf.get_size()
    if sw == 0 or sh == 0:
        return surf
    escala = min(lw / sw, lh / sh)
    novo = (max(1, int(sw * escala)), max(1, int(sh * escala)))
    return pygame.transform.smoothscale(surf, novo)


# --------------------------------------------------------------------------- #
# placeholder procedural
# --------------------------------------------------------------------------- #
def placeholder(caminho: str, tamanho: tuple[int, int],
                rotulo: str | None = None,
                cartela: bool = True) -> pygame.Surface:
    """Tela de 'registro corrompido' -- propositalmente diegética."""
    w, h = tamanho
    semente = abs(hash(caminho)) % 100000
    rnd = random.Random(semente)
    surf = pygame.Surface((w, h)).convert()

    base = [CORES["vazio"], CORES["tinta"], CORES["aco"]][semente % 3]
    desvio = rnd.choice([(0, 0, 0), (6, 2, 0), (0, 3, 8), (4, 0, 6)])
    base = tuple(min(255, c + d) for c, d in zip(base, desvio))
    surf.fill(base)

    # foco de luz radial, como uma lampada fraca na sala
    fx = rnd.uniform(0.25, 0.75)
    fy = rnd.uniform(0.20, 0.55)
    luz = pygame.Surface((w, h), pygame.SRCALPHA)
    passos = 26
    raio_max = int(max(w, h) * 0.78)
    for i in range(passos, 0, -1):
        t = i / passos
        alfa = int(16 * (1 - t) ** 1.6)
        if alfa <= 0:
            continue
        cor = (CORES["bruma"][0] + 24, CORES["bruma"][1] + 20,
               CORES["bruma"][2] + 14, alfa)
        pygame.draw.circle(luz, cor, (int(w * fx), int(h * fy)), int(raio_max * t))
    surf.blit(luz, (0, 0))

    # grade técnica sutil
    grade = pygame.Surface((w, h), pygame.SRCALPHA)
    passo = max(28, w // 44)
    for x in range(0, w, passo):
        pygame.draw.line(grade, CORES["bruma"] + (26,), (x, 0), (x, h))
    for y in range(0, h, passo):
        pygame.draw.line(grade, CORES["bruma"] + (26,), (0, y), (w, y))
    surf.blit(grade, (0, 0))

    # faixas horizontais de perda de sinal
    for _ in range(rnd.randint(3, 6)):
        fy2 = rnd.randint(0, max(1, h - 1))
        fh = rnd.randint(2, max(3, h // 90))
        faixa = pygame.Surface((w, fh), pygame.SRCALPHA)
        faixa.fill(CORES["osso"] + (rnd.randint(8, 22),))
        surf.blit(faixa, (rnd.randint(-30, 30), fy2))

    surf.blit(ruido_suave(w, h, semente, 26), (0, 0))

    if cartela and w > 380 and h > 220:
        _cartela(surf, caminho, rotulo, semente)

    aplicar_vinheta(surf, 200)
    return surf


def _cartela(surf: pygame.Surface, caminho: str, rotulo: str | None,
             semente: int) -> None:
    w, h = surf.get_size()
    cw, ch = int(w * 0.62), int(h * 0.34)
    cx, cy = (w - cw) // 2, (h - ch) // 2

    painel = pygame.Surface((cw, ch), pygame.SRCALPHA)
    painel.fill(CORES["vazio"] + (168,))
    surf.blit(painel, (cx, cy))
    pygame.draw.rect(surf, CORES["bruma"], (cx, cy, cw, ch), 1)

    b = max(14, cw // 26)
    cantos = ((cx, cy, 1, 1), (cx + cw, cy, -1, 1),
              (cx, cy + ch, 1, -1), (cx + cw, cy + ch, -1, -1))
    for ex, ey, dx, dy in cantos:
        pygame.draw.line(surf, CORES["ambar"], (ex, ey), (ex + b * dx, ey), 2)
        pygame.draw.line(surf, CORES["ambar"], (ex, ey), (ex, ey + b * dy), 2)

    f_tit = fonte("mono", max(15, ch // 9))
    f_sub = fonte("mono", max(12, ch // 13))

    t1 = f_tit.render("REGISTRO VISUAL INDISPONÍVEL", True, CORES["ambar"])
    surf.blit(t1, (cx + (cw - t1.get_width()) // 2, cy + int(ch * 0.20)))

    t2 = f_sub.render(rotulo or caminho, True, CORES["osso"])
    surf.blit(t2, (cx + (cw - t2.get_width()) // 2, cy + int(ch * 0.44)))

    t3 = f_sub.render("assets/imagens/" + caminho, True, CORES["cinza"])
    surf.blit(t3, (cx + (cw - t3.get_width()) // 2, cy + int(ch * 0.60)))

    t4 = f_sub.render("VSP-%04d" % (semente % 9973), True, CORES["bruma"])
    surf.blit(t4, (cx + cw - t4.get_width() - 12, cy + ch - t4.get_height() - 8))


# --------------------------------------------------------------------------- #
# vinheta reaproveitavel
# --------------------------------------------------------------------------- #
_cache_vinheta: dict[tuple, pygame.Surface] = {}
APERTOS = (0.0, 0.25, 0.5, 0.75)


def vinheta(w: int, h: int, aperto: float = 0.0) -> pygame.Surface:
    """Máscara radial em força total. `aperto` fecha o círculo (lucidez baixa).

    Devolve sempre alfa cheio; module com `set_alpha` em vez de gerar uma
    superfície nova por intensidade -- cada uma custa ~5 MB.
    """
    aperto = min(APERTOS, key=lambda a: abs(a - aperto))
    chave = (w, h, aperto)
    if chave in _cache_vinheta:
        return _cache_vinheta[chave]

    peq_w = 160
    peq_h = max(2, int(160 * h / max(1, w)))
    peq = pygame.Surface((peq_w, peq_h), pygame.SRCALPHA)
    cx, cy = peq_w / 2, peq_h / 2
    maxd = math.hypot(cx, cy)
    interno = 0.42 - 0.30 * aperto
    for y in range(peq_h):
        for x in range(peq_w):
            d = math.hypot(x - cx, y - cy) / maxd
            t = (d - interno) / max(0.01, 1.0 - interno)
            t = max(0.0, min(1.0, t))
            peq.set_at((x, y), (0, 0, 0, int(255 * (t ** 1.7))))
    grande = pygame.transform.smoothscale(peq, (w, h))
    _cache_vinheta[chave] = grande
    return grande


def aplicar_vinheta(alvo: pygame.Surface, forca: int = 230,
                    aperto: float = 0.0) -> None:
    if forca <= 0:
        return
    mascara = vinheta(alvo.get_width(), alvo.get_height(), aperto)
    mascara.set_alpha(max(0, min(255, forca)))
    alvo.blit(mascara, (0, 0))


def limpar_cache() -> None:
    _cache_img.clear()
