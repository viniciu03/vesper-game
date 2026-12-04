"""Os ambientes do VESPER.

Sete telas: cinco salas jogáveis (o jogador escolhe uma no menu), o
corredor e a saída. Uma partida atravessa exatamente três delas, o que
mantém a sessão curta o bastante para uma fila de estande.

Os textos são curtos de propósito: quem joga está em pé, com gente
esperando atrás.
"""
from __future__ import annotations

from ..config import CURSO, INSTITUICAO
from .roteiro import (Ambiente, Cinema, Dizer, Enigma, Examinar, Final,
                      Hotspot, Ir, Marcar, Narrar, Piscar, Sequencia, Som,
                      Trancado, Tremer, UmaVez)

VESPER = "VESPER"


def _abertura(local: str, primeira_fala: str) -> Sequencia:
    """Roteiro de despertar, igual para os cinco cenários."""
    return Sequencia(
        Narrar("Você acorda com o rosto grudado na mesa.", lento=True),
        Piscar(forte=True),
        Narrar("%s. A luz de emergência está acesa e há poeira demais "
               "para uma sala que você usou hoje de manhã." % local),
        Som("impacto", 0.5),
        Dizer(VESPER, "Permanência fora do horário detectada."),
        Dizer(VESPER, "Sou o sistema de encerramento noturno do %s. Para "
                      "abrir qualquer porta, valide seu vínculo."
                      % INSTITUICAO),
        Narrar(primeira_fala),
    )


# =========================================================================== #
# FASE 1  -  os cinco cenários
# =========================================================================== #
CENARIO_1 = Ambiente(
    ident="cenario_1",
    nome="Clínica Odontológica",
    legenda="bloco de saúde  -  consultório 2",
    imagem="cenarios/1.jpeg",
    trilha="amb_medico",
    fase=1,
    cor_luz="osso",
    rodape="O compressor liga sozinho de vez em quando.",
    ao_entrar=_abertura(
        "Consultório 2",
        "A porta pede um número. Alguma coisa nesta sala sabe qual é."),
    ao_voltar=Narrar("O ar continua com gosto de eugenol."),
    hotspots=[
        Hotspot("cartaz", (0.536, 0.435, 0.042, 0.105),
                "Cartaz na divisória",
                acao=Examinar(
                    "Um poster de anatomia dentária preso na divisória de "
                    "vidro, descascando nas bordas. O título ainda se lê.",
                    pista="Cartaz: a arcada adulta completa tem 32 dentes.")),
        Hotspot("ficha", (0.391, 0.545, 0.152, 0.215),
                "Balcão da recepção",
                acao=Examinar(
                    "A ficha do último atendimento continua aberta sobre o "
                    "balcão. A caligrafia é apressada.",
                    pista="Ficha do último paciente: extração dos 4 sisos, "
                          "concluída.")),
        Hotspot("autoclave", (0.448, 0.468, 0.088, 0.080),
                "Armário de esterilização",
                acao=Examinar(
                    "A autoclave dentro do armário travou em 134 graus. O "
                    "ciclo nunca terminou - e isso foi há muito tempo.",
                    pista="Autoclave parada no meio do ciclo, às 22h14.")),
        Hotspot("cadeira", (0.028, 0.418, 0.178, 0.302),
                "Cadeiras odontológicas",
                acao=Examinar("Uma fileira inteira de cadeiras reclinadas, "
                              "todas no mesmo ângulo. Como se a sala "
                              "tivesse esvaziado de uma vez só.")),
        Hotspot("porta", (0.598, 0.372, 0.070, 0.325),
                "Porta de vidro do fundo",
                cursor="porta",
                acao=Enigma("charada_1", ao_resolver=Sequencia(
                    Som("porta", 0.8),
                    Dizer(VESPER, "Vínculo parcial reconhecido. Prossiga "
                                  "para o corredor."),
                    Marcar("fase1_ok"),
                    Ir("corredor", "cortina")))),
    ],
)


