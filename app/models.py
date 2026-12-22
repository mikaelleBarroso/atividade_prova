from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class EstadoTarefa(str, Enum):
    rascunho = 'rascunho'
    a_fazer = 'a_fazer'
    fazendo = 'fazendo'
    feita = 'feita'
    lixeira = 'lixeira'


class Usuario(Base):
    __tablename__ = 'usuarios'

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    tarefas: Mapped[list['Tarefa']] = relationship(
        cascade='all, delete-orphan', lazy='selectin'
    )


class Tarefa(Base):
    __tablename__ = 'tarefas'

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[str] = mapped_column(String(500))
    estado: Mapped[EstadoTarefa]
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuarios.id'))
    criada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    atualizada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
