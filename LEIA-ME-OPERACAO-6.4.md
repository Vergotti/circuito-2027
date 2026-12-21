# Operação 6.4 · Política de privacidade e páginas institucionais · Revisão 1

Entrega de 21/12/2026. Implementação no ambiente de testes, autorizada pelo editor em 21/12.

## Arquivos

Novos:
- `gerador/paginas_institucionais.py`
- `gerador/institucional/sobre.md`
- `gerador/institucional/criterios-de-curadoria.md`
- `gerador/institucional/politica-de-uso-da-base.md`
- `gerador/institucional/privacidade.md` (Política de privacidade v1.1)

Alterados:
- `gerador/gerar.py` (chama o novo módulo depois de Fontes e metodologia; 5 linhas)
- `gerador/seguranca.py` (exceção para o e-mail institucional só nas páginas de Privacidade e de Política de uso da base)
- `estatico/css/circuito.css` (1 regra: no tablet e no celular, a coluna vazia do bloco de abertura não ocupa espaço)

## Publicação

1. Envie os arquivos para as mesmas pastas do repositório `Vergotti/circuito-2027`, mantendo a pasta `gerador/institucional/`.
2. Mensagem de commit:

       Operação 6.4 - Política de privacidade e páginas institucionais - Revisão 1

3. Em Actions, rode "Gerar e publicar o site (testes)" com liberar_queda = nao.

## Páginas

- /sobre/
- /criterios-de-curadoria/
- /politica-de-uso-da-base/
- /privacidade/

Composição de Fontes e metodologia, sem componente novo: trilha, rótulo O CIRCUITO, título, frase de destaque no lugar
da descrição, abertura e uma seção por subtítulo (##), com subtítulos internos (###) e listas no estilo já aprovado.
A forma de atribuição da Política de uso da base usa o bloco de citação de Fontes e metodologia.

## Textos

Os arquivos .md guardam os textos aprovados sem nenhuma alteração. O gerador só converte a marcação.
Único acréscimo: o e-mail circuitodovinil@gmail.com, com link, ao final de "Parcerias e solicitações especiais".
O e-mail da Política de privacidade já faz parte do texto aprovado (item 10) e também ganhou link.

## GA4 em módulo (Política de privacidade)

`MEDICAO_GA4 = True` em `gerador/paginas_institucionais.py` publica o texto v1.1 completo.
Contingência sem GA4: trocar para `False` e criar `gerador/institucional/privacidade-sem-ga4.md` com o novo item 6
aprovado pelo editor. O gerador troca o item 6 por esse texto e tira a linha do Google Analytics do item 7.
Sem o arquivo, a geração para com erro, para nunca publicar texto não aprovado.
