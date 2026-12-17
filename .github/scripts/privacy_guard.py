"""Publishing guard shared by test_site.py and check_site.py (and usable on any exported text).

Three lists:
- PROTECTED: personal data that must never appear in published material, stored only as SHA-256 digests of the
  normalised words so this repository does not publish what it protects. The plain list is kept privately.
- ATTRIBUTION: optional AI or tool promotional credits ("Generated with ...", robot emoji footers).
- MARKETING: stock phrases the owner does not want on the website.

Standard library only.
"""

from __future__ import annotations

import hashlib
import html
import re
import unicodedata

# (number of words, first 24 hex characters of sha256(" ".join(casefolded words)))
PROTECTED = {
    (2, "acfb54cbef454acf29586777"),
    (2, "7319ab7cf7a99f6abc5e4668"),
    (1, "e31aade2d1ae947c98feeaad"),
    (1, "d1d470d61a1e5e55f9958c8f"),
    (1, "e80e5969b4d9bd39333ad07e"),
    (2, "3a97f0bf05b8cbc194d0da8c"),
    (2, "9823f021ab4072169f7f8094"),
    (1, "dddb46cb7c81895d5db3145c"),
}

ATTRIBUTION = re.compile(
    r"(generated|created|written|made|built|powered)\s+(by|with|using)\s+(claude|chatgpt|openai|gpt-?\d|copilot|gemini|ai\b)"
    r"|co-authored-by:\s*(claude|chatgpt|copilot)|claude\.com/claude-code|\U0001F916|\bai-generated\b", re.I)

MARKETING = re.compile(
    r"passionate about|fast-paced world|cutting-edge|unlock (your|the) potential|seamless|empower|"
    r"transform your business|trusted partner|innovative solutions|tailored to your needs|"
    r"small company\.\s*big|where technology meets|next-generation|world-class|best-in-class", re.I)


def _words(text: str) -> list[str]:
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold())


def protected_hits(text: str) -> int:
    """How many protected phrases occur in the text (the phrases themselves are never returned)."""
    words = _words(text)
    hits = 0
    for n in {n for n, _ in PROTECTED}:
        for i in range(len(words) - n + 1):
            if (n, hashlib.sha256(" ".join(words[i:i + n]).encode()).hexdigest()[:24]) in PROTECTED:
                hits += 1
    return hits


def findings(text: str, marketing: bool = True) -> list[str]:
    """Human-readable findings for one text: protected personal data, AI credits, stock phrases, em dashes."""
    out = []
    n = protected_hits(text)
    if n:
        out.append(f"{n} protected personal-data phrase(s)")
    out += [f"AI/tool credit: {m.group(0)!r}" for m in ATTRIBUTION.finditer(text)]
    if marketing:
        visible = html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", text, flags=re.S))
        out += [f"stock phrase: {m.group(0)!r}" for m in MARKETING.finditer(visible)]
        if "\u2014" in visible:
            out.append("em dash in visible text")
    return out


if __name__ == "__main__":
    import sys
    from pathlib import Path
    bad = 0
    for arg in sys.argv[1:]:
        for f in ([Path(arg)] if Path(arg).is_file() else Path(arg).rglob("*")):
            if f.is_file() and f.suffix in (".html", ".txt", ".md", ".js", ".css", ".xml", ".json", ".py", ".eml"):
                for msg in findings(f.read_text(encoding="utf-8", errors="replace"), marketing=f.suffix == ".html"):
                    bad += 1
                    print(f"{f}: {msg}")
    print("privacy guard:", "OK" if not bad else f"{bad} finding(s)")
    sys.exit(1 if bad else 0)
