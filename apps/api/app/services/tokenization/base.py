from abc import ABC, abstractmethod


class Tokenizer(ABC):
    @abstractmethod
    def count(self, text: str) -> int: ...


def get_tokenizer(name: str) -> Tokenizer:
    from app.services.tokenization.claude import ClaudeTokenizer
    from app.services.tokenization.gemini import GeminiTokenizer
    from app.services.tokenization.gpt import GptTokenizer

    registry: dict[str, type[Tokenizer]] = {
        "gpt": GptTokenizer,
        "claude": ClaudeTokenizer,
        "gemini": GeminiTokenizer,
    }
    try:
        return registry[name]()
    except KeyError:
        raise ValueError(f"Unknown tokenizer '{name}'") from None