CENARIO_2 = Ambiente(
    ident="cenario_2",
    nome="Laboratório de Engenharia",
    legenda="bloco técnico  -  bancadas 1 a 6",
    imagem="cenarios/2.jpeg",
    trilha="amb_arquivo",
    fase=1,
    cor_luz="ambar",
    rodape="Um transformador zumbe em algum lugar atrás da parede.",
    ao_entrar=_abertura(
        "Laboratório de Engenharia",
        "A porta pede um número. Tem um circuito montado ali que ninguém "
        "chegou a desligar."),
    ao_voltar=Narrar("O zumbido do transformador não para."),
    hotspots=[
        Hotspot("bancada", (0.004, 0.436, 0.142, 0.288), "Bancada 3",
                acao=Examinar(
                    "Três resistores em série, ainda espetados na "
                    "protoboard, no meio das máquinas. Os valores estão "
                    "anotados a caneta na madeira.",
                    pista="Bancada 3, em série: 220 ohms + 330 ohms + "
                          "450 ohms.")),
        Hotspot("multimetro", (0.556, 0.462, 0.038, 0.082),
                "Quadro elétrico",
                acao=Examinar(
                    "O multímetro ficou pendurado no quadro, com o visor "
                    "congelado numa leitura. A bateria durou mais do que "
                    "devia.",
                    pista="Multímetro travado em 12 V na fonte da bancada.")),
        Hotspot("quadro", (0.276, 0.470, 0.220, 0.110),
                "Mesa de montagem",
                acao=Examinar(
                    "Uma demonstração inteira rabiscada na própria mesa, "
                    "apagada pela metade. Só a regra sobreviveu.",
                    pista="Quadro: 'em série, some; em paralelo, inverta'.")),
        Hotspot("manequim", (0.602, 0.430, 0.036, 0.240),
                "Manequim de EPI",
                acao=Examinar("Um manequim de treinamento, de macacão e "
                              "máscara, encostado na coluna ao lado da "
                              "passagem. A viseira está voltada para você. "
                              "Você jura que não estava.")),
        Hotspot("porta", (0.642, 0.340, 0.058, 0.290),
                "Passagem ao lado da coluna",
                cursor="porta",
                acao=Enigma("charada_2", ao_resolver=Sequencia(
                    Som("porta", 0.8),
                    Dizer(VESPER, "Vínculo parcial reconhecido. Prossiga "
                                  "para o corredor."),
                    Marcar("fase1_ok"),
                    Ir("corredor", "cortina")))),
    ],
)


CENARIO_3 = Ambiente(
    ident="cenario_3",
    nome="Biblioteca",
    legenda="acervo geral  -  segundo piso",
    imagem="cenarios/3.jpeg",
    trilha="amb_arquivo",
    fase=1,
    cor_luz="ambar",
    rodape="Papel úmido tem cheiro de pão velho.",
    ao_entrar=_abertura(
        "Biblioteca",
        "A porta pede um número. O balcão de empréstimos ficou aberto no "
        "meio de um atendimento."),
    ao_voltar=Narrar("As estantes parecem mais próximas do que antes."),
    hotspots=[
        Hotspot("balcao", (0.206, 0.548, 0.096, 0.062),
                "Balcão de empréstimos",
                acao=Examinar(
                    "A ficha do último empréstimo continua no balcão, com o "
                    "carimbo de devolução em branco.",
                    pista="Ficha do último leitor: devolução atrasada em "
                          "12 dias.")),
        Hotspot("aviso", (0.240, 0.492, 0.064, 0.052),
                "Quadro de avisos",
                acao=Examinar(
                    "No quadro verde, uma placa esmaltada do tempo em que "
                    "placas eram esmaltadas.",
                    pista="Regulamento: multa de R$ 0,50 por dia de "
                          "atraso.")),
        Hotspot("estante", (0.312, 0.487, 0.402, 0.118), "Estante 004",
                acao=Examinar(
                    "Classificação 004: computação. E a única prateleira "
                    "sem uma única falha - ninguém levava esses livros.",
                    pista="Estante 004 intacta: nenhum livro de computação "
                          "foi emprestado.")),
        Hotspot("corrente", (0.072, 0.622, 0.290, 0.042),
                "Corrente de interdição",
                acao=Examinar("Uma corrente zebrada isolando a entrada do "
                              "acervo. Ela foi posta por dentro - alguém "
                              "trancou a biblioteca estando lá dentro.")),
        Hotspot("porta", (0.118, 0.424, 0.102, 0.144),
                "Porta dupla da biblioteca",
                cursor="porta",
                acao=Enigma("charada_3", ao_resolver=Sequencia(
                    Som("porta", 0.8),
                    Dizer(VESPER, "Vínculo parcial reconhecido. Prossiga "
                                  "para o corredor."),
                    Marcar("fase1_ok"),
                    Ir("corredor", "cortina")))),
    ],
)


