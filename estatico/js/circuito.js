/* Circuito do Vinil BR 2027 · comportamento comum do cabeçalho (operação 2.2)
   Painéis de busca e de cidade. A cidade escolhida fica só neste aparelho e não é obrigatória.
   O uso da cidade nos filtros entra nas etapas 3 e 4. */
(function () {
  "use strict";
  var raiz = document.documentElement.getAttribute("data-base") || "/";
  var CHAVE = "circuito-cidade";

  function lerCidade() {
    try { var v = JSON.parse(localStorage.getItem(CHAVE) || "null"); return v && v.nome ? v : null; } catch (e) { return null; }
  }
  function gravarCidade(c) {
    try { if (c) localStorage.setItem(CHAVE, JSON.stringify(c)); else localStorage.removeItem(CHAVE); } catch (e) {}
  }
  function rotulo() {
    var c = lerCidade(), el = document.getElementById("cidade-rotulo");
    if (el) el.textContent = c ? c.nome + ", " + c.uf : "Brasil todo";
  }

  var botoes = { busca: document.getElementById("ferramenta-busca"), cidade: document.getElementById("ferramenta-cidade") };
  var paineis = { busca: document.getElementById("painel-busca"), cidade: document.getElementById("painel-cidade") };

  function abrir(qual) {
    Object.keys(paineis).forEach(function (k) {
      var aberto = k === qual && paineis[k].hidden;
      paineis[k].hidden = !aberto;
      botoes[k].setAttribute("aria-expanded", String(aberto));
      if (aberto) { var campo = paineis[k].querySelector("input"); if (campo) campo.focus(); }
    });
    if (qual === "cidade") carregarCidades();
  }
  Object.keys(botoes).forEach(function (k) {
    if (botoes[k]) botoes[k].addEventListener("click", function () { abrir(k); });
  });
  document.querySelectorAll("[data-fechar-painel]").forEach(function (b) {
    b.addEventListener("click", function () { abrir(null); });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && (!paineis.busca.hidden || !paineis.cidade.hidden)) abrir(null);
  });

  var cidades = null;
  function carregarCidades() {
    if (cidades) return;
    fetch(raiz + "dados/cidades.json").then(function (r) { return r.json(); }).then(function (lista) {
      cidades = lista;
      var dl = document.getElementById("lista-cidades");
      dl.innerHTML = lista.map(function (c) { return '<option value="' + c.nome.replace(/"/g, "&quot;") + ", " + c.uf + '"></option>'; }).join("");
    }).catch(function () { cidades = []; });
  }

  var formCidade = document.getElementById("form-cidade");
  if (formCidade) formCidade.addEventListener("submit", function (e) {
    e.preventDefault();
    var valor = document.getElementById("campo-cidade").value.trim().toLowerCase();
    var achada = (cidades || []).filter(function (c) { return (c.nome + ", " + c.uf).toLowerCase() === valor; })[0];
    var aviso = document.getElementById("cidade-aviso");
    if (!achada) { aviso.textContent = "Escolha uma cidade da lista. Só aparecem municípios com registro no Circuito."; return; }
    aviso.textContent = "";
    gravarCidade({ nome: achada.nome, uf: achada.uf, ibge: achada.ibge });
    rotulo(); abrir(null);
  });
  var todo = document.getElementById("cidade-brasil");
  if (todo) todo.addEventListener("click", function () { gravarCidade(null); rotulo(); abrir(null); });

  rotulo();
})();
