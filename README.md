# VESPER

Escape room narrativo em Python, ambientado no próprio campus. O jogador
escolhe uma entre cinco salas, resolve a charada que tranca a porta,
atravessa o corredor e sai pela catraca. **De 5 a 10 minutos por partida** -
feito para uma fila de estande de feira de projetos.

> Você dormiu estudando. Quando acordou, o prédio já estava fechado há
> anos, e o sistema de encerramento noturno ainda esta funcionando.

---

## Rodar

```bash
pip install -r requirements.txt
python main.py
```

Precisa de Python 3.10+ e nada mais. **Não precisa de imagem nenhuma para
jogar**: onde falta foto, o jogo desenha uma tela de "registro corrompido"
que faz parte da estética. Os sons também são sintetizados na primeira
execução.

### Modos de apresentação

```bash
python main.py --cenario 3              # começa direto na biblioteca
python main.py --sala corredor          # pula para a fase 2
python main.py --sala saida --lucidez 18  # demonstra a degradação visual
python main.py --final amanhecer        # mostra só o desfecho
```

Úteis no estande: pulam direto para a parte que você quer mostrar.

### Teclas

| tecla | efeito |
| --- | --- |
| clique | interagir / avançar |
| 1 a 5 | escolher o cenário no menu |
| TAB (segurar) | revelar tudo que e clicável |
| J | pistas recolhidas |
| ESC | pausa |
| F11 | tela cheia |
| F12 | captura de tela |
| CTRL+M | mudo |
| F3 | fps e estado interno |

---

## As fotos

**São 7 imagens.** Leia **[DOSSIE.md](DOSSIE.md)**: lista o nome exato de
cada arquivo, o que e clicável em cada uma e onde no enquadramento, além do
gabarito das respostas (útil para ajudar quem travar no estande).

```
assets/imagens/cenarios/1.jpeg          Clínica Odontológica
assets/imagens/cenarios/2.jpeg          Laboratório de Engenharia
assets/imagens/cenarios/3.jpeg          Biblioteca
assets/imagens/cenarios/4.jpeg          Auditório
assets/imagens/cenarios/5.png           Laboratório de Informática
assets/imagens/cenarios/corredor.jpeg   Corredor (fase 2)
assets/imagens/cenarios/saida.jpeg      Hall com as catracas (fase 3)
```

A do corredor também vira fundo do menu; a da saída serve a cinemática e a
tela final. Regenere o dossiê depois de mexer no conteúdo:

```bash
python tools/dossie_fotos.py
```

As áreas clicáveis já estão ancoradas nas fotos que estão em `assets/`.
Trocando uma foto, ajuste o `rect` do hotspot correspondente em
`vesper/content/cenarios.py`. As coordenadas são normalizadas (0 a 1), então
funcionam em qualquer resolução.

---

## Desenho do jogo

### Três fases, sempre

1. **A sala escolhida.** Ao menos três objetos clicáveis, cada um com uma
   pista. A porta abre um terminal com uma charada montada com essas pistas
   (todas as respostas são números - rápido de digitar em pé).
2. **O corredor.** Três portas. Só a da esquerda aceita credencial, com uma
   questão de Sistemas de Informação sorteada de um conjunto, para quem
   esta na fila não decorar a resposta. As outras duas sacodem a tela e
   mostram um cadeado.
3. **A saída.** As catracas pedem quatro números primos, sorteados a cada
   partida entre doze - sempre com exatamente quatro primos, então a
   resposta nunca e ambígua.

### Lucidez

Uma barra de 0 a 100 que e, ao mesmo tempo, placar e câmera. Errar consome;
acertar devolve. Conforme cai, o jogo muda de aparencia:

| faixa | o que acontece |
| --- | --- |
| 75-100 | estavel |
| 50-74 | grão, vinheta fechando, sussurros |
| 25-49 | aberração cromática, fatias deslocadas, **aparecem objetos que não existem** |
| 0-24 | colapso: os rótulos dos objetos reais passam a mentir |

**Não há derrota.** Num estande, ninguém pode ser expulso do jogo no meio da
fila - a lucidez só vira nota no relatório final e assusta pelo caminho.

### Dificuldade oculta

O jogador clica numa porta sem saber no que esta se metendo. A classificação
(TRIVIAL, MODERADO, SEVERO, PESADELO) só aparece depois que ele vence, junto
com o custo do que acabou de fazer.

### Piscada

A tela e o olho do personagem: ela pisca sozinha, com fechamento rápido e
abertura mais lenta. Com a lucidez baixa as piscadas ficam mais frequentes,
e de vez em quando o olho custa a abrir.

