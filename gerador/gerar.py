"""Gerador do Circuito 2027 · operação 2.1 (gerador básico).

Uso:
  No GitHub Actions:  python gerador/gerar.py            (lê a planilha-mãe pela conta de serviço)
  Teste local:        python gerador/gerar.py --xlsx arquivo.xlsx

Variáveis de ambiente:
  GOOGLE_SA_KEY, SHEET_ID   credenciais (Secrets do GitHub); nunca impressas nem gravadas
  BASE_PATH                 caminho-base do site: "/circuito-2027/" nos testes, "/" na produção
  SAIDA                     pasta do site gerado (padrão: _site)

Nesta operação o site publicado é só uma página de teste com contagens agregadas.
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
        tabela[(uf, norm(nome))] = {"codigo_ibge": codigo, "municipio": nome, "lat": lat, "lng": lng}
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


def pagina(resumo, base_path):
    teste = base_path != "/"
    linhas = "".join(
        f"<tr><td>{html.escape(ROTULOS[aba])}</td><td>{d['registros']}</td>"
        f"<td>{d['municipios'] if d['municipios'] is not None else '–'}</td>"
        f"<td>{d['sem_municipio'] if d['sem_municipio'] is not None else '–'}</td></tr>"
        for aba, d in resumo["abas"].items()
    )
    robots = '<meta name="robots" content="noindex, nofollow">\n' if teste else ""
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>Circuito 2027 · ambiente de testes</title>
<style>
body{{font:16px/1.5 system-ui,sans-serif;margin:0;padding:32px;color:#1A1A1A;background:#fff}}
h1{{font-size:24px;margin:0 0 6px}} p{{margin:4px 0 18px;color:#6E6E6E}}
table{{border-collapse:collapse;min-width:min(640px,100%)}}
th,td{{text-align:left;padding:8px 12px;border-bottom:1px solid #D3DAE2}}
th{{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:#6E6E6E}}
td+td,th+th{{text-align:right}}
</style>
</head>
<body>
<h1>Circuito 2027 · ambiente de testes</h1>
<p>Operação 2.1 · gerador básico. Dados gerados em {html.escape(resumo['gerado_em_texto'])}. Página fora do Google (noindex).</p>
<table>
<thead><tr><th>Categoria</th><th>Registros</th><th>Municípios</th><th>Sem município reconhecido</th></tr></thead>
<tbody>{linhas}</tbody>
</table>
</body>
</html>
"""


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
    os.makedirs(os.path.join(saida, "dados"), exist_ok=True)
    with open(os.path.join(saida, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina(resumo, base_path))
    with open(os.path.join(saida, "dados", "resumo.json"), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in resumo.items() if k != "gerado_em_texto"}, f, ensure_ascii=False, indent=1)
    if base_path == "/":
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
