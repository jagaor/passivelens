import re
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

# ---------------------------------------------------------------------------
# Modelos de datos
# ---------------------------------------------------------------------------

@dataclass
class TechMatch:
    """Tecnología detectada con su nivel de confianza y categoría."""
    name: str
    category: str
    confidence: str  # high | medium | low

@dataclass
class TechProfile:
    """Perfil tecnológico consolidado de un dominio."""
    domain: str
    technologies: list[TechMatch] = field(default_factory=list)
    subdomains: list[str] = field(default_factory=list)

@dataclass
class RawResult:
    """Resultado crudo de una fuente externa."""
    source: str  # shodan | crtsh | favicon
    headers: dict[str, str] = field(default_factory=dict)
    subdomains: list[str] = field(default_factory=list)
    favicon_hash: Optional[int] = None
    js_urls: list[str] = field(default_factory=list)

# ---------------------------------------------------------------------------
# Carga del catálogo de firmas (cacheado a nivel de módulo)
# ---------------------------------------------------------------------------

_signatures: dict | None = None

def _load_signatures() -> dict:
    global _signatures
    if _signatures is not None:
        return _signatures
    sig_path = Path(__file__).parent / "signatures.yaml"
    with open(sig_path, "r", encoding="utf-8") as f:
        _signatures = yaml.safe_load(f)
    return _signatures

# ---------------------------------------------------------------------------
# Funciones auxiliares de matching
# ---------------------------------------------------------------------------

def _match_headers(headers: dict, catalog: dict) -> list[TechMatch]:
    """Compara cabeceras HTTP contra el catálogo de firmas."""
    matches = []
    header_rules = catalog.get("headers", {})
    for header_name, patterns in header_rules.items():
        header_value = headers.get(header_name.lower())
        if header_value is None:
            continue
        for rule in patterns:
            pattern = rule["pattern"]
            if re.search(pattern, header_value, re.IGNORECASE):
                matches.append(TechMatch(
                    name=rule["tech"],
                    category=rule["category"],
                    confidence=rule["confidence"]
                ))
    return matches

def _match_favicon(favicon_hash: int, catalog: dict) -> list[TechMatch]:
    """Busca el hash del favicon en el catálogo."""
    matches = []
    favicon_rules = catalog.get("favicon_hashes", {})
    rule = favicon_rules.get(favicon_hash)
    if rule:
        matches.append(TechMatch(
            name=rule["tech"],
            category=rule["category"],
            confidence=rule["confidence"]
        ))
    return matches

def _match_js_patterns(js_urls: list[str], catalog: dict) -> list[TechMatch]:
    """Aplica regex sobre las URLs JS para detectar librerías."""
    matches = []
    js_rules = catalog.get("js_patterns", [])
    for url in js_urls:
        for rule in js_rules:
            pattern = rule["pattern_regex"]
            if re.search(pattern, url, re.IGNORECASE):
                matches.append(TechMatch(
                    name=rule["tech"],
                    category=rule["category"],
                    confidence=rule["confidence"]
                ))
    return matches

# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def build_profile(domain: str, results: list[RawResult]) -> TechProfile:
    """Convierte una lista de RawResult en un TechProfile completo.

    Args:
        domain: Nombre del dominio objetivo.
        results: Resultados crudos de los adaptadores.

    Returns:
        TechProfile con tecnologías deduplicadas y ordenadas por confianza.
    """
    catalog = _load_signatures()
    all_matches: list[TechMatch] = []
    subdomains: set[str] = set()

    for raw in results:
        # Procesar cabeceras (solo de Shodan)
        if raw.source == "shodan" and raw.headers:
            all_matches.extend(_match_headers(raw.headers, catalog))

        # Procesar favicon
        if raw.source == "favicon" and raw.favicon_hash is not None:
            all_matches.extend(_match_favicon(raw.favicon_hash, catalog))

        # Procesar patrones JS
        if raw.js_urls:
            all_matches.extend(_match_js_patterns(raw.js_urls, catalog))

        # Acumular subdominios
        if raw.subdomains:
            subdomains.update(raw.subdomains)

    # Deduplicar por nombre (conservar el primero, que suele ser el de mayor confianza)
    seen = set()
    unique_matches = []
    for match in all_matches:
        if match.name not in seen:
            seen.add(match.name)
            unique_matches.append(match)

    # Ordenar por confianza: high > medium > low
    order = {"high": 0, "medium": 1, "low": 2}
    unique_matches.sort(key=lambda m: order.get(m.confidence, 3))

    return TechProfile(
        domain=domain,
        technologies=unique_matches,
        subdomains=sorted(subdomains)
    )
