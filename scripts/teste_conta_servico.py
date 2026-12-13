"""Teste da conta de serviço do Google para a planilha do Circuito do Vinil BR.

MODO=copia (fase 1): cópia privada, em repositório privado.
MODO=mae   (fase 2): planilha-mãe, em repositório PÚBLICO. Os registros são públicos, então este modo
                     mostra só contagens: nenhum nome de coluna e nenhum dado. A planilha-mãe continua
                     pública até 14 dias depois da troca, por isso o acesso sem login é esperado e só informado.

Verifica três coisas:
  1. Leitura: a conta lê todas as abas da cópia (só estrutura e contagens; nenhum dado de registro é impresso).
  2. Escrita: o Google recusa a alteração por falta de permissão de edição (a conta é só Leitora).
     A tentativa é inofensiva: regrava o título da planilha com o mesmo título. Se fosse aceita, nada mudaria.
  3. Privacidade: sem login, a cópia nega o acesso (resultado claro, não apenas a ausência de dados).

A comparação com a exportação de 12/12 é informativa e não afeta a aprovação.

Variáveis de ambiente (vindas dos Secrets do GitHub):
  GOOGLE_SA_KEY  conteúdo completo do arquivo JSON da chave da conta de serviço
  SHEET_ID       ID da cópia da planilha (trecho entre /d/ e /edit no endereço)
"""
import json
import os
import sys

import requests
from google.auth.transport.requests import AuthorizedSession
from google.oauth2 import service_account

ESCOPO_LEITURA = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
# Escopo amplo só para provar que a recusa vem do compartilhamento como Leitor, e não do escopo.
ESCOPO_ESCRITA = ["https://www.googleapis.com/auth/spreadsheets"]
RESUMO = os.environ.get("GITHUB_STEP_SUMMARY")
MODO = os.environ.get("MODO", "copia").strip().lower()

# Linhas com a primeira coluna preenchida na exportação .xlsx de 12/12/2026, para comparação.
REFERENCIA_12_12 = {
    "Feiras": 715, "Lojas": 562, "Lojas Online": 114, "Organizadores": 29, "Guia": 6,
    "Na Agulha": 52, "No Lado B": 16, "Fabricantes": 7, "Bares de Escuta": 57, "Leiloes": 10, "LEIA-ME": 2,
}


def escrever(linhas):
    texto = "\n".join(linhas) + "\n"
    print(texto)
    if RESUMO:
        with open(RESUMO, "a", encoding="utf-8") as f:
            f.write(texto)


def falhar(msg):
    escrever(["## Teste falhou", "", msg])
    sys.exit(1)


def credencial(info, escopo):
    try:
        return service_account.Credentials.from_service_account_info(info, scopes=escopo)
    except (ValueError, KeyError):
        falhar("A chave não tem o formato de uma conta de serviço. Gere a chave em JSON de novo.")


