#!/usr/bin/env python3
"""Check the front matter of content/ and, with --public DIR, the weight of the built site.

Rules of the project:
  - title present, draft stated, known state, no project field outside params;
  - nature in the closed list of its part, axes in the closed list;
  - a page of an axis folder carries exactly that axis, a common page of recherches/ none;
  - draft: false only in state P or R (never L, ?, V, D), and verifie true once the page has a text;
  - only folders are siblings of folders: a folder with a subfolder holds no article;
  - HTML + CSS + JS of each built page <= 100 KB (raw bytes, files linked from the HTML;
    modules loaded later by a script are not followed); warning when the site reaches 700 MB.

With --navigation (and --public), the navigation of every built page follows the tree of the
built site, read from the paths of public/:
  - data-nav="chemin": the ancestors from level 1 down to the parent, the page itself left out,
    no line current; absent on level 1, which has no ancestor but the home page;
  - data-nav="enfants": the children of a section; on a reading page, no other page, and every
    fragment it points to exists in the page;
  - data-nav="freres": the children of the parent, the page itself current, in the order of the
    parent's column of children;
  - data-nav="parent": the parent (the home page for level 1); data-nav="rang": "NN / NN";
    data-nav="precedent" and "suivant": the neighbours among the siblings, absent at the ends;
  - one click reaches a page: no cell that opens a window first, no preview, no card
    (data-aller-partie, data-apercu*, data-fiche*), home pages included.
The home page and the search page keep their own navigation and are left out.

Not covered yet: ANR labels (no field defined), broken links, where JavaScript is allowed.

Usage: python3 scripts/verifier.py [--content DIR] [--public DIR [--navigation]]
Exit status: 0 no error, 1 at least one error, 2 unusable input.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
AXES = ("gouvernance-du-numerique", "corpus-et-reseaux", "hermeneutique-computationnelle")
STATES = ("P", "R", "V", "L", "?", "D")
NATURES = {
    "auteur": {"portrait", "parcours", "cv"},
    "savoirs": {"auteur", "notion", "lecture", "epistemologie"},
    "savoir-faire": {"famille", "module", "seance", "fiche-methode", "fiche-technologie",
                     "fiche-outil"},
    "recherches": {"axe", "publication", "ouvrage", "communication", "projet", "logiciel",
                   "donnees", "carte", "concept", "note", "bibliographie", "entretien"},
    "transmission": {"cours", "seance", "conference", "presse", "media", "tribune"},
}
PROJECT_FIELDS = ("axes", "nature", "etat", "verifie", "sources", "hceres", "enseigne")
PAGE_LIMIT = 100_000
SITE_WARNING = 700_000_000


# --- Front matter: the YAML subset used by the pages, nothing more -------------------------

def scalar(text):
    """Convert a YAML scalar: quoted string, boolean, null or plain string."""
    text = text.strip()
    if text.startswith('"'):
        match = re.fullmatch(r'("(?:[^"\\]|\\.)*")\s*(?:#.*)?', text)
        if not match:
            raise ValueError(f"chaîne mal fermée : {text}")
        return json.loads(match[1])
    if text.startswith("'"):
        match = re.fullmatch(r"'((?:[^']|'')*)'\s*(?:#.*)?", text)
        if not match:
            raise ValueError(f"chaîne mal fermée : {text}")
        return match[1].replace("''", "'")
    text = re.sub(r"(^|\s)#.*$", "", text).strip()
    return {"true": True, "false": False, "": None, "null": None, "~": None}.get(text, text)


def flow_list(text):
    """Convert an inline list such as [a, "b, c"]."""
    item = r'"(?:[^"\\]|\\.)*"|\'(?:[^\']|\'\')*\'|[^\s,\[\]"\'][^,\[\]]*'
    match = re.fullmatch(rf"\[\s*((?:{item})(?:\s*,\s*(?:{item}))*)?\s*,?\s*\]\s*(?:#.*)?", text)
    if not match:
        raise ValueError(f"liste illisible : {text}")
    return [scalar(part) for part in re.findall(item, match[1] or "")]


def blocks(lines, first, last):
    """Return {key: (start, end, inline value)} for the keys of one mapping level."""
    found, current, indent = {}, None, None
    for i in range(first, last):
        line = lines[i].rstrip("\r\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        depth = len(line) - len(line.lstrip(" "))
        indent = depth if indent is None else indent
        if current and (depth > indent or (depth == indent and line.lstrip().startswith("- "))):
            found[current][1] = i + 1
            continue
        match = re.fullmatch(r"([\w-]+):(?:\s+(.*))?", line.strip())
        if depth != indent or not match:
            raise ValueError(f"ligne {i + 1} illisible : {line}")
        current = match[1]
        if current in found:
            raise ValueError(f"champ en double : {current}")
        found[current] = [i, i + 1, (match[2] or "").strip()]
    return found


def value(lines, start, end, inline):
    """Read one field: scalar or list; a deeper structure is returned as raw text."""
    rest = [line.strip() for line in lines[start + 1:end]
            if line.strip() and not line.lstrip().startswith("#")]
    if inline.startswith("["):
        return flow_list(" ".join([inline, *rest]))
    if not rest:
        return scalar(inline)
    if not scalar(inline) and all(re.match(r"- (?![\w-]+:(\s|$))", line) for line in rest):
        return [scalar(line[2:]) for line in rest]
    return "\n".join([inline, *rest])


def split_page(text):
    """Split a page into lines and the index of the line that closes the front matter."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip() != "---":
        raise ValueError("en-tête YAML absent")
    for i, line in enumerate(lines[1:], 1):
        if line.rstrip() == "---":
            return lines, i
    raise ValueError("en-tête YAML non fermé")


