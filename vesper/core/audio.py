"""Trilha e efeitos.

Nada de assets externos obrigatórios: na primeira execução sintetizamos os
WAVs em `assets/sons/gerados/` usando apenas a biblioteca padrão. Um arquivo
com o mesmo nome solto em `assets/sons/` tem prioridade e substitui o som
sintetizado.

Quando o jogo roda empacotado, a síntese vai para a pasta gravável ao lado
do executável -- nunca para dentro do pacote, que é somente leitura.
"""
from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

import pygame

from ..config import SONS, SONS_EXTERNOS

TAXA = 22050
# onde os WAVs sintetizados são gravados (sempre uma pasta com escrita)
GERADOS = SONS_EXTERNOS / "gerados"
# ordem de busca: substituicoes do usuário primeiro, embutidos por último
PASTAS_SOM = (SONS_EXTERNOS, SONS, GERADOS, SONS / "gerados")


# --------------------------------------------------------------------------- #
# síntese
# --------------------------------------------------------------------------- #
def _env(i: int, n: int, ataque: float = 0.01, decaimento: float = 0.6) -> float:
    """Envelope ataque/decaimento simples, 0..1."""
    if n <= 1:
        return 0.0
    t = i / n
    a = max(1e-4, ataque)
    if t < a:
        return t / a
    d = (t - a) / max(1e-4, 1.0 - a)
    return math.exp(-d / max(1e-3, decaimento))


