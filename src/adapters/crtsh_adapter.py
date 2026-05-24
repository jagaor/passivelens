import httpx
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class RawResult:
    source: str
    data: Dict[str, Any]
    error: str | None = None

class CrtshAdapter:
    """Adapter para Certificate Transparency usando crt.sh."""

    BASE_URL = "https://crt.sh/"

    async def fetch(self, domain: str) -> RawResult:
        """Obtiene subdominios del dominio dado desde crt.sh."""
        params = {"q": f"%.{domain}", "output": "json"}
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(self.BASE_URL, params=params)
                response.raise_for_status()
                entries: List[Dict[str, Any]] = response.json()
                if not entries:
                    return RawResult(source="crtsh", data={"subdomains": [], "cert_count": 0})
                subdomains: List[str] = []
                for entry in entries:
                    name_value = entry.get("name_value", "")
                    # Dividir por newlines para obtener todos los nombres
                    names = name_value.split("\n")
                    for name in names:
                        name = name.strip().lower()
                        # Filtrar wildcards y vacíos
                        if name and not name.startswith("*."):
                            subdomains.append(name)
                # Deduplicar manteniendo orden
                seen = set()
                unique_subdomains = []
                for sub in subdomains:
                    if sub not in seen:
                        seen.add(sub)
                        unique_subdomains.append(sub)
                cert_count = len(entries)
                return RawResult(source="crtsh", data={"subdomains": unique_subdomains, "cert_count": cert_count})
        except Exception as e:
            return RawResult(source="crtsh", data={"subdomains": [], "cert_count": 0}, error=str(e))
