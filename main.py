"""VESPER - ponto de entrada.

    python main.py              inicia o jogo
    python main.py --cenario 3  começa direto no cenário 3 (demo)
    python main.py --sala X     vai direto para o ambiente X (demo)
    python main.py --final X    vai direto para o final X (demo)
"""
from __future__ import annotations

import argparse
import sys


def principal(argv=None) -> int:
    ap = argparse.ArgumentParser(description="VESPER")
    ap.add_argument("--cenario", type=int, choices=range(1, 6),
                    help="começa direto neste cenário (1 a 5)")
    ap.add_argument("--sala", help="começa direto neste ambiente")
    ap.add_argument("--final", help="vai direto para este final")
    ap.add_argument("--lucidez", type=float,
                    help="lucidez inicial (para testar a degradação)")
    ap.add_argument("--autoteste", action="store_true",
                    help="verifica a instalação e sai (usado no empacotamento)")
    args = ap.parse_args(argv)

    if args.autoteste:
        return autoteste()

    from vesper.core.app import App

    app = App()

    if args.final:
        from vesper.scenes.final import CenaFinal
        primeira = CenaFinal(app, args.final)
    elif args.sala or args.cenario:
        from vesper.content import cenarios as mod_cenarios
        from vesper.scenes.ambiente import CenaAmbiente
        if args.cenario:
            app.estado.cenario = args.cenario
        alvo = args.sala or mod_cenarios.inicial(args.cenario or 1)
        if args.lucidez is not None:
            app.estado.lucidez = args.lucidez
        primeira = CenaAmbiente(app, alvo)
    else:
        from vesper.scenes.menu import CenaMenu
        primeira = CenaMenu(app)

    app.executar(primeira)
    return 0


def autoteste() -> int:
    """Sobe o jogo, desenha alguns quadros e testa a escrita em disco.

    Existe porque um executável empacotado não tem console: sem isto não há
    como saber se o build funciona a não ser abrindo e olhando. Grava um
    relatório ao lado do executável e devolve 0 se estiver tudo certo.
    """
    import traceback

    linhas = []
    ok = True
    try:
        import pygame

        from vesper import config
        from vesper.core import assets, estado as mod_estado
        from vesper.core.app import App
        from vesper.scenes.menu import CenaMenu

        linhas.append("empacotado : %s" % config.EMPACOTADO)
        linhas.append("assets     : %s" % config.ASSETS)
        linhas.append("dados      : %s" % config.DADOS)

        app = App()
        linhas.append("vídeo      : %s" % pygame.display.get_driver())
        linhas.append("áudio      : %s sons" % len(app.audio.sons))
        if not app.audio.sons:
            ok = False
            linhas.append("!! nenhum som carregado")

        app.empilhar(CenaMenu(app))
        app._aplicar_pendentes()
        for _ in range(45):
            pygame.event.pump()
            app._atualizar(1 / 60)
            app._desenhar()
            app._aplicar_pendentes()
        linhas.append("render     : 45 quadros do menu")

        # imagens: com ou sem foto, tem de sair uma superfície valida
        img = assets.imagem("cenarios/1.jpg", (320, 180))
        linhas.append("imagem     : %dx%d" % img.get_size())

        # quantas fotos já estão no lugar (as que faltam viram placeholder)
        from vesper.content import cinemas as mc, finais as mf
        from vesper.content import cenarios as mcen
        esperadas = [a.imagem for a in mcen.AMBIENTES.values()]
        esperadas += [f.imagem for f in mf.FINAIS.values()]
        esperadas += [q.imagem for qs in mc.CINEMAS.values() for q in qs
                      if q.imagem]
        esperadas = list(dict.fromkeys(esperadas))
        achadas = [c for c in esperadas if assets.existe(c)]
        linhas.append("fotos      : %d de %d no lugar"
                      % (len(achadas), len(esperadas)))
        linhas.append("             (procura em %s)" % config.IMAGENS_EXTERNAS)

        # escrita em disco
        e = mod_estado.Estado()
        e.sala = "autoteste"
        mod_estado.salvar_partida(e)
        lido = mod_estado.carregar_partida()
        if lido is None or lido.sala != "autoteste":
            ok = False
            linhas.append("!! falhou ao gravar/ler a partida em %s"
                          % mod_estado.ARQ_PARTIDA)
        else:
            linhas.append("escrita    : ok em %s" % config.SAVES)
        mod_estado.apagar_partida()

        pygame.quit()
    except Exception:
        ok = False
        linhas.append("!! exceção:")
        linhas.append(traceback.format_exc())

    linhas.insert(0, "AUTOTESTE %s" % ("OK" if ok else "FALHOU"))
    relatorio = "\n".join(linhas) + "\n"
    print(relatorio)
    try:
        from vesper.config import DADOS
        (DADOS / "autoteste.txt").write_text(relatorio, encoding="utf-8")
    except Exception:
        pass
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(principal())