---

## Estrutura

```
main.py                     ponto de entrada
vesper/
  config.py                 resolução lógica, paleta, nomes da instituição
  core/     app, cena, assets, audio, estado/save
  fx/       texto, pós-processamento, piscada, transições
  ui/       widgets, cursor
  puzzles/  charada, quiz, selecao
  scenes/   menu, ambiente, enigma, cinema, final
  content/  roteiro (a linguagem), cenarios, enigmas, cinemas, finais
tools/      dossie, testes, empacotamento
```

### Por onde começar a ler

1. **`vesper/content/roteiro.py`** - a mini-linguagem em que o jogo e
   escrito (condições, ações, hotspots, ambientes).
2. **`vesper/content/cenarios.py`** - os sete ambientes declarados nessa
   linguagem. E o roteiro propriamente dito.
3. **`vesper/scenes/ambiente.py`** - o interpretador, e onde a lucidez vira
   apresentação.
4. **`vesper/core/app.py`** - laco principal, pilha de cenas e pipeline de
   render em `_desenhar`.
5. **`vesper/fx/camadas.py`** - pos-processamento e a piscada.
6. **`vesper/puzzles/`** - os três mecanismos, independentes entre si.

Decisoes que valem explicacao, caso perguntem:

- **Tudo e desenhado em 1600x900 logicos** e a GPU escala para a janela
  (`pygame.SCALED`). Por isso os hotspots usam coordenadas de 0 a 1.
- **Nenhum asset externo e obrigatório.** Imagens que faltam viram tela de
  "registro corrompido"; os sons são sintetizados com `wave` + `math` da
  biblioteca padrão, sem numpy.
- **Superfícies desenhadas com `BLEND_ADD` guardam a intensidade no RGB,
  nunca no alfa** - o blend aditivo ignora o alfa e o resultado seria um
  retângulo sólido. Ver `widgets.brilho_retangulo` e `texto_brilhante`.
- **Nada de superfície de tela cheia em cache por intensidade.** Vinheta e
  scanlines ficam em cache uma vez em alfa cheio e são moduladas com
  `set_alpha`; o grão e um ladrilho de 256 px repetido.

### Trocar a ambientação

`INSTITUICAO` e `CURSO` em `vesper/config.py` aparecem no menu, nas falas do
VESPER e no corredor. Trocar os dois reambienta o jogo inteiro sem tocar no
conteúdo.

---

## Verificacao

```bash
python tools/teste_cenas.py         # renderiza tudo e aciona todo hotspot
python tools/teste_jogabilidade.py  # simula as 5 partidas, sem abrir janela
```

O segundo também confere que as respostas das charadas são aceitas, que o
sorteio da catraca sempre tem exatamente quatro primos e que as questões do
quiz estão bem formadas.

---

## Enviar para testar

```bash
python tools/empacotar.py
```

Gera em `dist/`:

| pacote | para quem |
| --- | --- |
| `VESPER-windows-<data>.zip` | qualquer pessoa no Windows, sem instalar nada |
| `VESPER-codigo-<data>.zip` | Mac/Linux, ou quem vai ler o código |

Para mandar **tudo de uma vez** (jogo + fotos + código numa pasta só):

```bash
python tools/pacote_completo.py
```

Gera `dist/VESPER/` e o zip `VESPER-completo-<data>.zip` (~23 MB). Tudo fica
no mesmo nível - `VESPER.exe` ao lado de `main.py`, `vesper/`, `assets/`,
`README.md` e `DOSSIE.md`. O executável e o `python main.py` compartilham a
mesma pasta `assets/` e o mesmo `saves/`, entao as fotos existem uma vez só.

O `LEIA-ME.txt` na raiz explica os dois caminhos (clicar no `.exe` ou rodar
com Python) e avisa que o `DOSSIE.md` tem o gabarito.

Avise que o Windows mostra "O Windows protegeu o computador" na primeira
vez (todo executável sem assinatura paga): **Mais informações > Executar
assim mesmo**.

**Trocar as fotos depois não exige reempacotar.** O jogo procura as imagens
primeiro numa pasta `assets/imagens/` ao lado do executável. Para atualizar
a prévia de alguém, mande só a pasta `assets/`.

Para conferir um pacote antes de mandar:

```bash
dist\VESPER.exe --autoteste
```

Sobe o jogo, desenha alguns quadros, testa áudio e escrita em disco, conta
quantas fotos já estão no lugar e grava um relatório em `autoteste.txt`.
