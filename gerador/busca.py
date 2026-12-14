"""Busca global (operação 4.1): /busca/?q=termo.

- Índice em dados/busca.json, só com campos públicos que as fichas já mostram (nome, município, UF, perfil do
  Instagram, endereço da ficha e, conforme a categoria, data, situação, local, organizador, endereço físico,
  classificação). Nenhuma coluna fora da allowlist.
- A página é estática; o navegador carrega o índice e filtra.
- Categorias numa lista ordenada, para o Leia entrar na etapa 5 como mais uma categoria do índice.
"""
import html
import json
import os

import componentes as c
import fichas_feiras as ff

e = html.escape
CATEGORIAS = [  # chave, aba, rótulo, rota da listagem
    ("feiras", "Feiras", "Feiras", "feiras/"),
    ("lojas", "Lojas", "Lojas físicas", "lojas/"),
    ("online", "Lojas Online", "Lojas online", "lojas-online/"),
    ("bares", "Bares de Escuta", "Bares de escuta", "bares-de-escuta/"),
    ("organizadores", "Organizadores", "Organizadores", "organizadores/"),
    ("leiloes", "Leiloes", "Leilões", "leiloes/"),
    ("fabricantes", "Fabricantes", "Fabricantes", "fabricantes/"),
]


def perfil(r):
    ig = c.instagram_url(r.get("Instagram"))
    return ig.rstrip("/").rsplit("/", 1)[-1] if ig else ""


def item(chave, aba, r, hoje):
    uf = r.get("UF") or r.get("Estado", "")
    x = {"k": chave, "n": r.get("Nome do Evento") or r.get("Nome", ""), "c": r.get("Cidade", ""), "uf": uf, "u": r["_url"]}
    h = perfil(r)
    if h:
        x["h"] = h
    if chave == "feiras":
        x["s"] = ff.situacao(r, hoje)
        for k2, campo in (("d", "Data"), ("l", "Local"), ("o", "Organizador")):
            if r.get(campo):
                x[k2] = r[campo][:10] if k2 == "d" else r[campo]
    else:
        ig = c.instagram_url(r.get("Instagram"))
        if ig:
            x["i"] = ig
        if chave in ("lojas", "bares") and r.get("Endereço"):
            x["e"] = r["Endereço"]
        if chave == "bares" and r.get("Tipo"):
            x["t"] = r["Tipo"]
        if chave == "online" and c.site_url(r.get("Site")):
            x["si"] = c.site_url(r.get("Site"))
    return x


def gerar(registros, hoje, base, saida, gravar):
    idx = []
    cont = {}
    for chave, aba, rot, rota in CATEGORIAS:
        lista = registros.get(aba, [])
        cont[aba] = len(lista)
        idx += [item(chave, aba, r, hoje) for r in lista]
    os.makedirs(os.path.join(saida, "dados"), exist_ok=True)
    with open(os.path.join(saida, "dados", "busca.json"), "w", encoding="utf-8") as fp:
        json.dump({"categorias": [[k, r, rota] for k, _, r, rota in CATEGORIAS], "registros": idx}, fp, ensure_ascii=False, separators=(",", ":"))
    vazio = c.estado_vazio(base, "Nada por aqui", "Nenhum registro do Circuito corresponde a esta busca. Tente o nome de uma feira ou de uma loja, um município ou um perfil do Instagram.", [("Ver as feiras", "feiras/")])
    corpo = f"""<div class="limite pagina-explore" data-busca>
{c.trilha(base, [("Início", ""), ("Busca", None)])}
<div class="page-head"><div><p class="kicker">BUSCA GLOBAL</p><h1>Resultados</h1></div>
<p class="desc" data-busca-desc>Busca em todos os registros do Circuito: feiras, lojas físicas, lojas online, bares de escuta, organizadores, leilões e fabricantes.</p></div>
<p class="cat-note" data-busca-total aria-live="polite">Use a busca no topo da página para procurar pelo nome, pelo município ou pelo perfil do Instagram.</p>
<div data-busca-grupos></div>
<div class="list-wrap" data-vazio hidden>{vazio}</div>
</div>"""
    gravar("busca/index.html", corpo, titulo="Busca · Circuito do Vinil BR",
           descricao="Busca global nos registros do Circuito do Vinil BR: feiras, lojas, bares de escuta, organizadores, leilões e fabricantes.",
           ativo="", js_extra=["busca.js"])
    return {"indice": len(idx), "por_aba": cont}
