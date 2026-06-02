# Seeds — Dados de Demonstração

Scripts para popular o banco Supabase com dados realistas para apresentações do MVP.

## seed_pastor_gabs.py

Cria a igreja **Igreja Renascer em Cristo** (Pastor Gabriel "Gabs" Ferreira) com 12 fiéis,
8 eventos (passados e futuros), ~30 contribuições, 6 comunicados e 15 pedidos de oração
com status variados.

Todos os usuários (pastor + fiéis) são criados em `auth.users` com senha `Demo123!`.

### Pré-requisitos

- Python 3.10+
- `supabase==2.28.0` e `python-dotenv` (já em `api-fastapi/requirements.txt`)
- Arquivo `.env` na raiz do projeto com `SUPABASE_URL` e `SUPABASE_SECRET_KEY`

### Como rodar

```bash
# Da raiz do projeto
py seeds/seed_pastor_gabs.py
```

Saída esperada (resumo):

```
Igreja: Igreja Renascer em Cristo (código: IG3847)
Login do Pastor: pastor.gabs@congregafiel.com / Demo123!
Login dos fiéis: <nome>.<sobrenome>@congregafiel.com / Demo123!

Registros criados:
  igrejas:        1
  membros:        13 (1 pastor + 12 fiéis)
  eventos:        8 (4 passados, 4 futuros)
  contribuicoes:  30
  comunicados:    6
  pedidos_oracao: 15 (5 pendente, 5 orado, 5 respondido)
```

### Reverter (apagar a igreja Pastor Gabs e todos os dados associados)

```bash
py seeds/seed_pastor_gabs.py --reset
```

Pede confirmação interativa antes de apagar. Remove:
- A igreja `Igreja Renascer em Cristo` (CASCADE remove membros/eventos/contribuições/comunicados/pedidos)
- Todos os 13 usuários em `auth.users`

### Idempotência

Se o seed já foi rodado, executar novamente sem `--reset` aborta com mensagem clara.
Use `--reset` antes de rodar de novo.

### Como funciona

1. Carrega cliente Supabase do `api-fastapi/supabase_client.py` (service_role, bypassa RLS)
2. Detecta colunas opcionais (`resposta`, `respondido_em`) em `pedidos_oracao`
3. Cria pastor em `auth.users` → insere igreja → insere pastor como membro
4. Loop dos 12 fiéis: auth user → membro
5. Insere eventos, contribuições, comunicados, pedidos de oração

Em caso de falha no insert da igreja, o auth user do pastor é removido automaticamente
(rollback). Para outras falhas parciais, use `--reset` para limpar tudo.
