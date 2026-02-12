from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path

from sqlmodel import select

from backend.core.db import ProjectRow, get_session
from backend.core.models import Project
from backend.utils.paths import projects_root


def project_dir(project_id: str) -> Path:
    path = projects_root() / project_id
    path.mkdir(parents=True, exist_ok=True)
    (path / 'assets').mkdir(exist_ok=True)
    return path


def project_file(project_id: str) -> Path:
    return project_dir(project_id) / 'project.json'


def create_project(name: str) -> Project:
    project_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()
    project = Project(id=project_id, name=name, created_at=now, updated_at=now)
    save_project(project)
    return project


def save_project(project: Project) -> Project:
    project.updated_at = datetime.utcnow().isoformat()
    data = project.model_dump()
    project_file(project.id).write_text(json.dumps(data, indent=2), encoding='utf-8')

    with get_session() as session:
        row = session.get(ProjectRow, project.id)
        if row is None:
            row = ProjectRow(
                id=project.id,
                name=project.name,
                created_at=project.created_at,
                updated_at=project.updated_at,
                data_json=json.dumps(data)
            )
        else:
            row.name = project.name
            row.updated_at = project.updated_at
            row.data_json = json.dumps(data)
        session.add(row)
        session.commit()

    return project


def load_project(project_id: str) -> Project:
    with get_session() as session:
        row = session.get(ProjectRow, project_id)
        if row:
            return Project.model_validate_json(row.data_json)

    file_path = project_file(project_id)
    if not file_path.exists():
        raise FileNotFoundError(project_id)
    return Project.model_validate_json(file_path.read_text(encoding='utf-8'))


def list_projects() -> list[Project]:
    projects: list[Project] = []
    with get_session() as session:
        rows = session.exec(select(ProjectRow).order_by(ProjectRow.updated_at.desc())).all()
        for row in rows:
            projects.append(Project.model_validate_json(row.data_json))
    return projects
