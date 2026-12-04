# Dossiê do VESPER

> Gerado por `python tools/dossie_fotos.py`. Não edite à mão.

Ambientação: **UNIARA**, curso de **Sistemas de Informação**.
Uma partida atravessa 3 fases: o cenário escolhido, o corredor e a saída.

## 1. As 7 imagens

Todas vão em `assets/imagens/cenarios/`, com o nome exato da tabela.
Extensão livre: `.jpg`, `.png` ou `.webp`.

| arquivo | ambiente | fase |
| --- | --- | --- |
| `cenarios/1.jpeg` | Clínica Odontológica | 1 |
| `cenarios/2.jpeg` | Laboratório de Engenharia | 1 |
| `cenarios/3.jpeg` | Biblioteca | 1 |
| `cenarios/4.jpeg` | Auditório | 1 |
| `cenarios/5.png` | Laboratório de Informática | 1 |
| `cenarios/corredor.jpeg` | Corredor Central | 2 |
| `cenarios/saida.jpeg` | Hall de Entrada | 3 |

A imagem da saída e reaproveitada na cinemática final e no fundo da tela de desfecho; a do corredor também serve de fundo do menu. Enquanto uma foto não existe, o jogo desenha no lugar uma tela de 'registro corrompido' - da para jogar tudo sem nenhuma imagem.

### Como fotografar

| item | recomendação |
| --- | --- |
| Proporção | 16:9 (o jogo corta o excedente pelo centro) |
| Resolução | 1920x1080 ou mais |
| Câmera | Na altura dos olhos, parada, sem flash |
| Enquadramento | Deixe respiro nas bordas: o jogo aplica deriva de 6% e vinheta forte nos cantos |
| Tratamento com IA | Peça 'abandonado há anos': poeira, mofo, luz de emergência, móveis fora de lugar. Mantenha a arquitetura reconhecível - metade da graça e a pessoa reconhecer o próprio prédio |
| Pessoas | Nenhuma |

## 2. O que e clicável em cada imagem

A coluna **onde na foto** diz que parte do enquadramento o jogo trata como clicável. Se na sua foto o objeto cair em outro lugar, ajuste o `rect` do hotspot em `vesper/content/cenarios.py` (coordenadas de 0 a 1: x, y, largura, altura).

### `cenarios/1.jpeg` - Clínica Odontológica

*bloco de saúde  -  consultório 2*  |  fase 1

| objeto | tipo | onde na foto | pista que entrega |
| --- | --- | --- | --- |
| Cartaz na divisória | pista | centro, meio | Cartaz: a arcada adulta completa tem 32 dentes. |
| Balcão da recepção | pista | centro, meio | Ficha do último paciente: extração dos 4 sisos, concluída. |
| Armário de esterilização | pista | centro, meio | Autoclave parada no meio do ciclo, às 22h14. |
| Cadeiras odontológicas | cenario | terço esquerdo, meio | - |
| Porta de vidro do fundo | ENIGMA | centro, meio | - |

### `cenarios/2.jpeg` - Laboratório de Engenharia

*bloco técnico  -  bancadas 1 a 6*  |  fase 1

| objeto | tipo | onde na foto | pista que entrega |
| --- | --- | --- | --- |
| Bancada 3 | pista | terço esquerdo, meio | Bancada 3, em série: 220 ohms + 330 ohms + 450 ohms. |
| Quadro elétrico | pista | centro, meio | Multímetro travado em 12 V na fonte da bancada. |
| Mesa de montagem | pista | centro, meio | Quadro: 'em série, some; em paralelo, inverta'. |
| Manequim de EPI | cenario | centro, meio | - |
| Passagem ao lado da coluna | ENIGMA | terço direito, meio | - |

### `cenarios/3.jpeg` - Biblioteca

*acervo geral  -  segundo piso*  |  fase 1

| objeto | tipo | onde na foto | pista que entrega |
| --- | --- | --- | --- |
| Balcão de empréstimos | pista | terço esquerdo, meio | Ficha do último leitor: devolução atrasada em 12 dias. |
| Quadro de avisos | pista | terço esquerdo, meio | Regulamento: multa de R$ 0,50 por dia de atraso. |
| Estante 004 | pista | centro, meio | Estante 004 intacta: nenhum livro de computação foi emprestado. |
| Corrente de interdição | cenario | terço esquerdo, meio | - |
| Porta dupla da biblioteca | ENIGMA | terço esquerdo, meio | - |

### `cenarios/4.jpeg` - Auditório

*bloco central  -  auditório 1*  |  fase 1

| objeto | tipo | onde na foto | pista que entrega |
| --- | --- | --- | --- |
| Mapa de assentos no quadro | pista | terço direito, meio | Mapa: 12 fileiras, 15 poltronas em cada uma. |
| Fileira interditada | pista | centro, meio | Fileira 7 interditada por inteiro - 15 lugares fora de uso. |
| Palco | pista | terço direito, meio | Slide no palco: 'Semana Acadêmica - encerramento'. |
| Caixa de som suspensa | cenario | terço direito, parte alta | - |
| Placa de saída | cenario | terço esquerdo, meio | - |
| Porta dupla do auditório | ENIGMA | terço esquerdo, meio | - |