def front_matter(text):
    """Parse the front matter; params becomes a dict (empty when absent)."""
    lines, end = split_page(text)
    top = blocks(lines, 1, end)
    data = {key: value(lines, *block) for key, block in top.items() if key != "params"}
    data["params"] = {}
    if "params" in top:
        start, stop, inline = top["params"]
        if scalar(inline) is not None:
            raise ValueError("params doit être un bloc indenté")
        data["params"] = {k: value(lines, *b) for k, b in blocks(lines, start + 1, stop).items()}
    return data


# --- Checks -------------------------------------------------------------------------------

def check_page(relative, text):
    """Return the list of errors of one content page."""
    try:
        data = front_matter(text)
    except ValueError as error:
        return [str(error)]
    errors, params, parts = [], data["params"], relative.parts
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        errors.append("title absent ou vide")
    errors += [f"{k} doit être sous params" for k in PROJECT_FIELDS if k in data]
    if "type" in data:
        errors.append("type est réservé à Hugo ; utiliser params.nature")

    part = parts[0] if len(parts) > 1 else ""
    nature, state = params.get("nature"), params.get("etat")
    if nature not in NATURES.get(part, set()) | {"index"}:
        errors.append(f"nature hors liste pour cette partie : {nature}")
    if state not in STATES:
        errors.append(f"etat hors liste : {state}")

    axes = params.get("axes") or []
    if not isinstance(axes, list):
        errors.append("axes doit être une liste")
    else:
        errors += [f"axe inconnu : {a}" for a in axes if a not in AXES]
        if len(axes) != len(set(axes)):
            errors.append("axe répété")
        if part == "recherches":
            # Only the three line folders carry an axis; ressources/ is common to them.
            expected = [parts[1]] if len(parts) > 2 and parts[1] in AXES else []
            if axes != expected:
                errors.append(f"axes = {axes} ; attendu d'après le dossier : {expected}")

    if not isinstance(data.get("draft"), bool):
        errors.append("draft absent ou non booléen")
    elif data["draft"] is False:
        # Decision of 21 December 2026: the frame (P and R pages, titles only) may be public;
        # a page that carries a text is public only once verified.
        if state not in ("P", "R"):
            errors.append(f"page publique en état {state} (P ou R seulement)")
        lines, end = split_page(text)
        if any(line.strip() for line in lines[end + 1:]) and params.get("verifie") is not True:
            errors.append("page publique avec un texte : verifie: true exigé")
    return errors


