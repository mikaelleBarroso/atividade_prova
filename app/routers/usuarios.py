from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.auth import CurrentUser
from app.database import SessionDep
from app.models import Usuario
from app.schemas import (
    FiltroPagina,
    Mensagem,
    UsuarioCreate,
    UsuarioResponse,
)
from app.security import get_password_hash

router = APIRouter(prefix='/usuarios', tags=['usuarios'])


@router.post(
    '/', status_code=HTTPStatus.CREATED, response_model=UsuarioResponse
)
async def criar_usuario(dados: UsuarioCreate, db: SessionDep):
    usuario_existente = await db.scalar(
        select(Usuario).where(Usuario.email == dados.email)
    )
    if usuario_existente:
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='E-mail já cadastrado'
        )

    senha_hash = await run_in_threadpool(get_password_hash, dados.senha)
    usuario = Usuario(
        nome=dados.nome, email=dados.email, senha_hash=senha_hash
    )
    db.add(usuario)
    await db.commit()
    await db.refresh(usuario)
    return usuario


@router.get('/', response_model=list[UsuarioResponse])
async def listar_usuarios(
    db: SessionDep, filtro: Annotated[FiltroPagina, Query()]
):
    consulta = select(Usuario).offset(filtro.offset).limit(filtro.limit)
    usuarios = await db.scalars(consulta)
    return usuarios.all()


@router.put('/{usuario_id}', response_model=UsuarioResponse)
async def atualizar_usuario(
    usuario_id: int,
    dados: UsuarioCreate,
    db: SessionDep,
    usuario_atual: CurrentUser,
):
    if usuario_atual.id != usuario_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail='Permissão negada'
        )

    try:
        usuario_atual.nome = dados.nome
        usuario_atual.email = dados.email
        usuario_atual.senha_hash = await run_in_threadpool(
            get_password_hash, dados.senha
        )
        await db.commit()
        await db.refresh(usuario_atual)
        return usuario_atual
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail='E-mail já cadastrado'
        )


@router.delete('/{usuario_id}', response_model=Mensagem)
async def remover_usuario(
    usuario_id: int, db: SessionDep, usuario_atual: CurrentUser
):
    if usuario_atual.id != usuario_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail='Permissão negada'
        )

    await db.delete(usuario_atual)
    await db.commit()
    return {'message': 'Usuário removido'}