CENARIO_4 = Ambiente(
    ident="cenario_4",
    nome="Auditório",
    legenda="bloco central  -  auditório 1",
    imagem="cenarios/4.jpeg",
    trilha="amb_subsolo",
    fase=1,
    cor_luz="sonho",
    rodape="A acústica devolve os seus passos com meio segundo de atraso.",
    ao_entrar=_abertura(
        "Auditório 1",
        "A porta pede um número. O mapa de assentos continua colado na "
        "parede lateral."),
    ao_voltar=Narrar("As poltronas continuam viradas para você."),
    hotspots=[
        Hotspot("mapa", (0.672, 0.466, 0.160, 0.050),
                "Mapa de assentos no quadro",
                acao=Examinar(
                    "O mapa da sala ficou desenhado no quadro branco, com "
                    "as fileiras numeradas à mão.",
                    pista="Mapa: 12 fileiras, 15 poltronas em cada uma.")),
        Hotspot("fita", (0.352, 0.556, 0.242, 0.220),
                "Fileira interditada",
                acao=Examinar(
                    "Uma fileira inteira destoa das outras: as poltronas "
                    "estão rebatidas e presas, ninguém senta ali.",
                    pista="Fileira 7 interditada por inteiro - 15 lugares "
                          "fora de uso.")),
        Hotspot("palco", (0.618, 0.522, 0.272, 0.055), "Palco",
                acao=Examinar(
                    "A mesa da banca continua montada e o púlpito continua "
                    "com o microfone aberto. O evento nunca foi encerrado.",
                    pista="Slide no palco: 'Semana Acadêmica - "
                          "encerramento'.")),
        Hotspot("caixa_som", (0.844, 0.150, 0.094, 0.090),
                "Caixa de som suspensa",
                acao=Examinar("Ela chia baixinho, num auditório sem "
                              "energia. Todos os canais estão no zero, "
                              "menos o do microfone do palco.")),
        Hotspot("placa_saida", (0.268, 0.472, 0.036, 0.042),
                "Placa de saída",
                acao=Examinar("A única luz verde da sala, acesa sobre a "
                              "porta dupla. Ainda funciona.")),
        Hotspot("porta", (0.103, 0.418, 0.116, 0.140),
                "Porta dupla do auditório",
                cursor="porta",
                acao=Enigma("charada_4", ao_resolver=Sequencia(
                    Som("porta", 0.8),
                    Dizer(VESPER, "Vínculo parcial reconhecido. Prossiga "
                                  "para o corredor."),
                    Marcar("fase1_ok"),
                    Ir("corredor", "cortina")))),
    ],
)