class Assets(HTMLParser):
    """Collect the stylesheets and scripts that a page links to."""

    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("src"):
            self.urls.add(a["src"])
        elif tag == "link" and a.get("href") and (
                {"stylesheet", "modulepreload"} & set((a.get("rel") or "").lower().split())):
            self.urls.add(a["href"])


def check_public(public):
    """Return (errors, warnings) on the weight of the built site."""
    errors, warnings, heaviest = [], [], (0, "")
    pages = sorted(public.rglob("*.html"))
    for page in pages:
        name = page.relative_to(public).as_posix()
        parser = Assets()
        parser.feed(page.read_text(encoding="utf-8"))
        files = set()
        for url in parser.urls:
            path = unquote(urlsplit(urljoin(f"/{name}", url)).path).lstrip("/")
            if (public / path).is_file():
                files.add(public / path)
            else:
                errors.append(f"{name} : fichier externe ou introuvable, non pesé : {url}")
        weight = page.stat().st_size + sum(f.stat().st_size for f in files)
        heaviest = max(heaviest, (weight, name))
        if weight > PAGE_LIMIT:
            errors.append(f"{name} : {weight / 1000:.1f} Ko (HTML, CSS et JS), limite 100 Ko")
    total = sum(f.stat().st_size for f in public.rglob("*") if f.is_file())
    if total >= SITE_WARNING:
        warnings.append(f"le site pèse {total / 1e6:.0f} Mo, alerte à 700 Mo")
    print(f"{len(pages)} pages HTML ; la plus lourde : {heaviest[1]}, "
          f"{heaviest[0] / 1000:.1f} Ko ; site : {total / 1e6:.1f} Mo")
    return errors, warnings


# --- Navigation: the tree read from the built site ------------------------------------------

NAV_ZONES = ("chemin", "enfants", "freres", "parent", "rang", "precedent", "suivant")
NAV_EXCLUDED = ("recherche/",)


