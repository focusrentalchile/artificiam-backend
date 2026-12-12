from collections.abc import Callable

from app.core.text import slugify


def generate_unique_slug(source: str, exists: Callable[[str], bool], max_length: int = 180) -> str:
    base = slugify(source, max_length=max_length - 4)
    candidate, suffix = base, 2
    while exists(candidate):
        candidate = f"{base}-{suffix}"
        suffix += 1
    return candidate
