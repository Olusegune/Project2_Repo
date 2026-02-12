from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class HeroProfile(BaseModel):
    hero_name: str = 'Unnamed Hero'
    tagline: str = 'Guardian of the Victor-Verse'
    origin_backstory: str = ''
    powers_limitations: str = ''
    faction_alignment: str = 'Neutral Good'
    visual_style_keywords: str = 'comic, cinematic, neon'
    archetype: str = 'Protector'
    mission: str = 'Defend the Victor-Verse from collapse.'


class ChatMessage(BaseModel):
    role: Literal['user', 'assistant', 'system']
    content: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Asset(BaseModel):
    id: int | None = None
    project_id: str
    kind: Literal['image', 'video']
    filename: str
    file_path: str
    provider: str
    prompt: str
    status: Literal['queued', 'running', 'done', 'failed'] = 'done'
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Project(BaseModel):
    id: str
    name: str
    created_at: str
    updated_at: str
    hero_profile: HeroProfile | None = None
    chat_history: list[ChatMessage] = Field(default_factory=list)
    shot_list: list[str] = Field(default_factory=list)
    assets: list[Asset] = Field(default_factory=list)


class CreateProjectRequest(BaseModel):
    name: str


class HeroGenerateRequest(BaseModel):
    project_id: str
    hero_name: str = 'Unnamed Hero'
    tagline: str = ''
    origin_backstory: str = ''
    powers_limitations: str = ''
    faction_alignment: str = ''
    visual_style_keywords: str = ''


class HeroGenerateResponse(BaseModel):
    hero_profile: HeroProfile


class ChatSendRequest(BaseModel):
    project_id: str
    user_text: str


class ChatSendResponse(BaseModel):
    assistant_message: str
    updated_project: Project


class MediaGenerateRequest(BaseModel):
    project_id: str
    prompt: str = ''


class SettingsModel(BaseModel):
    llm_provider: str = 'mock_llm'
    image_provider: str = 'dummy_image'
    video_provider: str = 'dummy_video'
    api_keys: dict[str, str] = Field(default_factory=dict)


class DBProject(BaseModel):
    id: str
    name: str
    created_at: str
    updated_at: str
    data_json: dict[str, Any]
