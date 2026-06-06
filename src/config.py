import os
from pathlib import Path

import yaml
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIGS_DIR = PROJECT_ROOT / "configs"


def load_config() -> dict:

    # Step 1: Load .env file so os.getenv() picks up our variables
    load_dotenv(PROJECT_ROOT / ".env")

    # Step 2: Read the base config (shared tunables)
    base_path = CONFIGS_DIR / "base.yaml"
    with open(base_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Step 3: Determine which country profile to load
    country_code = os.getenv("COUNTRY", "india").lower()
    country_path = CONFIGS_DIR / "countries" / f"{country_code}.yaml"

    if not country_path.exists():
        raise FileNotFoundError(
            f"Country config not found: {country_path}\n"
            f"Available: {[p.stem for p in (CONFIGS_DIR / 'countries').glob('*.yaml')]}"
        )

    with open(country_path, "r", encoding="utf-8") as f:
        country_config = yaml.safe_load(f)

    # Step 4: Merge country config into base config under the "country" key
    config["country"] = country_config

    # Step 5: Override LLM provider from environment variable
    # This lets .env control which provider is active, while base.yaml
    # holds the model IDs and per-provider details.
    config["llm"]["provider"] = os.getenv("LLM_PROVIDER", "gemini")

    return config



_cached_config: dict | None = None


def get_config() -> dict:
    """Return the cached config, loading it on first call."""
    global _cached_config
    if _cached_config is None:
        _cached_config = load_config()
    return _cached_config