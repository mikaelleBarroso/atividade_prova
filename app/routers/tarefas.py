from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from app.auth import CurrentUser
from app.database import SessionDep
from app.models import Tarefa
from app.schemas import (
    FiltroTarefa,
    Mensagem,
    TarefaCreate,
    TarefaResponse,
    TarefaUpdate,
)

router = APIRouter(prefix='/tarefas', tags=['tarefas'])


@router.post(
    '/', status_code=HTTPStatus.CREATED, response_model=TarefaResponse
)
async def criar_tarefa(
    dados: TarefaCreate, db: SessionDep, usuario: CurrentUser
):
    tarefa = Tarefa(
        titulo=dados.titulo,
        descricao=dados.descricao,
        estado=dados.estado,
        usuario_id=usuario.id,
    )
    db.add(tarefa)
    await db.commit()
    await db.refresh(tarefa)
    return tarefa


@router.get('/', response_model=list[TarefaResponse])
async def listar_tarefas(
    db: SessionDep,
    usuario: CurrentUser,
    filtro: Annotated[FiltroTarefa, Query()],
):
    consulta = select(Tarefa).where(Tarefa.usuario_id == usuario.id)

    if filtro.titulo:
        consulta = consulta.where(Tarefa.titulo.icontains(filtro.titulo))
    if filtro.descricao:
        consulta = consulta.where(Tarefa.descricao.icontains(filtro.descricao))
    if filtro.estado:
        consulta = consulta.where(Tarefa.estado == filtro.estado)

    tarefas = await db.scalars(
        consulta.offset(filtro.offset).limit(filtro.limit)
    )
    return tarefas.all()


@router.patch('/{tarefa_id}', response_model=TarefaResponse)
async def atualizar_tarefa(
    tarefa_id: int,
    dados: TarefaUpdate,
    db: SessionDep,
    usuario: CurrentUser,
):
    tarefa = await db.scalar(
        select(Tarefa).where(
            Tarefa.id == tarefa_id, Tarefa.usuario_id == usuario.id
        )
    )
    if not tarefa:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Tarefa não encontrada'
        )

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(tarefa, campo, valor)

    await db.commit()
    await db.refresh(tarefa)
    return tarefa


@router.delete('/{tarefa_id}', response_model=Mensagem)
async def remover_tarefa(tarefa_id: int, db: SessionDep, usuario: CurrentUser):
    tarefa = await db.scalar(
        select(Tarefa).where(
            Tarefa.id == tarefa_id, Tarefa.usuario_id == usuario.id
        )
    )
    if not tarefa:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail='Tarefa não encontrada'
        )

    await db.delete(tarefa)
    await db.commit()
    return {'message': 'Tarefa removida'}
