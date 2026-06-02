// =============================================================
// Serviço de MFA (2FA por TOTP) — wrapper sobre o Supabase Auth
// Usa o SDK do Supabase no cliente para enrollment e desafio de
// autenticação em duas etapas. A sessão é estabelecida a partir do
// access_token + refresh_token devolvidos pelo backend no login.
//
// Requer que o UMD do Supabase JS esteja carregado na página
// (<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2">).
//
// IMPORTANTE: o 2FA precisa estar habilitado no projeto Supabase
// (Dashboard → Authentication → Multi-Factor Authentication → TOTP).
// =============================================================
const MfaServico = (() => {
  "use strict";

  // Mesmas chaves públicas usadas pelo RealtimeServico (anon key é segura no front)
  const SUPABASE_URL = "https://wrhcwejbvbxjymnhiywy.supabase.co";
  const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6IndyaGN3ZWpidmJ4anltbmhpeXd5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzI1Nzg3MDMsImV4cCI6MjA4ODE1NDcwM30.7P--rZhwI56SCHkoY2WWINnJ4CbzIVb07k993-PFXfA";

  let _client = null;

  function disponivel() {
    return typeof window !== "undefined" && typeof window.supabase !== "undefined";
  }

  function cliente() {
    if (_client) return _client;
    if (!disponivel()) return null;
    _client = window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
      auth: { persistSession: false, autoRefreshToken: false },
    });
    return _client;
  }

  // Estabelece a sessão Supabase a partir dos tokens do backend.
  async function estabelecerSessao(accessToken, refreshToken) {
    const c = cliente();
    if (!c) throw new Error("Supabase JS não carregado");
    const { error } = await c.auth.setSession({
      access_token: accessToken,
      refresh_token: refreshToken,
    });
    if (error) throw error;
    return c;
  }

  // Após o login com senha: verifica se há um fator TOTP verificado que
  // exige desafio. Retorna { necessario, factorId }. Em qualquer erro
  // (ex.: MFA desabilitado no projeto), retorna { necessario: false }.
  async function avaliarDesafio() {
    const c = cliente();
    if (!c) return { necessario: false, factorId: null };
    try {
      const { data, error } = await c.auth.mfa.getAuthenticatorAssuranceLevel();
      if (error || !data) return { necessario: false, factorId: null };
      if (data.nextLevel === "aal2" && data.nextLevel !== data.currentLevel) {
        const fatores = await c.auth.mfa.listFactors();
        const totp = (fatores.data && fatores.data.totp && fatores.data.totp[0]) || null;
        return { necessario: !!totp, factorId: totp ? totp.id : null };
      }
      return { necessario: false, factorId: null };
    } catch (e) {
      return { necessario: false, factorId: null };
    }
  }

  // Valida o código TOTP de 6 dígitos durante o login.
  // Retorna a sessão elevada (AAL2) com novo access_token.
  async function verificarDesafio(factorId, codigo) {
    const c = cliente();
    if (!c) throw new Error("Supabase JS não carregado");
    const { error } = await c.auth.mfa.challengeAndVerify({ factorId, code: codigo });
    if (error) throw error;
    const sess = await c.auth.getSession();
    return sess.data ? sess.data.session : null;
  }

  // ---------- Enrollment (gestão do 2FA pelo usuário logado) ----------

  // Lista os fatores TOTP existentes do usuário (verificados ou não).
  async function listarFatores() {
    const c = cliente();
    if (!c) return [];
    const { data, error } = await c.auth.mfa.listFactors();
    if (error || !data) return [];
    return (data.totp || []);
  }

  // Inicia o cadastro de um novo fator TOTP.
  // Retorna { factorId, qrCode (SVG), secret, uri }.
  async function iniciarCadastro(nomeAmigavel) {
    const c = cliente();
    if (!c) throw new Error("Supabase JS não carregado");
    const opcoes = { factorType: "totp" };
    if (nomeAmigavel) opcoes.friendlyName = nomeAmigavel;
    const { data, error } = await c.auth.mfa.enroll(opcoes);
    if (error) throw error;
    return {
      factorId: data.id,
      qrCode: data.totp.qr_code,
      secret: data.totp.secret,
      uri: data.totp.uri,
    };
  }

  // Confirma o cadastro validando o primeiro código gerado pelo app.
  async function confirmarCadastro(factorId, codigo) {
    const c = cliente();
    if (!c) throw new Error("Supabase JS não carregado");
    const { error } = await c.auth.mfa.challengeAndVerify({ factorId, code: codigo });
    if (error) throw error;
    return true;
  }

  // Remove (desativa) um fator TOTP.
  async function removerFator(factorId) {
    const c = cliente();
    if (!c) throw new Error("Supabase JS não carregado");
    const { error } = await c.auth.mfa.unenroll({ factorId });
    if (error) throw error;
    return true;
  }

  // ---------- Controlador de UI compartilhado ----------
  // Liga a seção de gestão de 2FA (mesma marcação em perfil e painel).
  // Espera os IDs: mfaStatus, btnAtivar2FA, btnDesativar2FA, mfaCadastro,
  // mfaQrCode, mfaSegredo, mfaCodigoConfirm, btnConfirmar2FA, btnCancelar2FA.
  async function montarGestao2FA(sessao) {
    var $ = function (id) { return document.getElementById(id); };
    var status = $("mfaStatus");
    if (!status) return;

    var toast = (window.UIServico && UIServico.mostrarToast) || function () {};

    if (!disponivel()) {
      status.textContent = "Recurso indisponível neste momento.";
      return;
    }
    if (!sessao || !sessao.refreshToken) {
      status.textContent = "Para gerenciar o 2FA, saia e faça login novamente.";
      return;
    }

    try {
      await estabelecerSessao(sessao.accessToken, sessao.refreshToken);
    } catch (e) {
      status.textContent = "Para gerenciar o 2FA, saia e faça login novamente.";
      return;
    }

    var btnAtivar = $("btnAtivar2FA");
    var btnDesativar = $("btnDesativar2FA");
    var areaCadastro = $("mfaCadastro");
    var factorEmCadastro = null;

    async function atualizarEstado() {
      var fatores = await listarFatores();
      var verificado = fatores.find(function (f) { return f.status === "verified"; });
      for (var i = 0; i < fatores.length; i++) {
        if (fatores[i].status === "unverified") {
          try { await removerFator(fatores[i].id); } catch (e) { /* ignora */ }
        }
      }
      if (verificado) {
        status.textContent = "✅ 2FA ativado — sua conta está protegida por verificação em duas etapas.";
        btnAtivar.style.display = "none";
        btnDesativar.style.display = "";
        btnDesativar.dataset.factorId = verificado.id;
      } else {
        status.textContent = "2FA desativado. Ative para uma camada extra de segurança no login.";
        btnAtivar.style.display = "";
        btnDesativar.style.display = "none";
      }
      areaCadastro.style.display = "none";
    }

    btnAtivar.addEventListener("click", async function () {
      btnAtivar.disabled = true;
      try {
        var info = await iniciarCadastro("CongregaFiel");
        factorEmCadastro = info.factorId;
        var qrEl = $("mfaQrCode");
        qrEl.innerHTML = "";
        if (info.qrCode && info.qrCode.indexOf("<svg") !== -1) {
          qrEl.innerHTML = info.qrCode;
        } else {
          var img = document.createElement("img");
          img.src = info.qrCode;
          img.alt = "QR Code 2FA";
          img.width = 180; img.height = 180;
          qrEl.appendChild(img);
        }
        $("mfaSegredo").textContent = info.secret;
        areaCadastro.style.display = "block";
        $("mfaCodigoConfirm").value = "";
        $("mfaCodigoConfirm").focus();
      } catch (e) {
        toast("Não foi possível iniciar o 2FA. Verifique se está habilitado no projeto.", "error");
      } finally {
        btnAtivar.disabled = false;
      }
    });

    $("btnConfirmar2FA").addEventListener("click", async function () {
      var codigo = ($("mfaCodigoConfirm").value || "").trim();
      if (!/^\d{6}$/.test(codigo)) {
        toast("Informe o código de 6 dígitos.", "error");
        return;
      }
      this.disabled = true;
      try {
        await confirmarCadastro(factorEmCadastro, codigo);
        toast("2FA ativado com sucesso!", "success");
        await atualizarEstado();
      } catch (e) {
        toast("Código inválido. Tente novamente.", "error");
      } finally {
        this.disabled = false;
      }
    });

    $("btnCancelar2FA").addEventListener("click", async function () {
      if (factorEmCadastro) {
        try { await removerFator(factorEmCadastro); } catch (e) { /* ignora */ }
        factorEmCadastro = null;
      }
      areaCadastro.style.display = "none";
    });

    btnDesativar.addEventListener("click", async function () {
      if (!window.confirm("Tem certeza que deseja desativar a verificação em duas etapas?")) return;
      this.disabled = true;
      try {
        await removerFator(this.dataset.factorId);
        toast("2FA desativado.", "info");
        await atualizarEstado();
      } catch (e) {
        toast("Não foi possível desativar o 2FA.", "error");
      } finally {
        this.disabled = false;
      }
    });

    await atualizarEstado();
  }

  return {
    disponivel,
    estabelecerSessao,
    avaliarDesafio,
    verificarDesafio,
    listarFatores,
    iniciarCadastro,
    confirmarCadastro,
    removerFator,
    montarGestao2FA,
  };
})();
