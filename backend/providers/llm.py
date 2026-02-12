from __future__ import annotations

from backend.core.models import ChatMessage
from backend.providers.interfaces import LLMProvider


class MockLLMProvider(LLMProvider):
    def send_message(self, history: list[ChatMessage], system_rules: str, user_text: str, settings: dict):
        response = (
            'Canon Update:\n'
            f'- User request acknowledged: {user_text}\n'
            '- Suggested refinement: increase emotional stakes while preserving core mission.\n'
            '- Keep Victor-Verse continuity anchor intact.'
        )
        return response, {'canon_safe': True, 'rules_preview': system_rules[:80]}
