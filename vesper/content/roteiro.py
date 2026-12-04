"""Mini-linguagem de roteiro: condições, ações, hotspots e ambientes.

Todo o conteúdo do jogo é declarado com estas peças. A cena de ambiente
apenas interpreta o que estiver aqui, então adicionar conteúdo novo nunca
exige mexer no motor.

As ações são enfileiradas: uma ação que precisa de resposta do jogador
(um texto para ler, um enigma a resolver) bloqueia a fila até ser
concluída.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


# =========================================================================== #
# condições
# =========================================================================== #
class Cond:
    def ok(self, e) -> bool:
        raise NotImplementedError

    def __and__(self, outra: "Cond") -> "Cond":
        return E(self, outra)

    def __or__(self, outra: "Cond") -> "Cond":
        return Ou(self, outra)

    def __invert__(self) -> "Cond":
        return Nao(self)


class Sempre(Cond):
    def ok(self, e) -> bool:
        return True


class Nunca(Cond):
    def ok(self, e) -> bool:
        return False


@dataclass
class TemFlag(Cond):
    flag: str

    def ok(self, e) -> bool:
        return e.tem_flag(self.flag)


@dataclass
class Resolveu(Cond):
    enigma: str

    def ok(self, e) -> bool:
        return e.resolveu(self.enigma)


@dataclass
class Visitou(Cond):
    sala: str

    def ok(self, e) -> bool:
        return self.sala in e.visitadas


@dataclass
class LucidezAbaixo(Cond):
    valor: float

    def ok(self, e) -> bool:
        return e.lucidez < self.valor


@dataclass
class ContagemPistas(Cond):
    minimo: int

    def ok(self, e) -> bool:
        return len(e.pistas) >= self.minimo


class E(Cond):
    def __init__(self, *conds: Cond) -> None:
        self.conds = conds

    def ok(self, e) -> bool:
        return all(c.ok(e) for c in self.conds)


class Ou(Cond):
    def __init__(self, *conds: Cond) -> None:
        self.conds = conds

    def ok(self, e) -> bool:
        return any(c.ok(e) for c in self.conds)


@dataclass
class Nao(Cond):
    cond: Cond

    def ok(self, e) -> bool:
        return not self.cond.ok(e)


@dataclass
class Custom(Cond):
    """Escape hatch para regras que não valem uma classe própria."""
    fn: Callable[[object], bool]

    def ok(self, e) -> bool:
        return bool(self.fn(e))


# =========================================================================== #
# ações
# =========================================================================== #
class Acao:
    """Uma ação devolve True se já terminou, False se bloqueou a fila."""

    def executar(self, ctx) -> bool:
        raise NotImplementedError


@dataclass
class Narrar(Acao):
    """Texto do narrador/pensamento. Bloqueia até o jogador avançar."""
    texto: str
    quem: str | None = None
    lento: bool = False

    def executar(self, ctx) -> bool:
        ctx.mostrar_texto(self.texto, self.quem, lento=self.lento)
        return False


@dataclass
class Dizer(Acao):
    """Fala atribuída a um personagem (quase sempre o VESPER)."""
    quem: str
    texto: str

    def executar(self, ctx) -> bool:
        ctx.mostrar_texto(self.texto, self.quem)
        return False


@dataclass
class Examinar(Acao):
    """Olhar um objeto. Se trouxer `pista`, ela vai para o bloco de notas.

    E o elo central do design: os objetos do cenário não são decoração, são
    as três partes da charada que tranca a porta.
    """
    texto: str
    pista: str = ""

    def executar(self, ctx) -> bool:
        nova = bool(self.pista) and ctx.estado.anotar_pista(self.pista)
        ctx.mostrar_texto(self.texto, None, pista=self.pista if nova else "")
        return False


@dataclass
class Enigma(Acao):
    """Abre um enigma. A dificuldade fica escondida até a resolução."""
    ident: str
    ao_resolver: Acao | None = None

    def executar(self, ctx) -> bool:
        ctx.abrir_enigma(self.ident, self.ao_resolver)
        return False


@dataclass
class Ir(Acao):
    sala: str
    tipo: str = "fade"

    def executar(self, ctx) -> bool:
        ctx.ir_para_sala(self.sala, self.tipo)
        return False


@dataclass
class Trancado(Acao):
    """Porta que não abre: sacode a tela e mostra o cadeado."""
    texto: str = "Trancada."
    custo: float = 2.0

    def executar(self, ctx) -> bool:
        ctx.porta_trancada(self.texto, self.custo)
        return False


@dataclass
class Marcar(Acao):
    flag: str

    def executar(self, ctx) -> bool:
        ctx.estado.flags.add(self.flag)
        return True


@dataclass
class Lucidez(Acao):
    delta: float
    motivo: str = ""

    def executar(self, ctx) -> bool:
        ctx.aplicar_lucidez(self.delta, self.motivo)
        return True


@dataclass
class Som(Acao):
    nome: str
    volume: float = 1.0

    def executar(self, ctx) -> bool:
        ctx.app.som(self.nome, self.volume)
        return True


@dataclass
class Tremer(Acao):
    forca: float = 10.0
    surto: float = 0.0

    def executar(self, ctx) -> bool:
        ctx.app.pos.sacudir(self.forca)
        if self.surto:
            ctx.app.pos.surtar(self.surto)
        return True


@dataclass
class Piscar(Acao):
    """Força uma piscada do personagem -- pontua bem uma revelação."""
    forte: bool = False

    def executar(self, ctx) -> bool:
        ctx.app.piscada.forcar(demorada=self.forte)
        return True


@dataclass
class Se(Acao):
    cond: Cond
    entao: Acao | None = None
    senao: Acao | None = None

    def executar(self, ctx) -> bool:
        alvo = self.entao if self.cond.ok(ctx.estado) else self.senao
        if alvo is not None:
            ctx.enfileirar_no_topo(alvo)
        return True


class Sequencia(Acao):
    def __init__(self, *acoes: Acao) -> None:
        self.acoes = [a for a in acoes if a is not None]

    def executar(self, ctx) -> bool:
        for a in reversed(self.acoes):
            ctx.enfileirar_no_topo(a)
        return True


@dataclass
class Final(Acao):
    ident: str

    def executar(self, ctx) -> bool:
        ctx.disparar_final(self.ident)
        return False


@dataclass
class Cinema(Acao):
    """Corta para uma sequência cinemática antes de continuar."""
    ident: str

    def executar(self, ctx) -> bool:
        ctx.abrir_cinema(self.ident)
        return False


@dataclass
class UmaVez(Acao):
    """Executa `ação` apenas na primeira vez; depois roda `depois`."""
    chave: str
    acao: Acao
    depois: Acao | None = None

    def executar(self, ctx) -> bool:
        if self.chave in ctx.estado.lidos:
            if self.depois is not None:
                ctx.enfileirar_no_topo(self.depois)
            return True
        ctx.estado.lidos.add(self.chave)
        ctx.enfileirar_no_topo(self.acao)
        return True


# =========================================================================== #
# geografia
# =========================================================================== #
@dataclass
class Hotspot:
    """Área clicável. `rect` é normalizado (0..1) sobre a imagem do ambiente."""
    ident: str
    rect: tuple[float, float, float, float]
    rotulo: str
    acao: Acao
    cursor: str = "olho"
    visivel: Cond = field(default_factory=Sempre)


@dataclass
class Ambiente:
    """Uma tela jogável: foto de fundo + hotspots + roteiro de entrada."""
    ident: str
    nome: str
    imagem: str
    fase: int = 1
    trilha: str = "amb_medico"
    legenda: str = ""
    hotspots: list[Hotspot] = field(default_factory=list)
    ao_entrar: Acao | None = None          # só na primeira visita
    ao_voltar: Acao | None = None          # nas visitas seguintes
    rodape: str = ""                       # sussurro exibido no rodape
    cor_luz: str = "osso"                  # tinta da iluminacao
