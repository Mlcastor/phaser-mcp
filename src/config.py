from __future__ import annotations

from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    """Application configuration loaded from environment variables.

    Phase 1 note: we keep config minimal and expand as features land.
    """

    log_level: str = Field(
        default="info", description="Logging level (debug|info|warning|error)."
    )
    data_dir: str = Field(
        default="data", description="Directory containing docs.json and embeddings.npy"
    )


def load_config() -> AppConfig:
    """Load config from environment variables (future-proofed for later)."""
    # Phase 1: keep it simple; pydantic settings can be added later.
    return AppConfig()
