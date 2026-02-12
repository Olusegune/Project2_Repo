from __future__ import annotations

from datetime import datetime
from pathlib import Path

from backend.core.models import Asset, HeroProfile
from backend.providers.interfaces import VideoProvider


class DummyVideoProvider(VideoProvider):
    def generate(self, hero_profile: HeroProfile, prompt: str, output_path: Path, settings: dict) -> Asset:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b'')
        return Asset(
            project_id='',
            kind='video',
            filename=output_path.name,
            file_path=str(output_path),
            provider='dummy_video',
            prompt=prompt,
            status='done',
            created_at=datetime.utcnow().isoformat()
        )


class ExternalVideoProviderStub(VideoProvider):
    def generate(self, hero_profile: HeroProfile, prompt: str, output_path: Path, settings: dict) -> Asset:
        raise NotImplementedError('TODO: Implement Runway/Luma/Pika provider call here.')
