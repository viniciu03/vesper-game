# -*- coding: utf-8 -*-
"""Monta UMA pasta com tudo, pronta para mandar para alguém.

    python tools/pacote_completo.py

Gera `dist/VESPER/` e o zip `dist/VESPER-completo-<data>.zip`. Tudo fica no
mesmo nível -- executável, código, fotos e documentação:

    LEIA-ME.txt   VESPER.exe   README.md   DOSSIE.md
    main.py       requirements.txt
    assets/       vesper/      tools/

O executável e o `python main.py` compartilham a mesma pasta `assets/`, entao
as fotos existem uma vez só: o jogo empacotado procura os assets ao lado dele
antes de usar os que carrega embutidos.

Reaproveita o executável já construído em `dist/`. Se não existir, constrói.
"""
from __future__ import annotations

import shutil
import sys
import time
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from tools import empacotar as emp  # noqa: E402

DIST = RAIZ / "dist"
NOME = "VESPER"
PASTA = DIST / NOME

LEIAME = """VESPER - escape room no campus da UNIARA
========================================

Obrigado por testar. São 5 a 10 minutos.


COMO JOGAR (o jeito fácil)
--------------------------
  Abra a pasta e clique duas vezes em VESPER.exe. Não precisa
  instalar nada, nem Python.

  Na primeira vez o Windows pode mostrar uma tela azul dizendo
  "O Windows protegeu o computador". Isso acontece com todo
  executável sem assinatura digital paga, que custa caro para um
  trabalho de faculdade. Clique em "Mais informações" e depois em
  "Executar assim mesmo".

  A primeira abertura demora uns segundos a mais que as seguintes.


NO MAC OU NO LINUX
------------------
  O .exe só roda no Windows. O código está nesta mesma pasta e serve
  nos três sistemas:

      pip install -r requirements.txt
      python main.py

  Precisa de Python 3.10 ou mais novo.


CONTROLES
---------
  clique          interagir / avançar as falas
  1 a 5           escolher o cenário no menu
  TAB (segurar)   revelar tudo que é clicável na sala
  J               pistas já recolhidas
  ESC             pausa
  F11             tela cheia
  F12             captura de tela
  CTRL+M          mudo


O QUE É ISTO
------------
  Você dormiu estudando e acordou depois do fechamento. O prédio
  está abandonado há anos e o sistema de encerramento noturno ainda
  funciona - e não abre porta nenhuma até você provar que estuda
  aqui.

  São 5 cenários para escolher no menu e 3 fases por partida: a sala
  que você escolher, o corredor e a saída. Vale jogar de novo
  escolhendo outro cenário - a sala muda, o corredor e a saída não.

  As fotos são do campus, tratadas com IA para parecerem abandonadas.


O QUE EU PRECISO SABER
----------------------
  1. Você entendeu o que tinha que fazer, sem alguém do lado
     explicando?
  2. Travou em algum enigma? Qual, e por quanto tempo?
  3. Você percebeu que os objetos da sala davam as pistas da charada?
  4. Achou as coisas clicáveis, ou ficou clicando no vazio?
  5. Algum enigma pareceu fácil ou difícil demais para a nota que o
     jogo deu no fim ("TRIVIAL", "MODERADO", "SEVERO", "PESADELO")?
  6. Quanto tempo levou? Cansou em algum ponto?
  7. Deu algum erro, travamento ou lentidão? Em que parte?

  Se travar de vez, aperte ESC > ABANDONAR A SESSÃO e comece de novo.


O QUE TEM AQUI DENTRO
---------------------
  Se você só quer jogar, precisa de UM arquivo: VESPER.exe. O resto
  é o projeto, para quem quiser olhar.

  VESPER.exe         o jogo, para Windows

  assets/            as fotos do campus e as fontes. O jogo procura
                     aqui antes de usar o que está embutido no .exe,
                     então dá para trocar uma foto sem reempacotar.

  main.py            ponto de entrada da versão em Python
  requirements.txt   a única dependência (pygame)
  vesper/            o jogo em si: cenas, enigmas, efeitos, conteúdo
  tools/             testes, empacotamento, gerador do dossiê

  README.md          como o jogo é feito e por onde ler o código
  DOSSIE.md          o que é clicável em cada foto -- e o GABARITO

  saves/             aparece depois da primeira partida. Apagar essa
                     pasta zera o progresso.


  ATENÇÃO: o DOSSIE.md tem todas as respostas. Não abra antes de
  jogar, ou perde a graça.
"""


def limpar() -> None:
    """Apaga a pasta anterior.

    No Windows a remocao falha se o .exe acabou de rodar e o antivirus
    ainda segura o arquivo, entao tentamos algumas vezes antes de desistir
    -- e desistimos com erro, nunca em silencio: montar por cima de uma
    pasta velha entregaria saves e caches junto.
    """
    for tentativa in range(5):
        if not PASTA.exists():
            break
        shutil.rmtree(PASTA, ignore_errors=tentativa < 4)
        if PASTA.exists():
            time.sleep(0.5)
    if PASTA.exists():
        raise SystemExit("nao consegui apagar %s -- feche o jogo e tente de "
                         "novo" % PASTA)
    PASTA.mkdir(parents=True)


def garantir_exe() -> Path:
    exe = DIST / (NOME + (".exe" if sys.platform == "win32" else ""))
    if exe.exists():
        print("reaproveitando %s" % exe.name)
        return exe
    print("executável ainda não existe, construindo...")
    return emp.construir()


def copiar_fonte(destino: Path) -> int:
    """Copia o projeto respeitando as mesmas exclusões do zip de código."""
    destino.mkdir(parents=True, exist_ok=True)
    n = 0
    for caminho in sorted(RAIZ.rglob("*")):
        rel = caminho.relative_to(RAIZ)
        if any(p in emp.IGNORAR_PASTAS for p in rel.parts):
            continue
        if caminho.suffix.lower() in emp.IGNORAR_SUFIXOS:
            continue
        if caminho.name in emp.IGNORAR_ARQUIVOS:
            continue
        if caminho.name == ".gitignore":
            continue
        if not caminho.is_file():
            continue
        alvo = destino / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(caminho, alvo)
        n += 1
    return n


def tamanho(p: Path) -> float:
    if p.is_file():
        return p.stat().st_size / (1024 * 1024)
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / (1024 * 1024)


def main() -> int:
    exe = garantir_exe()
    limpar()

    # o projeto inteiro na raiz da pasta -- inclusive assets/, que serve
    # tanto ao executável quanto ao `python main.py`
    n_fonte = copiar_fonte(PASTA)
    shutil.copy2(exe, PASTA / exe.name)
    (PASTA / "LEIA-ME.txt").write_text(LEIAME, encoding="utf-8")

    destino = DIST / ("%s-completo-%s.zip" % (NOME, emp._data()))
    if destino.exists():
        destino.unlink()
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for caminho in sorted(PASTA.rglob("*")):
            if caminho.is_file():
                z.write(caminho, Path(NOME) / caminho.relative_to(PASTA))

    print()
    print("PASTA MONTADA: %s" % PASTA)
    for item in sorted(PASTA.iterdir(), key=lambda p: (p.is_dir(), p.name)):
        marca = "/" if item.is_dir() else " "
        print("  %-20s %6.1f MB" % (item.name + marca, tamanho(item)))
    print()
    print("  %d arquivos ao todo" % (n_fonte + 2))
    print()
    print("PARA ENVIAR (um arquivo só):")
    print("  %s  (%.1f MB)" % (destino.name, tamanho(destino)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
