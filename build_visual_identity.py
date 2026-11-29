"""Apply the shared Imsfrane identity after all public pages are generated."""

from hashlib import sha256
from pathlib import Path
import re

HEAD_END = re.compile(r"</head\s*>", re.IGNORECASE)
IDENTITY_LINK = re.compile(
    r'<link\b[^>]*\bhref=["\'][^"\']*/(?:atlas|visual)-identity\.css(?:\?[^"\']*)?["\'][^>]*>\s*',
    re.IGNORECASE,
)


def build(root=Path("public")):
    stylesheet = Path(__file__).with_name("atlas-identity.css").read_bytes()
    version = sha256(stylesheet).hexdigest()[:12]
    (root / "atlas-identity.css").write_bytes(stylesheet)
    link = f'<link rel="stylesheet" href="/Imsfrane-demo/atlas-identity.css?v={version}">\n'
    counts = dict.fromkeys(("fr", "en", "es", "ar"), 0)
    total = 0

    for page in sorted(root.rglob("*.html")):
        parts = page.relative_to(root).parts
        if "admin" in parts:
            continue
        original = page.read_text(encoding="utf-8")
        if not HEAD_END.search(original):
            continue
        content = IDENTITY_LINK.sub("", original)
        updated = HEAD_END.sub(lambda match: link + match[0], content, count=1)
        assert updated.count(link) == 1, page
        if updated != original:
            page.write_text(updated, encoding="utf-8")
        total += 1
        if parts[0] in counts:
            counts[parts[0]] += 1

    assert all(counts.values()), counts
    print(f"Applied Atlas identity to {total} pages ({counts}).")


if __name__ == "__main__":
    build()
