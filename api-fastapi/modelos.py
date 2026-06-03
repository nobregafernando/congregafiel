# =============================================================
# CongregaFiel — Modelos de Dados (Pydantic)
# Definição dos schemas de validação para a API
# =============================================================

import re
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


# -------------------- Validações reutilizáveis --------------------
MSG_SENHA_FRACA = (
    "A senha deve ter ao menos 8 caracteres, com maiúscula, "
    "minúscula, número e caractere especial"
)


def validar_senha_forte(senha: str) -> str:
    """Critério de senha forte espelhado do frontend (UIServico.validarForcaSenha)."""
    s = senha or ""
    forte = (
        len(s) >= 8
        and re.search(r"[A-Z]", s)
        and re.search(r"[a-z]", s)
        and re.search(r"\d", s)
        and re.search(r"[^A-Za-z0-9]", s)
    )
    if not forte:
        raise ValueError(MSG_SENHA_FRACA)
    return s


def validar_formato_email(email: str) -> str:
    if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email or ""):
        raise ValueError("E-mail inválido")
    return email.strip().lower()


# -------------------- Igreja --------------------
class IgrejaCriar(BaseModel):
    nome: str = Field(..., min_length=2, description="Nome da igreja")
    endereco: Optional[str] = Field("", description="Endereço completo")
    descricao: Optional[str] = Field("", description="Descrição da igreja")
    codigo: str = Field(..., description="Código único da igreja (ex: CF1234)")
    nome_pastor: Optional[str] = Field("", description="Nome do pastor")
    email: Optional[str] = Field(None, description="E-mail da igreja")


class IgrejaAtualizar(BaseModel):
    nome: Optional[str] = Field(None, min_length=2)
    endereco: Optional[str] = None
    descricao: Optional[str] = None
    nome_pastor: Optional[str] = None
    email: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# -------------------- Membro --------------------
class MembroCriar(BaseModel):
    nome_completo: str = Field(..., min_length=2, description="Nome completo")
    email: str = Field(..., description="E-mail do membro")
    telefone: Optional[str] = Field("", description="Telefone de contato")
    tipo: Optional[str] = Field("membro", description="Tipo: pastor ou membro")
    igreja_id: str = Field(..., description="UUID da igreja vinculada")
    codigo_igreja: Optional[str] = Field(None, description="Código da igreja")


class MembroAtualizar(BaseModel):
    nome_completo: Optional[str] = Field(None, min_length=2)
    email: Optional[str] = None
    telefone: Optional[str] = None
    tipo: Optional[str] = None


# -------------------- Evento --------------------
class EventoCriar(BaseModel):
    titulo: str = Field(..., min_length=2, max_length=160, description="Título do evento")
    descricao: Optional[str] = Field("", max_length=2000, description="Descrição do evento")
    data: str = Field(..., description="Data no formato AAAA-MM-DD")
    horario: Optional[str] = Field("", description="Horário do evento")
    local: Optional[str] = Field("", description="Local do evento")
    tipo: Optional[str] = Field("evento", description="Tipo: culto, estudo, conferencia, especial, evento")
    igreja_id: str = Field(..., description="UUID da igreja organizadora")


class EventoAtualizar(BaseModel):
    titulo: Optional[str] = Field(None, min_length=2)
    descricao: Optional[str] = None
    data: Optional[str] = None
    horario: Optional[str] = None
    local: Optional[str] = None
    tipo: Optional[str] = None


# -------------------- Contribuição --------------------
class ContribuicaoCriar(BaseModel):
    membro_id: str = Field(..., description="UUID do membro contribuinte")
    igreja_id: str = Field(..., description="UUID da igreja")
    membro_nome: Optional[str] = Field("", description="Nome do membro")
    tipo: str = Field(..., description="Tipo: dizimo, oferta, doacao ou outro")
    valor: float = Field(..., gt=0, description="Valor da contribuição")
    data: Optional[str] = Field(None, description="Data no formato AAAA-MM-DD")
    descricao: Optional[str] = Field("", description="Descrição adicional")


class ContribuicaoAtualizar(BaseModel):
    tipo: Optional[str] = Field(None, description="Tipo: dizimo, oferta, doacao ou outro")
    valor: Optional[float] = Field(None, gt=0, description="Valor da contribuição")
    data: Optional[str] = Field(None, description="Data no formato AAAA-MM-DD")
    descricao: Optional[str] = Field(None, description="Descrição adicional")


