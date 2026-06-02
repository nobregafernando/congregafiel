// =============================================================
// CongregaFiel — Microserviço de Autenticação
// Responsabilidade: registrar igrejas, registrar membros,
// login unificado e recuperação de senha.
// Porta padrão: 4001
// =============================================================

require("dotenv").config();
const express = require("express");
const cors = require("cors");
const { supabase, criarClienteAuth } = require("./supabase");

const app = express();
const PORTA = process.env.PORT || 4001;

app.use(cors());
app.use(express.json());

// -------------------------------------------------------
// Health-check
// -------------------------------------------------------
app.get("/health", (_req, res) => {
  res.json({ servico: "auth-service", status: "ok", timestamp: new Date().toISOString() });
});

// -------------------------------------------------------
// Auxiliar: gerar código único da igreja (ex: CF1234)
// -------------------------------------------------------
function gerarCodigo(nomeIgreja) {
  const letras = nomeIgreja.replace(/[^a-zA-ZÀ-ú]/g, "").substring(0, 2).toUpperCase();
  const prefixo = letras.length >= 2 ? letras : "CF";
  const digitos = String(Math.floor(1000 + Math.random() * 9000));
  return prefixo + digitos;
}

// Critério de senha forte (espelhado do frontend e das demais APIs)
const MSG_SENHA_FRACA =
  "A senha deve ter ao menos 8 caracteres, com maiúscula, minúscula, número e caractere especial";

function senhaForte(senha) {
  const s = senha || "";
  return (
    s.length >= 8 &&
    /[A-Z]/.test(s) &&
    /[a-z]/.test(s) &&
    /\d/.test(s) &&
    /[^A-Za-z0-9]/.test(s)
  );
}

// -------------------------------------------------------
// POST /api/auth/registrar-igreja
// -------------------------------------------------------
app.post("/api/auth/registrar-igreja", async (req, res) => {
  const { nome_pastor, nome_igreja, email, senha, endereco, latitude, longitude } = req.body;

  if (!nome_pastor || !nome_igreja || !email || !senha) {
    return res.status(400).json({ erro: "nome_pastor, nome_igreja, email e senha são obrigatórios" });
  }
  if (!senhaForte(senha)) {
    return res.status(400).json({ erro: MSG_SENHA_FRACA });
  }

  try {
    // 1. Criar usuário no Supabase Auth
    const { data: authData, error: authError } = await supabase.auth.admin.createUser({
      email,
      password: senha,
      email_confirm: true,
      user_metadata: { tipo: "igreja", nome: nome_pastor },
    });

    if (authError) {
      if (authError.message.includes("already been registered")) {
        return res.status(409).json({ erro: "E-mail já cadastrado" });
      }
      return res.status(400).json({ erro: authError.message });
    }

    const userId = authData.user.id;
    const codigo = gerarCodigo(nome_igreja);

    // 2. Inserir na tabela igrejas
    const dadosIgreja = { id: userId, nome: nome_igreja, codigo, nome_pastor, email };
    if (endereco)       dadosIgreja.endereco = endereco;
    if (latitude != null)  dadosIgreja.latitude = latitude;
    if (longitude != null) dadosIgreja.longitude = longitude;

    const { data: igreja, error: dbError } = await supabase
      .from("igrejas")
      .insert(dadosIgreja)
      .select()
      .single();

    if (dbError) {
      await supabase.auth.admin.deleteUser(userId); // rollback
      return res.status(400).json({ erro: dbError.message });
    }

    // 3. Inserir pastor como membro
    await supabase.from("membros").insert({
      nome_completo: nome_pastor,
      email,
      tipo: "pastor",
      igreja_id: userId,
      codigo_igreja: codigo,
    });

    return res.status(201).json({
      mensagem: "Igreja cadastrada com sucesso",
      usuario: {
        id: userId,
        tipo: "igreja",
        nome: nome_pastor,
        email,
        igrejaId: userId,
        nomeIgreja: igreja.nome,
        codigoIgreja: codigo,
      },
    });
  } catch (err) {
    return res.status(500).json({ erro: "Erro interno: " + err.message });
  }
});

// -------------------------------------------------------
// POST /api/auth/registrar-membro
// -------------------------------------------------------
app.post("/api/auth/registrar-membro", async (req, res) => {
  const { nome_completo, email, telefone, codigo_igreja, senha } = req.body;

  if (!nome_completo || !email || !codigo_igreja || !senha) {
    return res.status(400).json({ erro: "nome_completo, email, codigo_igreja e senha são obrigatórios" });
  }
  if (!senhaForte(senha)) {
    return res.status(400).json({ erro: MSG_SENHA_FRACA });
  }

  try {
    // 1. Verificar código da igreja
    const { data: igreja, error: igrejaError } = await supabase
      .from("igrejas")
      .select("id, nome, codigo")
      .eq("codigo", codigo_igreja.toUpperCase())
      .single();

    if (igrejaError || !igreja) {
      return res.status(404).json({ erro: "Código da igreja não encontrado" });
    }

    // 2. Criar usuário no Supabase Auth
    const { data: authData, error: authError } = await supabase.auth.admin.createUser({
      email,
      password: senha,
      email_confirm: true,
      user_metadata: { tipo: "membro", nome: nome_completo },
    });

    if (authError) {
      if (authError.message.includes("already been registered")) {
        return res.status(409).json({ erro: "E-mail já cadastrado" });
      }
      return res.status(400).json({ erro: authError.message });
    }

    const userId = authData.user.id;

    // 3. Inserir membro no banco
    const { data: membro, error: dbError } = await supabase
      .from("membros")
      .insert({
        id: userId,
        nome_completo,
        email,
        telefone: telefone || "",
        tipo: "membro",
        igreja_id: igreja.id,
        codigo_igreja: igreja.codigo,
      })
      .select()
      .single();

    if (dbError) {
      await supabase.auth.admin.deleteUser(userId); // rollback
      return res.status(400).json({ erro: dbError.message });
    }

    return res.status(201).json({
      mensagem: "Membro cadastrado com sucesso",
      usuario: {
        id: userId,
        tipo: "membro",
        nome: nome_completo,
        email,
        igrejaId: igreja.id,
        nomeIgreja: igreja.nome,
        codigoIgreja: igreja.codigo,
      },
    });
  } catch (err) {
    return res.status(500).json({ erro: "Erro interno: " + err.message });
  }
});