CENARIO_5 = Ambiente(
    ident="cenario_5",
    nome="Laboratório de Informática",
    legenda="bloco de %s  -  lab 4" % CURSO,
    imagem="cenarios/5.png",
    trilha="amb_medico",
    fase=1,
    cor_luz="vesper",
    rodape="Doze coolers girando em uma sala que ninguém usa.",
    ao_entrar=_abertura(
        "Laboratório 4",
        "A porta pede um número. As máquinas continuam ligadas, todas na "
        "mesma tela de login."),
    ao_voltar=Narrar("Todos os monitores mostram o mesmo cursor piscando."),
    hotspots=[
        Hotspot("etiqueta", (0.022, 0.588, 0.170, 0.230),
                "Etiqueta de patrimônio",
                acao=Examinar(
                    "Uma etiqueta do setor de patrimônio colada na lateral "
                    "do gabinete, com o inventário da sala.",
                    pista="Patrimônio: 24 máquinas instaladas neste "
                          "laboratório.")),
        Hotspot("ordem", (0.882, 0.470, 0.032, 0.125),
                "Ordem de serviço",
                acao=Examinar(
                    "Uma ordem de serviço plastificada ao lado da porta, "
                    "nunca executada.",
                    pista="Ordem de serviço: 5 máquinas aguardando "
                          "manutenção.")),
        Hotspot("quadro_aviso", (0.752, 0.392, 0.058, 0.215),
                "Tela de projeção",
                acao=Examinar(
                    "A tela ficou meio descida. Presa nela com fita, uma "
                    "folha em letra de professor.",
                    pista="Aviso: 3 máquinas reservadas para o professor.")),
        Hotspot("monitor", (0.686, 0.550, 0.042, 0.115),
                "Monitor aceso",
                acao=Examinar("A tela de login pede uma matrícula. Você "
                              "digita a sua e o campo apaga sozinho.")),
        Hotspot("porta", (0.813, 0.433, 0.068, 0.437),
                "Porta do laboratório",
                cursor="porta",
                acao=Enigma("charada_5", ao_resolver=Sequencia(
                    Som("porta", 0.8),
                    Dizer(VESPER, "Vínculo parcial reconhecido. Prossiga "
                                  "para o corredor."),
                    Marcar("fase1_ok"),
                    Ir("corredor", "cortina")))),
    ],
)


# =========================================================================== #
# FASE 2  -  o corredor
# =========================================================================== #
CORREDOR = Ambiente(
    ident="corredor",
    nome="Corredor Central",
    legenda="fase 2  -  três portas, uma credencial",
    imagem="cenarios/corredor.jpeg",
    trilha="amb_arquivo",
    fase=2,
    cor_luz="osso",
    rodape="A luz de emergência pisca em intervalos irregulares.",
    ao_entrar=Sequencia(
        Narrar("O corredor é mais comprido do que você lembra."),
        Piscar(),
        Dizer(VESPER, "Três portas. Apenas uma aceita credencial de %s."
                      % CURSO),
        Dizer(VESPER, "As outras duas estão lacradas. Insistir nelas não "
                      "faz bem a você."),
    ),
    ao_voltar=Narrar("As três portas continuam onde estavam. Você acha."),
    hotspots=[
        Hotspot("placa", (0.580, 0.484, 0.122, 0.104),
                "Quadro no fim do corredor",
                acao=Examinar(
                    "Um quadro branco quase apagado. Sobrou uma seta a "
                    "caneta, apontando para a esquerda, e a sigla de %s "
                    "ao lado dela." % CURSO,
                    pista="Placa: %s fica à esquerda." % CURSO)),
        Hotspot("porta_esq", (0.148, 0.430, 0.106, 0.300),
                "Porta à esquerda", cursor="porta",
                acao=Enigma("porta_corredor", ao_resolver=Sequencia(
                    Som("porta", 0.9),
                    Dizer(VESPER, "Credencial aceita. Há uma saída adiante."),
                    Marcar("fase2_ok"),
                    Ir("saida", "cortina")))),
        Hotspot("porta_meio", (0.386, 0.396, 0.150, 0.334),
                "Porta do meio", cursor="porta",
                acao=Trancado("A maçaneta gira meio giro e para. Do outro "
                              "lado não há som nenhum - nem eco, nem ar.")),
        Hotspot("porta_dir", (0.838, 0.414, 0.118, 0.344),
                "Porta à direita", cursor="porta",
                acao=Trancado("Lacrada por dentro. A fresta embaixo da "
                              "porta está vedada com fita, do lado de lá.")),
        Hotspot("cadeiras", (0.000, 0.626, 0.126, 0.148),
                "Cadeiras empilhadas",
                acao=Examinar("Carteiras empilhadas contra a parede, como "
                              "quem desocupa uma sala. A etiqueta de "
                              "patrimônio venceu há tanto tempo que o ano "
                              "parece erro de impressão.")),
    ],
)


