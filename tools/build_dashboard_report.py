"""Pack the dashboard assets into a single HTML file for offline viewing."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build():
    assets = ROOT / "dashboard"
    page = (assets / "index.html").read_text(encoding="utf-8")
    css = (assets / "styles.css").read_text(encoding="utf-8")
    scripts = [(assets / name).read_text(encoding="utf-8")
               for name in ("reference.js", "app.js")]
    page = page.replace('<link rel="stylesheet" href="styles.css">', "<style>\n" + css + "\n</style>")
    for name in ("reference.js", "app.js"):
        page = page.replace(f'<script defer src="{name}"></script>', "")
    # Inline scripts at the end of the body, after the elements they use.
    # Escape closing script sequences in the generated JavaScript source.
    script_tags = "\n".join("<script>\n" + script.replace("</script", "<\\/script") + "\n</script>"
                            for script in scripts)
    page = page.replace("</body>", script_tags + "\n</body>")
    (ROOT / "Open-Dashboard.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    build()
