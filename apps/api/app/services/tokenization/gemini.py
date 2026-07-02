from app.services.tokenization.base import Tokenizer


class GeminiTokenizer(Tokenizer):
    """Heuristic approximation (~4 chars/token)."""

    def count(self, text: str) -> int:
        if not text:
            return 0
        return max(1, round(len(text) / 4))
