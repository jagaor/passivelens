"""
Módulo de generación de informes (Report Builder).

Funciones:
- render(profile, output_format, out_dir): Genera el informe en el formato especificado.
"""

import json
import os
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.table import Table
from jinja2 import Environment, FileSystemLoader

# Importamos el tipo TechProfile (asumimos que está definido en fingerprinter.py)
from src.fingerprinter import TechProfile


def render(profile: TechProfile, output_format: str, out_dir: str) -> Optional[str]:
    """
    Genera el informe según el formato indicado.

    Args:
        profile: Objeto TechProfile con la información recopilada.
        output_format: 'terminal', 'json' o 'html'.
        out_dir: Directorio donde guardar los archivos generados (ignorado si format='terminal').

    Returns:
        Ruta del archivo generado, o None si format='terminal'.
    """
    if output_format == 'terminal':
        _render_terminal(profile)
        return None

    # Asegurar que out_dir existe
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    # Normalizar nombre de dominio para el nombre de archivo
    domain_normalized = profile.domain.replace('.', '_').replace(':', '_')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    if output_format == 'json':
        filename = f"{domain_normalized}_{timestamp}.json"
        filepath = os.path.join(out_dir, filename)
        data = asdict(profile)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return filepath

    elif output_format == 'html':
        filename = f"{domain_normalized}_{timestamp}.html"
        filepath = os.path.join(out_dir, filename)
        # Configurar Jinja2 con la carpeta de plantillas
        template_dir = os.path.join(os.path.dirname(__file__), '..', 'templates')
        env = Environment(loader=FileSystemLoader(template_dir))
        template = env.get_template('report.html.j2')
        html_content = template.render(profile=asdict(profile))
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        return filepath

    else:
        raise ValueError(f"Formato de salida no soportado: {output_format}")


def _render_terminal(profile: TechProfile) -> None:
    """Imprime el informe en terminal usando Rich."""
    console = Console()

    # Cabecera
    console.print("[bold cyan]PassiveLens Report[/bold cyan]")
    console.print(f"Dominio: {profile.domain}")
    console.print(f"IP: {profile.ip or 'N/A'}")
    console.print(f"ASN: {profile.asn or 'N/A'}")
    console.print(f"País: {profile.country or 'N/A'}")
    console.print()

    # Tabla de tecnologías
    if profile.technologies:
        table = Table(title="Tecnologías Detectadas")
        table.add_column("Tecnología", style="cyan")
        table.add_column("Categoría", style="magenta")
        table.add_column("Confianza", style="green")
        table.add_column("Evidencia", style="yellow")
        for tech in profile.technologies:
            table.add_row(
                tech.name,
                tech.category,
                tech.confidence,
                tech.evidence or ''
            )
        console.print(table)
    else:
        console.print("[yellow]No se detectaron tecnologías.[/yellow]")

    # Subdominios
    if profile.subdomains:
        console.print("\n[bold]Subdominios encontrados:[/bold]")
        for sub in profile.subdomains:
            console.print(f"  {sub}")
    else:
        console.print("\n[yellow]No se encontraron subdominios.[/yellow]")

    # Hash favicon
    if profile.favicon_hash:
        console.print(f"\n[bold]Favicon hash (mmh3):[/bold] {profile.favicon_hash}")
    else:
        console.print("\n[yellow]No se pudo obtener el favicon hash.[/yellow]")

    console.print()
