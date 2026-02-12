from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from backend.core.db import init_db
from backend.core.models import (
    ChatMessage,
    ChatSendRequest,
    ChatSendResponse,
    CreateProjectRequest,
    HeroGenerateRequest,
    HeroGenerateResponse,
    MediaGenerateRequest,
    Project,
    SettingsModel,
)
from backend.core.storage import create_project, list_projects, load_project, project_dir, save_project
from backend.providers.registry import build_image, build_llm, build_video
from backend.utils.logging import setup_logging
from backend.utils.paths import config_path

app = FastAPI(title='Victor-Verse Hero Builder Backend')
logger = setup_logging()

VICTOR_VERSE_CANON_RULES = """
Victor-Verse Canon Rules (Placeholder):
1. Heroes must preserve continuity with prior project canon unless user explicitly retcons.
2. Tone is hopeful, cinematic, and character-driven.
3. Powers always include clear limitations and stakes.
""".strip()


def load_settings() -> SettingsModel:
    path = config_path()
    if not path.exists():
        settings = SettingsModel()
        path.write_text(settings.model_dump_json(indent=2), encoding='utf-8')
        return settings
    return SettingsModel.model_validate_json(path.read_text(encoding='utf-8'))


def save_settings(settings: SettingsModel) -> SettingsModel:
    config_path().write_text(settings.model_dump_json(indent=2), encoding='utf-8')
    return settings


@app.on_event('startup')
def startup() -> None:
    init_db()
    logger.info('Backend started')


@app.get('/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@app.get('/projects', response_model=list[Project])
def get_projects() -> list[Project]:
    return list_projects()


@app.post('/projects', response_model=Project)
def post_projects(payload: CreateProjectRequest) -> Project:
    return create_project(payload.name)


@app.get('/projects/{project_id}', response_model=Project)
def get_project(project_id: str) -> Project:
    try:
        return load_project(project_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail='Project not found') from exc


@app.post('/projects/{project_id}/save', response_model=Project)
def post_save(project_id: str, payload: Project) -> Project:
    if project_id != payload.id:
        raise HTTPException(status_code=400, detail='Project ID mismatch')
    return save_project(payload)


@app.post('/hero/generate', response_model=HeroGenerateResponse)
def generate_hero(payload: HeroGenerateRequest) -> HeroGenerateResponse:
    project = load_project(payload.project_id)
    hero = {
        'hero_name': payload.hero_name or project.name,
        'tagline': payload.tagline or 'Defender of the fracturing multiverse.',
        'origin_backstory': payload.origin_backstory or 'Forged in a collapsing timeline nexus.',
        'powers_limitations': payload.powers_limitations or 'Wields chrono-light constructs but drains stamina quickly.',
        'faction_alignment': payload.faction_alignment or 'Victor Vanguard',
        'visual_style_keywords': payload.visual_style_keywords or 'cinematic, cel-shaded, neon accents',
        'archetype': 'Strategist Guardian',
        'mission': 'Prevent timeline corruption and protect civilians.'
    }
    project.hero_profile = hero
    save_project(project)
    return HeroGenerateResponse(hero_profile=project.hero_profile)


@app.post('/chat/send', response_model=ChatSendResponse)
def chat_send(payload: ChatSendRequest) -> ChatSendResponse:
    project = load_project(payload.project_id)
    settings = load_settings()
    provider = build_llm(settings.llm_provider)

    project.chat_history.append(ChatMessage(role='user', content=payload.user_text))
    assistant_text, _ = provider.send_message(project.chat_history, VICTOR_VERSE_CANON_RULES, payload.user_text, settings.model_dump())
    project.chat_history.append(ChatMessage(role='assistant', content=assistant_text))
    save_project(project)
    return ChatSendResponse(assistant_message=assistant_text, updated_project=project)


@app.post('/media/image/generate', response_model=Project)
def media_image_generate(payload: MediaGenerateRequest) -> Project:
    project = load_project(payload.project_id)
    settings = load_settings()
    provider = build_image(settings.image_provider)
    hero_profile = project.hero_profile or {'hero_name': project.name}

    filename = f"image_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.png"
    out_path = project_dir(project.id) / 'assets' / filename

    asset = provider.generate(hero_profile=hero_profile, prompt_overrides=payload.prompt, output_path=out_path, settings=settings.model_dump())
    asset.project_id = project.id
    project.assets.append(asset)
    save_project(project)
    return project


@app.post('/media/video/generate', response_model=Project)
def media_video_generate(payload: MediaGenerateRequest) -> Project:
    project = load_project(payload.project_id)
    settings = load_settings()
    provider = build_video(settings.video_provider)
    hero_profile = project.hero_profile or {'hero_name': project.name}

    filename = f"video_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.mp4"
    out_path = project_dir(project.id) / 'assets' / filename

    asset = provider.generate(hero_profile=hero_profile, prompt=payload.prompt, output_path=out_path, settings=settings.model_dump())
    asset.project_id = project.id
    project.assets.append(asset)
    save_project(project)
    return project


@app.get('/assets/{project_id}/{filename}')
def get_asset_file(project_id: str, filename: str):
    file_path = project_dir(project_id) / 'assets' / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail='Asset not found')
    return FileResponse(path=file_path)


@app.get('/settings', response_model=SettingsModel)
def get_settings() -> SettingsModel:
    return load_settings()


@app.post('/settings', response_model=SettingsModel)
def post_settings(payload: SettingsModel) -> SettingsModel:
    return save_settings(payload)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    uvicorn.run('backend.app:app', host='127.0.0.1', port=args.port, reload=False)
