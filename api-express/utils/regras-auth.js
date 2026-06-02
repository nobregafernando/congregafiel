const MSG_SENHA_FRACA =
  "A senha deve ter ao menos 8 caracteres, com maiúscula, minúscula, número e caractere especial";

function gerarCodigoIgreja(nomeIgreja, randomFn = Math.random) {
  const baseNome = typeof nomeIgreja === "string" ? nomeIgreja : "";
  const letras = baseNome.replace(/[^a-zA-ZÀ-ú]/g, "").substring(0, 2).toUpperCase();
  const prefixo = letras.length >= 2 ? letras : "CF";
  const digitos = String(Math.floor(1000 + randomFn() * 9000));
  return prefixo + digitos;
}

// Critério de senha forte espelhado do frontend (UIServico.validarForcaSenha)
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

function emailValido(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email || "");
}

function validarPayloadRegistroIgreja(payload) {
  const { nome_pastor, nome_igreja, email, senha } = payload || {};
  if (!nome_pastor || !nome_igreja || !email || !senha) {
    return "Todos os campos são obrigatórios";
  }
  if (!emailValido(email)) {
    return "E-mail inválido";
  }
  if (!senhaForte(senha)) {
    return MSG_SENHA_FRACA;
  }
  return null;
}

function validarPayloadRegistroMembro(payload) {
  const { nome_completo, email, codigo_igreja, senha } = payload || {};
  if (!nome_completo || !email || !codigo_igreja || !senha) {
    return "Todos os campos são obrigatórios";
  }
  if (!emailValido(email)) {
    return "E-mail inválido";
  }
  if (!senhaForte(senha)) {
    return MSG_SENHA_FRACA;
  }
  return null;
}

function validarPayloadLogin(payload) {
  const { email, senha } = payload || {};
  if (!email || !senha) {
    return "E-mail e senha são obrigatórios";
  }
  return null;
}

function validarPayloadRecuperarSenha(payload) {
  const { email } = payload || {};
  if (!email) {
    return "E-mail é obrigatório";
  }
  return null;
}

module.exports = {
  gerarCodigoIgreja,
  senhaForte,
  emailValido,
  MSG_SENHA_FRACA,
  validarPayloadRegistroIgreja,
  validarPayloadRegistroMembro,
  validarPayloadLogin,
  validarPayloadRecuperarSenha,
};
