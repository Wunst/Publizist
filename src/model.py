from dataclasses import dataclass
from datetime import date
from typing import Optional

from .output import Output


@dataclass
class Post:
    """Represents a post"""

    url: str
    title: str
    authors: list[str]
    date: date
    keywords: list[str]
    lang: Optional[str]
    """ISO language code as used in the HTML `lang` property, e.g. `en`, `de`"""
