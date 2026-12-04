"""Empacota o jogo num executável Windows e monta o ZIP para distribuir.

    python tools/empacotar.py

Gera `dist/VESPER.exe` e `dist/VESPER-windows-<data>.zip`, pronto
para mandar para quem não tem Python instalado.

O executável leva os assets embutidos, mas continua procurando primeiro numa
pasta `assets/` ao lado dele -- então dá para trocar as fotos depois sem
reempacotar. Saves, capturas e sons sintetizados também ficam ao lado do
executável.
"""
from __future__ import annotations

import datetime
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIST = RAIZ / "dist"
BUILD = RAIZ / "build"
NOME = "VESPER"

LEIAME = """VESPER - prévia para teste
==========================

COMO JOGAR
  Abra VESPER.exe. Não precisa instalar nada.

  Na primeira vez o Windows pode mostrar uma tela azul dizendo
  "O Windows protegeu o computador". Isso acontece com todo executável
  sem assinatura digital paga. Clique em "Mais informações" e depois em
  "Executar assim mesmo".

  A primeira abertura demora uns segundos a mais que as seguintes.

CONTROLES
  clique          interagir / avançar as falas
  1 a 5           escolher o cenário no menu
  TAB (segurar)   revelar tudo que é clicável na sala
  J               pistas já recolhidas
  ESC             pausa
  F11             tela cheia
  F12             captura de tela
  CTRL+M          mudo

O QUE É ESSA PRÉVIA
{FOTOS}
  São 5 cenários para escolher no menu e 3 fases por partida: a sala
  que você escolher, o corredor e a saída. Dá para terminar em 5 a 10
  minutos - e vale jogar de novo escolhendo outro cenário.

O QUE EU PRECISO SABER
  1. Você entendeu o que tinha que fazer, sem alguém do lado explicando?
  2. Travou em algum enigma? Qual, e por quanto tempo?
  3. Você percebeu que os objetos da sala davam as pistas da charada?
  4. Algum enigma pareceu fácil ou difícil demais para a nota que o jogo
     deu no fim ("TRIVIAL", "MODERADO", "SEVERO", "PESADELO")?
  5. Quanto tempo levou? Cansou em algum ponto?
  6. Deu algum erro, travamento ou lentidão? Em que parte?

  Se travar de vez, aperte ESC > ABANDONAR A SESSÃO e comece de novo.

ONDE FICAM SEUS DADOS
  Na pasta saves/, ao lado do executável. Apagar essa pasta zera tudo.
"""


def _aviso_fotos() -> str:
    """Ajusta o LEIA-ME ao estado real dos assets, para não mentir depois."""
    sys.path.insert(0, str(RAIZ))
    from vesper.content import cenarios as mcen
    from vesper.core import assets

    esperadas = list(dict.fromkeys(a.imagem for a in mcen.AMBIENTES.values()))
    faltam = [c for c in esperadas if not assets.existe(c)]

    if not faltam:
        return "  Esta versão está completa: cenários, enigmas e desfecho.\n"
    if len(faltam) == len(esperadas):
        return (
            "  As FOTOS DOS CENÁRIOS AINDA NÃO ESTÃO PRONTAS. No lugar delas\n"
            "  aparece uma tela de \"registro visual indisponível\" com o nome\n"
            "  do arquivo que vai entrar ali. É proposital, não é bug - o\n"
            "  resto do jogo está completo.\n")
    return (
        "  Faltam %d das %d fotos de cenário. Onde a foto ainda não existe\n"
        "  aparece uma tela de \"registro visual indisponível\". E proposital,\n"
        "  não é bug - o resto do jogo está completo.\n"
        % (len(faltam), len(esperadas)))


def limpar() -> None:
    for pasta in (BUILD, DIST):
        if pasta.exists():
            shutil.rmtree(pasta, ignore_errors=True)
    for spec in RAIZ.glob("*.spec"):
        spec.unlink()