# -------------------- Comunicado --------------------
class ComunicadoCriar(BaseModel):
    igreja_id: str = Field(..., description="UUID da igreja")
    titulo: str = Field(..., min_length=2, max_length=160, description="Título do comunicado")
    conteudo: str = Field(..., max_length=5000, description="Conteúdo do comunicado")
    prioridade: Optional[str] = Field("normal", description="Prioridade: normal ou urgente")


class ComunicadoAtualizar(BaseModel):
    titulo: Optional[str] = Field(None, min_length=2)
    conteudo: Optional[str] = None
    prioridade: Optional[str] = None


# -------------------- Pedido de Oração --------------------
class PedidoOracaoCriar(BaseModel):
    igreja_id: str = Field(..., description="UUID da igreja")
    membro_id: str = Field(..., description="UUID do membro")
    membro_nome: Optional[str] = Field("", max_length=120, description="Nome do membro")
    pedido: str = Field(..., min_length=1, max_length=2000, description="Texto do pedido de oração")


class PedidoOracaoAtualizar(BaseModel):
    pedido: Optional[str] = None
    status: Optional[str] = Field(None, description="Status: pendente, orado ou respondido")
    resposta: Optional[str] = Field(None, description="Resposta da igreja ao pedido")
    respondido_por: Optional[str] = Field(None, description="Nome de quem respondeu")


# -------------------- Autenticação --------------------
class RegistrarIgrejaReq(BaseModel):
    nome_pastor: str = Field(..., min_length=2, max_length=120, description="Nome do pastor responsável")
    nome_igreja: str = Field(..., min_length=2, max_length=120, description="Nome da igreja")
    email: str = Field(..., max_length=160, description="E-mail para login")
    senha: str = Field(..., min_length=8, description="Senha de acesso (forte)")
    endereco: Optional[str] = Field("", max_length=300, description="Endereço da igreja")
    latitude: Optional[float] = Field(None, description="Latitude")
    longitude: Optional[float] = Field(None, description="Longitude")

    _v_email = field_validator("email")(validar_formato_email)
    _v_senha = field_validator("senha")(validar_senha_forte)


class RegistrarMembroReq(BaseModel):
    nome_completo: str = Field(..., min_length=2, max_length=120, description="Nome completo do membro")
    email: str = Field(..., max_length=160, description="E-mail para login")
    telefone: Optional[str] = Field("", max_length=20, description="Telefone de contato")
    codigo_igreja: str = Field(..., max_length=12, description="Código da igreja para vincular")
    senha: str = Field(..., min_length=8, description="Senha de acesso (forte)")

    _v_email = field_validator("email")(validar_formato_email)
    _v_senha = field_validator("senha")(validar_senha_forte)


class LoginReq(BaseModel):
    email: str = Field(..., max_length=160, description="E-mail cadastrado")
    senha: str = Field(..., description="Senha de acesso")


class RecuperarSenhaReq(BaseModel):
    email: str = Field(..., max_length=160, description="E-mail cadastrado para recuperação")

    _v_email = field_validator("email")(validar_formato_email)


class RedefinirSenhaReq(BaseModel):
    access_token: str = Field(..., description="Token de recuperação recebido por e-mail")
    senha: str = Field(..., min_length=8, description="Nova senha (forte)")

    _v_senha = field_validator("senha")(validar_senha_forte)


# -------------------- Hino (Harpa Cristã) --------------------
class HinoResposta(BaseModel):
    id: str
    numero: int
    titulo: str
    coro: str
    versos: dict
    letra_completa: Optional[str] = None


class HinoResumo(BaseModel):
    numero: int
    titulo: str


class HinoDestaqueDefinir(BaseModel):
    numero: int = Field(..., ge=1, le=640, description="Número do hino a refletir")


# -------------------- Mensagem do Dia --------------------
class MensagemDiaCriar(BaseModel):
    texto: str = Field(..., min_length=1, max_length=2000, description="Texto da mensagem")
    foto_url: Optional[str] = Field(None, description="URL pública da foto (já carregada no Storage)")
    foto_path: Optional[str] = Field(None, description="Path interno no bucket para futura exclusão")
