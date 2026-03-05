"""Utilitário de scraping HTML usando Playwright (browser real headless)."""
from __future__ import annotations

import logging

from django.conf import settings

from apps.monitors.exceptions import ScraperException

logger = logging.getLogger(__name__)


def _sanitize(text: str) -> str:
    """Remove caracteres NUL (0x00) que o PostgreSQL rejeita em campos TEXT."""
    return text.replace("\x00", "")


def extract_text(html: str) -> str:
    """
    Extrai apenas o texto visível de um HTML.

    Remove <script>, <style>, <head> e retorna só o conteúdo legível —
    ideal para monitorar o que o usuário realmente vê na tela.
    """
    from html.parser import HTMLParser

    class _TextExtractor(HTMLParser):
        _SKIP = {"script", "style", "head", "meta", "link", "noscript"}

        def __init__(self):
            super().__init__()
            self._parts: list[str] = []
            self._skip_depth: dict[str, int] = {}

        def handle_starttag(self, tag, attrs):
            if tag in self._SKIP:
                self._skip_depth[tag] = self._skip_depth.get(tag, 0) + 1

        def handle_endtag(self, tag):
            if tag in self._SKIP and self._skip_depth.get(tag, 0) > 0:
                self._skip_depth[tag] -= 1

        def _is_skipping(self) -> bool:
            return any(v > 0 for v in self._skip_depth.values())

        def handle_data(self, data):
            if not self._is_skipping():
                cleaned = data.strip()
                if cleaned:
                    self._parts.append(cleaned)

        def get_text(self) -> str:
            return "\n".join(self._parts)

    extractor = _TextExtractor()
    extractor.feed(html)
    return extractor.get_text()


def fetch_html(url: str, *, text_only: bool = False) -> str:
    """
    Busca HTML (ou texto visível) da URL usando Playwright (Chromium headless).

    Usa um browser real para renderizar a página completa incluindo JavaScript,
    evitando bloqueios de bot-detection.

    Args:
        url: URL completa da página a ser monitorada.
        text_only: Se True, retorna o texto visível (innerText do body) ao invés
                   do HTML raw. Ideal para modo TEXT — funciona com React/SPAs.

    Returns:
        HTML ou texto como string (sem bytes NUL).

    Raises:
        ScraperException: Se não for possível acessar a URL.
    """
    timeout_ms = getattr(settings, "SCRAPER_TIMEOUT_SECONDS", 30) * 1000

    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--disable-extensions",
                    "--disable-web-security",
                ],
            )
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                locale="pt-BR",
                timezone_id="America/Sao_Paulo",
                viewport={"width": 1280, "height": 800},
                java_script_enabled=True,
            )
            page = context.new_page()

            try:
                page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                # Aguarda rede estabilizar (máx 5s)
                try:
                    page.wait_for_load_state("networkidle", timeout=5000)
                except Exception:
                    pass  # Timeout em networkidle — usa o que já carregou

                if text_only:
                    # Captura o texto visível renderizado pelo browser — funciona
                    # com React, Angular, Vue e qualquer SPA.
                    content = page.inner_text("body")
                else:
                    content = page.content()

            finally:
                browser.close()

        logger.info(
            "Playwright: %s obtido de %s (%d bytes)",
            "texto" if text_only else "HTML",
            url,
            len(content),
        )
        return _sanitize(content)

    except ImportError:
        logger.warning(
            "Playwright não instalado, usando httpx como fallback para %s", url
        )
        return _fetch_html_httpx(url, int(timeout_ms / 1000))

    except Exception as exc:
        raise ScraperException(
            f"Playwright falhou ao acessar {url}: {exc}"
        ) from exc


def _fetch_html_httpx(url: str, timeout: int = 15) -> str:
    """Fallback HTTP simples via httpx quando Playwright não está disponível."""
    import httpx

    _headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        "Connection": "keep-alive",
    }

    try:
        with httpx.Client(
            headers=_headers,
            timeout=timeout,
            follow_redirects=True,
            verify=False,  # noqa: S501
        ) as client:
            response = client.get(url)
            response.raise_for_status()
            return _sanitize(response.text)
    except httpx.HTTPStatusError as exc:
        raise ScraperException(
            f"Erro HTTP {exc.response.status_code} ao acessar {url}"
        ) from exc
    except httpx.RequestError as exc:
        raise ScraperException(f"Erro de rede ao acessar {url}: {exc}") from exc


def fetch_json(url: str) -> str:
    """
    Busca o response JSON de uma URL de API e retorna como string formatada.

    Usa httpx simples (sem browser) pois APIs não precisam de JavaScript.
    O JSON é serializado com chaves ordenadas e indentação para que diffs
    linha-a-linha sejam legíveis e estáveis entre verificações.

    Args:
        url: URL da API a ser monitorada.

    Returns:
        JSON formatado como string (ou texto raw se não for JSON válido).

    Raises:
        ScraperException: Se não for possível acessar a URL.
    """
    import json

    import httpx

    _headers = {
        "User-Agent": "Page-Sentinel/1.0",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8",
    }

    try:
        with httpx.Client(
            headers=_headers,
            timeout=30,
            follow_redirects=True,
            verify=False,  # noqa: S501
        ) as client:
            response = client.get(url)
            response.raise_for_status()

            try:
                data = response.json()
                formatted = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)
            except Exception:
                # Não é JSON válido — retorna texto puro
                formatted = response.text

            return _sanitize(formatted)

    except httpx.HTTPStatusError as exc:
        raise ScraperException(
            f"Erro HTTP {exc.response.status_code} ao acessar {url}"
        ) from exc
    except httpx.RequestError as exc:
        raise ScraperException(f"Erro de rede ao acessar {url}: {exc}") from exc
