#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Adaptador para la API de Shodan.

Clase ShodanAdapter que obtiene información pasiva de un dominio:
- Resolución DNS a IP
- Datos del host (ASN, país, puertos)
- Cabeceras HTTP de banners cacheados

Autor: Javier Garrido Ortiz
"""

import os
import httpx
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class RawResult:
    """Resultado crudo devuelto por cualquier adaptador."""
    source: str
    data: dict = field(default_factory=dict)
    error: Optional[str] = None


class ShodanAdapter:
    """Adaptador para consultar la API de Shodan de forma pasiva."""

    BASE_DNS_URL = "https://api.shodan.io/dns/resolve"
    BASE_HOST_URL = "https://api.shodan.io/shodan/host/{ip}"

    def __init__(self):
        self.api_key = os.environ.get("SHODAN_API_KEY")
        if not self.api_key:
            raise EnvironmentError(
                "La variable de entorno SHODAN_API_KEY no está definida. "
                "Consigue una clave gratuita en https://account.shodan.io/register"
            )

    async def fetch(self, domain: str) -> RawResult:
        """
        Obtiene información pasiva del dominio usando la API de Shodan.

        Args:
            domain: Dominio objetivo (ej. "example.com").

        Returns:
            RawResult con datos estructurados.
        """
        async with httpx.AsyncClient(timeout=30) as client:
            # 1. Resolver dominio a IP
            try:
                dns_params = {"hostnames": domain, "key": self.api_key}
                dns_resp = await client.get(self.BASE_DNS_URL, params=dns_params)
                dns_resp.raise_for_status()
                dns_data = dns_resp.json()
                ip = dns_data.get(domain)
                if not ip:
                    return RawResult(source="shodan", error=f"No se pudo resolver el dominio {domain}")
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    print("[!] Shodan API: rate limit alcanzado. Espera unos segundos.")
                return RawResult(source="shodan", error=f"Error en resolución DNS: {e}")
            except Exception as e:
                return RawResult(source="shodan", error=f"Error inesperado en resolución DNS: {e}")

            # 2. Obtener información del host
            try:
                host_params = {"key": self.api_key}
                host_url = self.BASE_HOST_URL.format(ip=ip)
                host_resp = await client.get(host_url, params=host_params)
                host_resp.raise_for_status()
                host_data = host_resp.json()
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    print("[!] Shodan API: rate limit alcanzado. Espera unos segundos.")
                return RawResult(source="shodan", error=f"Error en consulta de host: {e}")
            except Exception as e:
                return RawResult(source="shodan", error=f"Error inesperado en consulta de host: {e}")

            # 3. Extraer campos relevantes
            ip_str = host_data.get("ip_str", ip)
            asn = host_data.get("asn", "")
            country = host_data.get("country_code", "")
            ports = host_data.get("ports", [])

            # 4. Extraer cabeceras HTTP de los banners
            headers: Dict[str, str] = {}
            data_banners = host_data.get("data", [])
            for banner in data_banners:
                http_headers = banner.get("http", {}).get("headers", {})
                if http_headers:
                    # Si es un dict, lo fusionamos
                    if isinstance(http_headers, dict):
                        headers.update(http_headers)
                    # Si es un string multilínea, lo parseamos
                    elif isinstance(http_headers, str):
                        for line in http_headers.split("\r\n"):
                            if ":" in line:
                                key, value = line.split(":", 1)
                                headers[key.strip()] = value.strip()

            result_data = {
                "ip": ip_str,
                "asn": asn,
                "country": country,
                "headers": headers,
                "ports": ports,
            }
            return RawResult(source="shodan", data=result_data)