# =========================================================================== #
# FASE 3  -  a saída
# =========================================================================== #
SAIDA = Ambiente(
    ident="saida",
    nome="Hall de Entrada",
    legenda="fase 3  -  catracas",
    imagem="cenarios/saida.jpeg",
    trilha="amb_subsolo",
    fase=3,
    cor_luz="vesper",
    rodape="Do lado de fora do vidro, está claro. Não deveria estar.",
    ao_entrar=Sequencia(
        Narrar("O hall. As portas de vidro, a recepção vazia, e as "
               "catracas."),
        Piscar(forte=True),
        Dizer(VESPER, "Última validação. A catraca não aceita matrícula, "
                      "só números primos."),
        Narrar("Atrás do vidro há luz do dia. Você entrou aqui de manhã."),
    ),
    ao_voltar=Narrar("A luz atrás do vidro não mudou de intensidade."),
    hotspots=[
        Hotspot("logo", (0.234, 0.386, 0.100, 0.150),
                "Logotipo na parede",
                acao=Examinar("O logotipo da instituição, em relevo na "
                              "parede. Você passou por baixo dele todos os "
                              "dias e nunca reparou no quanto ele é alto.")),
        Hotspot("mural", (0.286, 0.584, 0.072, 0.110), "Mural de avisos",
                acao=Examinar(
                    "Editais sobrepostos, camadas e camadas. O de cima "
                    "anuncia a colação de grau de uma turma que você "
                    "conhece.",
                    pista="Edital no mural: colação de grau da sua turma - "
                          "há muitos anos.")),
        Hotspot("recepcao", (0.600, 0.702, 0.288, 0.262), "Recepção",
                acao=Examinar(
                    "O livro de ponto aberto na última página. A última "
                    "assinatura é a sua, na entrada.",
                    pista="Livro de ponto: sua entrada registrada, sem "
                          "saída.")),
        Hotspot("vidro", (0.396, 0.484, 0.428, 0.152), "Portas de vidro",
                acao=Examinar(
                    "Trancadas por corrente, do lado de dentro. Lá fora o "
                    "campus está inteiro, movimentado, ensolarado.",
                    pista="Do lado de fora: o campus funcionando "
                          "normalmente.")),
        Hotspot("catraca", (0.356, 0.642, 0.242, 0.168), "Catracas",
                cursor="engrenagem",
                acao=Enigma("catraca", ao_resolver=Sequencia(
                    Som("revelar", 0.9),
                    Tremer(14.0, 0.8),
                    Dizer(VESPER, "Vínculo validado."),
                    Marcar("fase3_ok"),
                    Cinema("saida"),
                    Final("amanhecer")))),
    ],
)


# =========================================================================== #
AMBIENTES = {a.ident: a for a in (CENARIO_1, CENARIO_2, CENARIO_3, CENARIO_4,
                                  CENARIO_5, CORREDOR, SAIDA)}

# o que o menu mostra: número, ambiente e uma frase de isca
CENARIOS = [
    (1, CENARIO_1, "Um consultório que parou no meio de um atendimento."),
    (2, CENARIO_2, "Um circuito ligado que ninguém chegou a desligar."),
    (3, CENARIO_3, "Um empréstimo que nunca foi devolvido."),
    (4, CENARIO_4, "Uma plateia de poltronas viradas para você."),
    (5, CENARIO_5, "Vinte e quatro máquinas na mesma tela de login."),
]


def ambiente(ident: str) -> Ambiente:
    return AMBIENTES[ident]


def inicial(cenario: int) -> str:
    return "cenario_%d" % max(1, min(5, cenario))
