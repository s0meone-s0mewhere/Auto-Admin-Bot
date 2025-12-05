from dataclasses import dataclass
from typing import List, Optional


@dataclass
class TGPost:
    text: str
    date: str
    images: Optional[List[str]] = None
    channel: str = None
    post_id: str = None