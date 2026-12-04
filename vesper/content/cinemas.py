"""Sequências cinemáticas.

Só uma, e curta: a passagem pela catraca. Numa sessão de estande, cada
segundo de cutscene é um segundo a mais de fila.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Quadro:
    """Um beat da cinemática. `efeito` dispara o pós-processamento."""
    texto: str
    quem: str | None = None
    imagem: str | None = None
    efeito: str = ""              # tremor | surto | flash | impacto
    ambiente: str | None = None
    lento: bool = False


SAIDA = [
    Quadro("O braço da catraca gira uma vez e trava atrás de você.",
           imagem="cenarios/saida.jpeg", ambiente="amb_subsolo",
           efeito="impacto"),
    Quadro("As portas de vidro cedem sozinhas. Entra ar quente, barulho de "
           "conversa, sol.",
           imagem="cenarios/saida.jpeg"),
    Quadro("Obrigado por retornar. Sua permanência foi longa.",
           quem="VESPER", efeito="tremor"),
    Quadro("Você dá três passos para fora e se vira para olhar o prédio.",
           lento=True, efeito="surto"),
]


CINEMAS = {
    "saida": SAIDA,
}


def cinema(ident: str) -> list[Quadro]:
    return CINEMAS[ident]
