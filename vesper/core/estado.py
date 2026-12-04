"""Estado da partida, perfil persistente e serialização.

Uma partida do VESPER é curta: o jogador escolhe um dos cinco cenários,
passa por ele, pelo corredor e pela saída. O estado guarda só o necessário
para isso -- e os melhores tempos, que ficam entre partidas para virar
disputa no estande.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

from ..config import (LIMIAR_ESTAVEL, LIMIAR_FRATURADO, LIMIAR_TENSO,
                      LUCIDEZ_MAX, SAVES)

ARQ_PARTIDA = SAVES / "partida.json"
ARQ_PERFIL = SAVES / "perfil.json"


@dataclass
class RegistroEnigma:
    """O que aconteceu em um enigma -- alimenta o relatório final."""
    enigma: str
    dificuldade: str
    erros: int
    segundos: float
    usou_dica: bool


@dataclass
class Estado:
    """Tudo que descreve uma partida em andamento."""
    cenario: int = 1                       # qual das 5 salas foi escolhida
    sala: str = "cenario_1"
    fase: int = 1                          # 1 sala, 2 corredor, 3 saída
    lucidez: float = LUCIDEZ_MAX
    pistas: list[str] = field(default_factory=list)
    flags: set[str] = field(default_factory=set)
    resolvidos: set[str] = field(default_factory=set)
    visitadas: set[str] = field(default_factory=set)
    lidos: set[str] = field(default_factory=set)
    registros: list[RegistroEnigma] = field(default_factory=list)
    inicio: float = field(default_factory=time.time)
    decorrido: float = 0.0
    final: str | None = None

    # -- consultas --------------------------------------------------------- #
    def tem_flag(self, flag: str) -> bool:
        return flag in self.flags

    def resolveu(self, enigma: str) -> bool:
        return enigma in self.resolvidos

    def estagio(self) -> str:
        """Degradação mental -- dirige toda a apresentação visual."""
        if self.lucidez >= LIMIAR_ESTAVEL:
            return "estavel"
        if self.lucidez >= LIMIAR_TENSO:
            return "tenso"
        if self.lucidez >= LIMIAR_FRATURADO:
            return "fraturado"
        return "colapso"

    def intensidade(self) -> float:
        """0.0 (lúcido) .. 1.0 (colapso). Multiplicador dos efeitos visuais."""
        return max(0.0, min(1.0, 1.0 - self.lucidez / LUCIDEZ_MAX))

    def erros_totais(self) -> int:
        return sum(r.erros for r in self.registros)

    # -- mutacoes ---------------------------------------------------------- #
    def ajustar_lucidez(self, delta: float) -> float:
        antes = self.lucidez
        self.lucidez = max(0.0, min(LUCIDEZ_MAX, self.lucidez + delta))
        return self.lucidez - antes

    def anotar_pista(self, texto: str) -> bool:
        """Guarda uma pista. Devolve False se já tinha sido encontrada."""
        if not texto or texto in self.pistas:
            return False
        self.pistas.append(texto)
        return True

    # -- serialização ------------------------------------------------------ #
    def para_dict(self) -> dict:
        return {
            "cenario": self.cenario,
            "sala": self.sala,
            "fase": self.fase,
            "lucidez": self.lucidez,
            "pistas": list(self.pistas),
            "flags": sorted(self.flags),
            "resolvidos": sorted(self.resolvidos),
            "visitadas": sorted(self.visitadas),
            "lidos": sorted(self.lidos),
            "registros": [vars(r) for r in self.registros],
            "decorrido": self.decorrido,
        }

    @classmethod
    def de_dict(cls, d: dict) -> "Estado":
        e = cls()
        e.cenario = int(d.get("cenario", 1))
        e.sala = d.get("sala", "cenario_1")
        e.fase = int(d.get("fase", 1))
        e.lucidez = float(d.get("lucidez", LUCIDEZ_MAX))
        e.pistas = list(d.get("pistas", []))
        e.flags = set(d.get("flags", []))
        e.resolvidos = set(d.get("resolvidos", []))
        e.visitadas = set(d.get("visitadas", []))
        e.lidos = set(d.get("lidos", []))
        e.registros = [RegistroEnigma(**r) for r in d.get("registros", [])]
        e.decorrido = float(d.get("decorrido", 0.0))
        return e


# --------------------------------------------------------------------------- #
# perfil (persiste entre partidas)
# --------------------------------------------------------------------------- #
@dataclass
class Perfil:
    # melhor desempenho por cenário: {"1": {"tempo":..., "lucidez":...}}
    melhores: dict[str, dict] = field(default_factory=dict)
    concluidos: int = 0

    def registrar(self, cenario: int, tempo: float, lucidez: float,
                  erros: int) -> bool:
        """Grava uma conclusão. Devolve True se for um novo recorde."""
        chave = str(cenario)
        anterior = self.melhores.get(chave)
        recorde = anterior is None or tempo < anterior.get("tempo", 1e9)
        if recorde:
            self.melhores[chave] = {"tempo": tempo, "lucidez": lucidez,
                                    "erros": erros}
        self.concluidos += 1
        return recorde

    def melhor_de(self, cenario: int) -> dict | None:
        return self.melhores.get(str(cenario))

    def para_dict(self) -> dict:
        return {"melhores": self.melhores, "concluidos": self.concluidos}

    @classmethod
    def de_dict(cls, d: dict) -> "Perfil":
        p = cls()
        p.melhores = dict(d.get("melhores", {}))
        p.concluidos = int(d.get("concluidos", 0))
        return p


# --------------------------------------------------------------------------- #
# disco
# --------------------------------------------------------------------------- #
def _ler(caminho) -> dict | None:
    try:
        with open(caminho, "r", encoding="utf-8") as fp:
            return json.load(fp)
    except (OSError, ValueError):
        return None


def _gravar(caminho, dados: dict) -> None:
    try:
        SAVES.mkdir(parents=True, exist_ok=True)
        tmp = caminho.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as fp:
            json.dump(dados, fp, ensure_ascii=False, indent=1)
        tmp.replace(caminho)
    except OSError:
        pass


def salvar_partida(estado: Estado) -> None:
    _gravar(ARQ_PARTIDA, estado.para_dict())


def carregar_partida() -> Estado | None:
    d = _ler(ARQ_PARTIDA)
    return Estado.de_dict(d) if d else None


def existe_partida() -> bool:
    return ARQ_PARTIDA.exists()


def apagar_partida() -> None:
    try:
        ARQ_PARTIDA.unlink()
    except OSError:
        pass


def salvar_perfil(perfil: Perfil) -> None:
    _gravar(ARQ_PERFIL, perfil.para_dict())


def carregar_perfil() -> Perfil:
    d = _ler(ARQ_PERFIL)
    return Perfil.de_dict(d) if d else Perfil()
