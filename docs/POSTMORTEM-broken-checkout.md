# Postmortem — Incidente "broken-checkout" (Dia do Caos)

**Sistema:** CongregaFiel — `finance-service` (rota de contribuições / pagamentos)
**Severidade:** Alta — 30% das contribuições falhando, banco 4x mais lento
**Branch de correção:** `hotfix/broken-checkout` (criada a partir de `main`)
**Status:** Em resolução

---

## Desafio 1 — Backlog de emergência (3 sub-tarefas)

| # | Sub-tarefa | Responsável (papel) | Status |
|---|------------|---------------------|--------|
| 1 | **Isolar o erro de pagamento** — identificar a linha ofensiva | Dev (Piloto) | ✅ |
| 2 | **Otimizar a consulta** que causou o gargalo no banco | Dev (Navegador) | ✅ |
| 3 | **Documentar (Postmortem)** o que aconteceu | SM / equipe | ✅ |

---

## Linha do tempo

- **16:30** — Deploy da nova versão em produção.
- **16:35** — Alertas vermelhos: rota de contribuições falhando para 30% dos fiéis; banco 4x mais lento.
- **16:36** — PO prioriza backlog de crise; equipe quebra em 3 sub-tarefas.
- **16:40** — Devs criam `hotfix/broken-checkout` a partir da `main`.
- **16:45** — Pair Programming inicia (Piloto codifica, Navegador valida).

---

## Causa raiz

1. `POST /api/contribuicoes` usava `parseInt(valor)`, **truncando os centavos**
   (R$ 50,90 → 50). Contribuições com centavos eram registradas com valor errado.
2. `GET /api/contribuicoes` ordenava por **`descricao`** (texto longo, sem índice),
   provocando *full scan* e quadruplicando o tempo de resposta do banco.

**Arquivo:** `microservices/services/finance-service/index.js`

---

## Correção aplicada

1. `POST /api/contribuicoes` voltou a usar `Number(valor)` → centavos preservados.
2. `GET /api/contribuicoes` voltou a ordenar por `data` (coluna indexada) → fim do *full scan*,
   tempo de resposta do banco normalizado.

Validação (Pair Programming): **Piloto** aplicou a correção da query; **Navegador**
revisou a lógica e confirmou que nenhuma credencial foi exposta no diff.

---

## Retrospectiva (5 min)

**O que foi bem 👍**
- Backlog de crise quebrado rápido em 3 sub-tarefas; papéis (PO/SM/Devs) claros.
- Pair Programming acelerou a correção e pegou o risco de centavos antes do merge.
- Gitflow respeitado: nada commitado direto na `main`; tudo isolado em `hotfix/broken-checkout`.
- Conflito de merge resolvido de forma colaborativa, sem expor credenciais.

**O que melhorar 🔧**
- Faltava teste cobrindo valores com centavos — teria barrado o `parseInt` no CI.
- Faltava índice/validação de coluna de ordenação — monitorar queries lentas em produção.
- Padronizar `config.json` por serviço desde o início evita divergência entre devs.

**Ações 🎯**
- [ ] Adicionar teste de regressão para `valor` com centavos no `finance-service`.
- [ ] Criar índice em `contribuicoes(data)` no Supabase.
- [ ] Adotar revisão obrigatória (CODEOWNERS) antes do merge na `main`.