def main():
    chave = os.environ.get("GOOGLE_SA_KEY", "").strip()
    sheet_id = os.environ.get("SHEET_ID", "").strip()
    if not chave:
        falhar("O secret GOOGLE_SA_KEY está vazio ou não existe.")
    if not sheet_id:
        falhar("O secret SHEET_ID está vazio ou não existe.")
    try:
        info = json.loads(chave)
    except json.JSONDecodeError:
        falhar("GOOGLE_SA_KEY não é um JSON válido. Cole o conteúdo inteiro do arquivo da chave.")

    base = f"https://sheets.googleapis.com/v4/spreadsheets/{sheet_id}"
    leitura = AuthorizedSession(credencial(info, ESCOPO_LEITURA))

    # 1. Leitura
    r = leitura.get(base, params={"fields": "properties.title,sheets.properties.title"}, timeout=60)
    if r.status_code == 404:
        falhar("Planilha não encontrada. Confira o SHEET_ID.")
    if r.status_code == 403:
        msg = r.json().get("error", {}).get("message", "")
        if "has not been used" in msg or "disabled" in msg:
            falhar("A Google Sheets API não está ativada no projeto do Google Cloud.")
        falhar(f"Sem permissão. Compartilhe a cópia com {info.get('client_email')} como Leitor.")
    if r.status_code != 200:
        falhar(f"Erro inesperado da API: HTTP {r.status_code}.")

    meta = r.json()
    titulo = meta["properties"]["title"]
    abas = [s["properties"]["title"] for s in meta.get("sheets", [])]
    leitura_ok = True

    linhas = [
        "## 1. Leitura",
        "",
        f"- Conta: `{info.get('client_email')}`",
        f"- Modo: {'planilha-mãe (fase 2)' if MODO == 'mae' else 'cópia privada (fase 1)'}",
        f"- Planilha: {titulo}",
        f"- Abas encontradas: {len(abas)}",
        "",
        "| Aba | Leitura | Linhas com 1ª coluna preenchida | Exportação de 12/12 | Comparação | Colunas no cabeçalho |",
        "| --- | --- | ---: | ---: | --- | --- |",
    ]
    divergencias = []
    for aba in abas:
        rv = leitura.get(f"{base}/values/'{aba}'", timeout=60)
        ref = REFERENCIA_12_12.get(aba)
        if rv.status_code != 200:
            leitura_ok = False
            linhas.append(f"| {aba} | FALHOU (HTTP {rv.status_code}) | | {ref if ref is not None else ''} | | |")
            continue
        valores = rv.json().get("values", [])
        cabecalho = valores[0] if valores else []
        primeira = sum(1 for v in valores[1:] if v and str(v[0]).strip())
        nomes = [str(c).strip() for c in cabecalho if str(c).strip()]
        # No modo da planilha-mãe (repositório público), só a quantidade de colunas.
        colunas = str(len(nomes)) if MODO == "mae" else f"{len(nomes)}: " + ", ".join(nomes)
        if ref is None:
            comp = "aba fora da referência"
            divergencias.append(f"{aba}: aba não existia na exportação de 12/12")
        elif primeira == ref:
            comp = "igual"
        else:
            comp = f"diferente ({primeira - ref:+d})"
            divergencias.append(f"{aba}: {primeira} linhas, referência {ref} ({primeira - ref:+d})")
        linhas.append(f"| {aba} | OK | {primeira} | {ref if ref is not None else '-'} | {comp} | {colunas} |")
    for aba in REFERENCIA_12_12:
        if aba not in abas:
            divergencias.append(f"{aba}: aba da referência não encontrada na cópia")
    linhas += [
        "",
        "Leitura: **OK**, todas as abas lidas." if leitura_ok else "Leitura: **FALHOU** em alguma aba.",
        "",
        "**Comparação com a exportação de 12/12** (informativa, não afeta a aprovação):",
        "",
    ]
    linhas += [f"- Divergência: {d}" for d in divergencias] if divergencias else ["- Nenhuma divergência."]
    linhas.append("")

    # 2. Escrita (deve ser recusada)
    escrita = AuthorizedSession(credencial(info, ESCOPO_ESCRITA))
    rw = escrita.post(
        f"{base}:batchUpdate",
        json={"requests": [{"updateSpreadsheetProperties": {"properties": {"title": titulo}, "fields": "title"}}]},
        timeout=60,
    )
    erro = {}
    try:
        erro = rw.json().get("error", {})
    except ValueError:
        pass
    estado = erro.get("status", "")
    mensagem = erro.get("message", "")
    motivos = [d.get("reason", "") for d in erro.get("details", []) if isinstance(d, dict)]
    outro_motivo = (
        "has not been used" in mensagem
        or "disabled" in mensagem
        or "ACCESS_TOKEN_SCOPE_INSUFFICIENT" in motivos
        or "SERVICE_DISABLED" in motivos
        or "insufficient authentication scopes" in mensagem.lower()
    )
    if rw.status_code == 403 and estado == "PERMISSION_DENIED" and not outro_motivo:
        escrita_resultado = "negada"
        texto_escrita = "Escrita: **recusada por falta de permissão de edição**, como esperado."
    elif rw.status_code == 200:
        escrita_resultado = "aceita"
        texto_escrita = "Escrita: **ALERTA: foi aceita.** Confira se a conta está como Leitor na cópia (nada foi alterado: o título regravado é o mesmo)."
    else:
        escrita_resultado = "inconclusiva"
        texto_escrita = "Escrita: **inconclusiva.** A recusa não veio da falta de permissão de edição; veja o código e o motivo acima."
    escrita_recusada = escrita_resultado == "negada"
    linhas += [
        "## 2. Escrita",
        "",
        "Tentativa de alteração inofensiva (regravar o título com o mesmo título).",
        "",
        f"- Resposta: HTTP {rw.status_code}",
        f"- Código do Google: {estado or 'nenhum'}",
        f"- Motivo: {', '.join(m for m in motivos if m) or 'não informado'}",
        "",
        texto_escrita,
        "",
    ]

    # 3. Privacidade: duas portas de leitura sem login.
    def sem_login(url):
        try:
            resp = requests.get(url, allow_redirects=False, timeout=60)
        except requests.RequestException:
            return "inconclusivo", "sem resposta"
        tipo = resp.headers.get("Content-Type", "")
        destino = resp.headers.get("Location", "")
        if resp.status_code in (301, 302, 303, 307, 308) and "accounts.google.com" in destino:
            return "negado", f"HTTP {resp.status_code}, redirecionado para o login do Google"
        if resp.status_code in (401, 403):
            return "negado", f"HTTP {resp.status_code}"
        if resp.status_code == 200 and ("text/csv" in tipo or "text/plain" in tipo):
            return "exposto", f"HTTP 200, conteúdo {tipo.split(';')[0]}"
        return "inconclusivo", f"HTTP {resp.status_code}, conteúdo {tipo.split(';')[0] or 'não informado'}"

    portas = [
        ("Consulta gviz", f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv"),
        ("Exportação CSV", f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"),
    ]
    resultados = [(nome, *sem_login(url)) for nome, url in portas]
    linhas += ["## 3. Privacidade da cópia", "", "| Acesso sem login | Resultado | Resposta |", "| --- | --- | --- |"]
    linhas += [f"| {n} | {r} | {d} |" for n, r, d in resultados]
    estados = [r for _, r, _ in resultados]
    if MODO == "mae":
        # A planilha-mãe é pública de propósito até 14 dias após a troca: o site atual depende disso.
        privada = True  # não entra na aprovação da fase 2
        if "exposto" in estados:
            privacidade = "pública (esperado)"
            texto_priv = "Acesso sem login: **aberto, como esperado** enquanto o site atual depender da planilha pública. Informativo."
        elif all(e == "negado" for e in estados):
            privacidade = "privada (inesperado)"
            texto_priv = "**ATENÇÃO:** a planilha-mãe negou acesso sem login. O site atual pode ter parado de ler os dados. Confira o compartilhamento."
        else:
            privacidade = "inconclusiva"
            texto_priv = "Acesso sem login: **inconclusivo.** Informativo."
        linhas[linhas.index("## 3. Privacidade da cópia")] = "## 3. Acesso público da planilha-mãe (informativo)"
    elif "exposto" in estados:
        privacidade = "exposta"
        texto_priv = "**ALERTA: a cópia entregou dados sem login.** Restrinja o compartilhamento."
        privada = False
    elif all(e == "negado" for e in estados):
        privacidade = "privada"
        texto_priv = "Privacidade: **acesso sem login negado nas duas portas.**"
        privada = True
    else:
        privacidade = "inconclusiva"
        texto_priv = "Privacidade: **inconclusiva.** Nenhum dado foi entregue, mas a recusa não foi clara. Conferir manualmente."
        privada = False
    if MODO == "mae" and privacidade == "privada (inesperado)":
        privada = False
    linhas += ["", texto_priv, ""]

    aprovado = leitura_ok and escrita_recusada and privada
    linhas += [
        "## Resultado",
        "",
        f"- Leitura: {'OK' if leitura_ok else 'falhou'}",
        f"- Escrita: {escrita_resultado}",
        f"- {'Acesso público' if MODO == 'mae' else 'Privacidade'}: {privacidade}",
        f"- Divergências com a referência: {len(divergencias)} (informativo)",
        "",
        f"**Fase {'2' if MODO == 'mae' else '1'} aprovada.**" if aprovado else f"**Fase {'2' if MODO == 'mae' else '1'} não aprovada.** Veja os itens acima.",
    ]
    escrever(linhas)
    if not aprovado:
        sys.exit(1)


if __name__ == "__main__":
    main()
