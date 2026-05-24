#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Autor: Javier Garrido Ortiz
# Punto de entrada CLI para PassiveLens

import os
import sys
from pathlib import Path
from typing import Optional, List

import typer
from rich.console import Console
from rich.table import Table

from pipeline import run_pipeline
from adapters.shodan_adapter import ShodanAdapter
from adapters.crtsh_adapter import CrtshAdapter
from adapters.favicon_adapter import FaviconAdapter
from report_builder import ReportBuilder

app = typer.Typer()
console = Console()

@app.command()
def scan(
    domain: str = typer.Argument(..., help="Dominio objetivo (ej. example.com)"),
    sources: str = typer.Option("shodan,crtsh,favicon", help="Fuentes activas separadas por coma"),
    output: str = typer.Option("terminal", help="Formato de salida: json, html, terminal"),
    out_dir: str = typer.Option("./reports", help="Directorio de salida para JSON/HTML"),
    no_color: bool = typer.Option(False, help="Desactivar colores en salida terminal"),
    verbose: bool = typer.Option(False, help="Mostrar información detallada durante el escaneo")
):
    """
    PassiveLens v1.0.0 — Descubre la tecnología detrás de cualquier web sin enviar un solo paquete activo.
    """
    # Configurar Rich console según no_color
    if no_color:
        console._no_color = True

    # Mostrar banner
    console.print("[bold cyan]PassiveLens v1.0.0[/bold cyan]")
    console.print(f"[bold]Target:[/bold] {domain}\n")

    # Parsear fuentes habilitadas
    enabled_sources = [s.strip().lower() for s in sources.split(",")]

    # Verificar SHODAN_API_KEY si se requiere
    if "shodan" in enabled_sources:
        if not os.getenv("SHODAN_API_KEY"):
            console.print("[bold red]Error:[/bold red] Variable de entorno SHODAN_API_KEY no definida.")
            raise typer.Exit(code=1)

    # Instanciar adapters habilitados
    adapters: List = []
    if "shodan" in enabled_sources:
        adapters.append(ShodanAdapter(api_key=os.getenv("SHODAN_API_KEY"), verbose=verbose))
    if "crtsh" in enabled_sources:
        adapters.append(CrtshAdapter(verbose=verbose))
    if "favicon" in enabled_sources:
        adapters.append(FaviconAdapter(verbose=verbose))

    if not adapters:
        console.print("[bold red]Error:[/bold red] No hay fuentes habilitadas.")
        raise typer.Exit(code=1)

    # Ejecutar pipeline
    try:
        profile = run_pipeline(domain, adapters, verbose=verbose)
    except Exception as e:
        console.print(f"[bold red]Error durante el escaneo:[/bold red] {e}")
        raise typer.Exit(code=1)

    # Generar reporte
    builder = ReportBuilder()
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    if output == "json":
        file_path = out_path / f"{domain}_report.json"
        builder.render_json(profile, file_path)
        console.print(f"[green]Reporte JSON guardado en:[/green] {file_path}")
    elif output == "html":
        file_path = out_path / f"{domain}_report.html"
        builder.render_html(profile, file_path)
        console.print(f"[green]Reporte HTML guardado en:[/green] {file_path}")
    else:  # terminal
        # Mostrar resumen en tabla
        table = Table(title="Resumen de tecnologías detectadas")
        table.add_column("Tecnología", style="cyan")
        table.add_column("Versión", style="magenta")
        table.add_column("Confianza", style="green")
        for tech in profile.technologies:
            table.add_row(tech.name, tech.version or "-", tech.confidence)
        console.print(table)

    if verbose:
        console.print(f"\n[dim]Fuentes utilizadas: {', '.join(enabled_sources)}[/dim]")

if __name__ == "__main__":
    app()
