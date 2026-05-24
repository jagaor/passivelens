import pytest
from src.fingerprinter import build_profile
from src.adapters.shodan_adapter import RawResult
from src.adapters.crtsh_adapter import RawResult as CrtShRawResult
from src.adapters.favicon_adapter import RawResult as FaviconRawResult


@pytest.fixture
def mock_shodan_result() -> RawResult:
    """Fixture que devuelve un RawResult simulado de Shodan."""
    return RawResult(
        headers={
            'Server': 'nginx/1.18.0',
            'X-Powered-By': 'PHP/8.1',
            'X-Generator': 'WordPress 6.4'
        },
        ip='93.184.216.34',
        banner='HTTP/1.1 200 OK\r\nServer: nginx/1.18.0\r\nX-Powered-By: PHP/8.1\r\nX-Generator: WordPress 6.4\r\n'
    )


@pytest.fixture
def mock_crtsh_result() -> CrtShRawResult:
    """Fixture que devuelve un RawResult simulado de crt.sh."""
    return CrtShRawResult(
        subdomains=['www.example.com', 'api.example.com', 'mail.example.com']
    )


@pytest.fixture
def mock_favicon_result() -> FaviconRawResult:
    """Fixture que devuelve un RawResult simulado de favicon."""
    return FaviconRawResult(favicon_hash=116323821)


@pytest.mark.asyncio
async def test_fingerprint_nginx(mock_shodan_result):
    """Verifica que el fingerprinter detecta nginx con alta confianza."""
    profile = await build_profile([mock_shodan_result], [], [])
    techs = {t.name: t for t in profile.technologies}
    assert 'nginx' in techs
    assert techs['nginx'].confidence == 'high'


@pytest.mark.asyncio
async def test_fingerprint_wordpress(mock_shodan_result):
    """Verifica que el fingerprinter detecta WordPress."""
    profile = await build_profile([mock_shodan_result], [], [])
    techs = {t.name: t for t in profile.technologies}
    assert 'WordPress' in techs
    assert techs['WordPress'].confidence == 'high'


@pytest.mark.asyncio
async def test_fingerprint_php(mock_shodan_result):
    """Verifica que el fingerprinter detecta PHP."""
    profile = await build_profile([mock_shodan_result], [], [])
    techs = {t.name: t for t in profile.technologies}
    assert 'PHP' in techs
    assert techs['PHP'].confidence == 'high'


@pytest.mark.asyncio
async def test_subdomain_aggregation(mock_crtsh_result):
    """Verifica que los subdominios se agregan correctamente."""
    profile = await build_profile([], [mock_crtsh_result], [])
    assert len(profile.subdomains) == 3
    assert 'www.example.com' in profile.subdomains
    assert 'api.example.com' in profile.subdomains
    assert 'mail.example.com' in profile.subdomains


@pytest.mark.asyncio
async def test_favicon_hash_match():
    """Verifica que el fingerprinter detecta Grafana por hash de favicon."""
    favicon_result = FaviconRawResult(favicon_hash=522860912)
    profile = await build_profile([], [], [favicon_result])
    techs = {t.name: t for t in profile.technologies}
    assert 'Grafana' in techs
    assert techs['Grafana'].confidence == 'high'


@pytest.mark.asyncio
async def test_empty_results():
    """Verifica que con resultados vacíos se devuelve un perfil válido."""
    profile = await build_profile([], [], [])
    assert len(profile.technologies) == 0
    assert len(profile.subdomains) == 0
    assert profile.ip is None
    assert profile.favicon_hash is None
