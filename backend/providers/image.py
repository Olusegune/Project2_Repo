from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw

from backend.core.models import Asset, HeroProfile
from backend.providers.interfaces import ImageProvider


class DummyImageProvider(ImageProvider):
    def generate(self, hero_profile: HeroProfile, prompt_overrides: str, output_path: Path, settings: dict) -> Asset:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.new('RGB', (1024, 1024), color=(22, 32, 54))
        draw = ImageDraw.Draw(img)
        text = f"{hero_profile.hero_name}\n{prompt_overrides or hero_profile.tagline}"
        draw.multiline_text((60, 120), text, fill=(232, 240, 255), spacing=12)
        img.save(output_path)

        return Asset(
            project_id='',
            kind='image',
            filename=output_path.name,
            file_path=str(output_path),
            provider='dummy_image',
            prompt=prompt_overrides,
            status='done',
            created_at=datetime.utcnow().isoformat()
        )


class OpenAIImageProvider(ImageProvider):
    def generate(self, hero_profile: HeroProfile, prompt_overrides: str, output_path: Path, settings: dict) -> Asset:
        raise NotImplementedError('TODO: Integrate OpenAI Images API using api_keys.openai from settings.')
