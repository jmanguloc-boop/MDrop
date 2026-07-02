from app.services.tokenization.base import Tokenizer


class ClaudeTokenizer(Tokenizer):
    """Heuristic approximation (~3.8 chars/token) — Anthropic doesn't ship a
    public offline tokenizer.
    """

    def count(self, text: str) -> int:
        if not text:
            return 0
        return max(1, round(len(text) / 3.8))
