"""Textos institucionais das seções (fonte única).

Aprovados por Marco em 14/12/2026 (revisão final da operação 4.2) como textos definitivos de cada seção.
Aparecem na abertura da seção na homepage e, de forma idêntica, na página principal da seção.
Qualquer mudança é feita só aqui. Textos de subseções (listagens, arquivos anuais, fichas) não entram aqui.
"""

SECOES = {
    "explore": "Descubra as próximas feiras de discos pelo Brasil, acompanhe a agenda de eventos e consulte o histórico de edições realizadas.",
    "conheca": "Descubra lojas de discos, bares de escuta, organizadores, leilões e fabricantes que movimentam a cultura do vinil no Brasil.",
    "mapa": "Feiras, lojas físicas e online, bares de escuta, organizadores, leilões e fabricantes, por município, em uma única visualização do mapeamento.",
    "leia": "Reportagens, crônicas e guias publicados integralmente no Circuito, ligados às feiras, às lojas e ao mapa.",
    "monitor": "Análises e visualizações sobre a cultura do vinil no Brasil, com fonte, método e data de atualização em cada indicador.",
    "participe": "Contribua com o mapeamento do Circuito. Envie informações sobre feiras e lugares, sugira correções ou fale com a redação.",
}


def texto(secao):
    return SECOES[secao]
