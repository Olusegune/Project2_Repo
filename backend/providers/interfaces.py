from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from backend.core.models import Asset, ChatMessage, HeroProfile


class LLMProvider(ABC):
    @abstractmethod
    def send_message(
        self,
        history: list[ChatMessage],
        system_rules: str,
        user_text: str,
        settings: dict[str, Any]
    ) -> tuple[str, dict[str, Any] | None]:
        raise NotImplementedError


class ImageProvider(ABC):
    @abstractmethod
    def generate(
        self,
        hero_profile: HeroProfile,
        prompt_overrides: str,
        output_path: Path,
        settings: dict[str, Any]
    ) -> Asset:
        raise NotImplementedError


class VideoProvider(ABC):
    @abstractmethod
    def generate(
        self,
        hero_profile: HeroProfile,
        prompt: str,
        output_path: Path,
        settings: dict[str, Any]
    ) -> Asset:
        raise NotImplementedError
