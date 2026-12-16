"""Configuração do gerador do Circuito 2027.

ALLOWLIST aprovada em 13/12/2026 (Etapa 1, operação 1.4).
- "publicar": colunas que podem aparecer em páginas e arquivos públicos.
- "calculo": colunas usadas em cálculos ou nos dados públicos dos mapas, sem aparecer como texto.
Qualquer coluna fora destas listas é descartada na leitura e nunca chega a arquivo algum.
Coluna nova na planilha fica excluída por padrão até sua publicação ser aprovada.
"""

ALLOWLIST = {
    "Feiras": {
        "publicar": ["Nome do Evento", "Estado", "Cidade", "Data", "Local", "Organizador", "Instagram", "Tipo", "Observações"],
        "calculo": ["Destaque"],
        "uf": "Estado", "cidade": "Cidade", "nome": "Nome do Evento",
    },
    "Lojas": {
        "publicar": ["Nome", "Estado", "Cidade", "Endereço", "Bairro", "Instagram", "Observações"],
        "calculo": ["Latitude", "Longitude"],
        "uf": "Estado", "cidade": "Cidade", "nome": "Nome",
    },
    "Lojas Online": {
        "publicar": ["Nome", "Cidade", "Estado", "Site", "Instagram", "Observações"],
        "calculo": [],
        "uf": "Estado", "cidade": "Cidade", "nome": "Nome",
    },
    "Organizadores": {
        # "Email" é de uso interno exclusivo: fora desta lista de propósito.
        "publicar": ["Nome", "Cidade", "Estado", "Feira principal", "Instagram", "Bio", "Site"],
        "calculo": [],
        "uf": "Estado", "cidade": "Cidade", "nome": "Nome",
    },
    "Bares de Escuta": {
        "publicar": ["Nome", "Cidade", "UF", "Endereço", "Bairro", "Instagram", "Tipo"],
        "calculo": ["Latitude", "Longitude"],
        "uf": "UF", "cidade": "Cidade", "nome": "Nome",
    },
    "Leiloes": {
        "publicar": ["Nome", "Cidade", "Estado", "Site", "Instagram", "Descrição"],
        "calculo": [],
        "uf": "Estado", "cidade": "Cidade", "nome": "Nome",
    },
    "Fabricantes": {
        "publicar": ["Nome", "Cidade", "Estado", "Instagram", "Site", "Tipo", "Descrição"],
        "calculo": [],
        "uf": "Estado", "cidade": "Cidade", "nome": "Nome",
    },
    "Guia": {"publicar": ["Título", "Data", "Resumo", "Link", "Imagem"], "calculo": [], "nome": "Título"},
    "Na Agulha": {"publicar": ["Título", "Data", "Resumo", "Link"], "calculo": ["Tipo"], "nome": "Título"},
    "No Lado B": {"publicar": ["Título", "Subtítulo", "Link", "Imagem", "Data"], "calculo": [], "nome": "Título"},
    # "LEIA-ME": fora da publicação (aba inteira).
}

# Abas antigas do Leia (operação 5.5). O site novo não publica nada delas: o Leia vem da planilha editorial. Continuam na
# lista só para que seus textos, já públicos no site atual, não sejam tratados como dado interno. Não entram na trava de
# queda, no relatório de pendências nem no resumo, e a ausência delas não interrompe a geração.
LEGADO_LEIA = ("Guia", "Na Agulha", "No Lado B")

# Nomes de exibição das categorias no resumo
ROTULOS = {
    "Feiras": "Feiras", "Lojas": "Lojas físicas", "Lojas Online": "Lojas online", "Organizadores": "Organizadores",
    "Bares de Escuta": "Bares de escuta", "Leiloes": "Leilões", "Fabricantes": "Fabricantes",
    "Guia": "Leia · Guia", "Na Agulha": "Leia · Na Agulha", "No Lado B": "Leia · No Lado B",
}
