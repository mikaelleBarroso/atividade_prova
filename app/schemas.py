from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import EstadoTarefa


class UsuarioCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: EmailStr


class Mensagem(BaseModel):
    message: str


class Token(BaseModel):
    access_token: str
    token_type: str


class FiltroPagina(BaseModel):
    model_config = ConfigDict(extra='forbid')

    offset: int = Field(0, ge=0)
    limit: int = Field(100, ge=1)


class TarefaCreate(BaseModel):
    titulo: str = Field(max_length=100)
    descricao: str = Field(max_length=500)
    estado: EstadoTarefa


class TarefaResponse(TarefaCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    criada_em: datetime
    atualizada_em: datetime


class FiltroTarefa(FiltroPagina):
    titulo: str | None = Field(None, min_length=3, max_length=20)
    descricao: str | None = Field(None, min_length=3, max_length=20)
    estado: EstadoTarefa | None = None


class TarefaUpdate(BaseModel):
    titulo: str | None = None
    descricao: str | None = None
    estado: EstadoTarefa | None = None