### `cenarios/5.png` - Laboratório de Informática

*bloco de Sistemas de Informação  -  lab 4*  |  fase 1

| objeto | tipo | onde na foto | pista que entrega |
| --- | --- | --- | --- |
| Etiqueta de patrimônio | pista | terço esquerdo, parte baixa | Patrimônio: 24 máquinas instaladas neste laboratório. |
| Ordem de serviço | pista | terço direito, meio | Ordem de serviço: 5 máquinas aguardando manutenção. |
| Tela de projeção | pista | terço direito, meio | Aviso: 3 máquinas reservadas para o professor. |
| Monitor aceso | cenario | terço direito, meio | - |
| Porta do laboratório | ENIGMA | terço direito, meio | - |

### `cenarios/corredor.jpeg` - Corredor Central

*fase 2  -  três portas, uma credencial*  |  fase 2

| objeto | tipo | onde na foto | pista que entrega |
| --- | --- | --- | --- |
| Quadro no fim do corredor | pista | centro, meio | Placa: Sistemas de Informação fica à esquerda. |
| Porta à esquerda | ENIGMA | terço esquerdo, meio | - |
| Porta do meio | trancada | centro, meio | - |
| Porta à direita | trancada | terço direito, meio | - |
| Cadeiras empilhadas | cenario | terço esquerdo, parte baixa | - |

### `cenarios/saida.jpeg` - Hall de Entrada

*fase 3  -  catracas*  |  fase 3

| objeto | tipo | onde na foto | pista que entrega |
| --- | --- | --- | --- |
| Logotipo na parede | cenario | terço esquerdo, meio | - |
| Mural de avisos | pista | terço esquerdo, meio | Edital no mural: colação de grau da sua turma - há muitos anos. |
| Recepção | pista | terço direito, parte baixa | Livro de ponto: sua entrada registrada, sem saída. |
| Portas de vidro | pista | centro, meio | Do lado de fora: o campus funcionando normalmente. |
| Catracas | ENIGMA | centro, parte baixa | - |

## 3. Gabarito

Para quem estiver no estande ajudando quem travar. **Não imprima junto com o resto.**

### Charadas dos cenários (fase 1)

| cenário | pergunta | resposta | conta |
| --- | --- | --- | --- |
| 1 - Clínica Odontológica | Quantos dentes restaram na boca do último paciente atendido nesta sala? | **28** | 32 dentes - 4 sisos |
| 2 - Laboratório de Engenharia | Qual é a resistência total do circuito montado na bancada 3, em ohms? | **1000** | 220 + 330 + 450 (resistores em série) |
| 3 - Biblioteca | Quanto o último leitor devia de multa, em reais, quando o prédio foi fechado? | **6** | 12 dias x R$ 0,50 |
| 4 - Auditório | Quantos lugares deste auditório ainda estavam liberados para uso? | **165** | 12 fileiras x 15 - 15 da fileira interditada |
| 5 - Laboratório de Informática | Quantas máquinas desta sala sobravam para os alunos? | **16** | 24 máquinas - 5 em manutenção - 3 reservadas |

### Corredor (fase 2)

A porta **da esquerda** e a certa. As outras duas só sacodem a tela e mostram o cadeado. A placa de sinalização no centro da a dica.

Questões possíveis (sorteadas a cada partida):

1. Em um sistema de informação, o que diferencia DADO de INFORMAÇÃO?
   - **Informação é o dado processado e colocado em contexto.**
2. Quais são os componentes clássicos de um sistema de informação?
   - **Pessoas, processos, dados, hardware e software.**
3. Qual dessas atividades é responsabilidade típica de um profissional de Sistemas de Informação?
   - **Analisar requisitos e traduzir a necessidade do negócio em solução computacional.**
4. Em um banco de dados relacional, para que serve uma chave primária?
   - **Identificar cada registro da tabela de forma única.**

### Catraca (fase 3)

Doze números sorteados, sempre com exatamente quatro primos. O jogador marca os quatro e confirma. Como o sorteio muda a cada partida, não há gabarito fixo: primo e o número maior que 1 divisível só por 1 e por ele mesmo.

## 4. Dificuldade oculta de cada porta

O jogador nunca vê isto antes de resolver - só no relatório final.

| enigma | classificação |
| --- | --- |
| PORTA DO CONSULTÓRIO | TRIVIAL |
| PORTA DO LABORATÓRIO | SEVERO |
| PORTA DA BIBLIOTECA | MODERADO |
| PORTA DO AUDITÓRIO | MODERADO |
| PORTA DO LABORATÓRIO | TRIVIAL |
| PORTA DE SERVIÇO | SEVERO |
| CATRACA DE SAÍDA | MODERADO |
