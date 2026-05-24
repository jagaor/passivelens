![banner](docs/banner.png)

## Architecture

![architecture](docs/architecture.png)

## Demo

![demo](docs/demo.png)

> 🇪🇸 Lee esto en [español](README.md).

# PassiveLens

**Discover the technology behind any website without sending a single active packet.**

PassiveLens is an open-source reconnaissance tool that leverages public data sources (Shodan, crt.sh, cached pages, favicon hashes) to fingerprint web technologies, enumerate subdomains, and generate structured reports — all without directly interacting with the target server.

## Features

- **Fully passive**: No requests sent to the target domain; all data obtained from third-party APIs and caches.
- **Multi-source intelligence**: Combines data from Shodan, crt.sh, and favicon hashing.
- **Technology fingerprinting**: Detects web servers, frameworks, CMS, JavaScript libraries, and more using a signature catalog.
- **Subdomain enumeration**: Discovers subdomains via crt.sh certificate transparency logs.
- **Favicon hash analysis**: Computes MurmurHash3 of the favicon and matches against known technology signatures.
- **Flexible output**: JSON for machine processing or rich terminal report with tables and colors.
- **Extensible**: Modular adapter design; easy to add new data sources.

## Architecture

PassiveLens is structured in five layers:

1. **CLI Layer** (Typer): Entry point receiving target domain, flags to enable/disable sources, and output format.
2. **Source Adapters**: Independent modules for Shodan API, crt.sh, and Favicon Fetcher. Each implements a common interface returning a `RawResult` dataclass.
3. **Fingerprinter Engine**: Applies a signature catalog (YAML) to raw results to identify technologies with confidence levels (high/medium/low). Also parses cached HTML for JavaScript endpoints and library versions.
4. **Report Builder** (Jinja2 + JSON): Consolidates the `TechProfile` into JSON or renders an HTML template with Rich tables for terminal output.
5. **Tests** (pytest + respx): Mocked responses ensure reproducible results without real network calls.

## Quick Start

### Prerequisites

- Python 3.11+
- API keys for Shodan (optional, but recommended for richer data)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/PassiveLens.git
cd PassiveLens

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Set environment variables for optional API keys:

```bash
export SHODAN_API_KEY="your_shodan_api_key"
```

If not set, Shodan adapter will be skipped.

### Usage

```bash
# Basic scan with default sources (Shodan, crt.sh, favicon)
python -m src.main example.com

# Enable only specific sources
python -m src.main example.com --sources shodan,crtsh

# Output as JSON
python -m src.main example.com --output json

# Generate HTML report
python -m src.main example.com --output html --report report.html
```

## Example Output

### Terminal (Rich)

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                          PassiveLens Report for example.com                     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

 Technologies
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Technology                     ┃ Confidence       ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ Nginx                           │ high             │
│ PHP                             │ high             │
│ jQuery 3.6.0                    │ medium           │
│ Font Awesome 5.15.3             │ medium           │
└──────────────────────────────────┴──────────────────┘

 Subdomains (5 found)
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Subdomain                                                                     ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ www.example.com                                                               │
│ mail.example.com                                                              │
│ api.example.com                                                               │
│ blog.example.com                                                              │
│ admin.example.com                                                             │
└────────────────────────────────────────────────────────────────────────────────┘
```

### JSON

```json
{
  "domain": "example.com",
  "technologies": [
    {"name": "Nginx", "version": null, "confidence": "high"},
    {"name": "PHP", "version": null, "confidence": "high"},
    {"name": "jQuery", "version": "3.6.0", "confidence": "medium"},
    {"name": "Font Awesome", "version": "5.15.3", "confidence": "medium"}
  ],
  "subdomains": ["www.example.com", "mail.example.com", "api.example.com", "blog.example.com", "admin.example.com"],
  "favicon_hash": 123456789
}
```

## Signature Catalog

Technologies are identified using a YAML-based signature catalog located in `src/signatures.yaml`. Each entry defines detection rules based on:

- HTTP headers (e.g., `Server`, `X-Powered-By`)
- Favicon MurmurHash3 hash
- JavaScript file paths or content patterns
- HTML meta tags

Example signature:

```yaml
nginx:
  name: "Nginx"
  confidence: high
  headers:
    - name: Server
      pattern: "nginx"
  favicon_hash: null
  js_patterns: []
```

## Data Sources

| Source   | Type                | Requires API Key | Notes                                  |
|----------|---------------------|------------------|----------------------------------------|
| Shodan   | IP, headers, banners| Yes (optional)   | Cached data; skip if key not set       |
| crt.sh   | Subdomains          | No               | Certificate transparency logs          |
| Favicon  | Hash calculation    | No               | Fetches favicon from Shodan or public cache |

## Project Structure

```
PassiveLens/
├── README.md
├── README.en.md
├── src/
│   ├── main.py
│   ├── pipeline.py
│   ├── adapters/
│   │   ├── shodan_adapter.py
│   │   ├── crtsh_adapter.py
│   │   └── favicon_adapter.py
│   ├── fingerprinter.py
│   ├── signatures.yaml
│   └── report_builder.py
├── templates/
│   └── report.html.j2
├── tests/
│   └── test_fingerprinter.py
├── requirements.txt
├── LICENSE
└── .gitignore
```

## Testing

```bash
pytest tests/
```

Tests use `respx` to mock HTTP calls to Shodan and crt.sh, making them reproducible without network access.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Author

Javier Garrido Ortiz

## Disclaimer

PassiveLens is intended for ethical security research and educational purposes only. Users are responsible for complying with applicable laws and regulations. The author does not condone unauthorized use.
