"""
Módulo orquestador de PassiveLens.

Define los dataclasses centrales y la función asíncrona run_pipeline
que coordina la ejecución de todos los adapters de fuentes pasivas.
"""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .fingerprinter import Fingerprinter


@dataclass
class TechMatch:
    """Representa una tecnología detectada con su nivel de confianza."""
    name: str
    category: str
    confidence: str  # 'high', 'medium', 'low'
    evidence: str


@dataclass
class RawResult:
    """Resultado crudo devuelto por un adapter de fuente."""
    source: str
    domain: str
    data: dict


@dataclass
class TechProfile:
    """Perfil tecnológico completo de un dominio."""
    domain: str
    ip: Optional[str] = None
    asn: Optional[str] = None
    country: Optional[str] = None
    subdomains: list[str] = field(default_factory=list)
    technologies: list[TechMatch] = field(default_factory=list)
    favicon_hash: Optional[str] = None
    js_libraries: list[str] = field(default_factory=list)
    raw_headers: dict = field(default_factory=dict)
    sources_used: list[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


async def run_pipeline(domain: str, adapters: list) -> TechProfile:
    """
    Ejecuta todos los adapters en paralelo, agrega los resultados y
    aplica el fingerprinter para generar un TechProfile.

    Args:
        domain: Dominio objetivo (ej. "example.com").
        adapters: Lista de adapters que implementan el método
                  async def fetch(domain: str) -> RawResult.

    Returns:
        TechProfile con la información consolidada.
    """
    # Ejecutar todos los adapters concurrentemente
    raw_results = await asyncio.gather(
        *(adapter.fetch(domain) for adapter in adapters),
        return_exceptions=True
    )

    # Inicializar perfil con datos básicos
    profile = TechProfile(domain=domain)

    # Procesar cada resultado (ignorar excepciones)
    for result in raw_results:
        if isinstance(result, Exception):
            continue
        if not isinstance(result, RawResult):
            continue

        profile.sources_used.append(result.source)
        data = result.data

        # Según la fuente, extraer campos relevantes
        if result.source == "shodan":
            profile.ip = data.get("ip_str")
            profile.asn = data.get("asn")
            profile.country = data.get("country_name")
            profile.raw_headers = data.get("http", {}).get("headers", {})
            # Si hay favicon en banners, se procesa en el adapter de favicon
        elif result.source == "crtsh":
            profile.subdomains = data.get("subdomains", [])
        elif result.source == "favicon":
            profile.favicon_hash = data.get("hash")
        # Otras fuentes pueden añadirse aquí

    # Aplicar fingerprinter sobre los resultados crudos
    fingerprinter = Fingerprinter()
    tech_matches, js_libs = fingerprinter.fingerprint(raw_results)
    profile.technologies = tech_matches
    profile.js_libraries = js_libs

    return profile