class Navigation(HTMLParser):
    """Collect the links of each data-nav zone, the ids of the page and its redirect state."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.zones = {}          # zone -> list of (href, current)
        self.texts = {}          # zone -> text
        self.ids = set()
        self.detours = []        # markers of a click that opens a preview or a card, not the page
        self.redirect = False
        self.stack = []          # open elements: (tag, zone or None)

    def zone(self):
        for _, name in reversed(self.stack):
            if name:
                return name
        return None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            self.redirect = True
        if a.get("id"):
            self.ids.add(a["id"])
        name = a.get("data-nav")
        if name:
            self.zones.setdefault(name, [])
            self.texts.setdefault(name, "")
        if tag not in ("br", "img", "input", "meta", "link", "hr", "source", "wbr"):
            self.stack.append((tag, name))
        current = self.zone()
        self.detours += [k for k in a if k.startswith(("data-apercu", "data-fiche"))]
        if "data-aller-partie" in a:
            self.detours.append("data-aller-partie")
        if tag == "a" and current and a.get("href") is not None:
            self.zones[current].append((a["href"], a.get("aria-current") in ("page", "true")))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        current = self.zone()
        if current:
            self.texts[current] += data


def excluded(url):
    """The search page and its descendants stand outside the tree."""
    return any(url.lstrip("/").removeprefix("en/").startswith(x) for x in NAV_EXCLUDED)


def tree_of(public):
    """Return (pages, parents, sections): URL paths of the built pages, the parent of each and the
    set of sections. Language roots ("/" and "/en/") are the home pages."""
    pages, homes = {}, {"/"}
    for file in sorted(public.rglob("index.html")):
        url = "/" + file.parent.relative_to(public).as_posix() + "/"
        url = "/" if url == "/./" else url
        parser = Navigation()
        parser.feed(file.read_text(encoding="utf-8"))
        if parser.redirect or excluded(url):
            continue
        pages[url] = parser
    if "/en/" in pages:
        homes.add("/en/")
    parents = {}
    for url in pages:
        if url in homes:
            continue
        parts = url.strip("/").split("/")
        parent = None
        for k in range(len(parts) - 1, 0, -1):
            candidate = "/" + "/".join(parts[:k]) + "/"
            if candidate in pages:
                parent = candidate
                break
        parents[url] = parent or ("/en/" if url.startswith("/en/") else "/")
    sections = set(parents.values())
    return pages, parents, sections


def check_navigation(public, content):
    """Return the errors of the navigation of the built site against its tree."""
    pages, parents, sections = tree_of(public)
    # A page with no child of its own is a section when content/ says so (empty section).
    for url in pages:
        rel = url.removeprefix("/en/").strip("/") if url.startswith("/en/") else url.strip("/")
        if (content / rel / "_index.fr.md").is_file() or (content / rel / "_index.en.md").is_file():
            sections.add(url)
    children = {}
    for url, parent in parents.items():
        children.setdefault(parent, set()).add(url)
    # A page of one language that complements another (sites.complements.languages in its front
    # matter) is also a child of the section of the same path in that language.
    for url in list(parents):
        if not url.startswith("/en/") or url.removeprefix("/en") in pages:
            continue
        rel = url.removeprefix("/en/").strip("/")
        for file in (content / rel / "index.en.md", content / f"{rel}.en.md"):
            if file.is_file() and re.search(r"complements:\s*\n\s*languages:\s*\[[^\]]*\bfr\b",
                                             file.read_text(encoding="utf-8")):
                parts = rel.split("/")
                for k in range(len(parts) - 1, -1, -1):
                    candidate = "/" + "/".join(parts[:k]) + ("/" if k else "")
                    if candidate in pages:
                        children.setdefault(candidate, set()).add(url)
                        break
    errors, checked = [], 0

    def links(parser, zone, base=None):
        return [(urlsplit(urljoin(base or url, h)).path, unquote(urlsplit(h).fragment), c)
                for h, c in parser.zones.get(zone, [])]

    # Order of the column of children of each section, as built.
    order = {s: [p for p, f, _ in links(pages[s], "enfants", s) if not f and p in pages and p != s]
             for s in sections if s in pages and s not in ("/", "/en/")}

    for url, parser in pages.items():
        if parser.detours:
            errors.append(f"{url} : clic de détour avant la page : {sorted(set(parser.detours))}")
        if url in ("/", "/en/"):
            continue
        checked += 1
        name = url
        # The ancestors, home page and page itself left out.
        chain, node = [], parents[url]
        while node not in ("/", "/en/"):
            chain.append(node)
            node = parents[node]
        chain.reverse()
        missing = [z for z in ("chemin", "enfants", "freres", "parent", "rang")
                   if z not in parser.zones and (z != "chemin" or chain)]
        if missing:
            errors.append(f"{name} : zone(s) absente(s) : {', '.join(missing)}")
            continue

        got = links(parser, "chemin")
        if [p for p, _, _ in got] != chain:
            errors.append(f"{name} : chemin {[p for p, _, _ in got]} au lieu de {chain}")
        elif any(c for _, _, c in got):
            errors.append(f"{name} : chemin, aucune ligne ne doit être courante")

        kids = [(p, f) for p, f, _ in links(parser, "enfants")]
        # Internal links to a page that was not built (a renamed or removed child).
        dead = sorted({urlsplit(urljoin(url, h)).path for h, _ in parser.zones.get("enfants", [])
                       if not urlsplit(h).netloc and urlsplit(urljoin(url, h)).path.endswith("/")
                       and urlsplit(urljoin(url, h)).path not in pages})
        if dead:
            errors.append(f"{name} : enfants, liens vers des pages absentes : {dead[:3]}")
        if url in sections:
            got_pages = [p for p, f in kids if not f and p in pages and p != url]
            expected = children.get(url, set())
            if set(got_pages) != expected or len(got_pages) != len(expected):
                lost = sorted(expected - set(got_pages))[:3]
                extra = sorted(set(got_pages) - expected)[:3]
                errors.append(f"{name} : enfants, manquants {lost}, en trop {extra}, "
                              f"{len(got_pages)} au lieu de {len(expected)}")
        else:
            others = sorted({p for p, f in kids if p in pages and p != url})
            if others:
                errors.append(f"{name} : une page de lecture n'a pas de pages enfants : {others[:3]}")
            absent = sorted({f for p, f in kids if p == url and f and f not in parser.ids})
            if absent:
                errors.append(f"{name} : enfants, ancres absentes de la page : {absent[:3]}")

        parent = parents[url]
        siblings = [p for p, _, _ in links(parser, "freres")]
        current = [p for p, _, c in links(parser, "freres") if c]
        if set(siblings) != children.get(parent, set()) or len(siblings) != len(set(siblings)):
            errors.append(f"{name} : frères, {len(siblings)} liens au lieu de "
                          f"{len(children.get(parent, set()))}")
        elif current != [url]:
            errors.append(f"{name} : frères, la page courante doit être la seule marquée")
        elif parent in order and order[parent] != siblings:
            errors.append(f"{name} : frères dans un autre ordre que la colonne du parent")
        else:
            rank = siblings.index(url) + 1
            text = " ".join(parser.texts.get("rang", "").split())
            if text != f"{rank:02d} / {len(siblings):02d}":
                errors.append(f"{name} : rang « {text} » au lieu de « {rank:02d} / {len(siblings):02d} »")
            for zone, k in (("precedent", rank - 2), ("suivant", rank)):
                target = [p for p, _, _ in links(parser, zone)]
                want = [siblings[k]] if 0 <= k < len(siblings) else []
                if target != want:
                    errors.append(f"{name} : {zone} {target} au lieu de {want}")

        up = [p for p, _, _ in links(parser, "parent")]
        if up != [parent]:
            errors.append(f"{name} : parent {up} au lieu de {[parent]}")

    print(f"navigation : {checked} pages contrôlées")
    return errors


def check_tree(content):
    """Only folders are siblings of folders: a folder that holds a subfolder holds no article.

    A subfolder is a section (it has an _index page); a page bundle (index page) is an article.
    """
    errors = []
    for folder in sorted({p.parent for p in content.rglob("_index.*.md")}):
        subfolders = sorted(d.name for d in folder.iterdir()
                            if d.is_dir() and any(d.glob("_index.*.md")))
        articles = sorted({p.name.split(".")[0] for p in folder.glob("*.md")
                           if not p.name.startswith("_index.")}
                          | {d.name for d in folder.iterdir()
                             if d.is_dir() and any(d.glob("index.*.md"))})
        if subfolders and articles:
            errors.append(f"{folder.relative_to(content)} : articles à côté de répertoires "
                          f"({', '.join(articles)})")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--content", type=Path, default=ROOT / "content", metavar="DIR")
    parser.add_argument("--public", type=Path, metavar="DIR", help="built site to weigh")
    parser.add_argument("--navigation", action="store_true",
                        help="also check the navigation of the built site against its tree")
    args = parser.parse_args()
    if args.navigation and not args.public:
        print("Erreur : --navigation demande --public", file=sys.stderr)
        return 2

    pages = sorted(args.content.rglob("*.md"))
    if not pages:
        print(f"Erreur : aucune page .md dans {args.content}", file=sys.stderr)
        return 2
    if args.public and not any(args.public.rglob("*.html")):
        print(f"Erreur : aucune page HTML dans {args.public}", file=sys.stderr)
        return 2

    errors, warnings = [], []
    for page in pages:
        relative = page.relative_to(args.content)
        errors += [f"{relative} : {e}"
                   for e in check_page(relative, page.read_text(encoding="utf-8"))]
    errors += check_tree(args.content)
    print(f"{len(pages)} pages de contenu")
    if args.public:
        more, warnings = check_public(args.public)
        errors += more
    if args.navigation:
        errors += check_navigation(args.public, args.content)
    for message in errors:
        print(f"ERREUR {message}")
    for message in warnings:
        print(f"ALERTE {message}")
    print(f"{len(errors)} erreur(s), {len(warnings)} alerte(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
