![banner](docs/banner.png)

## Arquitectura

![architecture](docs/architecture.png)

## Demo

![demo](docs/demo.png)

# PassiveLens

> 🇬🇧 Read this in [English](README.en.md).

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![Version](https://img.shields.io/badge/version-1.0.0-brightgreen)](https://github.com/javiergarridoortiz/PassiveLens)

**PassiveLens** es una herramienta de reconocimiento pasivo diseñada para ingenieros de ciberseguridad, analistas OSINT y entusiastas de la seguridad ofensiva/defensiva. Su objetivo es **descubrir la tecnología detrás de cualquier sitio web sin enviar un solo paquete activo** al objetivo, utilizando únicamente fuentes públicas y APIs pasivas.

## Motivación

En auditorías de seguridad, el reconocimiento es la fase más crítica. Sin embargo, muchas herramientas realizan peticiones directas al objetivo, lo que puede alertar a sistemas de detección o violar acuerdos de confidencialidad. PassiveLens nace para:

- Realizar **OSINT defensivo** sobre nuestra propia infraestructura.
- Identificar tecnologías, versiones y posibles vectores de ataque sin generar tráfico hacia el objetivo.
- Automatizar la recolección de información desde fuentes como Shodan, crt.sh y favicon hashing.

## Advertencia de uso responsable

PassiveLens debe utilizarse **únicamente contra dominios propios o con permiso explícito del propietario**. El uso no autorizado puede violar leyes locales e internacionales. Los autores no se hacen responsables del mal uso de esta herramienta.

## Diagrama de flujo

```
+-------------------+       +-------------------+       +-------------------+
|   CLI (Typer)     | ----> |   Source Adapters | ----> | Fingerprinter     |
|   dominio, flags  |       |   Shodan, crt.sh, |       | Engine            |
|                   |       |   Favicon         |       | Firmas YAML       |
+-------------------+       +-------------------+       +-------------------+
                                                              |
                                                              v
                                                      +-------------------+
                                                      | Report Builder    |
                                                      | JSON / HTML Rich  |
                                                      +-------------------+
```

## Arquitectura por módulos

PassiveLens se estructura en cinco capas claramente separadas:

1. **CLI Layer** (`src/main.py`): punto de entrada con Typer. Recibe dominio, flags de fuentes activas/desactivadas y formato de salida.
2. **Source Adapters** (`src/adapters/`): módulos independientes para Shodan, crt.sh y Favicon. Cada uno implementa una interfaz común que devuelve un dataclass `RawResult`.
3. **Fingerprinter Engine** (`src/fingerprinter.py`): recibe los `RawResults` y aplica un catálogo de firmas (`src/signatures.yaml`) para identificar tecnologías con nivel de confianza.
4. **Report Builder** (`src/report_builder.py`): consolida el `TechProfile` y lo serializa a JSON o renderiza una plantilla HTML con Rich.
5. **Tests** (`tests/`): pytest con respx para mockear respuestas externas.

## Instalación

```bash
# Clonar el repositorio
git clone https://github.com/javiergarridoortiz/PassiveLens.git
cd PassiveLens

# Instalar dependencias
pip install -r requirements.txt

# Configurar API key de Shodan (opcional, pero recomendado)
export SHODAN_API_KEY="tu_api_key"
```

## Uso

```bash
# Escaneo básico (usa todas las fuentes disponibles)
python -m src.main scan --domain ejemplo.com

# Escaneo especificando fuentes
python -m src.main scan --domain ejemplo.com --sources shodan,crtsh,favicon

# Escaneo sin Shodan (si no tienes API key)
python -m src.main scan --domain ejemplo.com --no-shodan

# Salida en JSON
python -m src.main scan --domain ejemplo.com --output json
```

### Ejemplos reales

```bash
# Analizar un dominio propio
python -m src.main scan --domain mipropia.com

# Guardar resultado en archivo
python -m src.main scan --domain ejemplo.com --output json > resultado.json
```

## Fuentes soportadas

| Fuente | Tipo | Requiere API Key | Descripción |
|--------|------|------------------|-------------|
| Shodan | Pasiva | Sí | Cabeceras HTTP cacheadas, banners, IPs |
| crt.sh | Pasiva | No | Enumeración de subdominios vía certificados SSL |
| Favicon mmh3 | Pasiva | No | Hash del favicon.ico para fingerprinting |

## MITRE ATT&CK

| Técnica | ID | Descripción |
|---------|----|-------------|
| Gather Victim Network Information | T1590.001 | PassiveLens recolecta información de red pasivamente. |
| Search Open Technical Databases | T1596.003 | Consulta Shodan y crt.sh como bases de datos abiertas. |

## Estructura de carpetas

```
PassiveLens/
├── README.md
├── README.en.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── src/
│   ├── main.py
│   ├── pipeline.py
│   ├── fingerprinter.py
│   ├── signatures.yaml
│   ├── report_builder.py
│   └── adapters/
│       ├── shodan_adapter.py
│       ├── crtsh_adapter.py
│       └── favicon_adapter.py
├── templates/
│   └── report.html.j2
└── tests/
    └── test_fingerprinter.py
```

## Contribución

Las contribuciones son bienvenidas. Por favor, abre un issue o un pull request para sugerir cambios.

## Licencia

Este proyecto está bajo la licencia MIT. Ver el archivo [LICENSE](LICENSE) para más detalles.

---

© 2025 Javier Garrido Ortiz