"""Gerador do Circuito 2027 · operações 2.1 (gerador básico) e 2.2 (base visual).

Uso:
  No GitHub Actions:  python gerador/gerar.py            (lê a planilha-mãe pela conta de serviço)
  Teste local:        python gerador/gerar.py --xlsx arquivo.xlsx

Variáveis de ambiente:
  GOOGLE_SA_KEY, SHEET_ID   credenciais (Secrets do GitHub); nunca impressas nem gravadas
  BASE_PATH                 caminho-base do site: "/circuito-2027/" nos testes, "/" na produção
  SAIDA                     pasta do site gerado (padrão: _site)

Nesta etapa o site publicado é só uma página de teste, já com o modelo visual comum, e contagens agregadas.
Os registros impressos e o resumo mostram apenas contagens; nunca nomes, endereços ou textos da planilha.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(__file__))
from config import ALLOWLIST, ROTULOS  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUSO = datetime.timezone(datetime.timedelta(hours=-3))


LOG_ARQUIVO = os.environ.get("LOG_ARQUIVO", "")


def log(msg):
    """Imprime e guarda a mesma linha num arquivo, que também passa pela varredura."""
    print(msg, flush=True)
    if LOG_ARQUIVO:
        with open(LOG_ARQUIVO, "a", encoding="utf-8") as f:
            f.write(msg + "\n")


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[’'`´]", "", s)
    s = re.sub(r"[-.]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def municipios():
    with open(os.path.join(RAIZ, "dados", "municipios-br.json"), encoding="utf-8") as f:
        base = json.load(f)
    tabela = {}
    for codigo, nome, uf, lat, lng in base["municipios"]:
        tabela[(uf, norm(nome))] = {"codigo_ibge": codigo, "municipio": nome, "uf": uf, "lat": lat, "lng": lng}
    return tabela


def enriquecer(registros, tabela):
    """Acrescenta o código IBGE. Devolve contagens de registros sem município reconhecido, por aba."""
    sem_municipio = {}
    for aba, lista in registros.items():
        cfg = ALLOWLIST[aba]
        if "uf" not in cfg:
            continue
        faltas = 0
        for r in lista:
            chave = (r.get(cfg["uf"], "").upper(), norm(r.get(cfg["cidade"], "")))
            m = tabela.get(chave)
            if m:
                r["_ibge"] = m["codigo_ibge"]
            else:
                faltas += 1
        sem_municipio[aba] = faltas
    return sem_municipio


def conteudo_teste(resumo):
    """Conteúdo provisório da página de testes: amostra tipográfica e contagens agregadas."""
    e = html.escape
    linhas = "".join(
        f"<tr><td>{e(ROTULOS[aba])}</td><td class='t-dados'>{d['registros']}</td>"
        f"<td class='t-dados'>{d['municipios'] if d['municipios'] is not None else '–'}</td>"
        f"<td class='t-dados'>{d['sem_municipio'] if d['sem_municipio'] is not None else '–'}</td></tr>"
        for aba, d in resumo["abas"].items()
    )
    return f"""<section class="block limite" aria-labelledby="titulo-teste">
