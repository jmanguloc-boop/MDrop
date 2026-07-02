from app.services.tokenization.base import Tokenizer

try:
    import tiktoken

    _ENCODING = tiktoken.get_encoding("o200k_base")
except Exception:  # pragma: no cover - fallback when tiktoken isn't installed
    _ENCODING = None


class GptTokenizer(Tokenizer):
    def count(self, text: str) -> int:
        if not text:
            return 0
        if _ENCODING is not None:
            return len(_ENCODING.encode(text))
        return max(1, len(text) // 4)  # heuristic fallback: ~4 chars/token
