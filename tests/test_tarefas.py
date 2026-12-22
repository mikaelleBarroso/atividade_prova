from http import HTTPStatus

import factory
import factory.fuzzy
import pytest

from app.models import EstadoTarefa, Tarefa


class TarefaFactory(factory.Factory):
    class Meta:
        model = Tarefa

    titulo = factory.Faker('sentence', nb_words=4)
    descricao = factory.Faker('text', max_nb_chars=200)
    estado = factory.fuzzy.FuzzyChoice(EstadoTarefa)


def test_criar_tarefa(client, token):
    tarefa = {
        'titulo': 'Estudar FastAPI',
        'descricao': 'Ler a aula 10',
        'estado': 'rascunho',
    }
    response = client.post(
        '/tarefas/',
        headers={'Authorization': f'Bearer {token}'},
        json=tarefa,
    )
    dados = response.json()
    assert response.status_code == HTTPStatus.CREATED
    assert dados['id'] == 1
    assert dados['titulo'] == tarefa['titulo']
    assert dados['descricao'] == tarefa['descricao']
    assert dados['estado'] == tarefa['estado']
    assert 'criada_em' in dados
    assert 'atualizada_em' in dados


@pytest.mark.asyncio
async def test_listar_tarefas_paginacao(session, client, usuario, token):
    session.add_all(TarefaFactory.create_batch(5, usuario_id=usuario.id))
    await session.commit()

    response = client.get(
        '/tarefas/?offset=1&limit=2',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert [t['id'] for t in response.json()] == [2, 3]


@pytest.mark.asyncio
async def test_atualizar_tarefa(session, client, usuario, token):
    tarefa = TarefaFactory(usuario_id=usuario.id, estado=EstadoTarefa.a_fazer)
    session.add(tarefa)
    await session.commit()

    response = client.patch(
        f'/tarefas/{tarefa.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={'estado': 'feita'},
    )
    dados = response.json()
    assert response.status_code == HTTPStatus.OK
    assert dados['id'] == tarefa.id
    assert dados['titulo'] == tarefa.titulo
    assert dados['descricao'] == tarefa.descricao
    assert dados['estado'] == 'feita'
    assert 'criada_em' in dados
    assert 'atualizada_em' in dados


@pytest.mark.asyncio
async def test_remover_tarefa(session, client, usuario, token):
    tarefa = TarefaFactory(usuario_id=usuario.id)
    session.add(tarefa)
    await session.commit()

    response = client.delete(
        f'/tarefas/{tarefa.id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Tarefa removida'}


def test_remover_tarefa_inexistente(client, token):
    response = client.delete(
        '/tarefas/999',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.asyncio
async def test_atualizar_tarefa_com_null_ignora_campo(
    session, client, usuario, token
):
    tarefa = TarefaFactory(usuario_id=usuario.id, estado=EstadoTarefa.a_fazer)
    session.add(tarefa)
    await session.commit()

    response = client.patch(
        f'/tarefas/{tarefa.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={'titulo': None},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json()['titulo'] == tarefa.titulo


@pytest.mark.parametrize(
    ('campo', 'tamanho'),
    [
        ('titulo', 101),
        ('descricao', 501),
    ],
)
def test_criar_tarefa_campo_muito_longo(client, token, campo, tamanho):
    dados = {
        'titulo': 'Título válido',
        'descricao': 'Descrição válida',
        'estado': 'rascunho',
    }
    dados[campo] = 'a' * tamanho

    response = client.post(
        '/tarefas/',
        headers={'Authorization': f'Bearer {token}'},
        json=dados,
    )
    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT


@pytest.mark.asyncio
async def test_remover_tarefa_de_outro_usuario(
    session, client, outro_usuario, token
):
    tarefa = TarefaFactory(usuario_id=outro_usuario.id)
    session.add(tarefa)
    await session.commit()

    response = client.delete(
        f'/tarefas/{tarefa.id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Tarefa não encontrada'}


@pytest.mark.parametrize(
    ('campo', 'valor'),
    [
        ('titulo', 'ab'),
        ('titulo', 'a' * 21),
        ('descricao', 'ab'),
        ('descricao', 'a' * 21),
    ],
)
def test_listar_tarefas_filtro_invalido(client, token, campo, valor):
    response = client.get(
        f'/tarefas/?{campo}={valor}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
