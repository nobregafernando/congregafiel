# CongregaFiel

[![CI](https://github.com/nobregafernando/congregafiel/actions/workflows/ci.yml/badge.svg)](https://github.com/nobregafernando/congregafiel/actions/workflows/ci.yml)

**Sistema Web para Gestao de Comunidades Eclesiasticas**

Plataforma digital que centraliza a gestao administrativa e pastoral de igrejas em um unico ambiente web, funcionando como uma rede social privada para cada congregacao.

> Produto Minimo Viavel (MVP) desenvolvido como requisito parcial para aprovacao no Curso Superior de Tecnologia em Analise e Desenvolvimento de Sistemas da **FACULDADE INSTED** - Campo Grande/MS, 2026.

---

## Indice

- [Sobre o Projeto](#sobre-o-projeto)
- [Funcionalidades](#funcionalidades)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Como Executar Localmente](#como-executar-localmente)
- [Variaveis de Ambiente](#variaveis-de-ambiente)
- [Testes](#testes)
- [Integracao Continua (CI)](#integracao-continua-ci)
- [Acessibilidade](#acessibilidade)
- [Deploy](#deploy)
- [Cronograma de Desenvolvimento](#cronograma-de-desenvolvimento)
- [Equipe](#equipe-de-desenvolvimento)
- [Licenca](#licenca)

---

## Sobre o Projeto

Igrejas de pequeno e medio porte enfrentam desafios na gestao de membros, controle financeiro, organizacao de eventos e comunicacao interna. O CongregaFiel resolve esses problemas oferecendo:

- **Centralizacao** - Membros, financas, eventos e comunicados em um so lugar
- **Privacidade** - Cada igreja possui seu ambiente isolado
- **Simplicidade** - Interface intuitiva para usuarios com diferentes niveis de familiaridade tecnologica
- **Acessibilidade** - Sistema responsivo e com recursos de acessibilidade integrados

---

## Funcionalidades

### Perfis de Acesso

| Perfil | Descricao |
|--------|-----------|
| **Pastor/Lider** (Admin) | Acesso completo: cadastra igreja, gerencia membros, registra pagamentos, cria eventos e envia comunicados |
| **Fiel/Membro** | Acesso ao perfil pessoal, visualizacao de eventos, historico de contribuicoes e comunicados |

### Modulos

- **Autenticacao** - Cadastro, login, logout, recuperacao e redefinicao de senha
- **Gestao da Igreja** - Cadastro e configuracao da congregacao, com localizacao no mapa
- **Gestao de Membros** - Cadastro, listagem com filtros, edicao e exclusao de fieis
- **Gestao Financeira** - Registro de dizimos, ofertas e doacoes com historico por membro
- **Eventos** - Criacao e divulgacao de eventos com data, horario, local e descricao
- **Comunicados** - Envio de avisos e informacoes para os membros
- **Pedidos de Oracao** - Espaco para solicitacoes de oracao da comunidade
- **Linha do Tempo** - Feed cronologico de atividades da igreja
- **Mensagem do Dia** - Publicacao pastoral (texto + imagem) exibida em tempo real
- **Harpa Crista** - Acervo de 640 hinos para consulta
- **Biblia** - Leitura e consulta de textos biblicos

---

## Arquitetura

O frontend (HTML/CSS/JS puro) consome duas APIs REST equivalentes, ambas conectadas ao mesmo banco PostgreSQL no Supabase. O frontend detecta automaticamente o ambiente (local x producao) e ajusta a URL da API.

```
┌──────────────────────────┐
│   Frontend (HTML/CSS/JS)  │  Firebase Hosting
│   public/                 │
└───────────┬──────────────┘
            │ HTTPS / REST
   ┌────────┴─────────┐
   │                  │
┌──▼───────────┐  ┌───▼───────────┐
│  API Express │  │  API FastAPI  │   (Vercel)
│  (Node.js)   │  │  (Python)     │
└──────┬───────┘  └───────┬───────┘
       │                  │
       └────────┬─────────┘
                │
        ┌───────▼────────┐
        │    Supabase    │  PostgreSQL + Auth + Storage
        └────────────────┘
```

> Existe tambem uma exploracao de arquitetura em **microservices/** (API Gateway + servicos), usada para fins de estudo.

---

## Tecnologias

| Camada | Tecnologia |
|--------|------------|
| Estrutura | HTML5 |
| Estilizacao | CSS3 (Flexbox, Grid Layout) |
| Logica do cliente | JavaScript (ES6+, sem frameworks) |
| API (Node) | Express.js |
| API (Python) | FastAPI + Pydantic |
| Banco de dados | Supabase (PostgreSQL) |
| Autenticacao | Supabase Auth |
| Armazenamento de arquivos | Supabase Storage |
| Mapas | Leaflet.js + OpenStreetMap |
| Testes | Vitest + happy-dom |
| CI | GitHub Actions |
| Hospedagem (frontend) | Firebase Hosting |
| Hospedagem (APIs) | Vercel |

---

## Estrutura do Projeto

```
congregafiel/
├── public/                     # Frontend (servido pelo Firebase Hosting)
│   ├── index.html / .css / .js     # Landing page
│   ├── favicon.svg
│   ├── autenticacao/               # Login, cadastro, recuperar/redefinir senha
│   ├── igreja/                     # Area do Pastor (Admin)
│   ├── membros/                    # Area do Fiel (Membro)
│   └── js/
│       ├── servicos/               # api-servico, sessao-servico, ui-servico, realtime
│       ├── utils/                  # eventos, pagamentos, linha-do-tempo, geolocalizacao
│       └── acessibilidade.js       # Widget de acessibilidade (auto-injetado)
├── api-express/                # API REST em Node.js / Express
│   ├── servidor.js
│   ├── middlewares/  utils/
│   └── vercel.json
├── api-fastapi/                # API REST em Python / FastAPI
│   ├── servidor.py
│   ├── modelos.py                  # Modelos Pydantic
│   ├── supabase_client.py
│   └── requirements.txt
├── microservices/              # Estudo de arquitetura (API Gateway + servicos)
├── database/                   # Schema e migracoes SQL do Supabase
│   ├── schema.sql
│   └── migracao-*.sql
├── seeds/                      # Dados iniciais
├── tests/                      # Testes unitarios (Vitest)
│   ├── helpers/
│   └── unit/
│       ├── public/                 # Testes do frontend (happy-dom)
│       └── api-express/            # Testes do backend (node)
├── docs/                       # Documentacao academica (Sprints)
├── .github/workflows/ci.yml    # Pipeline de Integracao Continua
├── firebase.json               # Configuracao do Firebase Hosting
├── package.json
└── vitest.config.cjs
```

---

## Como Executar Localmente

### Pre-requisitos

- [Node.js](https://nodejs.org/) 18 ou superior
- [Python](https://www.python.org/) 3.10 ou superior (apenas para a API FastAPI)
- Uma conta no [Supabase](https://supabase.com/) com as credenciais do projeto

### 1. Clonar o repositorio

```bash
git clone https://github.com/nobregafernando/congregafiel.git
cd congregafiel
```

### 2. Instalar dependencias do frontend / testes

```bash
npm install
```

### 3. Subir a API (escolha uma)

**Express (Node.js):**
```bash
cd api-express
npm install
node servidor.js          # padrao: http://localhost:3000
```

**FastAPI (Python):**
```bash
cd api-fastapi
pip install -r requirements.txt
uvicorn servidor:app --reload   # padrao: http://localhost:8000
# Documentacao Swagger em http://localhost:8000/docs
```

### 4. Servir o frontend

```bash
# A partir da pasta public/
cd public
python -m http.server 5500
```

Acesse `http://localhost:5500`. O frontend detecta o ambiente local automaticamente e direciona as chamadas para a API local.

---

## Variaveis de Ambiente

As APIs precisam de credenciais do Supabase. Copie `.env.example` para `.env` e preencha:

```bash
cp .env.example .env
```

| Variavel | Descricao |
|----------|-----------|
| `SUPABASE_URL` | URL do projeto Supabase |
| `SUPABASE_SECRET_KEY` | Chave secreta (service role) do Supabase |

> O arquivo `.env` esta no `.gitignore` e **nunca** deve ser versionado.

---

## Testes

O projeto utiliza **Vitest**. Os testes de frontend rodam em ambiente `happy-dom` e os de backend em `node`.

```bash
npm test            # roda toda a suite uma vez
npm run test:watch  # modo interativo (re-executa ao salvar)
npm run test:frontend   # apenas testes do frontend
npm run test:backend    # apenas testes da API Express
```

---

## Integracao Continua (CI)

A cada `push` ou `pull request` nas branches `main` e `develop`, o GitHub Actions executa automaticamente a suite de testes em **Node.js 18 e 20**.

O workflow esta definido em [`.github/workflows/ci.yml`](.github/workflows/ci.yml). O status atual e exibido pelo badge no topo deste README.

---

## Acessibilidade

Todas as paginas incluem um **widget de acessibilidade** (`public/js/acessibilidade.js`), um botao flutuante no canto inferior direito que permite:

- Aumentar e diminuir o tamanho do texto
- Ativar alto contraste
- Ativar modo em tons de cinza
- Destacar links
- Restaurar as configuracoes padrao

As preferencias sao salvas no navegador (`localStorage`) e o componente e operavel via teclado (foco e tecla `ESC` para fechar), com atributos ARIA apropriados.

---

## Deploy

| Recurso | Plataforma | URL |
|---------|-----------|-----|
| Frontend | Firebase Hosting | https://congregafiel.web.app |
| API Express | Vercel | https://api-express-tau.vercel.app |
| API FastAPI | Vercel | https://api-fastapi.vercel.app |
| Swagger (FastAPI) | Vercel | https://api-fastapi.vercel.app/docs |

```bash
# Frontend
npx firebase deploy --only hosting

# API Express
cd api-express && npx vercel --prod

# API FastAPI
cd api-fastapi && npx vercel --prod
```

---

## Cronograma de Desenvolvimento

| Sprint | Periodo | Atividades |
|--------|---------|------------|
| Sprint 1 | 24/02 - 02/03 | Documentacao, requisitos, escopo e prototipacao (Figma) |
| Sprint 2 | 03/03 - 09/03 | Estrutura HTML, estilizacao CSS e modulo de autenticacao |
| Sprint 3 | 10/03 - 16/03 | Modulos de membros, financeiro e eventos; integracao com API |
| Sprint 4 | 17/03 - 23/03 | Integracao com Supabase, modulos adicionais e testes |
| Sprint 5 | 24/05 - 01/06 | Backup (README + GitHub), CI e acessibilidade |
| Sprint 6 | 02/06 - 08/06 | Revisao, testes e entrega final |

---

## Equipe de Desenvolvimento

| Integrante | Area(s) |
|------------|---------|
| **Catieli Gama Cora** | Documentacao |
| **Fernando Alves da Nobrega** | Documentacao / Front-End |
| **Gabriel Franklin Barcellos** | Front-End / Back-End |
| **Jhenniffer Lopes da Silva Vargas** | Documentacao / Front-End |
| **Joao Pedro Aranda** | Back-End |

---

## Licenca

Projeto academico desenvolvido na FACULDADE INSTED - Campo Grande/MS, 2026.
