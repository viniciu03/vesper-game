"""Constantes globais do Instituto Vesper."""
import os
import sys
from pathlib import Path

# Empacotado com PyInstaller, os assets ficam numa pasta temporaria somente
# leitura; o que o jogo escreve (saves, sons sintetizados, capturas) tem de
# ir para outro lugar, senao some a cada execução.
EMPACOTADO = getattr(sys, "frozen", False)

if EMPACOTADO:
    RAIZ = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    _BASE_EXTERNA = Path(sys.executable).resolve().parent
else:
    RAIZ = Path(__file__).resolve().parent.parent
    _BASE_EXTERNA = RAIZ


def _gravavel(pasta: Path) -> bool:
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        sonda = pasta / ".escrita"
        sonda.write_text("", encoding="utf-8")
        sonda.unlink()
        return True
    except OSError:
        return False


# Pasta do executável quando da; se não der (instalado em Program Files,
# pendrive protegido), cai para a área do usuário.
if _gravavel(_BASE_EXTERNA):
    DADOS = _BASE_EXTERNA
else:
    DADOS = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "InstitutoVesper"
    DADOS.mkdir(parents=True, exist_ok=True)

# assets embutidos (somente leitura)
ASSETS = RAIZ / "assets"
IMAGENS = ASSETS / "imagens"
FONTES = ASSETS / "fontes"
SONS = ASSETS / "sons"

# assets ao lado do executável: tem prioridade, o que permite trocar fotos
# e fontes sem reempacotar nada
ASSETS_EXTERNOS = DADOS / "assets"
IMAGENS_EXTERNAS = ASSETS_EXTERNOS / "imagens"
FONTES_EXTERNAS = ASSETS_EXTERNOS / "fontes"
SONS_EXTERNOS = ASSETS_EXTERNOS / "sons"

SAVES = DADOS / "saves"
CAPTURAS = DADOS / "capturas"

TITULO = "VESPER"
SUBTITULO = "Sistema de Encerramento Noturno"

# Trocar estes dois nomes reambienta o jogo inteiro, sem tocar no conteúdo.
INSTITUICAO = "UNIARA"
CURSO = "Sistemas de Informação"

# sala escolhida -> corredor -> saída
TOTAL_FASES = 3

# Tudo e desenhado nesta resolução lógica e depois escalado para a janela.
# Isso torna hotspots normalizados (0..1) independentes de resolução.
LARGURA, ALTURA = 1600, 900
FPS = 60

CORES = {
    "vazio":    (7, 9, 12),
    "tinta":    (13, 17, 22),
    "aco":      (26, 33, 41),
    "bruma":    (43, 53, 63),
    "cinza":    (98, 110, 122),
    "osso":     (200, 198, 188),
    "papel":    (232, 228, 217),
    "ambar":    (224, 164, 76),
    "vesper":   (111, 211, 199),
    "sangue":   (142, 44, 44),
    "alerta":   (199, 75, 60),
    "sonho":    (139, 111, 211),
    "branco":   (255, 255, 255),
}

# A "lucidez" aqui funciona como folego: erros a consomem e ela dirige toda
# a degradação visual. Não há derrota - numa feira, ninguém pode ser expulso
# do jogo no meio da fila - mas ela vira nota no relatório final.
LUCIDEZ_MAX = 100.0
LIMIAR_ESTAVEL = 75.0
LIMIAR_TENSO = 50.0
LIMIAR_FRATURADO = 25.0

# Custo de lucidez por erro, conforme a dificuldade oculta do enigma.
CUSTO_ERRO = {"facil": 3.0, "medio": 5.0, "dificil": 7.0, "pesadelo": 10.0}
# Recompensa por resolver. Fica proxima do custo de errar de propósito: quem
# acerta de primeira sobe, quem erra uma vez fica no zero a zero, e as perdas
# fixas da narrativa puxam a lucidez para baixo ao longo da partida.
PREMIO_ACERTO = {"facil": 3.0, "medio": 5.0, "dificil": 8.0, "pesadelo": 12.0}
# Custo de pedir dica.
CUSTO_DICA = {"facil": 4.0, "medio": 5.0, "dificil": 6.0, "pesadelo": 8.0}

# a chave do estágio é ASCII porque é comparada no código; o que aparece
# na tela vem daqui
ROTULO_ESTAGIO = {
    "estavel": "ESTÁVEL",
    "tenso": "TENSO",
    "fraturado": "FRATURADO",
    "colapso": "COLAPSO",
}

ROTULO_DIFICULDADE = {
    "facil": "TRIVIAL",
    "medio": "MODERADO",
    "dificil": "SEVERO",
    "pesadelo": "PESADELO",
}
COR_DIFICULDADE = {
    "facil": CORES["vesper"],
    "medio": CORES["ambar"],
    "dificil": CORES["alerta"],
    "pesadelo": CORES["sonho"],
}
