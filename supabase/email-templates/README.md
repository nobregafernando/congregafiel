# Templates de E-mail — Supabase

## Como aplicar (2 passos no Dashboard)

### 1. Configurar URLs permitidas
Acesse o Supabase Dashboard → **Authentication → URL Configuration**:

- **Site URL**: `https://congregafiel.web.app`
- **Redirect URLs** (Allow list): adicione todas as URLs abaixo
  ```
  https://congregafiel.web.app/autenticacao/redefinir-senha.html
  https://congregafiel.web.app/autenticacao/login.html
  http://localhost:5000/autenticacao/redefinir-senha.html
  http://localhost:3000/autenticacao/redefinir-senha.html
  ```
  > Sem isso, o Supabase ignora o `redirectTo` enviado pela API e usa a Site URL padrão (que pode estar em localhost).

### 2. Colar o template HTML
Acesse **Authentication → Email Templates → Reset Password**:

- Subject: `Redefinir sua senha — Congrega Fiel`
- Cole o conteúdo de `recovery.html` no campo **Message body**.
- Variáveis suportadas usadas no template: `{{ .ConfirmationURL }}` (link de redefinição com token).
- Salve.

## Variáveis no Vercel
Para garantir que o link no e-mail aponte para o domínio correto, defina nos projetos do Vercel:

```
FRONTEND_URL=https://congregafiel.web.app
```

(em `api-express` e em `api-fastapi`).

## Fluxo completo de recuperação
1. Usuário acessa `/autenticacao/recuperar-senha.html` e digita o e-mail.
2. Frontend chama `POST /api/auth/recuperar-senha` na API.
3. API chama `supabase.auth.resetPasswordForEmail(email, { redirectTo: FRONTEND_URL + "/autenticacao/redefinir-senha.html" })`.
4. Supabase envia o e-mail (este template) com `{{ .ConfirmationURL }}` apontando para o link de verificação.
5. Usuário clica → Supabase verifica o token → redireciona para `/autenticacao/redefinir-senha.html#access_token=...&type=recovery`.
6. Página captura o `access_token` do hash e chama `POST /api/auth/redefinir-senha` com a nova senha.
7. API valida o token via `supabase.auth.getUser(access_token)` e atualiza a senha via `admin.updateUserById`.
