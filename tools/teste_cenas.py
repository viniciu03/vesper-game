"""Renderiza todas as cenas e aciona todos os hotspots procurando erros.

Rode da raiz do projeto:

    python tools/teste_cenas.py
"""
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame

# Os testes passam pelas telas de final, que gravam recordes no perfil do
# jogador. Sem isolar isso, rodar a suite mexe no save de quem for jogar.
from vesper.core import estado as _estado
_estado.salvar_perfil = lambda *a, **k: None
_estado.salvar_partida = lambda *a, **k: None
_estado.apagar_partida = lambda *a, **k: None

from vesper.content import cenarios as mod_cenarios
from vesper.content import cinemas as mod_cinemas
from vesper.content import enigmas as mod_enigmas
from vesper.content import finais as mod_finais
from vesper.core.app import App
from vesper.core.estado import Estado, RegistroEnigma
from vesper.scenes.ambiente import CenaAmbiente
from vesper.scenes.cinema import CenaCinema
from vesper.scenes.enigma import CenaEnigma
from vesper.scenes.final import CenaFinal
from vesper.scenes.menu import CenaMenu

falhas = []


def rodar(app, quadros=24):
    for _ in range(quadros):
        pygame.event.pump()
        app._atualizar(1 / 60)
        app._desenhar()
        app._aplicar_pendentes()


def tentar(rotulo, fn):
    try:
        fn()
        print("  ok    %s" % rotulo)
    except Exception:
        falhas.append(rotulo)
        print("  FALHA %s" % rotulo)
        traceback.print_exc(limit=6)


def avancar_dialogos(cena, app, limite=40):
    for _ in range(limite):
        if not isinstance(cena, CenaAmbiente) or cena.dialogo is None:
            break
        cena.dialogo["maq"].pular()
        cena._evento_dialogo(pygame.event.Event(pygame.KEYDOWN,
                                                key=pygame.K_SPACE))
        rodar(app, 2)


app = App()

print("\n== menu ==")
tentar("menu", lambda: (app.trocar(CenaMenu(app)), app._aplicar_pendentes(),
                        rodar(app, 40)))


def menu_hover():
    app.trocar(CenaMenu(app))
    app._aplicar_pendentes()
    for c in app.cena.cartoes:
        app._mouse = c.base.center
        rodar(app, 6)
    app.cena.ajuda_aberta = True
    rodar(app, 10)


tentar("menu/cartoes e ajuda", menu_hover)

print("\n== cinemáticas ==")
for ident in mod_cinemas.CINEMAS:
    def f(ident=ident):
        app.trocar(CenaCinema(app, mod_cinemas.cinema(ident)))
        app._aplicar_pendentes()
        for _ in range(8):
            rodar(app, 10)
            cena = app.cena
            if isinstance(cena, CenaCinema) and not cena.encerrando:
                cena.maq.pular()
                cena._avancar()
    tentar("cinema/" + ident, f)

print("\n== ambientes ==")
for ident in mod_cenarios.AMBIENTES:
    def f(ident=ident):
        app.estado = Estado()
        app.trocar(CenaAmbiente(app, ident))
        app._aplicar_pendentes()
        rodar(app, 16)
        avancar_dialogos(app.cena, app)
        rodar(app, 12)
        # com pouco folego: fantasmas, rótulos mentirosos e piscada rapida
        app.estado.lucidez = 18
        if isinstance(app.cena, CenaAmbiente):
            app.cena._gerar_fantasmas()
            app.cena.revelar = 1.0
        rodar(app, 24)
    tentar("ambiente/" + ident, f)

print("\n== hotspots ==")
for ident, local in mod_cenarios.AMBIENTES.items():
    def f(ident=ident, local=local):
        for h in local.hotspots:
            app.estado = Estado()
            app.estado.resolvidos = set(mod_enigmas.CATALOGO)
            app.trocar(CenaAmbiente(app, ident))
            app._aplicar_pendentes()
            cena = app.cena
            cena.fila.clear()
            cena.bloqueado = False
            cena.dialogo = None
            cena.enfileirar(h.acao)
            cena.processar()
            rodar(app, 6)
    tentar("hotspots/" + ident, f)

print("\n== enigmas ==")
for ident in mod_enigmas.CATALOGO:
    def f(ident=ident):
        app.estado = Estado()
        app.estado.pistas = ["Pista de teste número um, com texto longo o "
                             "bastante para quebrar em várias linhas.",
                             "Segunda pista.", "Terceira pista."]
        app.trocar(CenaAmbiente(app, "cenario_1"))
        app._aplicar_pendentes()
        e = mod_enigmas.criar(ident, app, app.estado)
        app.empilhar(CenaEnigma(app, e, lambda ok: None))
        app._aplicar_pendentes()
        rodar(app, 40)
        e.errar("teste")          # caminho de erro
        rodar(app, 12)
        e.acertar()               # caminho de acerto + relatório
        rodar(app, 50)
    tentar("enigma/" + ident, f)

print("\n== final ==")
for ident in mod_finais.FINAIS:
    def f(ident=ident):
        app.estado = Estado()
        app.estado.cenario = 3
        app.estado.decorrido = 412.0
        app.estado.pistas = ["a", "b", "c"]
        app.estado.registros = [
            RegistroEnigma("PORTA DA BIBLIOTECA", "medio", 1, 96.0, False),
            RegistroEnigma("PORTA DE SERVIÇO", "dificil", 0, 44.0, True),
            RegistroEnigma("CATRACA DE SAÍDA", "medio", 2, 61.0, False),
        ]
        app.trocar(CenaFinal(app, ident))
        app._aplicar_pendentes()
        cena = app.cena
        for _ in range(12):
            rodar(app, 6)
            cena.maq.pular()
            cena.t_etapa = 5
            cena._proxima_etapa()
        rodar(app, 24)
    tentar("final/" + ident, f)

# --------------------------------------------------------------------------- #
# entradas da linha de comando
#
# O --autoteste sai antes de montar a primeira cena, entao nao cobre o
# caminho que o jogador usa de verdade. Uma flag renomeada por engano
# (--cenario virou --cenário numa passada de acentuacao) passou batido por
# tudo e so quebrava ao abrir o jogo. Aqui rodamos `principal()` de verdade,
# com o laco principal neutralizado.
# --------------------------------------------------------------------------- #
print("\n== linha de comando ==")

import main as mod_main                                        # noqa: E402
from vesper.core.app import App as _App                        # noqa: E402

_executar_real = _App.executar
_App.executar = lambda self, cena: None
try:
    for rotulo, argv in [
        ("padrao (menu)", []),
        ("--cenario 3", ["--cenario", "3"]),
        ("--sala corredor", ["--sala", "corredor"]),
        ("--sala saida --lucidez 18", ["--sala", "saida", "--lucidez", "18"]),
        ("--final amanhecer", ["--final", "amanhecer"]),
    ]:
        def f(argv=argv):
            if mod_main.principal(argv) != 0:
                raise AssertionError("principal() devolveu erro")
        tentar("cli/" + rotulo, f)
finally:
    _App.executar = _executar_real

print("\n" + "=" * 46)
print("FALHAS (%d): %s" % (len(falhas), ", ".join(falhas)) if falhas
      else "TUDO PASSOU")
print("=" * 46)
pygame.quit()
sys.exit(1 if falhas else 0)
