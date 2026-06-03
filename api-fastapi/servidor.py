# =============================================================
# CongregaFiel — API REST com FastAPI + Supabase
# Servidor principal com todas as rotas RESTful
# Documentação automática em /docs (Swagger) e /redoc
# =============================================================

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from datetime import datetime
import os
import random
import re

from modelos import (
    IgrejaCriar, IgrejaAtualizar,
    MembroCriar, MembroAtualizar,
    EventoCriar, EventoAtualizar,
    ContribuicaoCriar, ContribuicaoAtualizar,
    ComunicadoCriar, ComunicadoAtualizar,
    PedidoOracaoCriar, PedidoOracaoAtualizar,
    RegistrarIgrejaReq, RegistrarMembroReq,
    LoginReq, RecuperarSenhaReq, RedefinirSenhaReq,
    HinoDestaqueDefinir,
    MensagemDiaCriar,
)
from supabase_client import supabase, criar_cliente_auth
from relatorios_utils import (
    resumo_mensal, historico_membro, comparativo_anual,
    top_contribuintes, inadimplentes, fluxo_caixa
)

# -------------------- Configuração --------------------
app = FastAPI(
    title="CongregaFiel API — Backend Principal",
    description="API REST para gestão de comunidades eclesiásticas. Backend principal acessado via API Gateway Express.",
    version="2.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================
# FUNÇÕES AUXILIARES
# =============================================

def gerar_codigo_igreja(nome_igreja: str) -> str:
    """Gera um código único para a igreja (2 letras + 4 dígitos)."""
    letras = re.sub(r'[^A-Za-z]', '', nome_igreja).upper()
    prefixo = letras[:2] if len(letras) >= 2 else "CF"
    sufixo = random.randint(1000, 9999)
    return f"{prefixo}{sufixo}"


# =============================================
# ROTAS — AUTENTICAÇÃO
# =============================================

@app.post("/api/auth/registrar-igreja", status_code=201, tags=["Autenticação"], summary="Registrar nova igreja")
def registrar_igreja(dados: RegistrarIgrejaReq):
    """Cria conta de igreja (pastor) com autenticação Supabase."""
    try:
        # 1. Criar usuário no Supabase Auth
        auth_resp = supabase.auth.admin.create_user({
            "email": dados.email,
            "password": dados.senha,
            "email_confirm": True,
            "user_metadata": {
                "tipo": "igreja",
                "nome": dados.nome_pastor,
            },
        })
        usuario_id = auth_resp.user.id

        # 2. Gerar código da igreja
        codigo = gerar_codigo_igreja(dados.nome_igreja)

        # 3. Inserir na tabela igrejas
        try:
            dados_igreja = {
                "id": usuario_id,
                "nome": dados.nome_igreja,
                "nome_pastor": dados.nome_pastor,
                "email": dados.email,
                "codigo": codigo,
            }
            if dados.endereco:
                dados_igreja["endereco"] = dados.endereco
            if dados.latitude is not None:
                dados_igreja["latitude"] = dados.latitude
            if dados.longitude is not None:
                dados_igreja["longitude"] = dados.longitude

            igreja_resp = supabase.table("igrejas").insert(dados_igreja).execute()

            # 4. Inserir pastor como membro
            supabase.table("membros").insert({
                "id": usuario_id,
                "nome_completo": dados.nome_pastor,
                "email": dados.email,
                "telefone": "",
                "tipo": "pastor",
                "igreja_id": usuario_id,
                "codigo_igreja": codigo,
            }).execute()

        except Exception:
            # Rollback: remover usuário do Auth se falhar no banco
            supabase.auth.admin.delete_user(usuario_id)
            raise HTTPException(status_code=500, detail="Erro ao salvar dados da igreja. Tente novamente.")

        igreja = igreja_resp.data[0]
        return {
            "mensagem": "Igreja registrada com sucesso",
            "usuario": {
                "id": usuario_id,
                "tipo": "igreja",
                "nome": dados.nome_pastor,
                "email": dados.email,
                "igrejaId": usuario_id,
                "nomeIgreja": igreja["nome"],
                "codigoIgreja": codigo,
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        msg = str(e)
        if "already been registered" in msg:
            raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado")
        raise HTTPException(status_code=500, detail=f"Erro ao registrar igreja: {msg}")


@app.post("/api/auth/registrar-membro", status_code=201, tags=["Autenticação"], summary="Registrar novo membro")
def registrar_membro(dados: RegistrarMembroReq):
    """Cria conta de membro vinculado a uma igreja existente."""
    try:
        # 1. Verificar se o código da igreja existe
        igreja_resp = supabase.table("igrejas").select("*").eq("codigo", dados.codigo_igreja).execute()
        if not igreja_resp.data:
            raise HTTPException(status_code=404, detail="Código de igreja não encontrado")

        igreja = igreja_resp.data[0]

        # 2. Criar usuário no Supabase Auth
        auth_resp = supabase.auth.admin.create_user({
            "email": dados.email,
            "password": dados.senha,
            "email_confirm": True,
            "user_metadata": {
                "tipo": "membro",
                "nome": dados.nome_completo,
            },
        })
        usuario_id = auth_resp.user.id

        # 3. Inserir na tabela membros
        try:
            supabase.table("membros").insert({
                "id": usuario_id,
                "nome_completo": dados.nome_completo,
                "email": dados.email,
                "telefone": dados.telefone or "",
                "tipo": "membro",
                "igreja_id": igreja["id"],
                "codigo_igreja": dados.codigo_igreja,
            }).execute()
        except Exception:
            supabase.auth.admin.delete_user(usuario_id)
            raise HTTPException(status_code=500, detail="Erro ao salvar dados do membro. Tente novamente.")

        return {
            "mensagem": "Membro registrado com sucesso",
            "usuario": {
                "id": usuario_id,
                "tipo": "membro",
                "nome": dados.nome_completo,
                "email": dados.email,
                "igrejaId": igreja["id"],
                "nomeIgreja": igreja["nome"],
                "codigoIgreja": dados.codigo_igreja,
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        msg = str(e)
        if "already been registered" in msg:
            raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado")
        raise HTTPException(status_code=500, detail=f"Erro ao registrar membro: {msg}")


@app.post("/api/auth/login", tags=["Autenticação"], summary="Login de usuário")
def login(dados: LoginReq):
    """Autentica um usuário (igreja ou membro) e retorna token de acesso."""
    try:
        auth_client = criar_cliente_auth()
        auth_resp = auth_client.auth.sign_in_with_password({
            "email": dados.email,
            "password": dados.senha,
        })

        usuario_auth = auth_resp.user
        sessao = auth_resp.session
        tipo = usuario_auth.user_metadata.get("tipo", "membro")

        if tipo == "igreja":
            # Buscar dados da igreja
            igreja_resp = supabase.table("igrejas").select("*").eq("id", usuario_auth.id).execute()
            if not igreja_resp.data:
                raise HTTPException(status_code=404, detail="Dados da igreja não encontrados")
            igreja = igreja_resp.data[0]
            usuario = {
                "id": usuario_auth.id,
                "tipo": "igreja",
                "nome": igreja.get("nome_pastor", ""),
                "email": usuario_auth.email,
                "igrejaId": igreja["id"],
                "nomeIgreja": igreja["nome"],
                "codigoIgreja": igreja.get("codigo", ""),
            }
        else:
            # Buscar dados do membro + nome da igreja
            membro_resp = supabase.table("membros").select("*").eq("id", usuario_auth.id).execute()
            if not membro_resp.data:
                raise HTTPException(status_code=404, detail="Dados do membro não encontrados")
            membro = membro_resp.data[0]

            nome_igreja = ""
            if membro.get("igreja_id"):
                igreja_resp = supabase.table("igrejas").select("nome").eq("id", membro["igreja_id"]).execute()
                if igreja_resp.data:
                    nome_igreja = igreja_resp.data[0]["nome"]

            usuario = {
                "id": usuario_auth.id,
                "tipo": "membro",
                "nome": membro.get("nome_completo", ""),
                "email": usuario_auth.email,
                "igrejaId": membro.get("igreja_id", ""),
                "nomeIgreja": nome_igreja,
                "codigoIgreja": membro.get("codigo_igreja", ""),
            }

        return {
            "usuario": usuario,
            "access_token": sessao.access_token,
            "refresh_token": sessao.refresh_token,
        }

    except HTTPException:
        raise
    except Exception as e:
        msg = str(e)
        if "Invalid login credentials" in msg:
            raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
        raise HTTPException(status_code=500, detail=f"Erro ao fazer login: {msg}")


def _obter_url_frontend(request: Request) -> str:
    """Resolve a URL base do frontend para o redirectTo do e-mail."""
    env_url = (os.getenv("FRONTEND_URL") or "").strip()
    if env_url:
        return env_url.rstrip("/")

    origem = request.headers.get("origin") or ""
    if origem and not re.match(r"^https?://(localhost|127\.0\.0\.1)", origem, re.IGNORECASE):
        return origem.rstrip("/")

    return "https://congregafiel.web.app"


@app.post("/api/auth/recuperar-senha", tags=["Autenticação"], summary="Recuperar senha")
def recuperar_senha(dados: RecuperarSenhaReq, request: Request):
    """Envia e-mail de recuperação de senha para o usuário."""
    try:
        base_url = _obter_url_frontend(request)
        redirect_to = f"{base_url}/autenticacao/redefinir-senha.html"
        supabase.auth.reset_password_for_email(
            dados.email, {"redirect_to": redirect_to}
        )
        return {"mensagem": "E-mail de recuperação enviado com sucesso"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao enviar e-mail de recuperação: {str(e)}")


@app.post("/api/auth/redefinir-senha", tags=["Autenticação"], summary="Redefinir senha com token")
def redefinir_senha(dados: RedefinirSenhaReq):
    """Confirma a nova senha usando o access_token recebido por e-mail."""
    try:
        usuario_resp = supabase.auth.get_user(dados.access_token)
        if not usuario_resp or not getattr(usuario_resp, "user", None):
            raise HTTPException(
                status_code=401,
                detail="Link inválido ou expirado. Solicite um novo e-mail de recuperação.",
            )
        usuario_id = usuario_resp.user.id
        supabase.auth.admin.update_user_by_id(usuario_id, {"password": dados.senha})
        return {"mensagem": "Senha redefinida com sucesso"}
    except HTTPException:
        raise
    except Exception as e:
        msg = str(e)
        if "expired" in msg.lower() or "invalid" in msg.lower():
            raise HTTPException(
                status_code=401,
                detail="Link inválido ou expirado. Solicite um novo e-mail de recuperação.",
            )
        raise HTTPException(status_code=500, detail=f"Erro ao redefinir senha: {msg}")


# =============================================
# ROTAS — IGREJAS
# =============================================

@app.get("/api/igrejas/publicas", tags=["Igrejas"], summary="Listar igrejas para o mapa")
def listar_igrejas_publicas():
    """Retorna dados públicos das igrejas para exibição no mapa."""
    resposta = supabase.table("igrejas").select(
        "id, nome, endereco, codigo, nome_pastor, latitude, longitude"
    ).order("nome").execute()
    return resposta.data


@app.get("/api/igrejas", tags=["Igrejas"], summary="Listar todas as igrejas")
def listar_igrejas():
    """Retorna a lista completa de igrejas cadastradas."""
    resposta = supabase.table("igrejas").select("*").order("criado_em").execute()
    return resposta.data


@app.get("/api/igrejas/{igreja_id}", tags=["Igrejas"], summary="Buscar igreja por ID")
def buscar_igreja(igreja_id: str):
    """Retorna os dados de uma igreja específica pelo seu ID."""
    resposta = supabase.table("igrejas").select("*").eq("id", igreja_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Igreja não encontrada")
    return resposta.data[0]


@app.post("/api/igrejas", status_code=201, tags=["Igrejas"], summary="Criar nova igreja")
def criar_igreja(igreja: IgrejaCriar):
    """Cadastra uma nova igreja no sistema."""
    dados = {
        "nome": igreja.nome,
        "endereco": igreja.endereco or "",
        "descricao": igreja.descricao or "",
        "codigo": igreja.codigo,
        "nome_pastor": igreja.nome_pastor or "",
        "email": igreja.email,
    }
    resposta = supabase.table("igrejas").insert(dados).execute()
    return resposta.data[0]


@app.put("/api/igrejas/{igreja_id}", tags=["Igrejas"], summary="Atualizar igreja")
def atualizar_igreja(igreja_id: str, atualizacao: IgrejaAtualizar):
    """Atualiza os dados de uma igreja existente."""
    campos = {}
    if atualizacao.nome is not None:
        campos["nome"] = atualizacao.nome
    if atualizacao.endereco is not None:
        campos["endereco"] = atualizacao.endereco
    if atualizacao.descricao is not None:
        campos["descricao"] = atualizacao.descricao
    if atualizacao.nome_pastor is not None:
        campos["nome_pastor"] = atualizacao.nome_pastor
    if atualizacao.email is not None:
        campos["email"] = atualizacao.email
    if atualizacao.latitude is not None:
        campos["latitude"] = atualizacao.latitude
    if atualizacao.longitude is not None:
        campos["longitude"] = atualizacao.longitude

    resposta = supabase.table("igrejas").update(campos).eq("id", igreja_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Igreja não encontrada")
    return resposta.data[0]


@app.delete("/api/igrejas/{igreja_id}", tags=["Igrejas"], summary="Remover igreja")
def remover_igreja(igreja_id: str):
    """Remove uma igreja do sistema pelo seu ID."""
    resposta = supabase.table("igrejas").delete().eq("id", igreja_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Igreja não encontrada")
    return {"mensagem": "Igreja removida com sucesso", "igreja": resposta.data[0]}


# =============================================
# ROTAS — MEMBROS
# =============================================

@app.get("/api/membros", tags=["Membros"], summary="Listar membros")
def listar_membros(
    igreja_id: Optional[str] = Query(None, description="Filtrar por igreja (UUID)"),
    tipo: Optional[str] = Query(None, description="Filtrar por tipo: pastor ou membro"),
):
    """Retorna a lista de membros com filtros opcionais."""
    query = supabase.table("membros").select("*")
    if igreja_id is not None:
        query = query.eq("igreja_id", igreja_id)
    if tipo is not None:
        query = query.eq("tipo", tipo)
    resposta = query.order("criado_em").execute()
    return resposta.data


@app.get("/api/membros/{membro_id}", tags=["Membros"], summary="Buscar membro por ID")
def buscar_membro(membro_id: str):
    """Retorna os dados de um membro específico."""
    resposta = supabase.table("membros").select("*").eq("id", membro_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Membro não encontrado")
    return resposta.data[0]


@app.post("/api/membros", status_code=201, tags=["Membros"], summary="Criar novo membro")
def criar_membro(membro: MembroCriar):
    """Cadastra um novo membro vinculado a uma igreja."""
    dados = {
        "nome_completo": membro.nome_completo,
        "email": membro.email,
        "telefone": membro.telefone or "",
        "tipo": membro.tipo or "membro",
        "igreja_id": membro.igreja_id,
        "codigo_igreja": membro.codigo_igreja,
    }
    resposta = supabase.table("membros").insert(dados).execute()
    return resposta.data[0]


@app.put("/api/membros/{membro_id}", tags=["Membros"], summary="Atualizar membro")
def atualizar_membro(membro_id: str, atualizacao: MembroAtualizar):
    """Atualiza os dados de um membro existente."""
    campos = {}
    if atualizacao.nome_completo is not None:
        campos["nome_completo"] = atualizacao.nome_completo
    if atualizacao.email is not None:
        campos["email"] = atualizacao.email
    if atualizacao.telefone is not None:
        campos["telefone"] = atualizacao.telefone
    if atualizacao.tipo is not None:
        campos["tipo"] = atualizacao.tipo

    resposta = supabase.table("membros").update(campos).eq("id", membro_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Membro não encontrado")
    return resposta.data[0]


@app.delete("/api/membros/{membro_id}", tags=["Membros"], summary="Remover membro")
def remover_membro(membro_id: str):
    """Remove um membro do sistema."""
    resposta = supabase.table("membros").delete().eq("id", membro_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Membro não encontrado")
    return {"mensagem": "Membro removido com sucesso", "membro": resposta.data[0]}


# =============================================
# ROTAS — EVENTOS
# =============================================

@app.get("/api/eventos", tags=["Eventos"], summary="Listar eventos")
def listar_eventos(
    igreja_id: Optional[str] = Query(None, description="Filtrar por igreja (UUID)"),
):
    """Retorna a lista de eventos ordenados por data."""
    query = supabase.table("eventos").select("*")
    if igreja_id is not None:
        query = query.eq("igreja_id", igreja_id)
    resposta = query.order("data").execute()
    return resposta.data


@app.get("/api/eventos/{evento_id}", tags=["Eventos"], summary="Buscar evento por ID")
def buscar_evento(evento_id: str):
    """Retorna os dados de um evento específico."""
    resposta = supabase.table("eventos").select("*").eq("id", evento_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    return resposta.data[0]


@app.post("/api/eventos", status_code=201, tags=["Eventos"], summary="Criar novo evento")
def criar_evento(evento: EventoCriar):
    """Cria um novo evento vinculado a uma igreja."""
    dados = {
        "titulo": evento.titulo,
        "descricao": evento.descricao or "",
        "data": evento.data,
        "horario": evento.horario or "",
        "local": evento.local or "",
        "tipo": evento.tipo or "evento",
        "igreja_id": evento.igreja_id,
    }
    resposta = supabase.table("eventos").insert(dados).execute()
    return resposta.data[0]


@app.put("/api/eventos/{evento_id}", tags=["Eventos"], summary="Atualizar evento")
def atualizar_evento(evento_id: str, atualizacao: EventoAtualizar):
    """Atualiza os dados de um evento existente."""
    campos = {}
    if atualizacao.titulo is not None:
        campos["titulo"] = atualizacao.titulo
    if atualizacao.descricao is not None:
        campos["descricao"] = atualizacao.descricao
    if atualizacao.data is not None:
        campos["data"] = atualizacao.data
    if atualizacao.horario is not None:
        campos["horario"] = atualizacao.horario
    if atualizacao.local is not None:
        campos["local"] = atualizacao.local
    if atualizacao.tipo is not None:
        campos["tipo"] = atualizacao.tipo

    resposta = supabase.table("eventos").update(campos).eq("id", evento_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    return resposta.data[0]


@app.delete("/api/eventos/{evento_id}", tags=["Eventos"], summary="Remover evento")
def remover_evento(evento_id: str):
    """Remove um evento do sistema."""
    resposta = supabase.table("eventos").delete().eq("id", evento_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    return {"mensagem": "Evento removido com sucesso", "evento": resposta.data[0]}


# =============================================
# ROTAS — CONTRIBUIÇÕES
# =============================================

@app.get("/api/contribuicoes", tags=["Contribuições"], summary="Listar contribuições")
def listar_contribuicoes(
    igreja_id: Optional[str] = Query(None, description="Filtrar por igreja (UUID)"),
    membro_id: Optional[str] = Query(None, description="Filtrar por membro (UUID)"),
    tipo: Optional[str] = Query(None, description="Filtrar por tipo"),
):
    """Retorna a lista de contribuições com filtros opcionais."""
    query = supabase.table("contribuicoes").select("*")
    if igreja_id is not None:
        query = query.eq("igreja_id", igreja_id)
    if membro_id is not None:
        query = query.eq("membro_id", membro_id)
    if tipo is not None:
        query = query.eq("tipo", tipo)
    resposta = query.order("data", desc=True).execute()
    return resposta.data


@app.get("/api/contribuicoes/{contribuicao_id}", tags=["Contribuições"], summary="Buscar contribuição por ID")
def buscar_contribuicao(contribuicao_id: str):
    """Retorna os dados de uma contribuição específica."""
    resposta = supabase.table("contribuicoes").select("*").eq("id", contribuicao_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    return resposta.data[0]


@app.post("/api/contribuicoes", status_code=201, tags=["Contribuições"], summary="Registrar contribuição")
def criar_contribuicao(contribuicao: ContribuicaoCriar):
    """Registra uma nova contribuição financeira."""
    # 1. Validar que o membro existe
    resposta_membro = supabase.table("membros").select("nome_completo").eq("id", contribuicao.membro_id).execute()
    if not resposta_membro.data:
        raise HTTPException(status_code=404, detail="Membro não encontrado")
    
    nome_membro = resposta_membro.data[0]["nome_completo"]
    
    # 2. Verificar duplicação (mesmo membro, tipo, valor, data ±1 dia)
    from datetime import datetime, timedelta
    data_obj = datetime.strptime(contribuicao.data, "%Y-%m-%d") if contribuicao.data else datetime.now()
    data_inicio = (data_obj - timedelta(days=1)).strftime("%Y-%m-%d")
    data_fim = (data_obj + timedelta(days=1)).strftime("%Y-%m-%d")
    
    duplicadas = supabase.table("contribuicoes").select("*").eq(
        "membro_id", contribuicao.membro_id
    ).eq("tipo", contribuicao.tipo).eq(
        "valor", contribuicao.valor
    ).gte("data", data_inicio).lte(
        "data", data_fim
    ).execute()
    
    aviso_duplicacao = None
    if duplicadas.data:
        aviso_duplicacao = f"Aviso: Encontrada {len(duplicadas.data)} contribuição(ões) similar(es) para este membro no período. Confirme se deseja registrar novamente."
    
    # 3. Preparar dados da contribuição
    dados = {
        "membro_id": contribuicao.membro_id,
        "igreja_id": contribuicao.igreja_id,
        "membro_nome": nome_membro,
        "tipo": contribuicao.tipo,
        "valor": contribuicao.valor,
        "data": contribuicao.data or datetime.now().strftime("%Y-%m-%d"),
        "descricao": contribuicao.descricao or "",
    }
    resposta = supabase.table("contribuicoes").insert(dados).execute()
    
    resultado = resposta.data[0]
    if aviso_duplicacao:
        resultado["aviso"] = aviso_duplicacao
    
    return resultado


@app.put("/api/contribuicoes/{contribuicao_id}", tags=["Contribuições"], summary="Atualizar contribuição")
def atualizar_contribuicao(contribuicao_id: str, atualizacao: ContribuicaoAtualizar):
    """Atualiza uma contribuição existente (tipo, valor, data, descrição)."""
    # 1. Buscar contribuição existente
    resposta_atual = supabase.table("contribuicoes").select("*").eq("id", contribuicao_id).execute()
    if not resposta_atual.data:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    
    # 2. Preparar dados para atualizar (apenas campos fornecidos)
    dados_atualizacao = {
        "atualizado_em": datetime.now().isoformat(),
    }
    
    if atualizacao.tipo is not None:
        if atualizacao.tipo not in ["dizimo", "oferta", "doacao", "outro"]:
            raise HTTPException(status_code=400, detail="Tipo inválido")
        dados_atualizacao["tipo"] = atualizacao.tipo
    
    if atualizacao.valor is not None:
        if atualizacao.valor <= 0:
            raise HTTPException(status_code=400, detail="Valor deve ser maior que zero")
        dados_atualizacao["valor"] = atualizacao.valor
    
    if atualizacao.data is not None:
        dados_atualizacao["data"] = atualizacao.data
    
    if atualizacao.descricao is not None:
        dados_atualizacao["descricao"] = atualizacao.descricao
    
    # 3. Executar atualização
    resposta = supabase.table("contribuicoes").update(dados_atualizacao).eq("id", contribuicao_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=500, detail="Erro ao atualizar contribuição")
    
    return resposta.data[0]


@app.delete("/api/contribuicoes/{contribuicao_id}", tags=["Contribuições"], summary="Remover contribuição")
def remover_contribuicao(contribuicao_id: str):
    """Remove uma contribuição do sistema."""
    resposta = supabase.table("contribuicoes").delete().eq("id", contribuicao_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Contribuição não encontrada")
    return {"mensagem": "Contribuição removida com sucesso", "contribuicao": resposta.data[0]}


# =============================================
# ROTAS — COMUNICADOS
# =============================================

@app.get("/api/comunicados", tags=["Comunicados"], summary="Listar comunicados")
def listar_comunicados(
    igreja_id: Optional[str] = Query(None, description="Filtrar por igreja (UUID)"),
):
    """Retorna a lista de comunicados."""
    query = supabase.table("comunicados").select("*")
    if igreja_id is not None:
        query = query.eq("igreja_id", igreja_id)
    resposta = query.order("criado_em", desc=True).execute()
    return resposta.data


@app.get("/api/comunicados/{comunicado_id}", tags=["Comunicados"], summary="Buscar comunicado por ID")
def buscar_comunicado(comunicado_id: str):
    """Retorna os dados de um comunicado específico."""
    resposta = supabase.table("comunicados").select("*").eq("id", comunicado_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Comunicado não encontrado")
    return resposta.data[0]


@app.post("/api/comunicados", status_code=201, tags=["Comunicados"], summary="Criar comunicado")
def criar_comunicado(comunicado: ComunicadoCriar):
    """Cria um novo comunicado para a igreja."""
    dados = {
        "igreja_id": comunicado.igreja_id,
        "titulo": comunicado.titulo,
        "conteudo": comunicado.conteudo,
        "prioridade": comunicado.prioridade or "normal",
    }
    resposta = supabase.table("comunicados").insert(dados).execute()
    return resposta.data[0]


@app.put("/api/comunicados/{comunicado_id}", tags=["Comunicados"], summary="Atualizar comunicado")
def atualizar_comunicado(comunicado_id: str, atualizacao: ComunicadoAtualizar):
    """Atualiza os dados de um comunicado existente."""
    campos = {}
    if atualizacao.titulo is not None:
        campos["titulo"] = atualizacao.titulo
    if atualizacao.conteudo is not None:
        campos["conteudo"] = atualizacao.conteudo
    if atualizacao.prioridade is not None:
        campos["prioridade"] = atualizacao.prioridade

    resposta = supabase.table("comunicados").update(campos).eq("id", comunicado_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Comunicado não encontrado")
    return resposta.data[0]


@app.delete("/api/comunicados/{comunicado_id}", tags=["Comunicados"], summary="Remover comunicado")
def remover_comunicado(comunicado_id: str):
    """Remove um comunicado do sistema."""
    resposta = supabase.table("comunicados").delete().eq("id", comunicado_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Comunicado não encontrado")
    return {"mensagem": "Comunicado removido com sucesso", "comunicado": resposta.data[0]}


# =============================================
# ROTAS — PEDIDOS DE ORAÇÃO
# =============================================

@app.get("/api/pedidos-oracao", tags=["Pedidos de Oração"], summary="Listar pedidos de oração")
def listar_pedidos_oracao(
    igreja_id: Optional[str] = Query(None, description="Filtrar por igreja (UUID)"),
    membro_id: Optional[str] = Query(None, description="Filtrar por membro (UUID)"),
    status: Optional[str] = Query(None, description="Filtrar por status"),
):
    """Retorna a lista de pedidos de oração com filtros opcionais."""
    query = supabase.table("pedidos_oracao").select("*")
    if igreja_id is not None:
        query = query.eq("igreja_id", igreja_id)
    if membro_id is not None:
        query = query.eq("membro_id", membro_id)
    if status is not None:
        query = query.eq("status", status)
    resposta = query.order("criado_em", desc=True).execute()
    return resposta.data


@app.get("/api/pedidos-oracao/{pedido_id}", tags=["Pedidos de Oração"], summary="Buscar pedido por ID")
def buscar_pedido_oracao(pedido_id: str):
    """Retorna os dados de um pedido de oração específico."""
    resposta = supabase.table("pedidos_oracao").select("*").eq("id", pedido_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Pedido de oração não encontrado")
    return resposta.data[0]


@app.post("/api/pedidos-oracao", status_code=201, tags=["Pedidos de Oração"], summary="Criar pedido de oração")
def criar_pedido_oracao(pedido: PedidoOracaoCriar):
    """Cria um novo pedido de oração."""
    dados = {
        "igreja_id": pedido.igreja_id,
        "membro_id": pedido.membro_id,
        "membro_nome": pedido.membro_nome or "",
        "pedido": pedido.pedido,
        "status": "pendente",
    }
    resposta = supabase.table("pedidos_oracao").insert(dados).execute()
    return resposta.data[0]


@app.put("/api/pedidos-oracao/{pedido_id}", tags=["Pedidos de Oração"], summary="Atualizar pedido de oração")
def atualizar_pedido_oracao(pedido_id: str, atualizacao: PedidoOracaoAtualizar):
    """Atualiza os dados de um pedido de oração."""
    campos = {}
    if atualizacao.pedido is not None:
        campos["pedido"] = atualizacao.pedido
    if atualizacao.status is not None:
        campos["status"] = atualizacao.status
    if atualizacao.resposta is not None:
        campos["resposta"] = atualizacao.resposta
    if atualizacao.respondido_por is not None:
        campos["respondido_por"] = atualizacao.respondido_por
    if atualizacao.resposta is not None or atualizacao.status == "respondido":
        from datetime import datetime, timezone
        campos["respondido_em"] = datetime.now(timezone.utc).isoformat()

    resposta = supabase.table("pedidos_oracao").update(campos).eq("id", pedido_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Pedido de oração não encontrado")
    return resposta.data[0]


@app.delete("/api/pedidos-oracao/{pedido_id}", tags=["Pedidos de Oração"], summary="Remover pedido de oração")
def remover_pedido_oracao(pedido_id: str):
    """Remove um pedido de oração do sistema."""
    resposta = supabase.table("pedidos_oracao").delete().eq("id", pedido_id).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Pedido de oração não encontrado")
    return {"mensagem": "Pedido removido com sucesso", "pedido": resposta.data[0]}


# =============================================
# ROTAS — BÍBLIA SAGRADA (ACF)
# =============================================

@app.get("/api/biblia/livros", tags=["Bíblia"], summary="Listar todos os livros da Bíblia")
def listar_livros_biblia(testamento: Optional[str] = Query(None, description="Filtrar: 'antigo' ou 'novo'")):
    """Retorna os 66 livros ordenados (39 AT + 27 NT)."""
    query = supabase.table("biblia_livros").select(
        "id, abreviacao, nome, testamento, ordem, total_capitulos"
    ).order("ordem")
    if testamento in ("antigo", "novo"):
        query = query.eq("testamento", testamento)
    return query.execute().data


@app.get(
    "/api/biblia/livros/{abreviacao}",
    tags=["Bíblia"],
    summary="Detalhes de um livro (com lista de capítulos)",
)
def obter_livro_biblia(abreviacao: str):
    """Retorna metadados do livro pelo seu código curto (ex: 'gn', 'sl', 'ap')."""
    resposta = supabase.table("biblia_livros").select("*").eq(
        "abreviacao", abreviacao.lower()
    ).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    livro = resposta.data[0]
    livro["capitulos"] = list(range(1, livro["total_capitulos"] + 1))
    return livro


@app.get(
    "/api/biblia/livros/{abreviacao}/capitulos/{capitulo}",
    tags=["Bíblia"],
    summary="Texto de um capítulo (todos os versículos)",
)
def obter_capitulo_biblia(abreviacao: str, capitulo: int):
    """Retorna o capítulo inteiro com todos seus versículos numerados."""
    if capitulo < 1:
        raise HTTPException(status_code=400, detail="Capítulo inválido")

    livro_resp = supabase.table("biblia_livros").select("*").eq(
        "abreviacao", abreviacao.lower()
    ).execute()
    if not livro_resp.data:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    livro = livro_resp.data[0]

    if capitulo > livro["total_capitulos"]:
        raise HTTPException(
            status_code=404,
            detail=f"Capítulo {capitulo} não existe em {livro['nome']} (total: {livro['total_capitulos']})",
        )

    versiculos = (
        supabase.table("biblia_versiculos")
        .select("versiculo, texto")
        .eq("livro_id", livro["id"])
        .eq("capitulo", capitulo)
        .order("versiculo")
        .execute()
        .data
    )

    return {
        "livro": {
            "id": livro["id"],
            "abreviacao": livro["abreviacao"],
            "nome": livro["nome"],
            "testamento": livro["testamento"],
            "ordem": livro["ordem"],
            "total_capitulos": livro["total_capitulos"],
        },
        "capitulo": capitulo,
        "tem_anterior": capitulo > 1,
        "tem_proximo": capitulo < livro["total_capitulos"],
        "total_versiculos": len(versiculos),
        "versiculos": versiculos,
    }


@app.get("/api/biblia/buscar", tags=["Bíblia"], summary="Pesquisar versículos por palavra ou trecho")
def buscar_biblia(
    termo: str = Query(..., min_length=2, description="Palavra ou trecho (ex: 'amor', 'no princípio')"),
    limite: int = Query(50, ge=1, le=200, description="Quantidade máxima de resultados"),
    testamento: Optional[str] = Query(None, description="Filtrar: 'antigo' ou 'novo'"),
):
    """Busca textual nos versículos. Retorna até `limite` resultados com referência."""
    termo_limpo = termo.strip()

    livros_query = supabase.table("biblia_livros").select(
        "id, abreviacao, nome, testamento, ordem"
    )
    if testamento in ("antigo", "novo"):
        livros_query = livros_query.eq("testamento", testamento)
    livros = {l["id"]: l for l in livros_query.execute().data}

    if not livros:
        return []

    versiculos = (
        supabase.table("biblia_versiculos")
        .select("livro_id, capitulo, versiculo, texto")
        .ilike("texto", f"%{termo_limpo}%")
        .in_("livro_id", list(livros.keys()))
        .limit(limite)
        .execute()
        .data
    )

    resultados = []
    for v in versiculos:
        livro = livros.get(v["livro_id"])
        if not livro:
            continue
        resultados.append({
            "livro_abreviacao": livro["abreviacao"],
            "livro_nome": livro["nome"],
            "testamento": livro["testamento"],
            "ordem_livro": livro["ordem"],
            "capitulo": v["capitulo"],
            "versiculo": v["versiculo"],
            "texto": v["texto"],
            "referencia": f"{livro['nome']} {v['capitulo']}:{v['versiculo']}",
        })

    resultados.sort(key=lambda r: (r["ordem_livro"], r["capitulo"], r["versiculo"]))
    return resultados


@app.get("/api/biblia/aleatorio", tags=["Bíblia"], summary="Versículo aleatório (versículo do dia)")
def versiculo_aleatorio_biblia():
    """Retorna 1 versículo aleatório com referência (útil para 'versículo do dia')."""
    # Em vez de ORDER BY RANDOM() (caro em 31k linhas), pegamos um ID inteiro aleatório
    # e usamos como offset numa janela conhecida.
    import random as _random

    livros = supabase.table("biblia_livros").select("id, abreviacao, nome").execute().data
    if not livros:
        raise HTTPException(status_code=404, detail="Bíblia não importada")
    livro = _random.choice(livros)

    contagem = (
        supabase.table("biblia_versiculos")
        .select("id", count="exact")
        .eq("livro_id", livro["id"])
        .limit(1)
        .execute()
    )
    total = contagem.count or 0
    if total == 0:
        raise HTTPException(status_code=404, detail="Sem versículos no livro sorteado")

    offset = _random.randint(0, total - 1)
    resposta = (
        supabase.table("biblia_versiculos")
        .select("capitulo, versiculo, texto")
        .eq("livro_id", livro["id"])
        .order("capitulo")
        .order("versiculo")
        .range(offset, offset)
        .execute()
    )
    if not resposta.data:
        raise HTTPException(status_code=500, detail="Falha ao sortear versículo")

    v = resposta.data[0]
    return {
        "livro_abreviacao": livro["abreviacao"],
        "livro_nome": livro["nome"],
        "capitulo": v["capitulo"],
        "versiculo": v["versiculo"],
        "texto": v["texto"],
        "referencia": f"{livro['nome']} {v['capitulo']}:{v['versiculo']}",
    }


# =============================================
# ROTAS — HARPA CRISTÃ (HINOS)
# =============================================

@app.get("/api/hinos", tags=["Harpa Cristã"], summary="Listar hinos da Harpa Cristã")
def listar_hinos(
    busca: Optional[str] = Query(None, description="Buscar por título ou trecho da letra"),
    limite: int = Query(50, ge=1, le=640, description="Quantidade máxima de resultados"),
    offset: int = Query(0, ge=0, description="Pular N resultados (paginação)"),
):
    """Lista hinos da Harpa Cristã. Sem `busca` retorna apenas número e título (resumo)."""
    if busca:
        termo = busca.strip()
        # Busca em título OU em letra completa (case-insensitive)
        query = (
            supabase.table("hinos")
            .select("id, numero, titulo, coro, versos, letra_completa")
            .or_(f"titulo.ilike.%{termo}%,letra_completa.ilike.%{termo}%")
            .order("numero")
            .range(offset, offset + limite - 1)
        )
        resposta = query.execute()
        return resposta.data

    # Listagem normal — somente número + título (lista lateral leve)
    resposta = (
        supabase.table("hinos")
        .select("numero, titulo")
        .order("numero")
        .range(offset, offset + limite - 1)
        .execute()
    )
    return resposta.data


@app.get("/api/hinos/{numero}", tags=["Harpa Cristã"], summary="Buscar hino por número")
def buscar_hino(numero: int):
    """Retorna o hino completo pelo seu número (1 a 640)."""
    if numero < 1 or numero > 640:
        raise HTTPException(status_code=400, detail="Número do hino deve estar entre 1 e 640")

    resposta = supabase.table("hinos").select("*").eq("numero", numero).execute()
    if not resposta.data:
        raise HTTPException(status_code=404, detail="Hino não encontrado")
    return resposta.data[0]


# =============================================
# ROTAS — HINO EM DESTAQUE (REALTIME)
# =============================================

@app.get(
    "/api/igrejas/{igreja_id}/hino-destaque",
    tags=["Harpa Cristã"],
    summary="Hino atualmente em destaque na igreja",
)
def obter_hino_destaque(igreja_id: str):
    """Retorna o hino que o pastor está refletindo agora, ou 204 se nenhum."""
    resposta = (
        supabase.table("hino_em_destaque")
        .select("*")
        .eq("igreja_id", igreja_id)
        .execute()
    )
    if not resposta.data:
        from fastapi import Response
        return Response(status_code=204)
    return resposta.data[0]


@app.post(
    "/api/igrejas/{igreja_id}/hino-destaque",
    tags=["Harpa Cristã"],
    summary="Pastor define o hino em destaque (refletir para os fiéis)",
)
def definir_hino_destaque(igreja_id: str, dados: HinoDestaqueDefinir):
    """Upsert do hino em destaque para a igreja. Aciona evento Realtime."""
    # Busca dados do hino para guardar o título
    hino_resp = supabase.table("hinos").select("numero, titulo").eq("numero", dados.numero).execute()
    if not hino_resp.data:
        raise HTTPException(status_code=404, detail="Hino não encontrado")
    hino = hino_resp.data[0]

    payload = {
        "igreja_id": igreja_id,
        "numero_hino": hino["numero"],
        "titulo_hino": hino["titulo"],
    }
    resposta = supabase.table("hino_em_destaque").upsert(payload, on_conflict="igreja_id").execute()
    if not resposta.data:
        raise HTTPException(status_code=500, detail="Falha ao registrar hino em destaque")
    return resposta.data[0]


@app.delete(
    "/api/igrejas/{igreja_id}/hino-destaque",
    tags=["Harpa Cristã"],
    summary="Pastor encerra a reflexão do hino",
)
def remover_hino_destaque(igreja_id: str):
    """Remove o hino em destaque (encerra a reflexão para os fiéis)."""
    resposta = supabase.table("hino_em_destaque").delete().eq("igreja_id", igreja_id).execute()
    return {"mensagem": "Reflexão encerrada", "removidos": len(resposta.data or [])}


# =============================================
# ROTAS — MENSAGEM DO DIA
# =============================================

@app.get(
    "/api/igrejas/{igreja_id}/mensagens-dia/atual",
    tags=["Mensagem do Dia"],
    summary="Mensagem ativa atual da igreja (para o fiel)",
)
def obter_mensagem_atual(igreja_id: str):
    """Retorna a única mensagem ativa da igreja, ou 204 se não houver."""
    resposta = (
        supabase.table("mensagens_dia")
        .select("*")
        .eq("igreja_id", igreja_id)
        .eq("ativa", True)
        .order("criado_em", desc=True)
        .limit(1)
        .execute()
    )
    if not resposta.data:
        from fastapi import Response
        return Response(status_code=204)
    return resposta.data[0]


@app.get(
    "/api/igrejas/{igreja_id}/mensagens-dia",
    tags=["Mensagem do Dia"],
    summary="Histórico de mensagens (para o pastor)",
)
def listar_mensagens(igreja_id: str, limite: int = Query(50, ge=1, le=200)):
    """Retorna todas as mensagens da igreja em ordem decrescente."""
    resposta = (
        supabase.table("mensagens_dia")
        .select("*")
        .eq("igreja_id", igreja_id)
        .order("criado_em", desc=True)
        .limit(limite)
        .execute()
    )
    return resposta.data


@app.post(
    "/api/igrejas/{igreja_id}/mensagens-dia",
    status_code=201,
    tags=["Mensagem do Dia"],
    summary="Pastor publica nova mensagem",
)
def criar_mensagem(igreja_id: str, dados: MensagemDiaCriar):
    """Cria uma nova mensagem ativa. As mensagens anteriores são automaticamente
    desativadas via trigger no banco. Aciona evento Realtime."""
    payload = {
        "igreja_id": igreja_id,
        "texto": dados.texto.strip(),
        "foto_url": dados.foto_url,
        "foto_path": dados.foto_path,
        "ativa": True,
        "criado_por": igreja_id,
    }
    resposta = supabase.table("mensagens_dia").insert(payload).execute()
    if not resposta.data:
        raise HTTPException(status_code=500, detail="Falha ao criar mensagem")
    return resposta.data[0]


@app.delete(
    "/api/mensagens-dia/{mensagem_id}",
    tags=["Mensagem do Dia"],
    summary="Pastor exclui uma mensagem (e a foto do storage)",
)
def remover_mensagem(mensagem_id: str):
    """Remove a mensagem e, se houver, também a foto do bucket."""
    # 1. Buscar a mensagem para obter o foto_path
    busca = supabase.table("mensagens_dia").select("*").eq("id", mensagem_id).execute()
    if not busca.data:
        raise HTTPException(status_code=404, detail="Mensagem não encontrada")
    msg = busca.data[0]

    # 2. Apagar foto do storage se existir
    if msg.get("foto_path"):
        try:
            supabase.storage.from_("mensagens-dia").remove([msg["foto_path"]])
        except Exception as exc:
            # Não falha a operação se a foto já tiver sido removida
            print(f"[mensagens-dia] aviso ao remover foto: {exc}")

    # 3. Apagar a linha
    supabase.table("mensagens_dia").delete().eq("id", mensagem_id).execute()
    return {"mensagem": "Mensagem removida", "id": mensagem_id}


# =============================================
# ROTAS — RELATÓRIOS FINANCEIROS
# =============================================

@app.get("/api/relatorios/resumo-mensal", tags=["Relatórios"], summary="Resumo mensal de contribuições")
def get_resumo_mensal(
    data_inicio: str = Query(..., description="Data início YYYY-MM-DD"),
    data_fim: str = Query(..., description="Data fim YYYY-MM-DD"),
):
    """Retorna resumo mensal de contribuições (total por mês e por tipo)."""
    resultado = resumo_mensal(data_inicio, data_fim)
    if "erro" in resultado:
        raise HTTPException(status_code=500, detail=resultado["erro"])
    return resultado


@app.get("/api/relatorios/historico/{membro_id}", tags=["Relatórios"], summary="Histórico de membro")
def get_historico_membro(
    membro_id: str,
    data_inicio: str = Query(None, description="Data início YYYY-MM-DD (opcional)"),
    data_fim: str = Query(None, description="Data fim YYYY-MM-DD (opcional)"),
):
    """Retorna histórico de contribuições de um membro específico."""
    resultado = historico_membro(membro_id, data_inicio, data_fim)
    if "status" in resultado and resultado["status"] == 404:
        raise HTTPException(status_code=404, detail=resultado["erro"])
    if "erro" in resultado:
        raise HTTPException(status_code=500, detail=resultado["erro"])
    return resultado


@app.get("/api/relatorios/comparativo-anual", tags=["Relatórios"], summary="Comparativo anual")
def get_comparativo_anual(
    ano1: str = Query(..., description="Primeiro ano YYYY"),
    ano2: str = Query(..., description="Segundo ano YYYY"),
):
    """Compara contribuições entre dois anos (mês a mês)."""
    resultado = comparativo_anual(ano1, ano2)
    if "erro" in resultado:
        raise HTTPException(status_code=500, detail=resultado["erro"])
    return resultado


@app.get("/api/relatorios/top-contribuintes", tags=["Relatórios"], summary="Top contribuintes")
def get_top_contribuintes(
    limite: int = Query(10, description="Quantidade máxima de resultados"),
    data_inicio: str = Query(None, description="Data início YYYY-MM-DD (opcional)"),
    data_fim: str = Query(None, description="Data fim YYYY-MM-DD (opcional)"),
):
    """Retorna ranking dos maiores contribuintes no período."""
    resultado = top_contribuintes(limite, data_inicio, data_fim)
    if "erro" in resultado:
        raise HTTPException(status_code=500, detail=resultado["erro"])
    return resultado


@app.get("/api/relatorios/inadimplentes", tags=["Relatórios"], summary="Membros inadimplentes")
def get_inadimplentes(
    dias_atraso: int = Query(30, description="Dias de atraso (padrão 30 dias)"),
):
    """Retorna membros com pagamentos atrasados."""
    resultado = inadimplentes(dias_atraso)
    if "erro" in resultado:
        raise HTTPException(status_code=500, detail=resultado["erro"])
    return resultado


@app.get("/api/relatorios/fluxo-caixa", tags=["Relatórios"], summary="Fluxo de caixa")
def get_fluxo_caixa(
    data_inicio: str = Query(..., description="Data início YYYY-MM-DD"),
    data_fim: str = Query(..., description="Data fim YYYY-MM-DD"),
):
    """Retorna fluxo de caixa dia a dia com saldo acumulado."""
    resultado = fluxo_caixa(data_inicio, data_fim)
    if "erro" in resultado:
        raise HTTPException(status_code=500, detail=resultado["erro"])
    return resultado


# =============================================
# ROTA RAIZ
# =============================================

@app.get("/", tags=["Info"], summary="Informações da API")
def raiz():
    """Retorna informações gerais sobre a API."""
    return {
        "nome": "CongregaFiel API — Backend Principal (FastAPI + Supabase)",
        "versao": "2.1.0",
        "descricao": "Backend principal. Acessado via API Gateway Express na porta 3000.",
        "documentacao": "/docs",
        "endpoints": {
            "auth_registrar_igreja": "/api/auth/registrar-igreja",
            "auth_registrar_membro": "/api/auth/registrar-membro",
            "auth_login": "/api/auth/login",
            "auth_recuperar_senha": "/api/auth/recuperar-senha",
            "igrejas": "/api/igrejas",
            "membros": "/api/membros",
            "eventos": "/api/eventos",
            "contribuicoes": "/api/contribuicoes",
            "comunicados": "/api/comunicados",
            "pedidos_oracao": "/api/pedidos-oracao",
            "harpa": "/api/hinos",
        },
    }
