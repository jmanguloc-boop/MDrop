from fastapi import APIRouter

from app.api.deps import SettingsDep

router = APIRouter(prefix="/tokenizers", tags=["tokenizers"])


@router.get("")
async def list_tokenizers(settings: SettingsDep) -> list[dict]:
    return [
        {"name": name, "price_per_1k": price}
        for name, price in settings.token_price_per_1k.items()
    ]
