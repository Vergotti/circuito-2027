# Operação 6.4 · Política de privacidade e páginas institucionais · Revisão 2

Entrega de 21/12/2026, com os dois ajustes da avaliação visual da Revisão 1 (commit 523acab, execução nº 102).

## Arquivos alterados (só estes)

- `estatico/css/circuito.css`: uma linha nova, `.inst .met-cab{position:static}`
- `gerador/institucional/politica-de-uso-da-base.md`: atribuição recomendada passa a ser "Fonte: Circuito do Vinil BR, circuitodovinil.com.br"

## Publicação

1. Envie os dois arquivos para as mesmas pastas do repositório, substituindo os atuais.
2. Mensagem de commit:

       Operação 6.4 - Política de privacidade e páginas institucionais - Revisão 2

3. Em Actions, rode "Gerar e publicar o site (testes)" com liberar_queda = nao.

## O que mudou

1. Títulos das seções no desktop: a coluna esquerda usava o comportamento "fixo na rolagem" herdado de Fontes e metodologia.
   O título acompanhava a leitura e, rolando a página, parava junto à base do bloco. Nas quatro páginas institucionais,
   o título agora fica sempre no início do conteúdo. A regra vale só para as páginas institucionais (classe `inst`):
   Fontes e metodologia continua como homologada. No tablet e no celular nada muda.
2. Travessão substituído por vírgula na atribuição recomendada da Política de uso da base.

Tipografia, espaçamentos, margens, colunas, rodapé e demais componentes sem mudança.