def _escrever(caminho: Path, amostras: list[float], volume: float = 0.8) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    pico = max((abs(v) for v in amostras), default=1.0) or 1.0
    ganho = volume / pico
    quadros = b"".join(
        struct.pack("<h", max(-32767, min(32767, int(v * ganho * 32767))))
        for v in amostras
    )
    with wave.open(str(caminho), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(quadros)


def _tom(freq: float, dur: float, ataque=0.01, decaimento=0.5,
         forma: str = "seno", detune: float = 0.0) -> list[float]:
    n = int(TAXA * dur)
    out = []
    fase = 0.0
    for i in range(n):
        f = freq * (1.0 + detune * i / max(1, n))
        fase += 2 * math.pi * f / TAXA
        if forma == "seno":
            v = math.sin(fase)
        elif forma == "triangulo":
            v = 2 / math.pi * math.asin(math.sin(fase))
        elif forma == "quadrada":
            v = 1.0 if math.sin(fase) >= 0 else -1.0
        else:  # dente de serra
            v = 2 * ((fase / (2 * math.pi)) % 1.0) - 1.0
        out.append(v * _env(i, n, ataque, decaimento))
    return out


def _ruido(dur: float, ataque=0.01, decaimento=0.5, corte: float = 0.25,
           semente: int = 1) -> list[float]:
    """Ruído branco passado por um filtro passa-baixa de um polo."""
    rnd = random.Random(semente)
    n = int(TAXA * dur)
    out = []
    ultimo = 0.0
    for i in range(n):
        bruto = rnd.uniform(-1, 1)
        ultimo += corte * (bruto - ultimo)
        out.append(ultimo * _env(i, n, ataque, decaimento))
    return out


def _somar(*trilhas: list[float]) -> list[float]:
    n = max((len(t) for t in trilhas), default=0)
    out = [0.0] * n
    for t in trilhas:
        for i, v in enumerate(t):
            out[i] += v
    return out


def _dep(base: list[float], atraso: float, ganho: float) -> list[float]:
    """Sobrepõe uma cópia atrasada (eco curto)."""
    d = int(TAXA * atraso)
    out = list(base) + [0.0] * d
    for i, v in enumerate(base):
        out[i + d] += v * ganho
    return out


# --------------------------------------------------------------------------- #
# receitas
# --------------------------------------------------------------------------- #
def _drone(dur: float, raiz: float, semente: int) -> list[float]:
    """Colchão grave e contínuo com batimento lento; feito para repetir."""
    n = int(TAXA * dur)
    rnd = random.Random(semente)
    parciais = [(1.0, 0.55), (1.5, 0.18), (2.0, 0.14), (2.99, 0.08), (4.02, 0.05)]
    fases = [rnd.uniform(0, 6.28) for _ in parciais]
    out = []
    for i in range(n):
        t = i / TAXA
        v = 0.0
        for k, (mult, amp) in enumerate(parciais):
            # batimento lento para o som nunca soar estatico
            lfo = 1.0 + 0.004 * math.sin(2 * math.pi * (0.05 + 0.037 * k) * t)
            v += amp * math.sin(2 * math.pi * raiz * mult * lfo * t + fases[k])
        # respiracao geral
        v *= 0.75 + 0.25 * math.sin(2 * math.pi * t / dur)
        # crossfade nas pontas para o loop não estalar
        borda = int(TAXA * 0.35)
        if i < borda:
            v *= i / borda
        elif i > n - borda:
            v *= (n - i) / borda
        out.append(v)
    return out


RECEITAS = {
    "clique": lambda: _somar(_tom(880, 0.05, 0.001, 0.10, "triangulo"),
                             _ruido(0.05, 0.001, 0.06, 0.6, 3)),
    "passar": lambda: _tom(1320, 0.06, 0.004, 0.10, "seno"),
    "tecla": lambda: _somar(_tom(1500, 0.03, 0.001, 0.05, "quadrada"),
                            _ruido(0.03, 0.001, 0.04, 0.8, 7)),
    "acerto": lambda: _dep(_somar(_tom(523.25, 0.55, 0.01, 0.55),
                                  _tom(659.25, 0.55, 0.06, 0.50),
                                  _tom(783.99, 0.60, 0.12, 0.45)), 0.14, 0.35),
    "erro": lambda: _somar(_tom(146.83, 0.45, 0.005, 0.30, "dente"),
                           _tom(138.59, 0.45, 0.005, 0.28, "dente"),
                           _ruido(0.30, 0.002, 0.18, 0.18, 11)),
    "pegar": lambda: _somar(_tom(1046.5, 0.16, 0.002, 0.16, "triangulo"),
                            _tom(1567.98, 0.20, 0.05, 0.14, "seno")),
    "porta": lambda: _somar(_ruido(1.1, 0.18, 0.45, 0.05, 23),
                            _tom(70, 1.1, 0.15, 0.40, "seno", detune=-0.25)),
    "coracao": lambda: _somar(_tom(52, 0.30, 0.004, 0.13, "seno"),
                              [0.0] * int(TAXA * 0.26) + _tom(46, 0.34, 0.004, 0.16, "seno")),
    "sussurro": lambda: _ruido(2.4, 0.45, 0.55, 0.035, 31),
    "impacto": lambda: _somar(_tom(44, 1.5, 0.001, 0.32, "seno", detune=-0.35),
                              _ruido(1.5, 0.001, 0.22, 0.10, 41)),
    "revelar": lambda: _dep(_somar(_tom(392.00, 0.9, 0.20, 0.55),
                                   _tom(587.33, 0.9, 0.35, 0.50)), 0.22, 0.4),
    "amb_medico": lambda: _drone(9.0, 55.0, 5),
    "amb_arquivo": lambda: _drone(9.0, 43.65, 9),
    "amb_subsolo": lambda: _drone(9.0, 36.71, 17),
    "amb_menu": lambda: _drone(9.0, 49.0, 2),
}

AMBIENTES = {"amb_medico", "amb_arquivo", "amb_subsolo", "amb_menu"}


# --------------------------------------------------------------------------- #
# gerenciador
# --------------------------------------------------------------------------- #
class Audio:
    def __init__(self) -> None:
        self.ativo = False
        self.sons: dict[str, pygame.mixer.Sound] = {}
        self.vol_efeitos = 0.7
        self.vol_ambiente = 0.5
        self.mudo = False
        self._canal_amb: pygame.mixer.Channel | None = None
        self._amb_atual: str | None = None
        self._canal_batida: pygame.mixer.Channel | None = None

        try:
            # pygame.init() já pode ter aberto o mixer no formato padrão;
            # reabrimos mono/22 kHz, que e o formato dos WAVs sintetizados.
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(TAXA, -16, 1, 512)
            pygame.mixer.set_num_channels(24)
            self.ativo = True
        except pygame.error:
            return

        self._canal_amb = pygame.mixer.Channel(0)
        self._canal_batida = pygame.mixer.Channel(1)
        self._garantir_arquivos()
        self._carregar()

    # -- geracao / carga -------------------------------------------------- #
    @staticmethod
    def _procurar(nome: str):
        for pasta in PASTAS_SOM:
            caminho = pasta / (nome + ".wav")
            if caminho.exists():
                return caminho
        return None

    def _garantir_arquivos(self) -> None:
        for nome, receita in RECEITAS.items():
            if self._procurar(nome) is not None:
                continue
            try:
                GERADOS.mkdir(parents=True, exist_ok=True)
                vol = 0.55 if nome in AMBIENTES else 0.85
                _escrever(GERADOS / (nome + ".wav"), receita(), vol)
            except Exception:
                pass

    def _carregar(self) -> None:
        for nome in RECEITAS:
            caminho = self._procurar(nome)
            if caminho is None:
                continue
            try:
                self.sons[nome] = pygame.mixer.Sound(str(caminho))
            except pygame.error:
                pass

    # -- reproducao ------------------------------------------------------- #
    def tocar(self, nome: str, volume: float = 1.0) -> None:
        if not self.ativo or self.mudo:
            return
        som = self.sons.get(nome)
        if som is None:
            return
        canal = pygame.mixer.find_channel(True)
        if canal is None:
            return
        canal.set_volume(max(0.0, min(1.0, volume * self.vol_efeitos)))
        canal.play(som)

    def ambiente(self, nome: str | None, fade: int = 900) -> None:
        if not self.ativo or self._canal_amb is None:
            return
        if nome == self._amb_atual:
            return
        self._amb_atual = nome
        self._canal_amb.fadeout(fade)
        if nome is None:
            return
        som = self.sons.get(nome)
        if som is None:
            return
        self._canal_amb.set_volume(0.0 if self.mudo else self.vol_ambiente)
        self._canal_amb.play(som, loops=-1, fade_ms=fade)

    def batida(self, ritmo: float) -> None:
        """Coração acelerado conforme a lucidez cai. `ritmo` 0..1 (0 = parado)."""
        if not self.ativo or self._canal_batida is None or self.mudo:
            return
        som = self.sons.get("coracao")
        if som is None or ritmo <= 0.0:
            return
        if not self._canal_batida.get_busy():
            self._canal_batida.set_volume(min(1.0, 0.25 + 0.55 * ritmo) * self.vol_efeitos)
            self._canal_batida.play(som)

    def alternar_mudo(self) -> bool:
        self.mudo = not self.mudo
        if self._canal_amb is not None:
            self._canal_amb.set_volume(0.0 if self.mudo else self.vol_ambiente)
        return self.mudo

    def parar_tudo(self) -> None:
        if self.ativo:
            pygame.mixer.stop()
            self._amb_atual = None
