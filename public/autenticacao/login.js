// login.js - Servico de login com Supabase via API
(() => {
  "use strict";

  const $ = UIServico.$;

  // Toggle senha
  const toggleBtn = $(".toggle-password");
  if (toggleBtn) {
    toggleBtn.addEventListener("click", () => {
      const input = $("#" + toggleBtn.dataset.target);
      if (!input) return;
      const isPassword = input.type === "password";
      input.type = isPassword ? "text" : "password";
      toggleBtn.setAttribute("aria-label", isPassword ? "Ocultar senha" : "Mostrar senha");
      $(".icon-eye", toggleBtn).style.display = isPassword ? "none" : "";
      $(".icon-eye-off", toggleBtn).style.display = isPassword ? "" : "none";
    });
  }

  function showError(id, msg) {
    const el = $("#" + id);
    const input = el?.previousElementSibling?.querySelector("input");
    if (el) { el.textContent = msg; el.classList.add("show"); }
    if (input) input.classList.add("input-error");
  }

  function clearErrors() {
    document.querySelectorAll(".error-msg").forEach(e => { e.textContent = ""; e.classList.remove("show"); });
    document.querySelectorAll("input").forEach(i => i.classList.remove("input-error"));
  }

  function setLoading(ativo) {
    const btn = $('button[type="submit"]');
    if (btn) {
      btn.disabled = ativo;
      btn.textContent = ativo ? "Entrando..." : "Entrar";
    }
  }

  // Monta o objeto de sessão a partir da resposta do backend.
  function montarSessao(resposta, accessToken) {
    return {
      tipo: resposta.usuario.tipo,
      id: resposta.usuario.id,
      nome: resposta.usuario.nome,
      email: resposta.usuario.email,
      igrejaId: resposta.usuario.igrejaId,
      nomeIgreja: resposta.usuario.nomeIgreja,
      codigoIgreja: resposta.usuario.codigoIgreja,
      accessToken: accessToken || resposta.access_token,
      refreshToken: resposta.refresh_token || null,
      logadoEm: new Date().toISOString(),
    };
  }

  function concluirLogin(sessao) {
    SessaoServico.salvar(sessao);
    UIServico.mostrarToast("Login realizado com sucesso!", "success");
    setTimeout(() => {
      window.location.href = sessao.tipo === "igreja"
        ? "../igreja/painel.html"
        : "../membros/painel.html";
    }, 600);
  }

  // Exibe o passo de verificação 2FA e conecta o formulário do código.
  function exibirPasso2FA(resposta, factorId) {
    $("#loginStep").style.display = "none";
    $("#mfaStep").style.display = "block";
    const inputCodigo = $("#mfaCodigo");
    if (inputCodigo) inputCodigo.focus();

    const mfaForm = $("#mfaForm");
    const btn = $("#btnVerificarMfa");

    mfaForm.onsubmit = async (ev) => {
      ev.preventDefault();
      $("#mfaError").textContent = "";
      $("#mfaError").classList.remove("show");
      const codigo = (inputCodigo.value || "").trim();
      if (!/^\d{6}$/.test(codigo)) {
        showError("mfaError", "Informe o código de 6 dígitos");
        return;
      }
      btn.disabled = true;
      btn.textContent = "Verificando...";
      try {
        const sessaoElevada = await MfaServico.verificarDesafio(factorId, codigo);
        const tokenFinal = sessaoElevada ? sessaoElevada.access_token : resposta.access_token;
        concluirLogin(montarSessao(resposta, tokenFinal));
      } catch (err) {
        showError("mfaError", "Código inválido ou expirado. Tente novamente.");
        btn.disabled = false;
        btn.textContent = "Verificar e entrar";
      }
    };

    $("#mfaCancelar").onclick = (ev) => {
      ev.preventDefault();
      $("#mfaStep").style.display = "none";
      $("#loginStep").style.display = "block";
      setLoading(false);
    };
  }

  $("#loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    clearErrors();

    const email = $("#email").value.trim();
    const senha = $("#senha").value;
    let valid = true;

    if (!email || !UIServico.validarEmail(email)) {
      showError("emailError", "Informe um e-mail valido");
      valid = false;
    }

    if (!senha) {
      showError("senhaError", "Informe sua senha");
      valid = false;
    }

    if (!valid) return;

    setLoading(true);

    try {
      const resposta = await ApiServico.login(email, senha);

      // Tenta o fluxo 2FA: estabelece a sessão Supabase e verifica se há
      // fator TOTP exigindo desafio. Se o SDK não estiver disponível ou o
      // MFA estiver desabilitado, segue o login normal sem interrupção.
      if (MfaServico.disponivel() && resposta.refresh_token) {
        try {
          await MfaServico.estabelecerSessao(resposta.access_token, resposta.refresh_token);
          const desafio = await MfaServico.avaliarDesafio();
          if (desafio.necessario && desafio.factorId) {
            exibirPasso2FA(resposta, desafio.factorId);
            return;
          }
        } catch (mfaErr) {
          // Falha ao avaliar MFA não bloqueia o login por senha.
          console.warn("[2FA] não foi possível avaliar o desafio:", mfaErr);
        }
      }

      concluirLogin(montarSessao(resposta));
    } catch (err) {
      UIServico.mostrarToast(err.message || "E-mail ou senha incorretos", "error");
      setLoading(false);
    }
  });
})();
