"""O desfecho do VESPER.

Um final só: quem passa a catraca, sai. A variação entre partidas vem do
cenário escolhido, do tempo e dos erros -- que viram o relatório.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FinalDef:
    ident: str
    titulo: str
    epigrafe: str
    cor: str                      # chave em config.CORES
    imagem: str
    paragrafos: list[str] = field(default_factory=list)
    epilogo: str = ""


AMANHECER = FinalDef(
    ident="amanhecer",
    titulo="VOCÊ SAIU",
    epigrafe="encerramento da permanência",
    cor="vesper",
    imagem="cenarios/saida.jpeg",
    paragrafos=[
        "O campus está cheio. Gente atravessando o pátio com fone de "
        "ouvido, fila na cantina, alguém discutindo um trabalho em voz alta "
        "perto da escada.",
        "Ninguém olha para você. Ninguém estranha a poeira no seu ombro.",
        "Você se vira para o prédio de onde acabou de sair. As janelas "
        "estão emparedadas com tapumes, e há uma placa na frente da porta "
        "que você empurrou há dez segundos: INTERDITADO.",
        "A data na placa tem quatro números. Você faz a conta de cabeça "
        "duas vezes, porque na primeira o resultado não pode estar certo.",
    ],
    epilogo=("O sistema de encerramento noturno nunca foi desligado. Ele "
             "só ficou sem ninguém para encerrar - até hoje de manhã, "
             "quando você sentou naquela mesa e cochilou."),
)


FINAIS = {f.ident: f for f in (AMANHECER,)}


def final(ident: str) -> FinalDef:
    return FINAIS[ident]
