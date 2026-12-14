/* Circuito do Vinil BR 2027 · Homepage (operação 4.2)
   Com uma cidade escolhida no cabeçalho: destaques de feiras e lojas em destaque dentro da cidade.
   Perto de mim: as três lojas físicas com localização exata mais próximas, com a distância. A localização
   fica só na memória da página. */
(function () {
  "use strict";
  var RAIZ = document.documentElement.getAttribute("data-base") || "/";
  var MESES = "jan fev mar abr mai jun jul ago set out nov dez".split(" ");
  var SEMANA = "dom seg ter qua qui sex sáb".split(" ");
  var blocoF = document.querySelector("[data-home-feiras]"), blocoL = document.querySelector("[data-home-lojas]");
  var intro = document.querySelector("[data-home-intro]"), botaoPerto = document.querySelector("[data-home-perto]");
  if (!blocoF || !blocoL) return;
  function esc(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function cidade() { try { var c = JSON.parse(localStorage.getItem("circuito-cidade") || "null"); return c && c.ibge ? c : null; } catch (x) { return null; } }
  function distKm(a, b, c, d) { var R = 6371, p = Math.PI / 180, x = (c - a) * p, y = (d - b) * p;
    var h = Math.sin(x / 2) * Math.sin(x / 2) + Math.cos(a * p) * Math.cos(c * p) * Math.sin(y / 2) * Math.sin(y / 2); return 2 * R * Math.asin(Math.sqrt(h)); }
  function km(d) { return (d < 10 ? d.toFixed(1).replace(".", ",") : Math.round(d)) + " km"; }

  /* Mesmas marcações das linhas geradas no servidor (linha_feira e linha_loja_iniciais) */
  function linhaFeira(f, destaque) {
    var d = new Date(f.d + "T12:00:00");
    return '<a class="row" href="' + RAIZ + f.u + '"><span class="date-badge"><b>' + ("0" + d.getDate()).slice(-2) + "</b><span>" + MESES[d.getMonth()] + "</span><span>" + SEMANA[d.getDay()] + "</span></span>" +
      '<span class="main"><span class="tags">' + (destaque ? '<span class="tag">Destaque da redação</span>' : "") + '<span class="tag st-proxima">● Próxima</span></span>' +
      '<span class="name">' + esc(f.n) + '</span><span class="meta"><span class="mono">' + esc(f.c) + " · " + esc(f.uf) + "</span> · " + f.d.slice(8, 10) + "/" + f.d.slice(5, 7) + "/" + f.d.slice(0, 4) +
      (f.l ? "<br>" + esc(f.l) : "") + (f.o ? "<br>Organização: " + esc(f.o) : "") + '</span></span><span class="go" aria-hidden="true">→</span></a>';
  }
  function linhaLoja(r, dist) {
    var ini = r.n.split(/\s+/).filter(function (p) { return /^[\wÀ-ÿ]/.test(p); }).slice(0, 2).map(function (p) { return p[0]; }).join("").toUpperCase() || "?";
    return '<a class="row" href="' + RAIZ + r.u + '"><span class="store-ini" aria-hidden="true">' + esc(ini) + '</span><span class="main"><span class="name">' + esc(r.n) +
      '</span><span class="meta"><span class="mono">' + esc(r.c) + ", " + esc(r.uf) + "</span>" + (r.e ? " · " + esc(r.e) : "") + (dist != null ? ' · <span class="mono">' + km(dist) + "</span>" : "") +
      '</span></span><span class="go" aria-hidden="true">→</span></a>';
  }

  var cid = cidade();
  var lojas = null;
  function carregarLojas() { return lojas ? Promise.resolve(lojas) : fetch(RAIZ + "dados/conheca/lojas.json").then(function (r) { return r.json(); }).then(function (j) { lojas = j; return j; }); }

  if (cid) {
    var escopo = "em " + cid.nome + ", " + cid.uf;
    blocoF.querySelector("[data-escopo]").textContent = escopo;
    blocoL.querySelector("[data-escopo]").textContent = escopo;
    intro.textContent = "Endereço, cidade e página própria de cada loja do mapeamento, " + escopo + ".";
    /* Feiras: até três marcadas na coluna Destaque dentro da cidade; sem marcação, as próximas em ordem cronológica */
    fetch(RAIZ + "dados/feiras-agenda.json").then(function (r) { return r.json(); }).then(function (j) {
      var daCidade = j.proximas.filter(function (f) { return String(f.m) === String(cid.ibge) && f.d; });
      var marcadas = daCidade.filter(function (f) { return f.x; }).slice(0, 3), editorial = marcadas.length > 0;
      var sel = editorial ? marcadas : daCidade.slice(0, 3);
      blocoF.querySelector("[data-titulo]").textContent = editorial ? "Destaques da redação" : "Próximas feiras";
      blocoF.querySelector("[data-linhas]").innerHTML = sel.length ? sel.map(function (f) { return linhaFeira(f, editorial); }).join("")
        : '<p class="empty">Nenhuma feira próxima ' + esc(escopo) + '. <a class="linkbtn" href="' + RAIZ + 'feiras/?aba=proximas#acervo">Ver o Brasil todo →</a></p>';
    }).catch(function () {});
    /* Lojas: rodízio diário dentro da cidade, como na capa do Conheça */
    carregarLojas().then(function (j) {
      var l = j.registros.filter(function (r) { return String(r.m) === String(cid.ibge); }).sort(function (a, b) { return a.n.localeCompare(b.n, "pt-BR"); });
      if (!l.length) {
        blocoL.querySelector("[data-linhas]").innerHTML = '<p class="empty">Nenhuma loja ' + esc(escopo) + ' neste recorte. Conhece uma loja aí? <a class="linkbtn" href="' + RAIZ + 'participe/">Indicar um lugar →</a></p>';
        return;
      }
      var dia = Math.round((new Date(j.meta.hoje + "T12:00:00") - new Date("2026-01-01T12:00:00")) / 864e5), ini = (dia * 3) % l.length, sel = [];
      for (var i = 0; i < Math.min(3, l.length); i++) sel.push(l[(ini + i) % l.length]);
      blocoL.querySelector("[data-linhas]").innerHTML = sel.map(function (r) { return linhaLoja(r); }).join("");
    }).catch(function () {});
  }

  /* Perto de mim */
  var original = null, aviso = blocoL.querySelector("[data-aviso]");
  botaoPerto.addEventListener("click", function () {
    var linhas = blocoL.querySelector("[data-linhas]");
    if (original !== null) {
      linhas.innerHTML = original; original = null; aviso.hidden = true;
      blocoL.querySelector("[data-titulo]").textContent = "Lojas em destaque";
      botaoPerto.setAttribute("aria-pressed", "false");
      intro.textContent = intro.textContent.replace(" Ordenadas pela distância até você.", "");
      return;
    }
    if (!navigator.geolocation) { aviso.innerHTML = 'Localização indisponível neste aparelho. Use o <a href="' + RAIZ + 'lojas/">Perto de mim em Lojas físicas</a>, com município de referência.'; aviso.hidden = false; return; }
    aviso.textContent = "Buscando sua localização…"; aviso.hidden = false;
    navigator.geolocation.getCurrentPosition(function (pos) {
      carregarLojas().then(function (j) {
        var la = pos.coords.latitude, lo = pos.coords.longitude;
        var l = j.registros.filter(function (r) { return r.la != null; }).map(function (r) { return { r: r, d: distKm(la, lo, r.la, r.lo) }; })
          .sort(function (a, b) { return a.d - b.d; }).slice(0, 3);
        original = linhas.innerHTML;
        linhas.innerHTML = l.map(function (x) { return linhaLoja(x.r, x.d); }).join("");
        blocoL.querySelector("[data-titulo]").textContent = "Lojas perto de você";
        botaoPerto.setAttribute("aria-pressed", "true");
        intro.textContent = intro.textContent + " Ordenadas pela distância até você.";
        aviso.innerHTML = '<a href="' + RAIZ + 'lojas/">Ver todas as lojas por distância →</a>';
      });
    }, function () {
      aviso.innerHTML = 'Não foi possível obter sua localização. Use o <a href="' + RAIZ + 'lojas/">Perto de mim em Lojas físicas</a>, com município de referência.';
    }, { timeout: 20000, maximumAge: 300000 });
  });
})();