<div class="sec-head"><h1 id="titulo-teste"><span class="idx" aria-hidden="true">00</span>Ambiente de testes</h1>
<p class="desc">Operação 2.2 · base visual: tipografia, cores, cabeçalho, rodapé e navegação. Dados gerados em <span class="t-dados">{e(resumo['gerado_em_texto'])}</span>. Página fora do Google.</p></div>
<p class="t-titulo" style="font-size:clamp(34px,4vw,56px)">O maior mapeamento do <span class="r">vinil</span> no Brasil</p>
<p style="max-width:60ch;font-size:18px;line-height:1.62;color:var(--escuro)">Texto corrido em DM Sans. Dados, datas e informações complementares em <span class="t-dados">Space Mono</span>. Títulos e chamadas em Anton.</p>
<p><span class="tag">Etiqueta</span> <span class="tag soft">Etiqueta clara</span> <a class="btn" href="#conteudo">Botão</a> <a class="btn ghost" href="#conteudo">Botão vazado</a> <a class="btn red" href="#conteudo">Botão vermelho</a> <a class="linkbtn" href="#conteudo">Link de ação →</a></p>
</section>
<section class="block tint" aria-labelledby="titulo-contagens"><div class="limite">
<div class="sec-head"><h2 id="titulo-contagens">Contagens da planilha</h2><p class="desc">Totais por categoria, calculados na geração com o código IBGE.</p></div>
<div style="overflow-x:auto"><table class="contagens"><thead><tr><th>Categoria</th><th>Registros</th><th>Municípios</th><th>Sem município reconhecido</th></tr></thead>
<tbody>{linhas}</tbody></table></div>
<style>.contagens{{border-collapse:collapse;width:min(680px,100%);background:var(--branco)}}.contagens th,.contagens td{{text-align:left;padding:10px 14px;border-bottom:1px solid var(--linha)}}.contagens th{{font-family:var(--dados);font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--escuro)}}.contagens td+td,.contagens th+th{{text-align:right}}</style>
</div></section>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", help="ler de um arquivo .xlsx local em vez da planilha-mãe")
    args = ap.parse_args()

    base_path = os.environ.get("BASE_PATH", "/")
    if not base_path.startswith("/") or not base_path.endswith("/"):
        log("Erro: BASE_PATH deve começar e terminar com '/'.")
        return 1
    saida = os.environ.get("SAIDA", os.path.join(RAIZ, "_site"))

    from leitura import ler
    from seguranca import varrer

    log("1. Leitura da planilha (allowlist aplicada na leitura)")
    registros, protegidos, ausentes, faltam_abas = ler(args.xlsx)
    if faltam_abas:
        log(f"   Erro: {len(faltam_abas)} aba(s) esperada(s) não encontrada(s): {', '.join(faltam_abas)}")
        return 1
    if ausentes:
        log(f"   Erro: {len(ausentes)} coluna(s) autorizada(s) não encontrada(s): {', '.join(ausentes)}")
        return 1
    log(f"   Abas lidas: {len(registros)} · valores protegidos em memória para conferência: {len(protegidos)}")

    log("2. Código IBGE")
    sem_municipio = enriquecer(registros, municipios())

    agora = datetime.datetime.now(FUSO)
    resumo = {"gerado_em": agora.isoformat(timespec="minutes"), "gerado_em_texto": agora.strftime("%d/%m/%Y, %Hh%M"), "abas": {}}
    for aba, lista in registros.items():
        cfg = ALLOWLIST[aba]
        tem_mun = "uf" in cfg
        resumo["abas"][aba] = {
            "registros": len(lista),
            "municipios": len({r["_ibge"] for r in lista if "_ibge" in r}) if tem_mun else None,
            "sem_municipio": sem_municipio.get(aba) if tem_mun else None,
        }
        log(f"   {ROTULOS[aba]}: {len(lista)} registros" + (f", {sem_municipio[aba]} sem município reconhecido" if tem_mun else ""))

    log("3. Gravação do site")
    from modelo import pagina
    import shutil
    if os.path.isdir(saida):
        shutil.rmtree(saida)
    shutil.copytree(os.path.join(RAIZ, "estatico"), os.path.join(saida, "estatico"))
    os.makedirs(os.path.join(saida, "dados"), exist_ok=True)
    teste = base_path != "/"
    with open(os.path.join(saida, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina(base_path, "Circuito do Vinil BR · ambiente de testes", conteudo_teste(resumo), noindex=teste))
    # Lista de municípios com registro, para o painel de cidade (dado agregado, sem registro individual)
    tabela_ibge = {v["codigo_ibge"]: v for v in municipios().values()}
    codigos = sorted({r["_ibge"] for lista in registros.values() for r in lista if "_ibge" in r})
    cidades = sorted(({"nome": tabela_ibge[c]["municipio"], "uf": tabela_ibge[c].get("uf", ""), "ibge": c} for c in codigos),
                     key=lambda c: (norm(c["nome"]), c["uf"]))
    with open(os.path.join(saida, "dados", "cidades.json"), "w", encoding="utf-8") as f:
        json.dump(cidades, f, ensure_ascii=False, separators=(",", ":"))
    log(f"   Páginas: 1 · arquivos estáticos copiados · municípios no painel de cidade: {len(cidades)}")
    with open(os.path.join(saida, "dados", "resumo.json"), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in resumo.items() if k != "gerado_em_texto"}, f, ensure_ascii=False, indent=1)
    if not teste:
        with open(os.path.join(saida, "robots.txt"), "w", encoding="utf-8") as f:
            f.write("User-agent: *\nAllow: /\n")

    resumo_md = os.environ.get("GITHUB_STEP_SUMMARY", "")
    if resumo_md:
        with open(resumo_md, "a", encoding="utf-8") as f:
            f.write(f"## Geração do site · {resumo['gerado_em_texto']}\n\n| Categoria | Registros | Municípios | Sem município reconhecido |\n| --- | ---: | ---: | ---: |\n")
            for aba, d in resumo["abas"].items():
                f.write(f"| {ROTULOS[aba]} | {d['registros']} | {d['municipios'] if d['municipios'] is not None else '–'} | {d['sem_municipio'] if d['sem_municipio'] is not None else '–'} |\n")

    log("4. Varredura de segurança dos artefatos (site, registro da execução e resumo)")
    extras = [LOG_ARQUIVO, resumo_md] + [p for p in os.environ.get("VARRER_TAMBEM", "").split(os.pathsep) if p]
    conferidos, problemas = varrer([saida] + extras, protegidos, os.environ.get("SHEET_ID", ""))
    if problemas:
        log(f"   BLOQUEADO: {len(problemas)} problema(s) em {conferidos} arquivo(s) conferido(s).")
        for caminho, tipo in problemas:
            log(f"   - {os.path.basename(caminho)}: {tipo}")
        if resumo_md:
            with open(resumo_md, "a", encoding="utf-8") as f:
                f.write(f"\n**Publicação bloqueada pela varredura de segurança:** {len(problemas)} problema(s). Detalhes no registro da execução, sem os valores.\n")
        return 2
    log(f"   OK: {conferidos} arquivo(s) conferido(s), nenhum problema.")
    if resumo_md:
        with open(resumo_md, "a", encoding="utf-8") as f:
            f.write(f"\n**Varredura de segurança:** {conferidos} arquivo(s) conferido(s), nenhum problema. Publicação liberada.\n")
    with open(os.path.join(saida, "dados", "varredura.json"), "w", encoding="utf-8") as f:
        json.dump({"arquivos_conferidos": conferidos, "problemas": 0}, f)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # nunca imprime a mensagem original, que pode conter dados
        tb = e.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        log(f"Erro inesperado: {type(e).__name__} em {os.path.basename(tb.tb_frame.f_code.co_filename)}, linha {tb.tb_lineno}.")
        sys.exit(1)
