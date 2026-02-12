from __future__ import annotations

from sqlmodel import Field, Session, SQLModel, create_engine, select

from backend.utils.paths import db_path


class ProjectRow(SQLModel, table=True):
    id: str = Field(primary_key=True)
    name: str
    created_at: str
    updated_at: str
    data_json: str


engine = create_engine(f'sqlite:///{db_path()}', connect_args={'check_same_thread': False})


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session() -> Session:
    return Session(engine)


def list_projects() -> list[ProjectRow]:
    with get_session() as session:
        return list(session.exec(select(ProjectRow).order_by(ProjectRow.updated_at.desc())).all())
