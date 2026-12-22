from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.auth import CurrentUser, create_access_token
from app.database import SessionDep
from app.models import Usuario
from app.schemas import Token
from app.security import verify_password

router = APIRouter(prefix='/auth', tags=['auth'])

type OAuth2Form = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post('/token', response_model=Token)
async def login(form_data: OAuth2Form, db: SessionDep):
    usuario = await db.scalar(
        select(Usuario).where(Usuario.email == form_data.username)
    )

    if not usuario or not await run_in_threadpool(
        verify_password, form_data.password, usuario.senha_hash
    ):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='E-mail ou senha incorretos',
        )

    access_token = create_access_token({'sub': usuario.email})
    return {'access_token': access_token, 'token_type': 'bearer'}


@router.post('/refresh_token', response_model=Token)
async def renovar_token(usuario: CurrentUser):
    novo_token = create_access_token({'sub': usuario.email})
    return {'access_token': novo_token, 'token_type': 'bearer'}
