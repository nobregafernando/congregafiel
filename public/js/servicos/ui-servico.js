// Servico de UI - funcoes utilitarias de interface
const UIServico = (() => {
  "use strict";

  const $ = function (sel, scope) { return (scope || document).querySelector(sel); };
  const $$ = function (sel, scope) { return Array.from((scope || document).querySelectorAll(sel)); };

  const MESES_CURTOS = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"];

  function criarDataLocal(valor) {
    if (typeof valor === "string") {
      const correspondencia = valor.match(/^(\d{4})-(\d{2})-(\d{2})$/);
      if (correspondencia) {
        return new Date(
          Number(correspondencia[1]),
          Number(correspondencia[2]) - 1,
          Number(correspondencia[3])
        );
      }
    }

    return new Date(valor);
  }

  // ---------- TOAST ----------
  let toastTimer = null;

  function mostrarToast(mensagem, tipo) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = mensagem;
    el.className = "toast show" + (tipo ? " toast--" + tipo : "");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      el.className = "toast";
    }, 3000);
  }

  // ---------- ESCAPE HTML ----------
  function escaparHtml(str) {
    const div = document.createElement("div");
    div.textContent = str || "";
    return div.innerHTML;
  }

  // ---------- INICIAIS ----------
  function obterIniciais(nome) {
    if (!nome) return "?";
    const partes = nome.trim().split(" ");
    if (partes.length === 1) return partes[0][0].toUpperCase();
    return (partes[0][0] + partes[partes.length - 1][0]).toUpperCase();
  }

  // ---------- FORMATACAO ----------
  function formatarData(dateStr, opcoes) {
    if (!dateStr) return "";
    const d = criarDataLocal(dateStr);
    const opts = opcoes || { day: "2-digit", month: "2-digit", year: "numeric" };
    return d.toLocaleDateString("pt-BR", opts);
  }

  function formatarDataHora(isoStr) {
    const d = new Date(isoStr);
    return d.toLocaleDateString("pt-BR", {
      day: "2-digit",
      month: "short",
      year: "numeric"
    }) + " " + d.toLocaleTimeString("pt-BR", {
      hour: "2-digit",
      minute: "2-digit"
    });
  }

  function formatarMoeda(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
      style: "currency",
      currency: "BRL"
    });
  }

  function formatarDataAtual() {
    const agora = new Date();
    let formatado = agora.toLocaleDateString("pt-BR", {
      weekday: "long",
      day: "numeric",
      month: "long",
      year: "numeric"
    });
    return formatado.charAt(0).toUpperCase() + formatado.slice(1);
  }

  function obterPartesData(dateStr) {
    const d = criarDataLocal(dateStr);
    return { dia: d.getDate(), mes: MESES_CURTOS[d.getMonth()] };
  }

  // ---------- SIDEBAR ----------
  function configurarSidebar(opcoes) {
    const ops = opcoes || {};
    const sidebarEl = $(ops.sidebar || "#sidebar");
    const overlayEl = $(ops.overlay || "#sidebarOverlay");
    const toggleEl = $(ops.toggle || "#sidebarToggle, #menuToggle, #btnHamburger");
    const closeEl = $(ops.close || "#sidebarClose");

    if (!sidebarEl) return;

    const classeAberta = ops.classeAberta || "is-open";
    const classeOverlay = ops.classeOverlay || "is-visible";

    function abrir() {
      sidebarEl.classList.add(classeAberta);
      if (overlayEl) overlayEl.classList.add(classeOverlay);
      document.body.style.overflow = "hidden";
    }

    function fechar() {
      sidebarEl.classList.remove(classeAberta);
      if (overlayEl) overlayEl.classList.remove(classeOverlay);
      document.body.style.overflow = "";
    }

    if (toggleEl) {
      toggleEl.addEventListener("click", function () {
        sidebarEl.classList.contains(classeAberta) ? fechar() : abrir();
      });
    }

    if (closeEl) closeEl.addEventListener("click", fechar);
    if (overlayEl) overlayEl.addEventListener("click", fechar);

    window.addEventListener("resize", function () {
      if (window.innerWidth > 820) fechar();
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && sidebarEl.classList.contains(classeAberta)) {
        fechar();
      }
    });

    return { abrir: abrir, fechar: fechar };
  }

  // ---------- LOGOUT ----------
  function configurarLogout(opcoes) {
    const ops = opcoes || {};
    const seletor = ops.seletor || "#btnLogout, #btnSair";
    const url = ops.url || "../autenticacao/login.html";

    const btn = $(seletor);
    if (!btn) return;

    btn.addEventListener("click", function (e) {
      e.preventDefault();
      SessaoServico.encerrar(url);
    });
  }

  // ---------- POPULAR HEADER ----------
  function popularHeader(sessao, mapeamento) {
    const mapa = mapeamento || {};

    const elNomeIgreja = $(mapa.nomeIgreja || "#churchName, #topbarChurchName, #topbarChurch");
    const elNomeUsuario = $(mapa.nomeUsuario || "#userName, #topbarUserName, #topbarName");
    const elAvatar = $(mapa.avatar || "#userAvatar, #topbarAvatarInitial, #topbarAvatar");

    if (elNomeIgreja) elNomeIgreja.textContent = sessao.nomeIgreja || "Igreja";
    if (elNomeUsuario) elNomeUsuario.textContent = sessao.nome || "";
    if (elAvatar) elAvatar.textContent = obterIniciais(sessao.nome);
  }

  // ---------- VALIDACAO ----------
  function validarEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  }

  // Critério de senha forte: mínimo 8 caracteres + maiúscula + minúscula
  // + número + caractere especial. Usado no cliente e espelhado no servidor.
  function validarForcaSenha(senha) {
    const s = senha || "";
    const requisitos = {
      minimo: s.length >= 8,
      maiuscula: /[A-Z]/.test(s),
      minuscula: /[a-z]/.test(s),
      numero: /\d/.test(s),
      especial: /[^A-Za-z0-9]/.test(s)
    };
    const atendidos = Object.values(requisitos).filter(Boolean).length;
    const valido = atendidos === 5;
    let nivel = "fraca";
    if (valido) nivel = "forte";
    else if (atendidos >= 3) nivel = "media";
    return { valido: valido, nivel: nivel, atendidos: atendidos, requisitos: requisitos };
  }

  // Mensagem padrão usada quando a senha não atende ao critério forte
  const MSG_SENHA_FRACA = "A senha deve ter ao menos 8 caracteres, com maiúscula, minúscula, número e caractere especial";

  // Monta um medidor visual de força de senha logo após o input informado.
  // Requer o CSS compartilhado public/css/senha-forca.css.
  const ROTULOS_REQ = {
    minimo: "8+ caracteres",
    maiuscula: "Letra maiúscula",
    minuscula: "Letra minúscula",
    numero: "Número",
    especial: "Caractere especial"
  };
  const ROTULOS_NIVEL = { fraca: "Fraca", media: "Média", forte: "Forte" };

  function montarMedidorSenha(input) {
    if (!input || input._medidorSenha) return;
    input._medidorSenha = true;

    const medidor = document.createElement("div");
    medidor.className = "senha-forca";
    medidor.setAttribute("aria-live", "polite");

    let reqHtml = "";
    Object.keys(ROTULOS_REQ).forEach(function (chave) {
      reqHtml += '<li data-req="' + chave + '">' + ROTULOS_REQ[chave] + "</li>";
    });

    medidor.innerHTML =
      '<div class="senha-forca__barra"><span class="senha-forca__preenchido"></span></div>' +
      '<div class="senha-forca__rotulo">Força: <strong>—</strong></div>' +
      '<ul class="senha-forca__requisitos">' + reqHtml + "</ul>";

    const grupo = input.closest(".form-group") || input.parentElement;
    (grupo || input).insertAdjacentElement("afterend", medidor);

    const preenchido = medidor.querySelector(".senha-forca__preenchido");
    const rotulo = medidor.querySelector(".senha-forca__rotulo strong");
    const itens = medidor.querySelectorAll(".senha-forca__requisitos li");

    function atualizar() {
      const r = validarForcaSenha(input.value);
      medidor.classList.toggle("senha-forca--ativo", input.value.length > 0);
      medidor.className = medidor.className.replace(/\bsenha-forca--(fraca|media|forte)\b/g, "").trim();
      if (input.value.length > 0) medidor.classList.add("senha-forca--" + r.nivel);
      preenchido.style.width = (r.atendidos / 5 * 100) + "%";
      rotulo.textContent = input.value.length > 0 ? ROTULOS_NIVEL[r.nivel] : "—";
      itens.forEach(function (li) {
        li.classList.toggle("senha-forca__req--ok", !!r.requisitos[li.dataset.req]);
      });
    }

    input.addEventListener("input", atualizar);
    atualizar();
  }

  return {
    $: $,
    $$: $$,
    MESES_CURTOS: MESES_CURTOS,
    mostrarToast: mostrarToast,
    escaparHtml: escaparHtml,
    obterIniciais: obterIniciais,
    formatarData: formatarData,
    formatarDataHora: formatarDataHora,
    formatarMoeda: formatarMoeda,
    formatarDataAtual: formatarDataAtual,
    obterPartesData: obterPartesData,
    configurarSidebar: configurarSidebar,
    configurarLogout: configurarLogout,
    popularHeader: popularHeader,
    validarEmail: validarEmail,
    validarForcaSenha: validarForcaSenha,
    montarMedidorSenha: montarMedidorSenha,
    MSG_SENHA_FRACA: MSG_SENHA_FRACA
  };
})();
