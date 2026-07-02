from typing import Literal

from pydantic import BaseModel

Mode = Literal["safe", "balanced", "aggressive"]
TokenizerName = Literal["gpt", "claude", "gemini"]


class Toggles(BaseModel):
    preserve_tables: bool = False
    preserve_images: bool = False
    preserve_formulas: bool = False


class ProcessRequest(BaseModel):
    mode: Mode = "balanced"
    tokenizer: TokenizerName = "gpt"
    toggles: Toggles = Toggles()
