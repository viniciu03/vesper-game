"""Contrato base de uma cena."""
from __future__ import annotations

import pygame


class Cena:
    """Unidade de tela. O app mantém uma pilha delas.

    Se `desenha_abaixo` for True, a cena imediatamente inferior continua
    sendo desenhada (usado pelos enigmas, que aparecem sobre a sala).
    """

    desenha_abaixo = False
    atualiza_abaixo = False
    ambiente: str | None = None
    cursor = "seta"

    def __init__(self, app) -> None:
        self.app = app
        self.tempo = 0.0

    # ciclo de vida ------------------------------------------------------- #
    def entrar(self) -> None:
        pass

    def sair(self) -> None:
        pass

    def retomar(self) -> None:
        """Chamada quando uma cena empilhada acima é removida."""
        pass

    # laco ---------------------------------------------------------------- #
    def evento(self, ev: pygame.event.Event) -> None:
        pass

    def atualizar(self, dt: float) -> None:
        self.tempo += dt

    def desenhar(self, tela: pygame.Surface) -> None:
        pass

    # apresentação -------------------------------------------------------- #
    def intensidade(self) -> float:
        """Quanto de distorção aplicar. Por padrão segue a lucidez."""
        return self.app.estado.intensidade()
