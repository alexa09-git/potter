from __future__ import annotations

import requests
from typing import Any, Dict, List

from potter_spells.config import POTTER_API_BASE_URL


class PotterClient:
    def __init__(self, base_url: str = POTTER_API_BASE_URL) -> None:
        self.base_url = base_url.rstrip("/")

    def get_spells(self) -> List[Dict[str, Any]]:
        r = requests.get(f"{self.base_url}/spells", timeout=10)
        r.raise_for_status()
        data = r.json()
        if not isinstance(data, list):
            raise ValueError("Unexpected API response: expected list")
        return data

