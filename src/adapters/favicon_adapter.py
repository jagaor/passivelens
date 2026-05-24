#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Adaptador para fingerprinting de favicon mediante hash MurmurHash3.

Descarga el favicon.ico del dominio objetivo, calcula su hash
siguiendo el estándar de Shodan (base64 encode -> mmh3.hash).
"""

import mmh3
import base64
from dataclasses import dataclass
from typing import Optional

import httpx


@dataclass
class RawResult:
    """Resultado crudo devuelto por un adaptador."""
    source: str
    data: dict


class FaviconAdapter:
    """Adaptador para obtener el hash del favicon de un dominio."""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0, follow_redirects=True)

    async def fetch(self, domain: str) -> RawResult:
        """
        Descarga el favicon.ico y calcula su hash MurmurHash3.

        Args:
            domain: Dominio objetivo (ej. "example.com").

        Returns:
            RawResult con data={'favicon_hash': int o None, 'favicon_url': str o None}.
        """
        url = f"https://{domain}/favicon.ico"
        try:
            response = await self.client.get(url)
            if response.status_code == 200:
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    # Codificar en base64 y calcular hash
                    b64_content = base64.b64encode(response.content).decode("utf-8")
                    favicon_hash = mmh3.hash(b64_content)
                    return RawResult(
                        source="favicon",
                        data={"favicon_hash": favicon_hash, "favicon_url": url}
                    )
            # Si no se encuentra o es HTML, devolver None
            return RawResult(
                source="favicon",
                data={"favicon_hash": None, "favicon_url": None}
            )
        except (httpx.RequestError, httpx.HTTPStatusError, Exception):
            # Cualquier error (timeout, SSL, 404, etc.) -> None
            return RawResult(
                source="favicon",
                data={"favicon_hash": None, "favicon_url": None}
            )

    async def close(self):
        """Cierra el cliente HTTP."""
        await self.client.aclose()
