import uuid
from datetime import datetime


def unique_name(prefix: str = "Auto") -> str:
    """Generate a unique record name to avoid collision across parallel runs."""
    return f"{prefix}_{uuid.uuid4().hex[:8].upper()}"


def unique_code(prefix: str = "") -> str:
    return f"{prefix}{uuid.uuid4().hex[:6].upper()}"


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def today_str(fmt: str = "%d/%m/%Y") -> str:
    return datetime.now().strftime(fmt)
