const {
  gerarCodigoIgreja,
  senhaForte,
  emailValido,
  MSG_SENHA_FRACA,
  validarPayloadRegistroIgreja,
  validarPayloadRegistroMembro,
  validarPayloadLogin,
  validarPayloadRecuperarSenha,
} = require("../../../../api-express/utils/regras-auth");

describe("regras-auth", () => {
  describe("gerarCodigoIgreja", () => {
    it("gera prefixo com duas letras e quatro dígitos", () => {
      const codigo = gerarCodigoIgreja("Comunidade da Paz", () => 0.5);
      expect(codigo).toMatch(/^[A-ZÀ-Ú]{2}\d{4}$/);
      expect(codigo.startsWith("CO")).toBe(true);
    });

    it('usa prefixo "CF" quando nome não tem letras suficientes', () => {
      const codigo = gerarCodigoIgreja("1", () => 0);
      expect(codigo.startsWith("CF")).toBe(true);
      expect(codigo).toBe("CF1000");
    });
  });

  describe("senhaForte", () => {
    it("rejeita senhas que não atendem a todos os critérios", () => {
      expect(senhaForte("123456")).toBe(false);      // só números
      expect(senhaForte("senhafraca")).toBe(false);  // sem maiúscula/número/especial
      expect(senhaForte("Senha123")).toBe(false);     // sem caractere especial
      expect(senhaForte("Senha@1")).toBe(false);      // menos de 8 caracteres
    });
    it("aceita senha forte completa", () => {
      expect(senhaForte("Senha@123")).toBe(true);
    });
  });

  describe("emailValido", () => {
    it("valida formato de e-mail", () => {
      expect(emailValido("a@b.com")).toBe(true);
      expect(emailValido("invalido")).toBe(false);
      expect(emailValido("sem@dominio")).toBe(false);
    });
  });

  describe("validações de payload", () => {
    it("valida registro de igreja", () => {
      expect(validarPayloadRegistroIgreja({})).toBe("Todos os campos são obrigatórios");
      expect(validarPayloadRegistroIgreja({
        nome_pastor: "A",
        nome_igreja: "B",
        email: "invalido",
        senha: "Senha@123",
      })).toBe("E-mail inválido");
      expect(validarPayloadRegistroIgreja({
        nome_pastor: "A",
        nome_igreja: "B",
        email: "a@b.com",
        senha: "12345",
      })).toBe(MSG_SENHA_FRACA);
      expect(validarPayloadRegistroIgreja({
        nome_pastor: "A",
        nome_igreja: "B",
        email: "a@b.com",
        senha: "Senha@123",
      })).toBeNull();
    });

    it("valida registro de membro", () => {
      expect(validarPayloadRegistroMembro({})).toBe("Todos os campos são obrigatórios");
      expect(validarPayloadRegistroMembro({
        nome_completo: "Maria",
        email: "maria@x.com",
        codigo_igreja: "CF1234",
        senha: "12345",
      })).toBe(MSG_SENHA_FRACA);
      expect(validarPayloadRegistroMembro({
        nome_completo: "Maria",
        email: "maria@x.com",
        codigo_igreja: "CF1234",
        senha: "Senha@123",
      })).toBeNull();
    });

    it("valida login e recuperação de senha", () => {
      expect(validarPayloadLogin({})).toBe("E-mail e senha são obrigatórios");
      expect(validarPayloadLogin({ email: "x@x.com", senha: "123" })).toBeNull();

      expect(validarPayloadRecuperarSenha({})).toBe("E-mail é obrigatório");
      expect(validarPayloadRecuperarSenha({ email: "x@x.com" })).toBeNull();
    });
  });
});
