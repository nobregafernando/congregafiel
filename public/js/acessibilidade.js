/**
 * Widget de Acessibilidade - CongregaFiel
 *
 * Componente autossuficiente: injeta seus proprios estilos e marcacao,
 * persiste as preferencias do usuario em localStorage e nao depende de
 * nenhum outro arquivo. Basta incluir <script src=".../js/acessibilidade.js">
 * em qualquer pagina.
 *
 * Recursos:
 *  - Aumentar / diminuir o tamanho da fonte
 *  - Alto contraste
 *  - Modo tons de cinza (escala de cinza)
 *  - Destacar links
 *  - Restaurar padroes
 *
 * Acessivel via teclado (botao focavel, ESC fecha o painel) e com
 * atributos ARIA apropriados.
 */
(function () {
  "use strict";

  // Evita inicializar duas vezes caso o script seja incluido mais de uma vez.
  if (window.__acessibilidadeCarregada) return;
  window.__acessibilidadeCarregada = true;

  var CHAVE_ARMAZENAMENTO = "congregafiel:acessibilidade";
  var ESCALA_MIN = 0.85;
  var ESCALA_MAX = 1.6;
  var ESCALA_PASSO = 0.1;

  var preferencias = carregarPreferencias();

  function carregarPreferencias() {
    var padrao = {
      escala: 1,
      altoContraste: false,
      tonsDeCinza: false,
      destacarLinks: false,
    };
    try {
      var bruto = localStorage.getItem(CHAVE_ARMAZENAMENTO);
      if (!bruto) return padrao;
      var dados = JSON.parse(bruto);
      return Object.assign(padrao, dados);
    } catch (erro) {
      return padrao;
    }
  }

  function salvarPreferencias() {
    try {
      localStorage.setItem(CHAVE_ARMAZENAMENTO, JSON.stringify(preferencias));
    } catch (erro) {
      /* armazenamento indisponivel - segue sem persistir */
    }
  }

  function injetarEstilos() {
    var css = [
      ".acess-fab{position:fixed;right:20px;bottom:20px;z-index:99998;width:56px;height:56px;border-radius:50%;border:none;background:#5A4A3F;color:#fff;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;transition:transform .15s ease,background .15s ease}",
      ".acess-fab:hover{background:#6B5848;transform:scale(1.05)}",
      ".acess-fab:focus-visible{outline:3px solid #F0C674;outline-offset:2px}",
      ".acess-fab svg{width:30px;height:30px}",
      ".acess-painel{position:fixed;right:20px;bottom:88px;z-index:99999;width:280px;max-width:calc(100vw - 40px);background:#fff;color:#3a322c;border-radius:14px;box-shadow:0 10px 40px rgba(0,0,0,.28);padding:16px;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;display:none}",
      ".acess-painel[data-aberto='true']{display:block}",
      ".acess-painel h2{margin:0 0 12px;font-size:16px;font-weight:700;color:#3a322c;display:flex;align-items:center;gap:8px}",
      ".acess-grupo{margin-bottom:12px}",
      ".acess-rotulo{font-size:12px;font-weight:600;color:#7a6f66;text-transform:uppercase;letter-spacing:.04em;margin-bottom:6px;display:block}",
      ".acess-linha{display:flex;gap:8px}",
      ".acess-btn{flex:1;border:1px solid #e0d8d0;background:#faf7f4;color:#3a322c;border-radius:9px;padding:9px 8px;font-size:13px;font-weight:600;cursor:pointer;transition:background .12s ease,border-color .12s ease;display:flex;align-items:center;justify-content:center;gap:6px}",
      ".acess-btn:hover{background:#f0e9e2;border-color:#cfc4b8}",
      ".acess-btn:focus-visible{outline:2px solid #5A4A3F;outline-offset:1px}",
      ".acess-btn[aria-pressed='true']{background:#5A4A3F;border-color:#5A4A3F;color:#fff}",
      ".acess-reset{width:100%;margin-top:4px;border:none;background:transparent;color:#9b5d4d;font-size:13px;font-weight:600;cursor:pointer;padding:8px;border-radius:8px}",
      ".acess-reset:hover{background:#f7ede9}",
      ".acess-fechar{position:absolute;top:10px;right:10px;border:none;background:transparent;color:#9b9189;cursor:pointer;font-size:20px;line-height:1;padding:4px}",
      ".acess-fechar:hover{color:#3a322c}",
      // Efeitos aplicados ao documento
      "html.acess-contraste{filter:contrast(1.35)}",
      "html.acess-cinza{filter:grayscale(1)}",
      "html.acess-contraste.acess-cinza{filter:contrast(1.35) grayscale(1)}",
      "html.acess-links a{text-decoration:underline !important;outline:1px dashed currentColor;outline-offset:2px}",
      "@media print{.acess-fab,.acess-painel{display:none !important}}",
    ].join("");

    var estilo = document.createElement("style");
    estilo.id = "acess-estilos";
    estilo.textContent = css;
    document.head.appendChild(estilo);
  }

  function criarMarcacao() {
    var fab = document.createElement("button");
    fab.type = "button";
    fab.className = "acess-fab";
    fab.setAttribute("aria-label", "Abrir opcoes de acessibilidade");
    fab.setAttribute("aria-expanded", "false");
    fab.setAttribute("aria-controls", "acess-painel");
    fab.innerHTML =
      '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">' +
      '<path d="M12 2a2 2 0 1 1 0 4 2 2 0 0 1 0-4zm9 6.5a1 1 0 0 1-.7 1.2l-5.3 1.5V21a1 1 0 1 1-2 0v-5h-2v5a1 1 0 1 1-2 0v-9.8L3.7 9.7A1 1 0 0 1 4.3 7.8L9 9.1a4 4 0 0 0 6 0l4.7-1.3a1 1 0 0 1 1.3.7z"/>' +
      "</svg>";

    var painel = document.createElement("div");
    painel.className = "acess-painel";
    painel.id = "acess-painel";
    painel.setAttribute("role", "dialog");
    painel.setAttribute("aria-label", "Opcoes de acessibilidade");
    painel.setAttribute("data-aberto", "false");
    painel.innerHTML =
      '<button type="button" class="acess-fechar" aria-label="Fechar painel de acessibilidade">&times;</button>' +
      "<h2>Acessibilidade</h2>" +
      '<div class="acess-grupo">' +
      '<span class="acess-rotulo">Tamanho do texto</span>' +
      '<div class="acess-linha">' +
      '<button type="button" class="acess-btn" data-acao="diminuir" aria-label="Diminuir tamanho do texto">A&minus;</button>' +
      '<button type="button" class="acess-btn" data-acao="aumentar" aria-label="Aumentar tamanho do texto">A&plus;</button>' +
      "</div></div>" +
      '<div class="acess-grupo">' +
      '<span class="acess-rotulo">Visualizacao</span>' +
      '<div class="acess-linha">' +
      '<button type="button" class="acess-btn" data-toggle="altoContraste" aria-pressed="false">Contraste</button>' +
      '<button type="button" class="acess-btn" data-toggle="tonsDeCinza" aria-pressed="false">Tons de cinza</button>' +
      "</div>" +
      '<div class="acess-linha" style="margin-top:8px">' +
      '<button type="button" class="acess-btn" data-toggle="destacarLinks" aria-pressed="false">Destacar links</button>' +
      "</div></div>" +
      '<button type="button" class="acess-reset" data-acao="resetar">Restaurar padroes</button>';

    document.body.appendChild(fab);
    document.body.appendChild(painel);
    return { fab: fab, painel: painel };
  }

  function aplicarPreferencias() {
    var html = document.documentElement;
    html.style.fontSize = preferencias.escala === 1 ? "" : preferencias.escala * 100 + "%";
    html.classList.toggle("acess-contraste", preferencias.altoContraste);
    html.classList.toggle("acess-cinza", preferencias.tonsDeCinza);
    html.classList.toggle("acess-links", preferencias.destacarLinks);

    document.querySelectorAll(".acess-btn[data-toggle]").forEach(function (botao) {
      var chave = botao.getAttribute("data-toggle");
      botao.setAttribute("aria-pressed", preferencias[chave] ? "true" : "false");
    });
  }

  function alternarPainel(fab, painel, forcar) {
    var abrir = typeof forcar === "boolean" ? forcar : painel.getAttribute("data-aberto") !== "true";
    painel.setAttribute("data-aberto", abrir ? "true" : "false");
    fab.setAttribute("aria-expanded", abrir ? "true" : "false");
    if (abrir) {
      var primeiro = painel.querySelector(".acess-btn");
      if (primeiro) primeiro.focus();
    }
  }

  function inicializar() {
    injetarEstilos();
    var refs = criarMarcacao();
    var fab = refs.fab;
    var painel = refs.painel;

    aplicarPreferencias();

    fab.addEventListener("click", function () {
      alternarPainel(fab, painel);
    });

    painel.querySelector(".acess-fechar").addEventListener("click", function () {
      alternarPainel(fab, painel, false);
      fab.focus();
    });

    painel.addEventListener("click", function (evento) {
      var botao = evento.target.closest("[data-acao], [data-toggle]");
      if (!botao) return;

      var acao = botao.getAttribute("data-acao");
      var toggle = botao.getAttribute("data-toggle");

      if (toggle) {
        preferencias[toggle] = !preferencias[toggle];
      } else if (acao === "aumentar") {
        preferencias.escala = Math.min(ESCALA_MAX, +(preferencias.escala + ESCALA_PASSO).toFixed(2));
      } else if (acao === "diminuir") {
        preferencias.escala = Math.max(ESCALA_MIN, +(preferencias.escala - ESCALA_PASSO).toFixed(2));
      } else if (acao === "resetar") {
        preferencias = {
          escala: 1,
          altoContraste: false,
          tonsDeCinza: false,
          destacarLinks: false,
        };
      }

      salvarPreferencias();
      aplicarPreferencias();
    });

    // Fecha o painel com a tecla ESC
    document.addEventListener("keydown", function (evento) {
      if (evento.key === "Escape" && painel.getAttribute("data-aberto") === "true") {
        alternarPainel(fab, painel, false);
        fab.focus();
      }
    });

    // Fecha ao clicar fora do painel
    document.addEventListener("click", function (evento) {
      if (painel.getAttribute("data-aberto") !== "true") return;
      if (painel.contains(evento.target) || fab.contains(evento.target)) return;
      alternarPainel(fab, painel, false);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", inicializar);
  } else {
    inicializar();
  }
})();
