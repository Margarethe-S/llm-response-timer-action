from pathlib import Path
from urllib.parse import urlsplit


def resolve_api_url(argument, workspace):
    """Nur bei expliziter Auswahl die Konfiguration des Aufrufers lesen."""
    if argument != "@config":
        return argument

    path = Path(workspace) / "llm_config.txt"
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        return "http://localhost:1234/v1/chat/completions"

    entries = [
        line.strip()
        for line in lines
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if len(entries) != 1:
        raise ValueError("Expected one API_URL entry")
    key, _, value = entries[0].partition("=")
    url = value.strip()
    parsed = urlsplit(url)
    # Die URL erscheint im Log. Keine Zugangsdaten aus der Datei übernehmen.
    if (
        key.strip() != "API_URL"
        or parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username is not None
        or parsed.query
        or parsed.fragment
        or any(c.isspace() for c in url)
        or parsed.port == 0
    ):
        raise ValueError("Invalid API_URL")
    return url