def construir() -> Path:
    sep = ";" if os.name == "nt" else ":"
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean",
        "--onefile",
        "--windowed",                     # sem janela de console atrás
        "--name", NOME,
        "--add-data", "%s%s%s" % (RAIZ / "assets", sep, "assets"),
        # modulos pesados que não usamos
        "--exclude-module", "tkinter",
        "--exclude-module", "unittest",
        "--exclude-module", "pydoc",
        "--exclude-module", "email",
        "--exclude-module", "http",
        "--exclude-module", "xml",
    ]
    # opcional: solte um .ico aqui e ele vira o ícone do executável
    icone = RAIZ / "assets" / "imagens" / "ui" / "icone.ico"
    if icone.exists():
        cmd += ["--icon", str(icone)]
    cmd.append(str(RAIZ / "main.py"))

    print("$", " ".join(cmd[:6]), "...")
    subprocess.run(cmd, cwd=RAIZ, check=True)

    exe = DIST / (NOME + (".exe" if os.name == "nt" else ""))
    if not exe.exists():
        raise SystemExit("PyInstaller não produziu o executável esperado")
    return exe


def _data() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d")


def leiame_final() -> str:
    return LEIAME.replace("{FOTOS}", _aviso_fotos())


def montar_zip(exe: Path) -> Path:
    destino = DIST / ("%s-windows-%s.zip" % (NOME, _data()))
    leiame = DIST / "LEIA-ME.txt"
    leiame.write_text(leiame_final(), encoding="utf-8")

    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(exe, exe.name)
        z.write(leiame, "LEIA-ME.txt")
    return destino


# pastas e arquivos que nunca entram no pacote de código-fonte.
# "gerados" são os WAVs sintetizados: são saída de build, o jogo os refaz
# sozinho na primeira execução.
IGNORAR_PASTAS = {"__pycache__", "dist", "build", "saves", "capturas",
                  "gerados", ".git", ".idea", ".vscode"}
IGNORAR_SUFIXOS = {".spec", ".pyc", ".pyo", ".zip"}
# arquivos soltos gerados em tempo de execução
IGNORAR_ARQUIVOS = {"autoteste.txt", "LEIA-ME.txt", ".escrita"}


def montar_zip_fonte() -> Path:
    """Pacote para quem tem Python (serve em Windows, Mac e Linux)."""
    DIST.mkdir(parents=True, exist_ok=True)
    destino = DIST / ("%s-codigo-%s.zip" % (NOME, _data()))

    leiame = (
        "VESPER - prévia para teste (versão com Python)\n"
        "==============================================\n\n"
        "Precisa de Python 3.10 ou mais novo. Dentro desta pasta:\n\n"
        "    pip install -r requirements.txt\n"
        "    python main.py\n\n"
        "Serve em Windows, macOS e Linux.\n\n"
        "CONTROLES" + leiame_final().split("CONTROLES", 1)[1]
    )

    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for caminho in sorted(RAIZ.rglob("*")):
            if any(p in IGNORAR_PASTAS for p in caminho.parts):
                continue
            if caminho.suffix.lower() in IGNORAR_SUFIXOS:
                continue
            if caminho.name in IGNORAR_ARQUIVOS:
                continue
            if caminho.is_file():
                z.write(caminho, Path(NOME) / caminho.relative_to(RAIZ))
        z.writestr(str(Path(NOME) / "LEIA-ME.txt"), leiame)
    return destino


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    so_fonte = "--so-fonte" in argv

    saidas = []
    if not so_fonte:
        limpar()
        exe = construir()
        saidas.append(("executável Windows", montar_zip(exe)))
        print()
        print("executável : %s  (%.1f MB)"
              % (exe, exe.stat().st_size / (1024 * 1024)))

    saidas.append(("código-fonte", montar_zip_fonte()))

    print()
    print("PARA ENVIAR")
    for rotulo, caminho in saidas:
        print("  %-20s %s  (%.1f MB)"
              % (rotulo, caminho.name, caminho.stat().st_size / (1024 * 1024)))
    print()
    print("  pasta: %s" % DIST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
