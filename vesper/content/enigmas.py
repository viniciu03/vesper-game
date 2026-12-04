"""Catálogo de enigmas do VESPER.

São três tipos, um por fase: charada do ambiente (fase 1), questão de
Sistemas de Informação (fase 2) e a catraca de primos (fase 3).

A dificuldade declarada aqui é invisível para o jogador até ele resolver.
Ela controla o custo em lucidez por erro, o prêmio por acerto e o rótulo
revelado no relatório.
"""
from __future__ import annotations

from ..config import CURSO
from ..puzzles.charada import Charada
from ..puzzles.quiz import Quiz
from ..puzzles.selecao import Selecao


# =========================================================================== #
# FASE 1  -  uma charada por cenário, montada com as pistas da própria sala
# =========================================================================== #
def _consultorio(app, e):
    return Charada(
        app, e,
        dificuldade="facil",
        titulo="PORTA DO CONSULTÓRIO",
        subtitulo="clínica odontológica  -  validação de saída",
        pergunta=("Quantos dentes restaram na boca do último paciente "
                  "atendido nesta sala?"),
        respostas=["28", "vinte e oito"],
        unidade="número inteiro",
        dica=("O cartaz diz que um adulto tem 32 dentes. A ficha diz que "
              "foram extraídos os 4 sisos. 32 menos 4."),
    )


def _laboratorio(app, e):
    return Charada(
        app, e,
        dificuldade="dificil",
        titulo="PORTA DO LABORATÓRIO",
        subtitulo="laboratório de engenharia  -  validação de saída",
        pergunta=("Qual é a resistência total do circuito montado na "
                  "bancada 3, em ohms?"),
        respostas=["1000", "1k", "1000 ohms", "1000ohms", "mil"],
        unidade="ohms",
        dica=("Resistores em série somam. Os três valores anotados são "
              "220, 330 e 450."),
    )


def _biblioteca(app, e):
    return Charada(
        app, e,
        dificuldade="medio",
        titulo="PORTA DA BIBLIOTECA",
        subtitulo="acervo geral  -  validação de saída",
        pergunta=("Quanto o último leitor devia de multa, em reais, quando "
                  "o prédio foi fechado?"),
        respostas=["6", "6,00", "6.00", "r$ 6,00", "rs 6,00", "seis"],
        unidade="em reais, só o número",
        dica="Dias de atraso multiplicados pelo valor diário da multa.",
    )


def _auditorio(app, e):
    return Charada(
        app, e,
        dificuldade="medio",
        titulo="PORTA DO AUDITÓRIO",
        subtitulo="auditório central  -  validação de saída",
        pergunta=("Quantos lugares deste auditório ainda estavam liberados "
                  "para uso?"),
        respostas=["165", "cento e sessenta e cinco"],
        unidade="número inteiro",
        dica=("São 12 fileiras de 15 poltronas. Uma fileira inteira está "
              "interditada."),
    )


def _informatica(app, e):
    return Charada(
        app, e,
        dificuldade="facil",
        titulo="PORTA DO LABORATÓRIO",
        subtitulo="laboratório de informática  -  validação de saída",
        pergunta=("Quantas máquinas desta sala sobravam para os alunos?"),
        respostas=["16", "dezesseis"],
        unidade="número inteiro",
        dica=("Do total da etiqueta, tire as que estão em manutenção e as "
              "reservadas ao professor."),
    )


# =========================================================================== #
# FASE 2  -  a porta da esquerda no corredor
# =========================================================================== #
QUESTOES_SI = [
    {
        "pergunta": ("Em um sistema de informação, o que diferencia DADO "
                     "de INFORMAÇÃO?"),
        "alternativas": [
            "Dado é numérico; informação é textual.",
            "Informação é o dado processado e colocado em contexto.",
            "Dado vem do usuário; informação vem do sistema.",
            "São sinônimos: a distinção é apenas histórica.",
        ],
        "correta": 1,
        "dica": ("Pense no caminho: alguém coleta, o sistema processa, "
                 "alguém decide."),
    },
    {
        "pergunta": ("Quais são os componentes clássicos de um sistema de "
                     "informação?"),
        "alternativas": [
            "Apenas hardware e software.",
            "Somente banco de dados e rede.",
            "Pessoas, processos, dados, hardware e software.",
            "Servidor, cliente e cabeamento.",
        ],
        "correta": 2,
        "dica": "Um sistema de informação não é só tecnologia.",
    },
    {
        "pergunta": ("Qual dessas atividades é responsabilidade típica de um "
                     "profissional de Sistemas de Informação?"),
        "alternativas": [
            "Projetar a fundação estrutural do prédio.",
            "Analisar requisitos e traduzir a necessidade do negócio em "
            "solução computacional.",
            "Operar equipamentos de radiologia.",
            "Definir a política fiscal da instituição.",
        ],
        "correta": 1,
        "dica": "A ponte entre o problema do negócio e o sistema.",
    },
    {
        "pergunta": ("Em um banco de dados relacional, para que serve uma "
                     "chave primária?"),
        "alternativas": [
            "Criptografar os dados da tabela.",
            "Ordenar os registros em ordem alfabética.",
            "Identificar cada registro da tabela de forma única.",
            "Fazer o backup automático da tabela.",
        ],
        "correta": 2,
        "dica": "Ela responde: qual linha é esta, e nenhuma outra?",
    },
]


def _porta_corredor(app, e):
    return Quiz(
        app, e,
        questoes=QUESTOES_SI,
        dificuldade="dificil",
        titulo="PORTA DE SERVIÇO",
        subtitulo="corredor central  -  credencial de %s" % CURSO,
        instrucao="Escolha uma alternativa. Clique ou use as teclas A a D.",
    )


# =========================================================================== #
# FASE 3  -  a catraca
# =========================================================================== #
def _catraca(app, e):
    return Selecao(
        app, e,
        quantidade=4,
        colunas=6,
        linhas=2,
        dificuldade="medio",
        titulo="CATRACA DE SAÍDA",
        subtitulo="hall de entrada  -  liberação final",
        enunciado=("O leitor pede quatro números primos para destravar o "
                   "braço da catraca. Marque exatamente quatro."),
    )


# =========================================================================== #
CATALOGO = {
    "charada_1": _consultorio,
    "charada_2": _laboratorio,
    "charada_3": _biblioteca,
    "charada_4": _auditorio,
    "charada_5": _informatica,
    "porta_corredor": _porta_corredor,
    "catraca": _catraca,
}


def criar(ident: str, app, estado):
    """Instância o enigma `ident` já etiquetado para o registro de progresso."""
    fabrica = CATALOGO.get(ident)
    if fabrica is None:
        raise KeyError("enigma desconhecido: %s" % ident)
    enigma = fabrica(app, estado)
    enigma.ident = ident
    return enigma
