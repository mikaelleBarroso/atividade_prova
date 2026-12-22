import pytest
from sqlalchemy.exc import IntegrityError

from app.models import EstadoTarefa, Tarefa


@pytest.mark.asyncio
async def test_foreign_key_ativa_no_sqlite(session):
    tarefa = Tarefa(
        titulo='Órfã',
        descricao='Sem dono',
        estado=EstadoTarefa.rascunho,
        usuario_id=999,
    )
    session.add(tarefa)

    with pytest.raises(IntegrityError):
        await session.commit()
