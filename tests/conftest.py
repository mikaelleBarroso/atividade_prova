import factory
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app
from app.models import Base, Usuario
from app.security import get_password_hash


class UsuarioFactory(factory.Factory):
    class Meta:
        model = Usuario

    nome = factory.Sequence(lambda n: f'usuario{n}')
    email = factory.LazyAttribute(lambda obj: f'{obj.nome}@escola.br')
    senha_hash = 'sem-hash'


@pytest_asyncio.fixture
async def session():
    engine = create_async_engine(
        'sqlite+aiosqlite:///:memory:',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine.sync_engine, 'connect')
    def set_sqlite_pragma(dbapi_connection, _):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
def client(session):
    def get_db_override():
        return session

    app.dependency_overrides[get_db] = get_db_override
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def usuario(session):
    senha = 'secreta'
    usuario = UsuarioFactory(senha_hash=get_password_hash(senha))
    session.add(usuario)
    await session.commit()
    await session.refresh(usuario)
    usuario.senha_limpa = senha
    return usuario


@pytest_asyncio.fixture
async def outro_usuario(session):
    senha = 'secreta'
    usuario = UsuarioFactory(senha_hash=get_password_hash(senha))
    session.add(usuario)
    await session.commit()
    await session.refresh(usuario)
    usuario.senha_limpa = senha
    return usuario


@pytest.fixture
def token(client, usuario):
    response = client.post(
        '/auth/token',
        data={
            'username': usuario.email,
            'password': usuario.senha_limpa,
        },
    )
    return response.json()['access_token']
