import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    base_url: str
    headless: bool
    slow_mo: int
    default_timeout: int
    auth_state_file: str


def get_config() -> Config:
    return Config(
        base_url=os.environ.get("BASE_URL", "https://dev1-web.molace-pcc.net"),
        headless=os.environ.get("HEADLESS", "false").lower() == "true",
        slow_mo=int(os.environ.get("SLOW_MO", "0")),
        default_timeout=int(os.environ.get("DEFAULT_TIMEOUT", "30000")),
        auth_state_file=os.environ.get("AUTH_STATE_FILE", "auth-state.json"),
    )


config = get_config()
