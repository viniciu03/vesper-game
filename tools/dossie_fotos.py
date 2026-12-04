"""Gera o DOSSIE.md a partir do conteúdo real do jogo.

Percorre os ambientes coletando as imagens necessárias, descreve onde cada
área clicável cai no enquadramento e monta o gabarito das respostas.
Rode de novo sempre que mexer no conteúdo:

    python tools/dossie_fotos.py
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from vesper.config import CURSO, INSTITUICAO, TOTAL_FASES   # noqa: E402
from vesper.content import cenarios as mod_cenarios          # noqa: E402
from vesper.content import enigmas as mod_enigmas            # noqa: E402
from vesper.content import roteiro as R                      # noqa: E402
from vesper.core.estado import Estado                        # noqa: E402

COLUNAS = ("terço esquerdo", "centro", "terço direito")
LINHAS = ("parte alta", "meio", "parte baixa")

RESPOSTAS = {"charada_1": "28", "charada_2": "1000", "charada_3": "6",
             "charada_4": "165", "charada_5": "16"}


class _AppMin:
    def som(self, *a, **k):
        pass


def zona(rect) -> str:
    x, y, w, h = rect
    cx, cy = x + w / 2, y + h / 2
    return "%s, %s" % (COLUNAS[min(2, int(cx * 3))], LINHAS[min(2, int(cy * 3))])


def pista_de(acao) -> str:
    """Extrai a pista que um hotspot deposita no bloco de notas."""
    if isinstance(acao, R.Examinar):
        return acao.pista
    if isinstance(acao, R.Sequencia):
        for a in acao.acoes:
            p = pista_de(a)
            if p:
                return p
    if isinstance(acao, R.Se):
        return pista_de(acao.entao) or pista_de(acao.senao)
    if isinstance(acao, R.UmaVez):
        return pista_de(acao.acao)
    return ""


def tipo_de(h) -> str:
    if isinstance(h.acao, R.Enigma):
        return "ENIGMA"
    if isinstance(h.acao, R.Trancado):
        return "trancada"
    return "pista" if pista_de(h.acao) else "cenario"


def main() -> int:
    L: list[str] = []
    ap = L.append
    imagens = list(dict.fromkeys(a.imagem for a in
                                 mod_cenarios.AMBIENTES.values()))

    ap("# Dossiê do VESPER")
    ap("")
    ap("> Gerado por `python tools/dossie_fotos.py`. Não edite à mão.")
    ap("")
    ap("Ambientação: **%s**, curso de **%s**." % (INSTITUICAO, CURSO))
    ap("Uma partida atravessa %d fases: o cenário escolhido, o corredor e a "
       "saída." % TOTAL_FASES)
    ap("")

    # ------------------------------------------------------------------ #
    ap("## 1. As %d imagens" % len(imagens))
    ap("")
    ap("É só isso. Todas vão em `assets/imagens/cenarios/`, com o nome exato "
       "da tabela.")
    ap("Extensão livre: `.jpg`, `.png` ou `.webp`.")
    ap("")
    ap("| arquivo | ambiente | fase |")
    ap("| --- | --- | --- |")
    for local in mod_cenarios.AMBIENTES.values():
        ap("| `%s` | %s | %d |" % (local.imagem, local.nome, local.fase))
    ap("")
    ap("A imagem da saída e reaproveitada na cinemática final e no fundo da "
       "tela de desfecho; a do corredor também serve de fundo do menu. "
       "Enquanto uma foto não existe, o jogo desenha no lugar uma tela de "
       "'registro corrompido' - da para jogar tudo sem nenhuma imagem.")
    ap("")

    ap("### Como fotografar")
    ap("")
    ap("| item | recomendação |")
    ap("| --- | --- |")
    ap("| Proporção | 16:9 (o jogo corta o excedente pelo centro) |")
    ap("| Resolução | 1920x1080 ou mais |")
    ap("| Câmera | Na altura dos olhos, parada, sem flash |")
    ap("| Enquadramento | Deixe respiro nas bordas: o jogo aplica deriva de "
       "6% e vinheta forte nos cantos |")
    ap("| Tratamento com IA | Peça 'abandonado há anos': poeira, mofo, luz de "
       "emergência, móveis fora de lugar. Mantenha a arquitetura reconhecível "
       "- metade da graça e a pessoa reconhecer o próprio prédio |")
    ap("| Pessoas | Nenhuma |")
    ap("")

    # ------------------------------------------------------------------ #
    ap("## 2. O que e clicável em cada imagem")
    ap("")
    ap("A coluna **onde na foto** diz que parte do enquadramento o jogo trata "
       "como clicável. Se na sua foto o objeto cair em outro lugar, ajuste o "
       "`rect` do hotspot em `vesper/content/cenarios.py` (coordenadas de 0 "
       "a 1: x, y, largura, altura).")
    ap("")

    for local in mod_cenarios.AMBIENTES.values():
        ap("### `%s` - %s" % (local.imagem, local.nome))
        ap("")
        ap("*%s*  |  fase %d" % (local.legenda, local.fase))
        ap("")
        ap("| objeto | tipo | onde na foto | pista que entrega |")
        ap("| --- | --- | --- | --- |")
        for h in local.hotspots:
            ap("| %s | %s | %s | %s |"
               % (h.rotulo, tipo_de(h), zona(h.rect), pista_de(h.acao) or "-"))
        ap("")

    # ------------------------------------------------------------------ #
    ap("## 3. Gabarito")
    ap("")
    ap("Para quem estiver no estande ajudando quem travar. **Não imprima "
       "junto com o resto.**")
    ap("")
    ap("### Charadas dos cenários (fase 1)")
    ap("")
    ap("| cenário | pergunta | resposta | conta |")
    ap("| --- | --- | --- | --- |")
    contas = {
        "charada_1": "32 dentes - 4 sisos",
        "charada_2": "220 + 330 + 450 (resistores em série)",
        "charada_3": "12 dias x R$ 0,50",
        "charada_4": "12 fileiras x 15 - 15 da fileira interditada",
        "charada_5": "24 máquinas - 5 em manutenção - 3 reservadas",
    }
    for i in range(1, 6):
        ident = "charada_%d" % i
        e = mod_enigmas.CATALOGO[ident](_AppMin(), Estado())
        ap("| %d - %s | %s | **%s** | %s |"
           % (i, mod_cenarios.AMBIENTES["cenario_%d" % i].nome,
              e.pergunta.replace("\n", " "), RESPOSTAS[ident],
              contas[ident]))
    ap("")

    ap("### Corredor (fase 2)")
    ap("")
    ap("A porta **da esquerda** e a certa. As outras duas só sacodem a tela "
       "e mostram o cadeado. A placa de sinalização no centro da a dica.")
    ap("")
    ap("Questões possíveis (sorteadas a cada partida):")
    ap("")
    for i, q in enumerate(mod_enigmas.QUESTOES_SI):
        ap("%d. %s" % (i + 1, q["pergunta"]))
        ap("   - **%s**" % q["alternativas"][q["correta"]])
    ap("")

    ap("### Catraca (fase 3)")
    ap("")
    ap("Doze números sorteados, sempre com exatamente quatro primos. O "
       "jogador marca os quatro e confirma. Como o sorteio muda a cada "
       "partida, não há gabarito fixo: primo e o número maior que 1 divisível "
       "só por 1 e por ele mesmo.")
    ap("")

    # ------------------------------------------------------------------ #
    ap("## 4. Dificuldade oculta de cada porta")
    ap("")
    ap("O jogador nunca vê isto antes de resolver - só no relatório final.")
    ap("")
    ap("| enigma | classificação |")
    ap("| --- | --- |")
    from vesper.config import ROTULO_DIFICULDADE
    for ident in mod_enigmas.CATALOGO:
        e = mod_enigmas.CATALOGO[ident](_AppMin(), Estado())
        ap("| %s | %s |" % (e.titulo, ROTULO_DIFICULDADE[e.dificuldade]))
    ap("")

    destino = RAIZ / "DOSSIE.md"
    destino.write_text("\n".join(L), encoding="utf-8")
    antigo = RAIZ / "DOSSIE_FOTOS.md"
    if antigo.exists():
        antigo.unlink()
    print("escrito: %s  (%d imagens necessárias)" % (destino, len(imagens)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
