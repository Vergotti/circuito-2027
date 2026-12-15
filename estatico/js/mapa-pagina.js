/* Circuito do Vinil BR 2027 · página /mapa/ (operação 4.3)
   Contagem da vista (registros representados e marcadores visíveis), etiqueta da cidade da vista e
   compartilhamento com os filtros. O mapa em si é o módulo único da operação 2.4 (mapa.js). */
(function () {
  "use strict";
  var el = document.querySelector('[data-mapa="completo"][data-endereco]');
  if (!el) return;
  var contagem = document.querySelector("[data-contagem]"), chips = document.querySelector("[data-cidade-vista]");
  var botao = document.querySelector("[data-compartilhar]"), avisoShare = document.querySelector("[data-compartilhar-aviso]");
  function esc(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function fmt(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "."); }
  function pl(n, um, varios) { return fmt(n) + " " + (n === 1 ? um : varios); }

  /* Cidade do cabeçalho sem registros no mapa: a vista mostra o Brasil todo e avisa */
  var cabecalho = null, primeira = true;
  try { cabecalho = JSON.parse(localStorage.getItem("circuito-cidade") || "null"); } catch (x) {}
  var semFiltroNoEndereco = !/[?&](camadas|cidade|id)=/.test(location.search);
  var semCidadeSessao = false;
  try { semCidadeSessao = sessionStorage.getItem("circuito-mapa-sem-cidade") === "1"; } catch (x) {}

  el.addEventListener("circuito-mapa", function (ev) {
    var d = ev.detail;
    var onde = d.cidade ? " em " + esc(d.cidade.nome) + ", " + esc(d.cidade.uf) : "";
    contagem.innerHTML = "<b>" + pl(d.registros, "registro", "registros") + "</b> nesta vista" + onde +
      " · " + pl(d.emPontos, "registro", "registros") + " em " + pl(d.pontos, "ponto", "pontos") + " de endereço exato" +
      " · " + pl(d.emCirculos, "registro", "registros") + " em " + pl(d.circulos, "círculo", "círculos") + " de município";
    if (d.cidade) {
      chips.innerHTML = '<button type="button" class="chip" data-limpar-cidade aria-label="Remover o filtro de ' + esc(d.cidade.nome) +
        ' e ver o Brasil todo">Nesta vista: ' + esc(d.cidade.nome) + ", " + esc(d.cidade.uf) + '<span class="x" aria-hidden="true">✕</span></button>';
      chips.querySelector("[data-limpar-cidade]").addEventListener("click", function () { el._definirCidade(null); });
    } else if (primeira && cabecalho && cabecalho.ibge && semFiltroNoEndereco && !semCidadeSessao) {
      chips.innerHTML = '<p class="mapa-share-aviso">Ainda não há registros no mapa em ' + esc(cabecalho.nome) + ", " + esc(cabecalho.uf) + ". A vista mostra o Brasil todo.</p>";
    } else chips.innerHTML = "";
    primeira = false;
  });

  botao.addEventListener("click", function () {
    var url = location.href.split("#")[0];
    function mostrar(t) { avisoShare.textContent = t; avisoShare.hidden = false; clearTimeout(avisoShare._t); avisoShare._t = setTimeout(function () { avisoShare.hidden = true; }, 6000); }
    if (navigator.share) { navigator.share({ title: "Mapa do Circuito · Circuito do Vinil BR", url: url }).catch(function () {}); return; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { mostrar("Link com os filtros copiado."); }, function () { mostrar("Link desta vista: " + url); });
    } else mostrar("Link desta vista: " + url);
  });
})();
