"""Composição de texto: quebra de linha, parágrafos e máquina de escrever."""
from __future__ import annotations

import pygame

_cache_quebra: dict[tuple, list[str]] = {}


def quebrar(texto: str, fonte: pygame.font.Font, largura: int) -> list[str]:
    """Quebra `texto` em linhas que cabem em `largura`. Respeita \\n."""
    chave = (texto, id(fonte), largura)
    memo = _cache_quebra.get(chave)
    if memo is not None:
        return memo

    linhas: list[str] = []
    for bruta in texto.split("\n"):
        if not bruta.strip():
            linhas.append("")
            continue
        atual = ""
        for palavra in bruta.split(" "):
            teste = palavra if not atual else atual + " " + palavra
            if fonte.size(teste)[0] <= largura or not atual:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        linhas.append(atual)

    if len(_cache_quebra) > 900:
        _cache_quebra.clear()
    _cache_quebra[chave] = linhas
    return linhas


def altura_paragrafo(texto: str, fonte: pygame.font.Font, largura: int,
                     entrelinha: float = 1.42) -> int:
    return int(len(quebrar(texto, fonte, largura)) * fonte.get_height() * entrelinha)


def desenhar_paragrafo(alvo: pygame.Surface, texto: str, fonte: pygame.font.Font,
                       cor, x: int, y: int, largura: int,
                       entrelinha: float = 1.42, alinhamento: str = "esq",
                       alfa: int = 255, sombra: bool = True,
                       limite_chars: int | None = None) -> int:
    """Desenha um parágrafo e devolve a altura ocupada.

    `limite_chars` permite revelar só os N primeiros caracteres (efeito
    máquina de escrever) sem reprocessar a quebra de linha.
    """
    linhas = quebrar(texto, fonte, largura)
    passo = int(fonte.get_height() * entrelinha)
    cy = y
    consumidos = 0

    for linha in linhas:
        if limite_chars is not None:
            restante = limite_chars - consumidos
            if restante <= 0:
                break
            visivel = linha[:restante]
            consumidos += len(linha) + 1
        else:
            visivel = linha

        if visivel:
            img = fonte.render(visivel, True, cor)
            if alfa < 255:
                img.set_alpha(alfa)
            if alinhamento == "centro":
                px = x + (largura - img.get_width()) // 2
            elif alinhamento == "dir":
                px = x + largura - img.get_width()
            else:
                px = x
            if sombra:
                som = fonte.render(visivel, True, (0, 0, 0))
                som.set_alpha(int(alfa * 0.55))
                alvo.blit(som, (px + 2, cy + 2))
            alvo.blit(img, (px, cy))
        cy += passo

    return cy - y


def contar_chars(texto: str, fonte: pygame.font.Font, largura: int) -> int:
    """Total de caracteres considerando as quebras (para a máquina de escrever)."""
    linhas = quebrar(texto, fonte, largura)
    return sum(len(ln) + 1 for ln in linhas)


class Maquina:
    """Revela um texto caractere a caractere e avisa quando emitir um blip."""

    def __init__(self, texto: str = "", velocidade: float = 46.0) -> None:
        self.texto = texto
        self.velocidade = velocidade
        self.progresso = 0.0
        self.total = len(texto)
        self._blips = 0

    def definir(self, texto: str, velocidade: float | None = None) -> None:
        self.texto = texto
        self.total = len(texto)
        self.progresso = 0.0
        self._blips = 0
        if velocidade is not None:
            self.velocidade = velocidade

    def atualizar(self, dt: float) -> int:
        """Avança e devolve quantos blips de som tocar neste quadro."""
        if self.completo:
            return 0
        self.progresso = min(self.total, self.progresso + self.velocidade * dt)
        alvo = int(self.progresso) // 3
        blips = max(0, alvo - self._blips)
        self._blips = alvo
        return min(blips, 2)

    def pular(self) -> None:
        self.progresso = float(self.total)

    @property
    def completo(self) -> bool:
        return self.progresso >= self.total

    @property
    def revelados(self) -> int:
        return int(self.progresso)
