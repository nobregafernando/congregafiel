// redefinir-senha.js - Confirmacao de nova senha apos clique no link do e-mail
(() => {
  "use strict";

  const $ = UIServico.$;

  // ---------- Medidor de força de senha ----------
  UIServico.montarMedidorSenha($("#senha"));

  // ---------- Toggles de senha ----------
  document.querySelectorAll(".toggle-password").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = $("#" + btn.dataset.target);
      if (!input) return;
      const isPassword = input.type === "password";
      input.type = isPassword ? "text" : "password";
      btn.setAttribute("aria-label", isPassword ? "Ocultar senha" : "Mostrar senha");
      const eye = btn.querySelector(".icon-eye");
      const eyeOff = btn.querySelector(".icon-eye-off");
      if (eye) eye.style.display = isPassword ? "none" : "";
      if (eyeOff) eyeOff.style.display = isPassword ? "" : "none";
    });
  });

  // ---------- Extrair access_token do hash da URL ----------
  // O Supabase redireciona para: /redefinir-senha.html#access_token=...&type=recovery&...
  // Em alguns casos, pode vir como ?error=...&error_description=...
  function obterTokenDaUrl() {
    // Hash tem prioridade (fluxo normal do Supabase)
    const hash = window.location.hash.replace(/^#/, "");
    const hashParams = new URLSearchParams(hash);
    const tokenHash = hashParams.get("access_token");
    const tipoHash = hashParams.get("type");
    const erroHash = hashParams.get("error") || hashParams.get("error_code");

    if (tokenHash && (!tipoHash || tipoHash === "recovery")) {
      return { token: tokenHash, erro: null };
    }
    if (erroHash) {
      return { token: null, erro: hashParams.get("error_description") || erroHash };
    }

    // Fallback: query string
    const queryParams = new URLSearchParams(window.location.search);
    const tokenQuery = queryParams.get("access_token");
    const erroQuery = queryParams.get("error") || queryParams.get("error_code");
    if (tokenQuery) return { token: tokenQuery, erro: null };
    if (erroQuery) return { token: null, erro: queryParams.get("error_description") || erroQuery };

    return { token: null, erro: null };
  }

  const { token: accessToken, erro: erroLink } = obterTokenDaUrl();

  if (!accessToken) {
    $("#formState").style.display = "none";
    $("#invalidState").classList.add("active");
    if (erroLink) {
      UIServico.mostrarToast(decodeURIComponent(erroLink.replace(/\+/g, " ")), "error");
    }
    return;
  }

  // Limpar o hash da URL para nao deixar o token visivel (sem recarregar)
  if (window.history && window.history.replaceState) {
    window.history.replaceState(null, "", window.location.pathname);
  }

  // ---------- Helpers de formulario ----------
  function showError(id, msg) {
    const el = $("#" + id);
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    const wrapper = el.previousElementSibling;
    const input = wrapper && wrapper.querySelector ? wrapper.querySelector("input") : null;
    if (input) input.classList.add("input-error");
  }

  function clearErrors() {
    document.querySelectorAll(".error-msg").forEach((e) => {
      e.textContent = "";
      e.classList.remove("show");
    });
    document.querySelectorAll("#formState input").forEach((i) => i.classList.remove("input-error"));
  }

  function setLoading(ativo) {
    const btn = $("#btnRedefinir");
    if (!btn) return;
    btn.disabled = ativo;
    btn.textContent = ativo ? "Salvando..." : "Salvar nova senha";
  }

  // ---------- Submit ----------
  $("#resetForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    clearErrors();

    const senha = $("#senha").value;
    const confirma = $("#senhaConfirma").value;
    let valido = true;

    if (!UIServico.validarForcaSenha(senha).valido) {
      showError("senhaError", UIServico.MSG_SENHA_FRACA);
      valido = false;
    }
    if (senha !== confirma) {
      showError("confirmaError", "As senhas não coincidem");
      valido = false;
    }
    if (!valido) return;

    setLoading(true);
    try {
      await ApiServico.redefinirSenha(accessToken, senha);
      $("#formState").style.display = "none";
      $("#successState").classList.add("active");
      UIServico.mostrarToast("Senha atualizada! Redirecionando para o login...", "success");
      setTimeout(() => {
        window.location.href = "login.html";
      }, 1800);
    } catch (err) {
      const msg = (err && err.message) || "Não foi possível redefinir a senha";
      // Se for token invalido/expirado, mostrar estado de link invalido
      if (/inv[áa]lido|expirad/i.test(msg)) {
        $("#formState").style.display = "none";
        $("#invalidState").classList.add("active");
      }
      UIServico.mostrarToast(msg, "error");
      setLoading(false);
    }
  });
})();
