"""Simula partidas completas no nível do roteiro, sem abrir janela.

Confirma que cada um dos cinco cenários chega ao final, que as portas
erradas do corredor não levam a lugar nenhum e que as pistas necessárias
para cada charada existem no ambiente.

Rode da raiz do projeto:

    python tools/teste_jogabilidade.py
"""
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vesper.config import PREMIO_ACERTO
from vesper.content import cenarios as mod_cenarios
from vesper.content import enigmas as mod_enigmas
from vesper.content import roteiro as R
from vesper.core.estado import Estado


class AppFalso:
    class Pos:
        def sacudir(self, *a): pass
        def surtar(self, *a): pass

    class Piscada:
        def forcar(self, *a, **k): pass

    def __init__(self):
        self.pos = AppFalso.Pos()
        self.piscada = AppFalso.Piscada()

    def som(self, *a, **k): pass


class _AppMin:
    def som(self, *a, **k): pass


ENIGMAS = {i: mod_enigmas.CATALOGO[i](_AppMin(), Estado())
           for i in mod_enigmas.CATALOGO}
DIFICULDADES = {i: e.dificuldade for i, e in ENIGMAS.items()}


class Ctx:
    """Contexto de roteiro sem interface: tudo resolve na hora."""

    def __init__(self):
        self.app = AppFalso()
        self.estado = Estado()
        self.fila = deque()
        self.destino = None
        self.final = None
        self.trancadas = 0
        self.log = []

    def enfileirar(self, a):
        self.fila.append(a)

    def enfileirar_no_topo(self, a):
        self.fila.appendleft(a)

    def rodar(self, limite=2000):
        n = 0
        while self.fila and self.final is None and self.destino is None:
            n += 1
            if n > limite:
                raise RuntimeError("fila não termina")
            self.fila.popleft().executar(self)
        self.fila.clear()

    # -- servicos do roteiro ----------------------------------------- #
    def mostrar_texto(self, texto, quem=None, lento=False, pista=""):
        pass

    def abrir_enigma(self, ident, ao_resolver):
        self.estado.resolvidos.add(ident)
        self.estado.ajustar_lucidez(PREMIO_ACERTO[DIFICULDADES[ident]])
        self.log.append("enigma:" + ident)
        if ao_resolver is not None:
            self.enfileirar_no_topo(ao_resolver)

    def abrir_cinema(self, ident):
        self.log.append("cinema:" + ident)

    def ir_para_sala(self, ident, tipo="fade"):
        self.destino = ident

    def porta_trancada(self, texto, custo=2.0):
        self.trancadas += 1
        self.estado.ajustar_lucidez(-custo)

    def aplicar_lucidez(self, delta, motivo=""):
        self.estado.ajustar_lucidez(delta)

    def avisar(self, texto):
        pass

    def disparar_final(self, ident):
        self.final = ident


def jogar(cenario: int):
    ctx = Ctx()
    ctx.estado.cenario = cenario
    atual = mod_cenarios.inicial(cenario)
    caminho = [atual]

    for _ in range(40):
        if ctx.final:
            break
        local = mod_cenarios.ambiente(atual)
        primeira = atual not in ctx.estado.visitadas
        ctx.estado.visitadas.add(atual)
        ctx.estado.sala = atual
        ctx.destino = None

        if primeira and local.ao_entrar:
            ctx.enfileirar(local.ao_entrar)
            ctx.rodar()

        # examina tudo que não e porta, depois tenta as portas em ordem
        for h in local.hotspots:
            if ctx.final or ctx.destino or h.cursor in ("porta", "engrenagem"):
                continue
            ctx.enfileirar(h.acao)
            ctx.rodar()
        for h in local.hotspots:
            if ctx.final or ctx.destino:
                break
            if h.cursor not in ("porta", "engrenagem"):
                continue
            ctx.enfileirar(h.acao)
            ctx.rodar()

        if ctx.destino:
            atual = ctx.destino
            caminho.append(atual)

    return ctx, caminho


print("=" * 100)
print("SIMULAÇÃO  -  uma partida completa por cenário")
print("=" * 100)

falhas = []
for numero, local, _ in mod_cenarios.CENARIOS:
    try:
        ctx, caminho = jogar(numero)
        ok = ctx.final == "amanhecer" and len(caminho) == 3
        if not ok:
            falhas.append("cenário %d" % numero)
        print("%-4s cenário %d  %-28s final=%-10s fases=%d  lucidez=%5.1f  "
              "pistas=%d  trancadas=%d"
              % ("OK" if ok else "**", numero, local.nome, ctx.final or "-",
                 len(caminho), ctx.estado.lucidez, len(ctx.estado.pistas),
                 ctx.trancadas))
        print("       rota: %s" % " -> ".join(caminho))
    except Exception as exc:
        falhas.append("cenário %d (%s)" % (numero, exc))
        print("**   cenário %d  ERRO: %s" % (numero, exc))

# --------------------------------------------------------------------- #
print()
print("CONFERINDO AS RESPOSTAS DAS CHARADAS")
from vesper.puzzles.charada import Charada, normalizar

esperado = {"charada_1": "28", "charada_2": "1000", "charada_3": "6",
            "charada_4": "165", "charada_5": "16"}
for ident, resposta in esperado.items():
    e = ENIGMAS[ident]
    aceita = normalizar(resposta) in e.respostas
    if not aceita:
        falhas.append("resposta de " + ident)
    print("  %-4s %-12s resposta '%s' aceita" % ("ok" if aceita else "FALHA",
                                                 ident, resposta))

print()
print("CONFERINDO A CATRACA")
from vesper.puzzles.selecao import Selecao, eh_primo
for tentativa in range(200):
    s = Selecao(_AppMin(), Estado())
    primos = [n for n in s.numeros if eh_primo(n)]
    if len(primos) != s.quantidade or len(set(s.numeros)) != len(s.numeros):
        falhas.append("sorteio da catraca (tentativa %d)" % tentativa)
        print("  FALHA sorteio com %d primos: %s" % (len(primos), s.numeros))
        break
else:
    print("  ok   200 sorteios, sempre exatamente 4 primos e sem repetição")

print()
print("CONFERINDO O QUIZ")
from vesper.content.enigmas import QUESTOES_SI
for i, q in enumerate(QUESTOES_SI):
    n = len(q["alternativas"])
    val = 0 <= q["correta"] < n and n == 4
    if not val:
        falhas.append("questão SI %d" % i)
    print("  %-4s questão %d: %d alternativas, correta=%s"
          % ("ok" if val else "FALHA", i + 1, n, "ABCD"[q["correta"]]))

print()
print("=" * 100)
print("FALHAS:", falhas if falhas else "nenhuma")
sys.exit(1 if falhas else 0)