// -------------------------------------------------------
// POST /api/auth/login
// -------------------------------------------------------
app.post("/api/auth/login", async (req, res) => {
  const { email, senha } = req.body;

  if (!email || !senha) {
    return res.status(400).json({ erro: "E-mail e senha são obrigatórios" });
  }

  try {
    const authClient = criarClienteAuth();
    const { data: authData, error: authError } = await authClient.auth.signInWithPassword({
      email,
      password: senha,
    });

    if (authError) {
      return res.status(401).json({ erro: "E-mail ou senha incorretos" });
    }

    const userId = authData.user.id;
    const tipo = authData.user.user_metadata?.tipo;

    if (tipo === "igreja") {
      const { data: igreja } = await supabase.from("igrejas").select("*").eq("id", userId).single();
      if (!igreja) return res.status(404).json({ erro: "Dados da igreja não encontrados" });

      return res.json({
        usuario: {
          id: userId,
          tipo: "igreja",
          nome: igreja.nome_pastor,
          email: igreja.email,
          igrejaId: userId,
          nomeIgreja: igreja.nome,
          codigoIgreja: igreja.codigo,
        },
        access_token: authData.session.access_token,
        refresh_token: authData.session.refresh_token,
      });
    } else {
      const { data: membro } = await supabase
        .from("membros")
        .select("*, igrejas:igreja_id(nome, codigo)")
        .eq("id", userId)
        .single();

      if (!membro) return res.status(404).json({ erro: "Dados do membro não encontrados" });

      return res.json({
        usuario: {
          id: userId,
          tipo: "membro",
          nome: membro.nome_completo,
          email: membro.email,
          igrejaId: membro.igreja_id,
          nomeIgreja: membro.igrejas?.nome || "",
          codigoIgreja: membro.igrejas?.codigo || membro.codigo_igreja,
        },
        access_token: authData.session.access_token,
        refresh_token: authData.session.refresh_token,
      });
    }
  } catch (err) {
    return res.status(500).json({ erro: "Erro interno: " + err.message });
  }
});

// -------------------------------------------------------
// POST /api/auth/recuperar-senha
// -------------------------------------------------------
function obterUrlFrontend(req) {
  // Prioridade: FRONTEND_URL (env) > Origin do navegador > URL pública padrão
  const envUrl = process.env.FRONTEND_URL && process.env.FRONTEND_URL.trim();
  if (envUrl) return envUrl.replace(/\/+$/, "");

  const origem = req.headers.origin;
  if (origem && !/^https?:\/\/(localhost|127\.0\.0\.1)/i.test(origem)) {
    return origem.replace(/\/+$/, "");
  }

  return "https://congregafiel.web.app";
}

app.post("/api/auth/recuperar-senha", async (req, res) => {
  const { email } = req.body;
  if (!email) return res.status(400).json({ erro: "E-mail é obrigatório" });

  try {
    const baseUrl = obterUrlFrontend(req);
    const redirectTo = baseUrl + "/autenticacao/redefinir-senha.html";

    const { error } = await supabase.auth.resetPasswordForEmail(email, { redirectTo });
    if (error) return res.status(400).json({ erro: error.message });
    return res.json({ mensagem: "E-mail de recuperação enviado com sucesso" });
  } catch (err) {
    return res.status(500).json({ erro: "Erro interno: " + err.message });
  }
});

// -------------------------------------------------------
// POST /api/auth/redefinir-senha
// Recebe access_token (do link de e-mail) + nova senha
// -------------------------------------------------------
app.post("/api/auth/redefinir-senha", async (req, res) => {
  const { access_token, senha } = req.body;
  if (!access_token || !senha) {
    return res.status(400).json({ erro: "access_token e senha são obrigatórios" });
  }
  if (!senhaForte(senha)) {
    return res.status(400).json({ erro: MSG_SENHA_FRACA });
  }

  try {
    const { data: userData, error: userError } = await supabase.auth.getUser(access_token);
    if (userError || !userData?.user) {
      return res.status(401).json({ erro: "Link inválido ou expirado. Solicite um novo e-mail de recuperação." });
    }

    const { error: updateError } = await supabase.auth.admin.updateUserById(
      userData.user.id,
      { password: senha }
    );
    if (updateError) return res.status(400).json({ erro: updateError.message });

    return res.json({ mensagem: "Senha redefinida com sucesso" });
  } catch (err) {
    return res.status(500).json({ erro: "Erro interno: " + err.message });
  }
});

// -------------------------------------------------------
// Rota não encontrada
// -------------------------------------------------------
app.use((_req, res) => {
  res.status(404).json({ erro: "Rota não encontrada no auth-service" });
});

// -------------------------------------------------------
// Iniciar servidor
// -------------------------------------------------------
app.listen(PORTA, () => {
  console.log(`[auth-service] rodando na porta ${PORTA}`);
});

module.exports = app;
