from app.core.errors import ModeNotImplementedError
from app.schemas.optimization import Mode, Toggles
from app.services.optimization.stages.base import Stage
from app.services.optimization.stages.dedupe_running import DedupeRunningStage
from app.services.optimization.stages.formatting_noise import FormattingNoiseStage
from app.services.optimization.stages.whitespace import WhitespaceStage

# Safe and Balanced share this deterministic, lossless stage set for now.
# Balanced's table-compaction stage and Aggressive's lossy semantic stage
# land in a later milestone (ARCHITECTURE.md §3.2).
_DETERMINISTIC_STAGES: list[type[Stage]] = [
    DedupeRunningStage,
    WhitespaceStage,
    FormattingNoiseStage,
]


def build_stages(mode: Mode, toggles: Toggles) -> list[Stage]:
    if mode in ("safe", "balanced"):
        return [stage_cls() for stage_cls in _DETERMINISTIC_STAGES]
    raise ModeNotImplementedError(f"Mode '{mode}' is not implemented yet")
