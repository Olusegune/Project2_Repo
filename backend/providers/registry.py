from __future__ import annotations

from backend.providers.image import DummyImageProvider, OpenAIImageProvider
from backend.providers.interfaces import ImageProvider, LLMProvider, VideoProvider
from backend.providers.llm import MockLLMProvider
from backend.providers.video import DummyVideoProvider, ExternalVideoProviderStub

LLM_REGISTRY: dict[str, type[LLMProvider]] = {
    'mock_llm': MockLLMProvider,
}

IMAGE_REGISTRY: dict[str, type[ImageProvider]] = {
    'dummy_image': DummyImageProvider,
    'openai_image': OpenAIImageProvider,
}

VIDEO_REGISTRY: dict[str, type[VideoProvider]] = {
    'dummy_video': DummyVideoProvider,
    'external_video_stub': ExternalVideoProviderStub,
}


def build_llm(name: str) -> LLMProvider:
    cls = LLM_REGISTRY.get(name, MockLLMProvider)
    return cls()


def build_image(name: str) -> ImageProvider:
    cls = IMAGE_REGISTRY.get(name, DummyImageProvider)
    return cls()


def build_video(name: str) -> VideoProvider:
    cls = VIDEO_REGISTRY.get(name, DummyVideoProvider)
    return cls()
