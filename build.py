#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble toutes les pages du site Intracogito V1 (structure vide, DA aeon-style)
à partir de fragments partagés, avec balises SEO completes par page.
"""
import os
import json, re

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE_URL = "https://intracogito.fr"

# ---------------------------------------------------------------------------
# PUBLICATION PROGRAMMEE : une page dont la date (ci-dessous, ou son propre
# champ "date"/"date_published") est dans le futur reste en stock : ecrite et
# commitee, mais absente du site genere (pas de fichier, pas de carte, pas de
# sitemap, pas d'index de recherche) jusqu'a ce jour-la. Un rebuild quotidien
# programme suffit alors a la faire apparaitre, sans synchroniser le jour du
# push avec le jour voulu. Pour tester : BUILD_DATE=2026-11-08 python3 build.py
# ---------------------------------------------------------------------------
from datetime import date as _date, datetime as _datetime
from zoneinfo import ZoneInfo as _ZoneInfo
# Le jour du calendrier éditorial est celui d'Elouan (Paris), pas celui du
# serveur de build (Vercel tourne en UTC) : sans ça, une page pourrait
# apparaître jusqu'à ~1h en retard selon l'heure exacte du build.
try:
    _PARIS = _ZoneInfo("Europe/Paris")
except Exception:  # base des fuseaux absente (image de build minimale) : UTC+1 suffit pour le jour
    from datetime import timezone as _tz, timedelta as _td
    _PARIS = _tz(_td(hours=1))
TODAY = _date.fromisoformat(os.environ["BUILD_DATE"]) if os.environ.get("BUILD_DATE") else _datetime.now(_PARIS).date()

# PREVIEW_ALL=1 force toutes les pages "en stock" (date future) a apparaitre
# comme si elles etaient dues : usage reserve au build qui alimente l'Artifact
# de preview, pour qu'Elouan puisse systematiquement voir une page avant sa
# date de publication. Ne JAMAIS positionner cette variable pour le vrai site
# (Vercel ne la connait pas) : toujours rebuild sans elle avant de committer,
# pour ne pas laisser une page en stock apparaitre dans le disque reel.
PREVIEW_ALL = os.environ.get("PREVIEW_ALL") == "1"

def is_due(date_str):
    """True si date_str (YYYY-MM-DD) est aujourd'hui ou deja passe : publie.
    Toujours True si PREVIEW_ALL=1 (voir note ci-dessus)."""
    if PREVIEW_ALL:
        return True
    return date_str <= TODAY.isoformat()

def _remove_stale_file(href):
    """Supprime un fichier deja construit si sa page n'est plus due (date
    reculee apres un premier build) : evite qu'une page "en stock" reste
    accessible par son URL directe meme si elle n'apparait plus dans aucun
    listing, sitemap ou index de recherche."""
    path = os.path.join(ROOT, href)
    if os.path.exists(path):
        os.remove(path)
        print(f'[en stock] fichier obsolete supprime : {href}')

# ---------------------------------------------------------------------------
# RUBRIQUE MYTHOLOGIE : elle n'apparaît (menu, page de rubrique, sitemap) qu'à
# partir du jour où son premier article est dû. Date calculée automatiquement
# en lisant les entrées "category": "mythologie" de ce fichier : rien à régler
# à la main quand on programme le premier article.
# ---------------------------------------------------------------------------
_MYTHO_DATES = re.findall(r'"category":\s*"mythologie"[^{}]*?"date":\s*"(\d{4}-\d{2}-\d{2})"',
                          open(os.path.abspath(__file__), encoding="utf-8").read())
MYTHOLOGIE_OUVERTE = bool(_MYTHO_DATES) and is_due(min(_MYTHO_DATES))

IMG_DIMENSIONS = {
    "assets/img/philosophe-camus-cover.webp": (1200, 630),
    "assets/img/philosophe-nietzsche-cover.webp": (1200, 630),
    "assets/img/philosophe-socrate-cover.webp": (1200, 630),
    "assets/img/concept-eudaimonia-cover.webp": (1200, 630),
    "assets/img/concept-epoche-cover.webp": (1200, 630),
    "assets/img/concept-surhomme-cover.webp": (1200, 630),
    "assets/img/comparatif-ataraxie-vs-apathie-cover.webp": (1200, 630),
    "assets/img/comparatif-sartre-vs-camus-cover.webp": (1200, 630),
    "assets/img/comparatif-stoicisme-vs-tcc-cover.webp": (1200, 630),
    "assets/img/mythologie-boite-de-pandore-cover.webp": (1200, 630),
    "assets/img/mythologie-epee-de-damocles-cover.webp": (1200, 630),
    "assets/img/mythologie-supplice-de-tantale-cover.webp": (1200, 630),
    "assets/img/mythologie-icare-fig1.webp": (1100, 820),
    "assets/img/mythologie-icare-fig2.webp": (1100, 821),
    "assets/img/mythologie-icare-fig3.webp": (1100, 733),
    "assets/img/mythologie-icare-cover.webp": (1200, 630),
    "assets/img/comparatif-stoicisme-vs-bouddhisme-fig1.webp": (1100, 821),
    "assets/img/comparatif-stoicisme-vs-bouddhisme-fig2.webp": (1100, 820),
    "assets/img/comparatif-stoicisme-vs-bouddhisme-fig3.webp": (1100, 733),
    "assets/img/comparatif-stoicisme-vs-bouddhisme-cover.webp": (1200, 630),
    "assets/img/concept-allegorie-de-la-caverne-fig1.webp": (1100, 821),
    "assets/img/concept-allegorie-de-la-caverne-fig2.webp": (1100, 821),
    "assets/img/concept-allegorie-de-la-caverne-fig3.webp": (1100, 733),
    "assets/img/concept-allegorie-de-la-caverne-cover.webp": (1200, 630),
    "assets/img/philosophe-spinoza-fig1.webp": (1100, 826),
    "assets/img/philosophe-spinoza-fig2.webp": (1100, 815),
    "assets/img/philosophe-spinoza-fig3.webp": (1100, 733),
    "assets/img/philosophe-spinoza-cover.webp": (1200, 630),
    "assets/img/mythologie-ulysse-sirenes-fig1.webp": (1100, 733),
    "assets/img/mythologie-ulysse-sirenes-fig2.webp": (1100, 733),
    "assets/img/mythologie-ulysse-sirenes-fig3.webp": (1100, 733),
    "assets/img/mythologie-ulysse-sirenes-cover.webp": (1200, 630),
    "assets/img/concept-detachement-fig1.webp": (1100, 819),
    "assets/img/concept-detachement-fig2.webp": (1100, 822),
    "assets/img/concept-detachement-fig3.webp": (1100, 733),
    "assets/img/concept-detachement-cover.webp": (1200, 630),
    "assets/img/philosophe-pierre-hadot-fig1.webp": (1100, 815),
    "assets/img/philosophe-pierre-hadot-fig2.webp": (1100, 819),
    "assets/img/philosophe-pierre-hadot-fig3.webp": (1100, 733),
    "assets/img/philosophe-pierre-hadot-cover.webp": (1200, 630),
    "assets/img/mythologie-orphee-eurydice-fig1.webp": (1100, 813),
    "assets/img/mythologie-orphee-eurydice-fig2.webp": (1100, 814),
    "assets/img/mythologie-orphee-eurydice-fig3.webp": (1100, 733),
    "assets/img/mythologie-orphee-eurydice-cover.webp": (1200, 630),
    "assets/img/cogito-001-cover.webp": (1600, 817),
    "assets/img/intracogito-66-cover.webp": (1200, 627),
    "assets/img/author-elouan.webp": (300, 300),
    "assets/img/cogito-001-fig1-voyage-of-life.webp": (900, 592),
    "assets/img/cogito-001-fig2-developpement-limite.webp": (900, 625),
    "assets/img/cogito-001-fig3-ecole-athenes.webp": (900, 496),
    "assets/img/vitruvian-man.webp": (700, 700),
    "assets/img/cogito-002-cover.webp": (1148, 818),
    "assets/img/cogito-002-fig1-victor-frankl.webp": (1100, 407),
    "assets/img/cogito-002-fig2-circuit-recompense.webp": (1100, 733),
    "assets/img/cogito-002-fig3-sisyphe.webp": (1100, 567),
    "assets/img/cogito-002-fig4-ulysse-sirenes.webp": (1100, 733),
    "assets/img/cogito-003-cover.webp": (1100, 732),
    "assets/img/cogito-003-fig1-axiome-mathematiques.webp": (1100, 513),
    "assets/img/cogito-003-fig2-petit-prince.webp": (960, 527),
    "assets/img/cogito-003-fig3-alchimiste-coelho.webp": (880, 346),
    "assets/img/cogito-004-cover.webp": (1100, 697),
    "assets/img/cogito-004-fig1-quatre-nobles-verites.webp": (1100, 550),
    "assets/img/cogito-004-fig2-statue-bouddha.webp": (1100, 586),
    "assets/img/cogito-004-fig3-siddhartha-hesse.webp": (1100, 550),
    "assets/img/cogito-004-fig4-frederic-lenoir.webp": (1100, 632),
    "assets/img/cogito-005-cover.webp": (1160, 956),
    "assets/img/cogito-005-fig1-creation-michel-ange.webp": (1024, 532),
    "assets/img/cogito-005-fig2-les-lutteurs.webp": (1100, 550),
    "assets/img/cogito-005-fig3-schopenhauer.webp": (1100, 619),
    "assets/img/cogito-005-fig4-serment-horaces.webp": (1100, 640),
    "assets/img/cogito-006-cover.webp": (1100, 575),
    "assets/img/cogito-006-fig1-moine-bouddhiste.webp": (1100, 631),
    "assets/img/cogito-006-fig2-allegorie-caverne.webp": (980, 546),
    "assets/img/cogito-007-cover.webp": (1100, 578),
    "assets/img/cogito-007-fig1-cout-voie-par-defaut.webp": (1100, 409),
    "assets/img/cogito-007-fig2-diner-philosophes.webp": (1100, 505),
    "assets/img/cogito-007-fig3-proces-eichmann.webp": (1100, 550),
    "assets/img/cogito-007-fig4-escp.webp": (1100, 543),
    "assets/img/cogito-007-fig5-marionnettes.webp": (1100, 550),
    "assets/img/cogito-008-cover.webp": (1100, 603),
    "assets/img/concept-ascese-cover.webp": (1200, 630),
    "assets/img/mouvement-stoicisme-cover.webp": (1200, 630),
    "assets/img/philosophe-epictete-manuel-cover.webp": (1200, 630),
    "assets/img/philosophe-sartre-cover.webp": (1200, 630),
    "assets/img/concept-amor-fati-cover.webp": (1200, 630),
    "assets/img/concept-stoicisme-au-travail-cover.webp": (1200, 630),
    "assets/img/mouvement-epicurisme-cover.webp": (1200, 630),
    "assets/img/comparatif-epicurisme-vs-hedonisme-cover.webp": (1200, 630),
    "assets/img/comparatif-stoicisme-vs-epicurisme-cover.webp": (1200, 630),
    "assets/img/comparatif-remords-vs-regret-cover.webp": (1200, 630),
    "assets/img/mouvement-nihilisme-cover.webp": (1200, 630),
    "assets/img/mouvement-existentialisme-cover.webp": (1200, 630),
    "assets/img/mouvement-cynisme-cover.webp": (1200, 630),
    "assets/img/mouvement-hedonisme-cover.webp": (1200, 630),
    "assets/img/mouvement-absurdisme-cover.webp": (1200, 630),
    "assets/img/mouvement-cynisme-fig1.webp": (1024, 737),
    "assets/img/mouvement-cynisme-fig2.webp": (1024, 737),
    "assets/img/mouvement-epicurisme-fig1.webp": (1024, 741),
    "assets/img/mouvement-epicurisme-fig2.webp": (1024, 741),
    "assets/img/mouvement-epicurisme-fig3.webp": (1100, 733),
    "assets/img/mouvement-hedonisme-fig1.webp": (1024, 743),
    "assets/img/mouvement-hedonisme-fig2.webp": (1024, 743),
    "assets/img/mouvement-hedonisme-fig3.webp": (1100, 733),
    "assets/img/mouvement-absurdisme-fig1.webp": (1024, 738),
    "assets/img/mouvement-absurdisme-fig2.webp": (1024, 738),
    "assets/img/comparatif-remords-vs-regret-fig1.webp": (1024, 733),
    "assets/img/comparatif-remords-vs-regret-fig2.webp": (1024, 733),
    "assets/img/comparatif-remords-vs-regret-fig3.webp": (1100, 733),
    "assets/img/mouvement-nihilisme-fig1.webp": (1024, 757),
    "assets/img/mouvement-nihilisme-fig2.webp": (1024, 757),
    "assets/img/mouvement-nihilisme-fig3.webp": (1100, 733),
    "assets/img/mouvement-existentialisme-fig1.webp": (1024, 732),
    "assets/img/mouvement-existentialisme-fig2.webp": (1024, 732),
    "assets/img/mouvement-existentialisme-fig3.webp": (1100, 733),
    "assets/img/mouvement-cynisme-fig3.webp": (1100, 733),
    "assets/img/mouvement-stoicisme-fig1.webp": (1024, 748),
    "assets/img/mouvement-stoicisme-fig2.webp": (1024, 748),
    "assets/img/mouvement-stoicisme-fig3.webp": (1100, 733),
    "assets/img/philosophe-epictete-manuel-fig1.webp": (1024, 651),
    "assets/img/philosophe-epictete-manuel-fig2.webp": (1024, 651),
    "assets/img/philosophe-epictete-manuel-fig3.webp": (1100, 733),
    "assets/img/philosophe-sartre-fig1.webp": (1100, 734),
    "assets/img/philosophe-sartre-fig2.webp": (1024, 557),
    "assets/img/philosophe-sartre-fig3.webp": (1100, 600),
    "assets/img/concept-amor-fati-fig1.webp": (1024, 727),
    "assets/img/concept-amor-fati-fig2.webp": (1024, 727),
    "assets/img/concept-amor-fati-fig3.webp": (1100, 733),
    "assets/img/concept-stoicisme-au-travail-fig1.webp": (1024, 673),
    "assets/img/concept-stoicisme-au-travail-fig2.webp": (980, 653),
    "assets/img/concept-stoicisme-au-travail-fig3.webp": (1100, 346),
    "assets/img/comparatif-epicurisme-vs-hedonisme-fig1.webp": (1024, 499),
    "assets/img/comparatif-epicurisme-vs-hedonisme-fig2.webp": (1024, 499),
    "assets/img/comparatif-epicurisme-vs-hedonisme-fig3.webp": (1100, 733),
    "assets/img/comparatif-stoicisme-vs-epicurisme-fig1.webp": (1024, 743),
    "assets/img/comparatif-stoicisme-vs-epicurisme-fig2.webp": (1024, 743),
    "assets/img/comparatif-stoicisme-vs-epicurisme-fig3.webp": (1100, 733),
    "assets/img/concept-ascese-fig1.webp": (1100, 660),
    "assets/img/concept-ascese-fig2.webp": (1100, 790),
    "assets/img/concept-ascese-fig3.webp": (1100, 619),
    "assets/img/cogito-008-fig1-francois-jullien.webp": (1100, 495),
    "assets/img/cogito-008-fig2-citation-naval-ravikant.webp": (1100, 482),
    "assets/img/cogito-008-fig3-nighthawks-hopper.webp": (1100, 507),
    "assets/img/cogito-008-fig4-perfect-days.webp": (1100, 455),
}

def img_wh(path):
    dims = IMG_DIMENSIONS.get(path)
    if not dims and not path.startswith("http") and os.path.exists(os.path.join(ROOT, path)):
        try:  # dimensions lues dans le fichier si absentes de IMG_DIMENSIONS
            from PIL import Image
            with Image.open(os.path.join(ROOT, path)) as _im:
                dims = IMG_DIMENSIONS[path] = _im.size
        except Exception:
            pass
    return f' width="{dims[0]}" height="{dims[1]}"' if dims else ""

def img_src(path, prefix=""):
    """Chemin d'image utilisable dans une page (URL externe laissée telle quelle)."""
    if not path:
        return None
    return path if path.startswith("http") else f"{prefix}{path}"

# ---------------------------------------------------------------------------
# ÉDITIONS INTRACOGITO, chargées depuis content/intracogito/
#   - editions.json : métadonnées (titre, date, slug, crédit image, 3 recos...)
#   - NNN.html      : corps de l'édition au gabarit du site
# Pour ajouter des éditions : python3 tools/clean_intracogito.py <export> <num...>
# puis compléter editions.json (crédit, recommandations) et rebuilder.
# Si l'image de couverture locale manque, on retombe sur l'image Substack
# d'origine (utile pour un aperçu) et le build affiche un avertissement.
# ---------------------------------------------------------------------------
INTRACOGITO_DIR = os.path.join(ROOT, "content", "intracogito")
INTRACOGITO_EDITIONS = []
for _key, _e in json.load(open(os.path.join(INTRACOGITO_DIR, "editions.json"), encoding="utf-8")).items():
    _e = dict(_e)
    _e["body"] = open(os.path.join(INTRACOGITO_DIR, f"{_key}.html"), encoding="utf-8").read()
    # pas de séparateur entre l'intro et la première réflexion (gabarit #066)
    _e["body"] = _e["body"].replace("</p><hr/><p><strong>Réflexion № 01 :", "</p><p><strong>Réflexion № 01 :")
    # un séparateur avant chaque réflexion à partir de la 2e, même s'il manquait dans Substack
    _e["body"] = re.sub(r"(?<!<hr/>)(<p><strong>Réflexion № (?!01)\d+ :)", r"<hr/>\1", _e["body"])
    _e["href"] = f"essais/{_e['slug']}.html"
    _e["badge"] = f"Intracogito #{_e['num']:03d}"
    if not os.path.exists(os.path.join(ROOT, _e["cover"])):
        if _e.get("substack_cover_url"):
            print(f"[!] image manquante pour {_e['badge']} : {_e['cover']} -> image Substack utilisée")
            _e["cover"] = _e["substack_cover_url"]
        else:
            # pas d'image du tout : emplacement vide sur les cartes, bandeau sombre sur la page
            print(f"[!] pas d'image pour {_e['badge']} (déposer {_e['cover']})")
            _e["cover"] = None
    INTRACOGITO_EDITIONS.append(_e)
INTRACOGITO_EDITIONS.sort(key=lambda e: e["date"], reverse=True)
_intracogito_pending = [e for e in INTRACOGITO_EDITIONS if not is_due(e["date"])]
INTRACOGITO_EDITIONS = [e for e in INTRACOGITO_EDITIONS if is_due(e["date"])]
for _e in _intracogito_pending:
    print(f"[en stock] {_e['badge']} \u00ab {_e['title']} \u00bb : prevu le {_e['date']}, pas encore en ligne")
    _remove_stale_file(_e['href'])

MOIS_FR = ["", "janvier", "février", "mars", "avril", "mai", "juin",
           "juillet", "août", "septembre", "octobre", "novembre", "décembre"]

def format_date_fr(iso_date):
    """'2026-03-18' -> '18 mars 2026' (affichage visible, pour matcher le JSON-LD)."""
    y, m, d = iso_date.split("-")
    return f"{int(d)} {MOIS_FR[int(m)]} {y}"

_FONTS_HREF = (
    "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;"
    "0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,400;1,9..144,500&family=Source+Serif+4:ital,opsz,wght@0,8..60,300;0,8..60,400;"
    "0,8..60,600;0,8..60,700;1,8..60,400;1,8..60,600&family=IBM+Plex+Mono:wght@400;500;700&"
    "family=Inter:wght@300;400;500&display=swap"
)
# Chargement non bloquant (preload + bascule en stylesheet au onload), repli
# <noscript> pour les navigateurs sans JS. Corrige le "render-blocking
# requests" relevé par PageSpeed Insights le 31/10/2026 (~720ms sur mobile),
# sans changer l'affichage ni le FOIT (display=swap déjà en place).
FONTS_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com" />\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
    f'<link rel="preload" as="style" href="{_FONTS_HREF}" />\n'
    f'<link href="{_FONTS_HREF}" rel="stylesheet" media="print" onload="this.media=\'all\'" />\n'
    f'<noscript><link href="{_FONTS_HREF}" rel="stylesheet" /></noscript>'
)

SOCIAL_ICONS = """<a href="https://elouannoel.substack.com/" target="_blank" rel="noopener" aria-label="Substack">
          <svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 4h16v2.3H4V4zm0 5.1h16v2.3H4V9.1zM4 14.2h16V22l-8-4.3L4 22V14.2z"/></svg>
        </a>
        <a href="https://www.instagram.com/intracogito_fr/" target="_blank" rel="noopener" aria-label="Instagram">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/></svg>
        </a>
        <a href="https://www.tiktok.com/@intracogito" target="_blank" rel="noopener" aria-label="TikTok">
          <svg viewBox="0 0 24 24" fill="currentColor"><path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-2.88 2.5 2.89 2.89 0 0 1-2.89-2.89 2.89 2.89 0 0 1 2.89-2.89c.28 0 .54.04.79.1V9.01a6.27 6.27 0 0 0-.79-.05 6.34 6.34 0 0 0-6.34 6.34 6.34 6.34 0 0 0 6.34 6.34 6.34 6.34 0 0 0 6.33-6.34V8.69a8.18 8.18 0 0 0 4.78 1.52V6.76a4.85 4.85 0 0 1-1-.07z"/></svg>
        </a>
        <a href="https://www.threads.com/@intracogito_fr" target="_blank" rel="noopener" aria-label="Threads">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M13 3c-4 0-6.5 2.8-6.5 7.3v3.4c0 4.5 2.5 7.3 6.2 7.3 3.1 0 5.1-1.6 5.1-4.1 0-2-1.3-3.2-3.5-3.5l-2-.3c-1.1-.15-1.7-.6-1.7-1.3 0-.8.8-1.3 2-1.3 1.3 0 2.1.6 2.3 1.6l2.3-.4C16.8 9.6 15.2 8 12.9 8c-2.4 0-4 1.4-4 3.4 0 1.7 1.1 2.8 3.3 3.1l2 .3c1.2.2 1.7.6 1.7 1.3 0 .9-.9 1.5-2.3 1.5-1.8 0-2.9-.9-3.1-2.3"/></svg>
        </a>"""

BOOKMARK_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 3h12v18l-6-4-6 4V3z"/></svg>'
FILE_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 19.5V6a2 2 0 0 1 2-2h11l3 3v12.5a1.5 1.5 0 0 1-1.5 1.5H5.5A1.5 1.5 0 0 1 4 19.5z"/></svg>'
MENU_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="3" y1="7" x2="21" y2="7"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="17" x2="21" y2="17"/></svg>'
SEARCH_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
CLOSE_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="4" y1="4" x2="20" y2="20"/><line x1="20" y1="4" x2="4" y2="20"/></svg>'

def topbar(prefix="", on_hero=False, active=""):
    cls = "topbar on-hero" if on_hero else "topbar"
    def nav_cls(name):
        return ' class="active"' if name == active else ""
    return f"""<header class="{cls}">
  <div class="wrap topbar-inner">
    <div class="topbar-left">
      <div class="topbar-actions">
        <button class="menu-trigger" onclick="toggleMenu()" aria-label="Ouvrir le menu">
          {MENU_SVG}
          <span class="lbl">Menu</span>
        </button>
        <span class="topbar-sep" aria-hidden="true">/</span>
        <button class="search-trigger" onclick="toggleSearch()" aria-label="Rechercher">
          {SEARCH_SVG}
        </button>
      </div>
      <div class="topbar-social">
        {SOCIAL_ICONS}
      </div>
    </div>
    <a href="{prefix}index.html" class="topbar-logo" aria-label="Intracogito, accueil">
      <img class="logo-dark" src="{prefix}assets/img/logo-intracogito.png" alt="Intracogito" width="1200" height="151" />
      <img class="logo-light" src="{prefix}assets/img/logo-intracogito-light.png" alt="" aria-hidden="true" width="1200" height="151" />
    </a>
    <div class="topbar-right">
      <div class="topbar-right-row topbar-right-main">
        <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener">Newsletter</a>
      </div>
      <div class="topbar-right-row topbar-right-sub">
        <a href="{prefix}a-propos.html">À propos</a>
        <span class="topbar-sep" aria-hidden="true">/</span>
        <a href="https://buymeacoffee.com/elouannoel" target="_blank" rel="noopener">Soutenir</a>
      </div>
    </div>
  </div>
  {menu_overlay(prefix)}
  {search_overlay(prefix)}
</header>"""

def MYTHO_MENU(prefix=""):
    """Lien Mythologie du menu, seulement une fois la rubrique ouverte."""
    return f'\n        <a href="{prefix}mythologie.html" class="menu-topic t7">Mythologie</a>' if MYTHOLOGIE_OUVERTE else ""

def menu_overlay(prefix=""):
    return f"""<div class="menu-overlay" id="menu-overlay">
    <div class="wrap menu-top">
      <button class="menu-close" onclick="toggleMenu()">
        {CLOSE_SVG}
        Close
      </button>
      <div class="menu-top-social">
        {SOCIAL_ICONS}
      </div>
    </div>
    <nav class="wrap menu-body" aria-label="Menu principal">
      <div class="menu-topics">
        <a href="{prefix}intracogito.html" class="menu-topic t1">Intracogito</a>
        <a href="{prefix}cogito.html" class="menu-topic t2">Cogito</a>
        <a href="{prefix}philosophes.html" class="menu-topic t3">Philosophes</a>
        <a href="{prefix}concepts.html" class="menu-topic t4">Concepts</a>
        <a href="{prefix}comparatifs.html" class="menu-topic t5">Comparatifs</a>
        <a href="{prefix}mouvements.html" class="menu-topic t6">Mouvements</a>{MYTHO_MENU(prefix)}
      </div>
      <div class="menu-extra">
        <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener">Newsletter</a>
        <a href="{prefix}a-propos.html">À propos</a>
        <a href="https://buymeacoffee.com/elouannoel" target="_blank" rel="noopener">Soutenir</a>
      </div>
    </nav>
  </div>"""

def search_overlay(prefix=""):
    return f"""<div class="search-overlay" id="search-overlay">
    <div class="wrap search-overlay-inner">
      <div class="search-top">
        <button class="menu-close" onclick="toggleSearch()">
          {CLOSE_SVG}
          Close
        </button>
      </div>
      <div class="search-box">
        {SEARCH_SVG}
        <input type="text" id="search-input" placeholder="Rechercher un mot, un thème, un titre…" autocomplete="off" oninput="performSearch(this.value)" />
      </div>
      <div class="search-results" id="search-results"></div>
    </div>
  </div>"""

# ---------------------------------------------------------------------------
# BANNIÈRE NEWSLETTER : source unique, présente sur TOUTES les pages du site.
#   - pages article (éditions, Cogito, piliers) : insérée au milieu du texte
#     par real_article_page() (les anciens blocs écrits à la main sont remplacés)
#   - toutes les autres pages : bande juste avant le footer, via footer()
# Pour changer la bannière partout : modifier uniquement cette fonction.
# ---------------------------------------------------------------------------
NEWSLETTER_URL = "https://elouannoel.substack.com/"

def newsletter_insert(prefix=""):
    # Bannière newsletter (version du 23/11/2026, piste « bandeau sombre » choisie par Elouan) :
    # tableau de Venise assombri, citation en italique, phrase, bouton clair.
    # Le bloc doit finir par </a></div> : _NEWSLETTER_BLOCK_RE s'appuie dessus.
    return f"""<div class="newsletter-insert">
  <img class="newsletter-insert-bg" src="{prefix}assets/img/newsletter-popup-venise.webp" alt="" loading="lazy" width="495" height="733" />
  <p class="newsletter-insert-quote">Une vie qui n’est pas examinée ne mérite pas d’être vécue.</p>
  <p class="newsletter-insert-text">Ma newsletter reprend les thèmes de ce site : chaque dimanche, 4 à 5 citations interprétées pour éclairer ta vie de tous les jours. C’est gratuit.</p>
  <a href="{NEWSLETTER_URL}" target="_blank" rel="noopener" class="newsletter-insert-cta" data-umami-event="clic-newsletter-banniere">Lire la prochaine →</a>
</div>"""

_NEWSLETTER_BLOCK_RE = re.compile(r'<div class="newsletter-insert">.*?</a>\s*</div>', re.S)

def with_newsletter(body_html, prefix="../"):
    """Place la bannière au milieu d'un corps d'article (une seule fois)."""
    banner = newsletter_insert(prefix)
    if 'class="newsletter-insert"' in body_html:
        # bloc écrit à la main dans le texte : on garde l'emplacement, on prend la version à jour
        return _NEWSLETTER_BLOCK_RE.sub(lambda m: banner, body_html, count=1)
    for sep in ("<hr/>", "<h2"):
        idx = [m.start() for m in re.finditer(re.escape(sep), body_html)]
        if idx:
            cut = idx[(len(idx) - 1) // 2] if sep == "<hr/>" else idx[len(idx) // 2]
            return body_html[:cut] + banner + "\n" + body_html[cut:]
    return body_html + "\n" + banner

# ---------------------------------------------------------------------------
# LIVRE « LE DIALOGUE DES SIÈCLES » : bannière de pub (source unique)
#   - BOOK_URL : page d'attente du site tant que le livre n'est pas sorti.
#     Le jour de la sortie, remplacer par le lien Amazon (https://...) : toutes
#     les bannières suivent, et le lien s'ouvre alors dans un nouvel onglet.
#   - BOOK_RELEASE_TEXT : phrase de la page d'attente, À METTRE À JOUR (« d'ici
#     deux semaines » écrit le 02/11/2026).
#   - Placement : fin du texte de chaque page article (après la bannière
#     newsletter, qui reste au milieu) + accueil sous la grille d'articles.
# ---------------------------------------------------------------------------
BOOK_TITLE = "Le dialogue des siècles"
BOOK_TAGLINE = "Une philosophie pour mieux penser et agir"
BOOK_URL = "https://www.amazon.fr/dp/B0HSSMPT1X"  # sorti : page Amazon (décembre 2026)
BOOK_RELEASE_TEXT = "Le livre est disponible sur Amazon."

def _book_href(prefix=""):
    if BOOK_URL.startswith("http"):
        return f'href="{BOOK_URL}" target="_blank" rel="noopener"'
    return f'href="{prefix}{BOOK_URL}"'

def book_banner(prefix="", extra_class=""):
    cta = "Découvrir le livre" if BOOK_URL.startswith("http") else "Bientôt disponible"
    cls = f"book-banner {extra_class}".strip()
    return f"""<aside class="{cls}" aria-label="Le livre {BOOK_TITLE}">
  <a {_book_href(prefix)} data-umami-event="clic-banniere-livre">
    <img class="book-banner-wide" src="{prefix}assets/img/livre-dialogue-des-siecles-banniere-v3.webp" alt="Intracogito, {BOOK_TITLE} : {BOOK_TAGLINE.lower()}. Découvrir le livre d'Elouan Noël." loading="lazy" width="2644" height="486" />
    <span class="book-banner-mobile">
      <img src="{prefix}assets/img/livre-dialogue-des-siecles-couverture.webp" alt="" loading="lazy" width="338" height="490" />
      <span class="book-banner-text">
        <span class="book-banner-eyebrow">Le livre d’Elouan Noël</span>
        <span class="book-banner-title">{BOOK_TITLE}</span>
        <span class="book-banner-tagline">{BOOK_TAGLINE}</span>
        <span class="book-banner-cta">{cta} →</span>
      </span>
    </span>
  </a>
</aside>"""

def footer(prefix="", newsletter=True):
    # Bande unique et compacte : copyright · réseaux (icônes) + contact · mentions légales
    band = f'<section class="newsletter-band"><div class="wrap">{newsletter_insert(prefix)}</div></section>\n' if newsletter else ""
    return f"""{band}<footer id="a-propos">
  <div class="wrap footer-band">
    <span class="footer-copy">© 2026 Intracogito</span>
    <div class="footer-mid">
      <div class="footer-social">
        {SOCIAL_ICONS}
      </div>
      <a class="footer-mail" href="mailto:elouan.noel@gmail.com">elouan.noel@gmail.com</a>
    </div>
    <a class="footer-legal" href="{prefix}mentions-legales.html">Mentions légales</a>
  </div>
</footer>"""

TOGGLE_SCRIPT = """<script>
function toggleMenu(){
  var m = document.getElementById('menu-overlay');
  m.classList.toggle('open');
}
function switchRubriqueTab(el, which){
  var tabs = el.parentElement.querySelectorAll('a');
  for (var i = 0; i < tabs.length; i++) { tabs[i].classList.remove('active'); }
  el.classList.add('active');
  var gl = document.getElementById('grid-latest');
  var gp = document.getElementById('grid-popular');
  if (gl) gl.style.display = (which === 'latest') ? '' : 'none';
  if (gp) gp.style.display = (which === 'popular') ? '' : 'none';
  return false;
}
function toggleSearch(){
  var s = document.getElementById('search-overlay');
  if (!s) return;
  s.classList.toggle('open');
  if (s.classList.contains('open')) {
    var inp = document.getElementById('search-input');
    setTimeout(function(){ if (inp) inp.focus(); }, 60);
    _loadSearchIndex();
  }
}
function _loadSearchIndex(){
  if (!window.__searchIndexPromise) {
    window.__searchIndexPromise = fetch('/assets/search-index.json').then(function(r){ return r.json(); }).catch(function(){ return []; });
  }
  return window.__searchIndexPromise;
}
function _normalize(s){
  return (s || '').toString().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
}
function _escHtml(s){
  return (s || '').toString().replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; });
}
function _highlight(text, words){
  text = text || '';
  var normText = _normalize(text);
  var ranges = [];
  for (var w = 0; w < words.length; w++) {
    var word = words[w];
    if (!word) continue;
    var idx = 0;
    while (true) {
      var pos = normText.indexOf(word, idx);
      if (pos === -1) break;
      ranges.push([pos, pos + word.length]);
      idx = pos + word.length;
    }
  }
  if (!ranges.length) return _escHtml(text);
  ranges.sort(function(a,b){ return a[0] - b[0]; });
  var merged = [ranges[0].slice()];
  for (var i = 1; i < ranges.length; i++) {
    var r = ranges[i];
    var last = merged[merged.length - 1];
    if (r[0] <= last[1]) { last[1] = Math.max(last[1], r[1]); }
    else { merged.push(r.slice()); }
  }
  var out = '';
  var cursor = 0;
  for (var i = 0; i < merged.length; i++) {
    var r = merged[i];
    out += _escHtml(text.substring(cursor, r[0]));
    out += '<mark>' + _escHtml(text.substring(r[0], r[1])) + '</mark>';
    cursor = r[1];
  }
  out += _escHtml(text.substring(cursor));
  return out;
}
function performSearch(query){
  var out = document.getElementById('search-results');
  if (!out) return;
  var q = _normalize(query).trim();
  if (!q) { out.innerHTML = ''; return; }
  var words = q.split(/\s+/).filter(Boolean);
  _loadSearchIndex().then(function(items){
    var results = [];
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      var hayTitle = _normalize(it.title);
      var hayBadge = _normalize(it.badge);
      var hayText = _normalize(it.text);
      var hay = hayTitle + ' ' + hayBadge + ' ' + hayText;
      var ok = true;
      var score = 0;
      for (var w = 0; w < words.length; w++) {
        var word = words[w];
        if (hay.indexOf(word) === -1) { ok = false; break; }
        if (hayTitle.indexOf(word) !== -1) score += 10;
      }
      if (ok) {
        var idx = hayText.indexOf(words[0]);
        var snippet;
        if (idx >= 0) {
          snippet = '… ' + it.text.substring(Math.max(0, idx - 60), idx + 140) + ' …';
        } else {
          snippet = it.text.substring(0, 160) + (it.text.length > 160 ? ' …' : '');
        }
        results.push({ it: it, score: score, snippet: snippet });
      }
    }
    results.sort(function(a,b){ return b.score - a.score; });
    results = results.slice(0, 20);
    if (!results.length) {
      out.innerHTML = '<p class="search-empty">Aucun résultat pour « ' + _escHtml(query) + ' ».</p>';
      return;
    }
    out.innerHTML = results.map(function(r){
      return '<a class="search-result" href="' + r.it.href + '">' +
        '<img src="' + r.it.img + '" alt="" loading="lazy" />' +
        '<div><span class="search-result-badge">' + _escHtml(r.it.badge) + '</span>' +
        '<h3>' + _highlight(r.it.title, words) + '</h3>' +
        '<p>' + _highlight(r.snippet, words) + '</p></div></a>';
    }).join('');
  });
}
</script>"""

# ---------------------------------------------------------------------------
# HERO ROTATIF — l'essai Cogito en plein écran change chaque jour (31/10/2026,
# demande d'Elouan : avant un seul essai fixe, "La quête de notre destinée").
#
# Règle : tous les essais tagués "cogito" entrent automatiquement dans ce
# pool dès qu'ils sont ajoutés ci-dessous (aucune autre manip nécessaire,
# pas besoin de toucher HERO_ESSAI ni le reste du fichier).
# La rotation elle-même est calculée côté navigateur (site statique, pas de
# rebuild nécessaire chaque jour) : index = numéro de jour (continu, depuis
# l'epoch Unix) modulo le nombre d'essais du pool. Donc tous les visiteurs
# voient le même essai pendant 24h, puis ça change tout seul à minuit
# (heure du navigateur du visiteur, pas un fuseau serveur unique).
#
# Pour tester sans attendre un jour entier : ouvrir la page avec ?jour=0,
# ?jour=1, ?jour=2... pour forcer un index. Ajouter &debug=1 pour
# afficher un petit badge en bas de l'écran confirmant l'index actif.
#
# HERO_ESSAI (juste en dessous) ne sert plus qu'à fournir un rendu par
# défaut côté serveur (avant que le JS ne s'exécute) : il reste sur Cogito
# #001, ce n'est plus "LE" hero fixe, juste la première image affichée le
# temps que la rotation se mette en place au chargement.
# ---------------------------------------------------------------------------
COGITO_ESSAYS = [
    {
        "href": "essais/la-quete-de-notre-destinee.html",
        "badge": "Cogito #001",
        "num": 1,
        "date": "2026-03-18",
        "title": "La quête de notre destinée",
        "chapo": "Entre sens et identité",
        "cover": "assets/img/cogito-001-cover.webp",
        "cover_alt": "Hermann David Salomon Corrodi, Evening on the banks of the Nile (1905)",
    },
    {
        "href": "essais/la-matiere-premiere-du-heros.html",
        "badge": "Cogito #002",
        "num": 2,
        "date": "2026-04-01",
        "title": "La matière première du héros",
        "chapo": "Choisir sa souffrance",
        "cover": "assets/img/cogito-002-cover.webp",
        "cover_alt": "Voilier affrontant une mer démontée sous un ciel chargé",
    },
    {
        "href": "essais/la-force-de-lintuition.html",
        "badge": "Cogito #003",
        "num": 3,
        "date": "2026-04-22",
        "title": "La force de l'intuition",
        "chapo": "Entre le cœur et la raison",
        "cover": "assets/img/cogito-003-cover.webp",
        "cover_alt": "Albert Bierstadt, Yosemite Valley (1868)",
    },
    {
        "href": "essais/la-verite-du-chemin.html",
        "badge": "Cogito #004",
        "num": 4,
        "date": "2026-05-13",
        "title": "La vérité du chemin",
        "chapo": "Ce que le bouddhisme enseigne du chemin",
        "cover": "assets/img/cogito-004-cover.webp",
        "cover_alt": "Nicholas Roerich, Tibet. Himalayas (1933)",
    },
    {
        "href": "essais/lunite-du-corps-et-de-lesprit.html",
        "badge": "Cogito #005",
        "num": 5,
        "date": "2026-06-10",
        "title": "L'unité du corps et de l'esprit",
        "chapo": "Ce que le corps dit de la pensée",
        "cover": "assets/img/cogito-005-cover.webp",
        "cover_alt": "Paysage de campagne paisible, chemin, chèvre et village au loin",
    },
    {
        "href": "essais/le-poids-de-lidentite.html",
        "badge": "Cogito #006",
        "num": 6,
        "date": "2026-07-15",
        "title": "Le poids de l'identité",
        "chapo": "À quoi choisit-on de s'identifier ?",
        "cover": "assets/img/cogito-006-cover.webp",
        "cover_alt": "John Ross Key, Mt. Diablo, San Joaquin Valley",
    },
    {
        "href": "essais/la-voie-par-defaut.html",
        "badge": "Cogito #007",
        "num": 7,
        "date": "2026-09-09",
        "title": "La voie par défaut",
        "chapo": "Sur le courage de penser par soi-même",
        "cover": "assets/img/cogito-007-cover.webp",
        "cover_alt": "Johann Ludwig Bleuler, Wimmis an der Kander bey Thun",
    },
    {
        "href": "essais/les-transformations-silencieuses.html",
        "badge": "Cogito #008",
        "num": 8,
        "date": "2026-10-07",
        "title": "Les transformations silencieuses",
        "chapo": "Ce qui change sans qu'on le voie",
        "cover": "assets/img/cogito-008-cover.webp",
        "cover_alt": "Richard Wilson, Italian Landscape (1765)",
    },
]

_cogito_pending = [e for e in COGITO_ESSAYS if not is_due(e["date"])]
COGITO_ESSAYS = [e for e in COGITO_ESSAYS if is_due(e["date"])]
for _e in _cogito_pending:
    print(f"[en stock] {_e['badge']} \u00ab {_e['title']} \u00bb : prevu le {_e['date']}, pas encore en ligne")
    _remove_stale_file(_e['href'])

# HERO DE LA HOMEPAGE : toujours le dernier essai Cogito publié.
# COGITO_ESSAYS est rangé dans l'ordre de publication (du plus ancien au plus
# récent) : il suffit d'ajouter le nouvel essai EN FIN de liste pour qu'il
# passe automatiquement en couverture au prochain build.
HERO_ESSAI = next(e for e in COGITO_ESSAYS if e["href"] == "essais/la-quete-de-notre-destinee.html")  # Cogito #001, fixé en une (demande Elouan 27/10)

# Tous les articles réels (Cogito + Intracogito), du plus récent au plus ancien :
# alimente la page Essais, les « Articles récents » de l'accueil et les recos.
ALL_ARTICLES = sorted(
    [{"href": c["href"], "meta": "Cogito", "title": c["title"], "chapo": c["badge"], "img": c["cover"], "date": c["date"]} for c in COGITO_ESSAYS]
    + [{"href": e["href"], "meta": "Intracogito", "title": e["title"], "chapo": e["badge"], "img": e["cover"], "date": e["date"]} for e in INTRACOGITO_EDITIONS],
    key=lambda a: a["date"], reverse=True,
)
ARTICLES_BY_HREF = {a["href"]: a for a in ALL_ARTICLES}

def short_date(iso):
    """'2026-11-17' -> '17/11/26' (date affichée sur les cartes)."""
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y[2:]}"

def article_card(a, prefix="", chapo=None, show_author=True):
    return card(f"{prefix}{a['href']}", meta=a["meta"], title=a["title"], chapo=chapo if chapo is not None else a["chapo"], author="Elouan Noël" if show_author else None, img=img_src(a["img"], prefix), date=a.get("date"))

def hero_rotation_script(essays):
    data = json.dumps(essays, ensure_ascii=False)
    return f"""<script type="application/json" id="cogito-essais-data">{data}</script>
<script>
(function(){{
  var dataEl = document.getElementById('cogito-essais-data');
  if (!dataEl) return;
  var essais = JSON.parse(dataEl.textContent || '[]');
  if (!essais.length) return;
  var DAY_MS = 24 * 60 * 60 * 1000;
  var params = new URLSearchParams(window.location.search);
  var forced = params.get('jour');
  var dayIndex = forced !== null ? parseInt(forced, 10) : Math.floor(Date.now() / DAY_MS);
  var idx = ((dayIndex % essais.length) + essais.length) % essais.length;
  var essai = essais[idx];
  var hero = document.getElementById('hero-rotatif');
  if (hero) hero.setAttribute('data-essai-index', idx);
  var badgeEl = document.getElementById('hero-badge');
  var titleEl = document.getElementById('hero-title');
  var chapoEl = document.getElementById('hero-chapo');
  var linkEl = document.getElementById('hero-link');
  var bgImgEl = document.getElementById('hero-bg-img');
  if (badgeEl) badgeEl.textContent = essai.badge || 'Rubrique';
  if (titleEl) titleEl.textContent = essai.title || 'Titre';
  if (chapoEl) {{
    if (essai.chapo) {{ chapoEl.textContent = essai.chapo; chapoEl.style.display = ''; }}
    else {{ chapoEl.style.display = 'none'; }}
  }}
  if (linkEl) linkEl.setAttribute('href', essai.href || '#');
  if (essai.cover && bgImgEl) {{
    bgImgEl.src = essai.cover;
    bgImgEl.alt = essai.cover_alt || essai.title || '';
  }}
  if (params.get('debug') === '1') {{
    var dbg = document.createElement('div');
    dbg.style.cssText = 'position:fixed;bottom:0;left:0;background:#111;color:#8f8;font:11px monospace;padding:4px 8px;z-index:9999;';
    dbg.textContent = 'debug hero rotatif, index actif: ' + idx + ' / ' + essais.length + ' (jour#' + dayIndex + ')';
    document.body.appendChild(dbg);
  }}
}})();
</script>"""

def card(href, badge=True, meta="Rubrique", title="Titre", chapo="Sous-titre", author=None, img=None, date=None):
    date_html = f'<span class="card-date">{short_date(date)}</span>' if date else ""
    badge_html = f'<span class="card-badge">{BOOKMARK_SVG}</span>' if badge else ""
    author_html = f'<span class="card-author">{author}</span>' if author else ""
    tag = "a" if href else "div"
    href_attr = f' href="{href}"' if href else ""
    img_html = f'<img src="{img}" alt="{title}" loading="lazy"{img_wh(img.replace("../", "", 1))} />' if img else '<div class="ph-box"><span>Image</span></div>'
    return f"""<{tag} class="card"{href_attr}>
      <div class="card-img">
        {img_html}
        {badge_html}
      </div>
      <span class="card-meta-line">{FILE_SVG if badge else ""}{meta}{date_html}</span>
      <h3 class="card-title">{title}</h3>
      <p class="card-chapo">{chapo}</p>
      {author_html}
    </{tag}>"""

OG_DEFAULT_IMAGE = f"{BASE_URL}/assets/img/og-default.jpg"

PLAUSIBLE_SCRIPT = """<!-- Privacy-friendly analytics by Plausible -->
<script async src="https://plausible.io/js/pa--T_GhxjEw82keNVG-arb8.js"></script>
<script>
  window.plausible=window.plausible||function(){(plausible.q=plausible.q||[]).push(arguments)},plausible.init=plausible.init||function(i){plausible.o=i||{}};
  plausible.init()
</script>"""

UMAMI_SCRIPT = """<!-- Privacy-friendly analytics by Umami -->
<script defer src="https://cloud.umami.is/script.js" data-website-id="653389b3-c8eb-448c-ba35-0a2e5c9e57ab"></script>"""

def head_meta(title, description, path, og_type="website", robots=None, extra_jsonld="", image=None):
    canonical = f"{BASE_URL}/{path}" if path else f"{BASE_URL}/"
    robots_tag = f'\n<meta name="robots" content="{robots}" />' if robots else ""
    rel = '../' if '/' in path else ''
    og_image = image or OG_DEFAULT_IMAGE
    return f"""<meta charset="UTF-8" />
<script>
/* Toute page s'ouvre en haut (sauf lien vers une ancre #...) : aussi au retour arrière,
   dans la preview (site affiché dans un cadre) et malgré le défilement doux du CSS. */
(function(){{
  if ('scrollRestoration' in history) {{ history.scrollRestoration = 'manual'; }}
  function goTop(){{
    if (location.hash) return;
    var h = document.documentElement, prev = h.style.scrollBehavior;
    h.style.scrollBehavior = 'auto';
    window.scrollTo(0, 0);
    if (document.body && document.body.scrollIntoView) {{ try {{ document.body.scrollIntoView({{block: 'start', behavior: 'auto'}}); }} catch (e) {{}} }}
    h.style.scrollBehavior = prev;
  }}
  goTop();
  document.addEventListener('DOMContentLoaded', goTop);
  window.addEventListener('pageshow', function(ev){{ if (ev.persisted) goTop(); }});
}})();
</script>
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title}</title>
<meta name="description" content="{description}" />
<link rel="canonical" href="{canonical}" />{robots_tag}
<link rel="icon" href="{rel}assets/img/favicon.png" type="image/png" />
<link rel="icon" href="{rel}assets/img/favicon-32.png" sizes="32x32" type="image/png" />
<link rel="apple-touch-icon" href="{rel}assets/img/apple-touch-icon.png" />
<meta property="og:type" content="{og_type}" />
<meta property="og:site_name" content="Intracogito" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{description}" />
<meta property="og:url" content="{canonical}" />
<meta property="og:image" content="{og_image}" />
<meta property="og:locale" content="fr_FR" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{title}" />
<meta name="twitter:description" content="{description}" />
<meta name="twitter:image" content="{og_image}" />
{FONTS_LINK}
<link rel="stylesheet" href="{rel}assets/site.css" />
{PLAUSIBLE_SCRIPT}
{UMAMI_SCRIPT}
{extra_jsonld}"""

# ---------------------------------------------------------------------------
# PAGE: index.html (contenu seul, sans head — publié via Artifact file_path)
# ---------------------------------------------------------------------------
PERSON_JSONLD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "Intracogito",
  "url": "https://intracogito.fr/",
  "inLanguage": "fr",
  "author": {
    "@type": "Person",
    "name": "Elouan Noël",
    "email": "mailto:elouan.noel@gmail.com",
    "sameAs": [
      "https://elouannoel.substack.com/",
      "https://www.instagram.com/intracogito_fr/",
      "https://www.tiktok.com/@intracogito",
      "https://www.threads.com/@intracogito_fr"
    ]
  }
}
</script>"""

# Accueil : grille de 18 articles, bannière livre insérée après le 9e (pleine largeur de la grille).
# Pas de bande newsletter sur l'accueil : la popup bas-droite joue déjà ce rôle.
def _home_grid_with_book(articles):
    cards = [article_card(x, show_author=False) for x in articles[:18]]
    cards.insert(min(9, len(cards)), book_banner(extra_class="book-banner-grid"))
    return "".join(cards)

INDEX_CONTENT = f"""<!-- ══════════════ TOPBAR ══════════════ -->
{topbar(active="")}
<main>

<!-- ══════════════ POPUP NEWSLETTER (accueil), carte bas-droite non bloquante, 1 fois par jour ══════════════ -->
<div class="newsletter-popup" id="newsletter-popup" role="dialog" aria-labelledby="newsletter-popup-title">
  <div class="newsletter-popup-card">
    <button class="newsletter-popup-close" id="newsletter-popup-close" aria-label="Fermer">
      {CLOSE_SVG}
    </button>
    <img class="newsletter-popup-img" src="assets/img/newsletter-popup-venise.webp" alt="Intracogito, Venise au soleil couchant (peinture)" loading="lazy" width="495" height="733" />
    <div class="newsletter-popup-body">
      <h2 id="newsletter-popup-title">Rejoins ma newsletter</h2>
      <hr class="newsletter-popup-rule" />
      <p><strong>Chaque dimanche</strong>, je t’envoie 4 ou 5 citations interprétées autour d’un thème.</p>
      <p><strong>Toutes les trois semaines</strong>, je publie aussi un essai philosophique pour aller plus loin.</p>
      <a href="{NEWSLETTER_URL}" target="_blank" rel="noopener" class="newsletter-popup-cta" data-umami-event="clic-newsletter-popup">Recevoir la prochaine édition <span aria-hidden="true">→</span></a>
      <p class="newsletter-popup-note">Gratuit · 1 e-mail par semaine · Désinscription en un clic</p>
    </div>
  </div>
</div>
<script>
(function(){{
  var KEY = 'ic_newsletter_popup_seen';
  var ONE_DAY = 24 * 60 * 60 * 1000;  // la popup réapparaît au plus une fois par 24 h
  try {{
    var last = localStorage.getItem(KEY);
    if (last && (Date.now() - parseInt(last, 10)) < ONE_DAY) return;
  }} catch (e) {{}}
  var popup = document.getElementById('newsletter-popup');
  if (!popup) return;
  function markSeen(){{
    try {{ localStorage.setItem(KEY, Date.now().toString()); }} catch (e) {{}}
  }}
  function closePopup(){{
    popup.classList.remove('open');
    markSeen();
  }}
  setTimeout(function(){{ popup.classList.add('open'); }}, 900);
  var closeBtn = document.getElementById('newsletter-popup-close');
  if (closeBtn) closeBtn.addEventListener('click', closePopup);
  document.addEventListener('keydown', function(ev){{ if (ev.key === 'Escape' && popup.classList.contains('open')) closePopup(); }});
}})();
</script>

<!-- ══════════════ HERO ROTATIF, un essai Cogito différent chaque jour ══════════════ -->
<section class="hero-full" id="hero-rotatif">
  <img class="bg-cover-img" id="hero-bg-img" src="{HERO_ESSAI['cover']}" alt="{HERO_ESSAI['cover_alt']}" loading="eager" fetchpriority="high" />
  <div class="wrap hero-full-content">
    <span class="hero-eyebrow" id="hero-badge">{HERO_ESSAI['badge']}</span>
    <h1 id="hero-title">{HERO_ESSAI['title']}</h1>
    <p class="chapo" id="hero-chapo">{HERO_ESSAI['chapo']}</p>
    <a href="{HERO_ESSAI['href']}" class="hero-cta" id="hero-link">Lire l'essai →</a>
  </div>
</section>
{hero_rotation_script(COGITO_ESSAYS)}

<!-- ══════════════ ARTICLES RÉCENTS (Cogito + Intracogito) ══════════════ -->
<section class="sec">
  <div class="wrap">
    <h2 class="sr-only">Articles récents</h2>
    <div class="card-grid">
      <!--GRILLE_ACCUEIL-->
    </div>
    <div class="sec-all">
      <a href="essais.html" class="hero-cta">Lire tous les articles →</a>
    </div>
  </div>
</section>


</main>
{footer(newsletter=False)}
{TOGGLE_SCRIPT}
"""

# Variante "contenu seul" (sans doctype/head/body), utilisée uniquement pour
# publier la homepage comme file_path d'un Artifact Claude, qui ajoute lui-même
# son propre squelette de page à la publication.
index_artifact_body = f"""<link rel="stylesheet" href="assets/site.css" />
{FONTS_LINK}
{PERSON_JSONLD}

{INDEX_CONTENT}"""

# Page complète et valide, c'est CELLE-CI qui est écrite sur disque comme
# index.html et servie par le vrai site (Vercel) : il lui faut son propre
# doctype/head/body, sinon le head_meta (title, description, favicon,
# og:image, sitemap, etc.) n'existe nulle part sur la page d'accueil réelle.
index_html = f"""<!doctype html>
<html lang="fr">
<head>
{head_meta("Intracogito | Réfléchir pour mieux agir", "Intracogito, magazine de philosophie en ligne : essais de fond, citations commentées, portraits de penseurs et grands concepts expliqués.", "", og_type="website", extra_jsonld=PERSON_JSONLD)}
</head>
<body>
{INDEX_CONTENT}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# PAGE: essais.html
# ---------------------------------------------------------------------------
ESSAIS_BREADCRUMB_JSONLD = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {{"@type": "ListItem", "position": 1, "name": "Intracogito", "item": "{BASE_URL}/"}},
    {{"@type": "ListItem", "position": 2, "name": "Essais", "item": "{BASE_URL}/essais.html"}}
  ]
}}
</script>"""

essais_html = f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(
    "Essais | Intracogito",
    "Tous les essais Intracogito : philosophes, concepts et comparatifs de philosophie pratique, expliqués simplement et appliqués au quotidien.",
    "essais.html",
    extra_jsonld=ESSAIS_BREADCRUMB_JSONLD
)}
</head>
<body>

{topbar(active="essais")}
<main>

<div class="wrap listing-head">
  <h1>Essais</h1>
  <p>Tous les articles du site, du plus récent au plus ancien.</p>
</div>

<h2 class="sec-title">Tous les articles</h2>
<section class="sec">
  <div class="wrap card-grid">
    <!--GRILLE_ESSAIS-->
  </div>
</section>

</main>
{footer()}
{TOGGLE_SCRIPT}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# PAGES DE RUBRIQUE : philosophes / concepts / comparatifs
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# POPULARITÉ (onglet "Popular" des rubriques Cogito / Intracogito) : likes et
# vues relevés sur le dashboard Substack (captures du 27/10/2026). Score =
# (likes / max_likes) + (vues / max_vues), calculé séparément pour chaque
# rubrique (échelles très différentes). Mettre à jour ces deux dicts et
# relancer le build quand de nouvelles stats sont dispo.
# ---------------------------------------------------------------------------
INTRACOGITO_STATS = {
    1:(20,561), 2:(15,167), 3:(11,77), 4:(9,132), 5:(11,143), 6:(8,120), 7:(8,123), 8:(9,109),
    9:(4,84), 10:(6,107), 11:(4,96), 12:(4,92), 13:(4,99), 14:(4,98), 15:(4,86), 16:(4,122),
    17:(3,81), 18:(2,79), 19:(3,86), 20:(1,68), 21:(3,93), 22:(3,98), 23:(8,122), 24:(3,96),
    26:(8,123), 27:(7,122), 28:(7,129), 29:(11,146), 30:(10,204), 31:(14,243), 32:(9,311),
    33:(10,306), 34:(10,401), 35:(11,407), 36:(8,371), 37:(14,438), 38:(10,394), 39:(9,430),
    40:(15,435), 41:(8,494), 42:(12,461), 43:(9,439), 44:(8,422), 45:(7,472), 46:(7,490),
    47:(8,596), 48:(12,609), 49:(12,559), 52:(6,499), 53:(6,529), 54:(5,508), 55:(8,500),
    56:(5,584), 57:(9,508), 58:(4,535), 59:(6,583), 60:(5,584), 61:(3,487), 62:(6,501),
    63:(3,590), 64:(6,604), 65:(6,523), 66:(3,481), 67:(3,341),
}
COGITO_STATS = {
    1:(4,363), 2:(9,430), 3:(8,419), 4:(7,444), 5:(10,625), 6:(2,571), 7:(4,644), 8:(12,704),
}

def _popularity_score(stats):
    max_l = max(v[0] for v in stats.values())
    max_v = max(v[1] for v in stats.values())
    return {num: (l / max_l + v / max_v) for num, (l, v) in stats.items()}

RUBRIQUES = {
    "philosophes": {
        "label": "Philosophes",
        "desc": "Les philosophes expliqués simplement : leurs idées clés et comment les appliquer au quotidien.",
        "subtopics": ["Stoïcisme", "Épicurisme", "Existentialisme", "Marc Aurèle", "Épictète",
                      "Sénèque", "Nietzsche", "Camus", "Socrate", "Spinoza"],
        "subtopic_links": {},
        "real_cards": [],  # alimente plus bas par la boucle PILIER_PAGES (pages en stock exclues selon leur date)
    },
    "concepts": {
        "label": "Concepts",
        "desc": "Les grands concepts de la philosophie pratique, définis et reliés à des situations concrètes.",
        "subtopics": ["Ataraxie", "Dichotomie du contrôle", "Absurde", "Vertu", "Eudaimonia",
                      "Résilience", "Détachement", "Présent", "Sens de la vie", "Liberté"],
    },
    "comparatifs": {
        "label": "Comparatifs",
        "desc": "Deux écoles, deux penseurs, deux idées mises face à face pour mieux choisir ce qui te convient.",
        "subtopics": ["Stoïcisme vs épicurisme", "Nietzsche vs Schopenhauer", "Bonheur vs sens",
                      "Raison vs instinct", "Stoïcisme vs bouddhisme"],
        "real_card": None,
    },
    "mouvements": {
        "label": "Mouvements",
        "desc": "Les grandes écoles de pensée philosophique, et comment leurs idées s'appliquent concrètement aujourd'hui.",
        "subtopics": ["Stoïcisme", "Épicurisme", "Existentialisme", "Nihilisme", "Cynisme", "Hédonisme", "Absurdisme"],
        "subtopic_links": {},
        "real_cards": [],
    },
    "mythologie": {
        "label": "Mythologie",
        "desc": "Les grands mythes grecs racontés simplement, et ce qu'ils nous apprennent sur nos vies aujourd'hui.",
        "subtopics": [],
        "subtopic_links": {},
        "real_cards": [],
    },
    "cogito": {
        "label": "Cogito",
        "desc": "Les essais Cogito : la version longue et approfondie d'Intracogito, une réflexion personnelle structurée toutes les 3 semaines.",
        "subtopics": [],
        "real_cards": [
            {"href": e["href"], "meta": "Cogito", "title": e["title"], "chapo": e["badge"], "author": "Elouan Noël", "img": e["cover"], "date": e["date"]}
            for e in sorted(COGITO_ESSAYS, key=lambda e: e["date"], reverse=True)
        ],  # derive de COGITO_ESSAYS (essais en stock exclus selon leur date)
        "popular_cards": sorted(
            [
                {"href": e["href"], "meta": "Cogito", "title": e["title"], "chapo": e["badge"], "author": "Elouan Noël", "img": e["cover"], "date": e["date"], "_num": e["num"]}
                for e in COGITO_ESSAYS
            ],
            key=lambda c: -_popularity_score(COGITO_STATS)[c["_num"]],
        ),
    },
    "intracogito": {
        "label": "Intracogito",
        "desc": "Les éditions Intracogito : citations philosophiques commentées, chaque semaine, pour penser mieux au quotidien.",
        "subtopics": [],
        "real_cards": [
            {"href": e["href"], "meta": "Intracogito", "title": e["title"], "chapo": e["badge"], "author": "Elouan Noël", "img": e["cover"], "date": e["date"]}
            for e in INTRACOGITO_EDITIONS
        ],
        "popular_cards": sorted(
            [
                {"href": e["href"], "meta": "Intracogito", "title": e["title"], "chapo": e["badge"], "author": "Elouan Noël", "img": e["cover"], "date": e["date"], "_num": e["num"]}
                for e in INTRACOGITO_EDITIONS
            ],
            key=lambda c: -_popularity_score(INTRACOGITO_STATS).get(c["_num"], 0),
        ),
    },
}

# (Le lien ARTICLES_BY_HREF <-> pages piliers se fait plus bas, dans la
# boucle PILIER_PAGES, une fois ces pages effectivement en ligne.)


def rubrique_page(slug, data):
    tabs = """<div class="rubrique-tabs">
      <a href="#" class="active" data-tab="latest" onclick="return switchRubriqueTab(this,'latest')">Latest</a>
      <a href="#" data-tab="popular" onclick="return switchRubriqueTab(this,'popular')">Popular</a>
    </div>"""
    subtopics_block = ""
    rubrique_breadcrumb = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {{"@type": "ListItem", "position": 1, "name": "Intracogito", "item": "{BASE_URL}/"}},
    {{"@type": "ListItem", "position": 2, "name": "{data['label']}", "item": "{BASE_URL}/{slug}.html"}}
  ]
}}
</script>"""
    real_cards = data.get("real_cards")
    if not real_cards:
        # Rubrique sans article publié : un simple message, aucune carte ni lien vide
        return f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(f"{data['label']} | Intracogito", data["desc"], f"{slug}.html", extra_jsonld=rubrique_breadcrumb)}
</head>
<body>

{topbar(active=slug)}
<main>

<div class="rubrique-head {slug}">
  <h1>{data['label']}</h1>
  <p>{data['desc']}</p>
</div>

<section class="sec rubrique-empty">
  <div class="wrap">
    <p class="rubrique-empty-label">Articles à venir</p>
    <p>Cette rubrique est en préparation. En attendant, retrouve les éditions Intracogito et les essais Cogito.</p>
    <a href="essais.html" class="hero-cta">Lire tous les articles →</a>
  </div>
</section>

</main>
{footer()}
{TOGGLE_SCRIPT}
</body>
</html>
"""
    # Nuage de sous-thèmes retiré (2026-10-30, demande Elouan) : la plupart des
    # tags ne menaient vers rien (href générique essais.html) ou redoublaient
    # les cartes déjà affichées plus bas. subtopics_block reste "" (voir plus haut).
    real_cards = data.get("real_cards")
    if real_cards and all(c.get("date") for c in real_cards):
        real_cards = sorted(real_cards, key=lambda c: c["date"], reverse=True)  # les plus récents en premier
    if real_cards:
        def _card(c):
            return card(**{k: v for k, v in c.items() if k != "_num"})
        cards = "\n    ".join(_card(c) for c in real_cards)
        popular_cards = data.get("popular_cards")
        cards_popular = "\n    ".join(_card(c) for c in popular_cards) if popular_cards else cards
    else:
        real = data.get("real_card")
        first_card = card(**real) if real else card(None, badge=False)
        cards = "\n    ".join([first_card, card(None, badge=False), card(None, badge=False), card(None, badge=False)])
        cards_popular = cards
    return f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(
    f"{data['label']} | Intracogito",
    data["desc"],
    f"{slug}.html",
    extra_jsonld=rubrique_breadcrumb
)}
</head>
<body>

{topbar(active=slug)}
<main>

<div class="rubrique-head {slug}">
  <h1>{data['label']}</h1>
  <p>{data['desc']}</p>
</div>
{subtopics_block}
{tabs}

<section class="sec rubrique-articles" aria-labelledby="articles-title">
  <div class="wrap sec-head">
    <h2 class="sec-title" id="articles-title">Tous les articles</h2>
  </div>
  <div class="wrap card-grid" id="grid-latest">
    {cards}
  </div>
  <div class="wrap card-grid" id="grid-popular" style="display:none;">
    {cards_popular}
  </div>
</section>

</main>
{footer()}
{TOGGLE_SCRIPT}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# PAGE : essais/exemple-stoicisme.html (gabarit d'article)
# ---------------------------------------------------------------------------
article_jsonld = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Intracogito", "item": "https://intracogito.fr/"},
    {"@type": "ListItem", "position": 2, "name": "Essais", "item": "https://intracogito.fr/essais.html"},
    {"@type": "ListItem", "position": 3, "name": "Titre", "item": "https://intracogito.fr/essais/exemple-stoicisme.html"}
  ]
}
</script>"""

article_html = f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(
    "Gabarit d'essai | Intracogito",
    "Gabarit de page essai Intracogito : structure vide à remplir, pas un essai réel.",
    "essais/exemple-stoicisme.html",
    og_type="article",
    robots="noindex, follow",
    extra_jsonld=article_jsonld
)}
</head>
<body>

{topbar(prefix="../", on_hero=True)}
<main>

<section class="article-hero">
  <div class="article-hero-content">
    <h1>Titre</h1>
    <p class="chapo">Sous-titre</p>
  </div>
</section>
<p class="article-credit" style="color:var(--ink-muted); text-align:right; padding: .4rem var(--px);">Crédit image</p>

<div class="wrap article-meta-wrap">
  <div class="article-tags">
    <a class="article-tag" href="../essais.html">Rubrique</a>
    <a class="article-tag" href="../essais.html">Rubrique</a>
    <a class="article-tag" href="../essais.html">Rubrique</a>
  </div>
  <div class="article-author-row">
    <div class="article-author-avatar"><div class="ph-box"><span>Photo</span></div></div>
    <div>
      <div class="article-author-name">Auteur</div>
      <p class="article-author-bio">Bio courte de l'auteur, une phrase.</p>
    </div>
  </div>
  <div class="article-sub-meta">
    <span>Durée de lecture</span>
    <span>·</span>
    <span>Nombre de mots</span>
  </div>
</div>

<div class="wrap article-body">
  <p class="placeholder">[Gabarit d'exemple, ce texte est un emplacement de démonstration. Le contenu réel de chaque essai sera rédigé par Elouan, dans son univers et son style. Il montre juste la structure attendue : une image concrète pour ouvrir, un renversement, une chute courte et applicable, voir le guide de style « Entre les lignes ».]</p>
  <p>[Paragraphe 1, image ou exemple concret d'ouverture]</p>
  <p>[Paragraphe 2, le renversement : ce que la citation ou le concept ne dit pas au premier abord]</p>

  <div class="newsletter-insert">
    <h3>Rejoins la newsletter</h3>
    <p>Une édition par semaine, 4 à 5 citations commentées. Gratuit, désabonnement en un clic.</p>
    <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener" class="hero-cta">S'abonner →</a>
  </div>

  <p>[Paragraphe 3, la chute : l'idée à retenir, formulée court]</p>
</div>

<div class="article-related">
  <div class="wrap">
    <h2 class="sec-title">À lire aussi</h2>
    <div class="card-grid">
      {card("../essais.html", badge=False)}
      {card("../essais.html", badge=False)}
      {card("../essais.html", badge=False)}
    </div>
  </div>
</div>

</main>
{footer(prefix="../")}
{TOGGLE_SCRIPT}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# ESSAIS RÉELS — repris de l'export Substack (dossier "posts" fourni par Elouan),
# nettoyés (figures simplifiées, scripts/boutons substack retirés). Images
# hébergées directement sur le CDN Substack d'Elouan (ses propres fichiers).
# ---------------------------------------------------------------------------

COGITO_001_BODY = """<p>J’aime beaucoup l’idée de destinée. Pas au sens déterministe, pas une trajectoire figée qui dirait : “Tu finiras comme ça, quoi qu’il arrive.”</p><p>Mais plutôt au sens d’une direction. L’idée qu’il existerait, quelque part, une version plus accomplie de moi-même. Une ligne idéale vers laquelle je pourrais tendre. Non pas écrite d’avance, mais potentielle.</p><p>L’exercice n’est pas de démontrer que cette croyance est vraie mais simplement que cette perspective peut être utile. Et c’est peut-être suffisant.</p><p>Cet essai a pour but d’exposer une réflexion personnelle qui m’a permis de cadrer la notion d’identité et de la relier à celle de sens et de ce vers quoi l’on aspire.</p><p>J’en présenterai d’abord les présupposés et les fondements théoriques, avant d’en proposer une analogie mathématique pour clarifier mon idée. Je mettrai enfin ce raisonnement en perspective avec la pensée d’Aristote, dont le concept de puissance vient éclairer ce raisonnement.</p><hr/><h2><strong>Ce que cela suppose</strong></h2><p>Ce cadre repose sur un présupposé fort : l’existence humaine ne serait pas neutre. Elle serait orientée Il y aurait en chacun de nous des puissances, des dispositions, des inclinations profondes, et vivre consisterait à les actualiser.</p><p>On peut rejeter cette hypothèse et considérer que la vie n’a pas de direction intrinsèque, que le sens se construit arbitrairement, ou qu’il n’y en a pas.</p><p>Mais si l’on accepte, ne serait-ce qu’à titre heuristique, l’idée que nous portons en nous une forme plus accomplie de nous-mêmes, alors la manière de vivre change.</p><p>La question devient : comment s’en rapprocher ?</p><figure><img alt="Thomas Cole, The Voyage of Life: Manhood (1842)" loading="lazy" width="900" height="592" src="../assets/img/cogito-001-fig1-voyage-of-life.webp"/><figcaption>Thomas Cole, The Voyage of Life: Manhood (1842)</figcaption></figure><hr/><h2><strong>L’itération comme chemin</strong></h2><p>Un vélo ne tient en équilibre que lorsqu’il est en mouvement ; à l’arrêt, il tombe.  C’est la “vélo”-cité qui crée la stabilité. Peut-être que la vie fonctionne de la même manière. </p><p>On cherche parfois à comprendre qui l’on est avant d’agir, à clarifier sa direction avant de commencer. Mais l’équilibre ne se trouve pas dans l’immobilité. C’est dans le mouvement que quelque chose se révèle. En expérimentant, en itérant, certaines choses ne prennent pas, d’autres accrochent, et quelques-unes finissent par s’imposer. </p><p>À force d’itérations, une cohérence apparaît. On ne découvre pas son identité d’un coup à mon sens ; on l’approche progressivement, en avançant. C’est dans l’exécution que le sens commence à se dessiner.</p><hr/><h2><strong>De l’élan à l’identité</strong></h2><p>Une fois que l’on admet que le mouvement et l’itération constituent un bon moyen de découvrir ce à quoi l’on aspire réellement, il devient possible de disséquer les phases de nos comportements. J’aime distinguer quatre étapes qui permettent de comprendre comment une activité passe, ou non, du statut d’essai à celui de dimension identitaire : </p><hr/><blockquote><p><strong>1 - Motivation    2- Discipline      3- Habitude     4- Identité</strong></p></blockquote><hr/><p><strong>Motivation: </strong></p><p>Prenons l’exemple de la course à pied. Au départ, il y a souvent un élan. Une vidéo inspirante, un ami, un objectif précis, un marathon à préparer. La motivation joue son rôle : elle déclenche le mouvement. </p><p><strong>Discipline:</strong></p><p>Puis vient la discipline. On suit un plan, on s’entraîne même quand l’envie est absente, parce qu’un objectif est en vue. Tant que cet objectif structure l’effort, la pratique tient.</p><p><strong>Habitude:</strong></p><p>Mais une fois la course terminée, l’objectif externe disparaît. C’est ici que quelque chose se joue. Soit la pratique s’arrête, parce qu’elle n’était qu’un moyen en vue d’une fin ponctuelle. Soit elle s’installe. Elle devient habitude : on court sans se demander si l’on doit courir. L’effort est intégré au rythme de vie.</p><p><strong>Identité</strong></p><p>Et parfois, pour certains, une étape supplémentaire est franchie. La course cesse d’être une activité parmi d’autres et devient une composante de l’identité. Cela devient évident et l’on se dit “je suis un coureur”. La pratique devient structurante ; elle organise le temps, les priorités, l’image de soi. </p><p>Toutes les itérations ne vont pas jusque-là, et ce n’est pas un échec. Mais lorsqu’une activité atteint ce niveau d’intégration, elle devient un terme stable dans l’équation personnelle. C’est à partir de là qu’une l’analogie mathématique peut nous aider à mettre ce cadre en image. </p><hr/><h2><strong>Le développement limité de notre vie</strong></h2><p>En mathématiques, un développement limité permet d’approximer une fonction complexe. </p><p>L’image importante à saisir c’est qu’une fonction a une courbe, comme la fonction exponentielle ci-dessous, et que plus un développement limité a d’ordres, plus la ligne bleue épouse la courbe de la fonction que l’on estime.</p><figure><img alt="Développement limité d'une fonction exponentielle par ordres successifs (illustration mathématique)" loading="lazy" width="900" height="625" src="../assets/img/cogito-001-fig2-developpement-limite.webp"/></figure><p>Ainsi, chaque nouvel ordre améliore l’approximation.</p><p>Peut-être que vivre, c’est faire la même chose avec soi-même. La “courbe idéale” n’est pas donnée d’un coup mais chacune de nos itérations correspond à un essai pour l’approcher progressivement.</p><p>Les ordres mathématiques deviennent nos piliers identitaires. Une fois que l’on en a trouvé un, on itère pour en ajouter un nouveau. On approxime notre vie idéale en ajoutant des dimensions identitaires :</p><p>Je suis père. Et…<br/>Je suis chercheur. Et…<br/>Je suis croyant. Et…<br/>Je suis un coureur.</p><p>Chaque fois qu’une dimension devient intégrée, elle affine la trajectoire.</p><p>A l’inverse, chaque fois qu’une tentative échoue à dépasser la discipline, elle nous renseigne aussi : ce n’est peut-être pas constitutif de qui l’on est. Ainsi, l’identité devient une série d’approximations successives.</p><hr/><h2><strong>Aristote et le concept de puissance</strong></h2><p>L’idée selon laquelle l’existence humaine serait orientée n’est pas nouvelle. Chez Aristote, on trouve une distinction fondamentale entre puissance (<em>dunamis</em>) et acte (<em>energeia</em>). Une chose n’est pas seulement ce qu’elle est actuellement ; elle est aussi ce qu’elle peut devenir. Le gland porte en puissance le chêne. L’actualisation de cette puissance constitue son accomplissement.</p><p>Transposée à l’existence humaine, cette idée implique que nous portons en nous des dispositions, des formes possibles, qui ne demandent qu’à être réalisées. La vie ne serait pas une simple succession d’événements contingents, mais un processus d’actualisation progressive.</p><figure><img alt="L’École d’Athènes, Raphaël (1510): Platon et Aristote entourés de philosophes antiques" loading="lazy" width="900" height="496" src="../assets/img/cogito-001-fig3-ecole-athenes.webp"/><figcaption>L’École d’Athènes, Raphaël (1510): Platon et Aristote entourés de philosophes antiques</figcaption></figure><p>Cette perspective repose sur une anthropologie exigeante : elle suppose que l’homme a une nature, et que cette nature contient une orientation. On peut contester ce présupposé. Mais il offre une cohérence conceptuelle à l’intuition développée ici : vivre, ce n’est pas inventer arbitrairement son identité, c’est découvrir par l’expérience ce que l’on porte en puissance.</p><hr/><h2><strong>Conclusion</strong></h2><p>Ce modèle n’a pas vocation à exclure les autres. Au contraire. Avoir plusieurs modèles de pensée permet de prendre de la hauteur sur sa propre existence.</p><p>Celui-ci est simplement une proposition : considérer que l’on porte en soi une ligne idéale, et que vivre consiste à s’en rapprocher par itérations successives. Si ce modèle t’aide à clarifier ne serait-ce qu’un peu qui tu es, ce vers quoi tu tends, alors il aura rempli sa fonction.</p><p>A bientôt pour de nouvelles réflexions, </p><p>Elouan</p>"""

INTRACOGITO_66_BODY = """<p>✹ L’édition d’aujourd’hui <em>d’Intracogito</em> propose des réflexions sur l’héritage entendu comme ce que l’on laisse au monde après notre passage.</p><p><strong>Réflexion № 01 :</strong></p><blockquote><p>Une civilisation se mesure à ce qu’elle pense devoir à ses morts.</p><p><strong>Hannah Arendt</strong></p></blockquote><p><em>~ Entre les lignes :</em></p><blockquote><p>Chaque mot qu’on prononce, chaque loi, chaque route a été façonné par des gens qui ne sont plus là. Une société qui se sent redevable envers ses morts (garde ses mémoires, entretient ses cimetières, refuse d’oublier) reconnaît qu’elle n’est pas née d’elle-même. Une société qui, elle, ne pense rien devoir à son passé n’a alors aucune raison de laisser quoi que ce soit aux suivants.</p></blockquote><hr/><p><strong>Réflexion № 02 :</strong></p><blockquote><p>Ne détruis jamais une clôture avant d’avoir compris pourquoi elle a été construite. Elle retient peut-être les loups dont tu ignores l’existence.</p><p><strong>G. K. Chesterton</strong></p></blockquote><p><em>~ Entre les lignes :</em></p><blockquote><p>Faire table rase est un réflexe de jeunesse : s’indigner contre des règles ou des institutions d’un autre temps nourrit l’élan d’innovation. Mais le temps est un bon filtre. À l’image des mythes qui survivent aux empires, ce qui dure a souvent survécu parce qu’il répondait à quelque chose. Durer ne légitime rien mais doit inciter à une forme d’humilité avant de démolir.</p></blockquote><hr/><p><strong>Réflexion № 03 :</strong></p><blockquote><p>Chaque génération doit, dans une relative opacité, découvrir sa mission, la remplir ou la trahir.</p><p>Frantz Fanon</p></blockquote><p><em>~ Entre les lignes :</em></p><blockquote><p>Personne ne remet de feuille de route à une génération. Les enfants de l’après-guerre avaient une mission lisible : reconstruire. Aujourd’hui, c’est beaucoup plus difficile, il n’y a que des tendances, des signaux faibles. Le devoir devient alors de déchiffrer ce flou. Ensuite, on se construit en alignement avec cet héritage, ou bien contre lui.</p></blockquote><hr/><p><strong>Réflexion № 04 :</strong></p><blockquote><p>Ce que tu laisses derrière toi n’est pas ce qui est gravé dans le marbre. C’est ce qui est tissé dans la vie des autres.</p><p><strong>Périclès</strong></p></blockquote><p><em>~ Entre les lignes :</em></p><blockquote><p>Une belle maison, une carrière réussie : tout ça se vend, se partage, s’abîme. Ce qui traverse vraiment le temps est immatériel : un souvenir, un échange, une façon d’aimer qu’on retrouve chez ses enfants. Ces traces se dégradent moins vite. Et elles pèsent lourd : elles transmettent de l’espoir et une énergie particulière.</p></blockquote>"""

COGITO_002_BODY = """<h2>Une question mal posée</h2>
<p>Il y a 5 ans, j’ai eu une discussion avec une amie qui venait de courir un marathon. À cette époque, ayant moi-même envie d’en courir un, je lui ai demandé, assez naïvement, comment elle avait vécu la course, si “elle n’avait pas trop souffert”.</p>
<p>Elle m’a répondu que cette question ne s’était pas posée. Elle courait à la mémoire d’un proche perdu récemment. Dans ce contexte, la souffrance n’était pas absente, mais elle était devenue secondaire.</p>
<p>Ce moment a été un premier déclic. Il m’a fait réaliser qu’il existe des situations difficiles dans lesquelles la souffrance n’est plus un problème en soi. À partir de ce constat, la perception qu’on en a change complètement.</p>
<p>L’objectif de cet essai est de revenir sur cette intuition : comprendre ce que l’on met derrière la souffrance, et proposer une manière de la sublimer.</p>
<h2>Ce que cela suppose</h2>
<p>Le terme de souffrance est souvent utilisé de manière large, sans distinction claire entre la douleur physique, l’inconfort mental, la frustration ou le sentiment d’absurdité. Pourtant, ces dimensions ne recouvrent pas exactement la même réalité.</p>
<p>L’hypothèse qui guide cet essai est la suivante : ce qui rend la souffrance difficile à supporter n’est pas uniquement son intensité, mais la place qu’elle occupe dans notre existence, et la manière dont nous l’interprétons. Une même expérience peut être vécue comme insupportable ou comme nécessaire selon le cadre dans lequel elle s’inscrit.</p>
<p>Ce raisonnement s’appuie sur trois piliers que j’essaie d’articuler ensemble : la pensée de certains philosophes qui ont fait de la souffrance un objet central, un mécanisme neurobiologique qui explique pourquoi le sens agit concrètement sur la douleur, et ma propre expérience.</p>
<hr/>
<h2>L’homme qui tenait debout dans les camps</h2>
<p>Viktor Frankl, psychiatre autrichien, a survécu à quatre camps de concentration nazis : Auschwitz, Dachau, Kaufering, Türkheim. Ce qu’il y a observé n’est pas de l’ordre de la théorie, c’est une constatation arrachée à l’expérience la plus extrême qui soit.</p>
<figure><img alt="Victor Frankl (1905-1997)" loading="lazy" width="1100" height="407" src="../assets/img/cogito-002-fig1-victor-frankl.webp"/><figcaption>Victor Frankl (1905-1997)</figcaption></figure>
<p>Dans des conditions où tout est retiré, liberté, dignité, chaleur, nourriture, il observe que certains tiennent quand d’autres s’effondrent. Et ce qui les distingue n’est pas la force physique, ni même le hasard des conditions. C’est la capacité à maintenir une raison d’être.</p>
<p>Certains survivaient parce qu’ils pensaient à retrouver un proche. D’autres parce qu’ils portaient en eux une œuvre inachevée, un témoignage à rendre, une promesse à honorer. Frankl lui-même pensait à sa femme, dont il ne savait pas encore qu’elle était morte. Cette pensée l’a maintenu debout.</p>
<p>Son intuition centrale, qu’il développera ensuite dans Man’s Search for Meaning : on peut supporter presque n’importe quel comment si l’on a un pourquoi suffisamment fort. La souffrance ne disparaît pas, mais elle cesse d’être absurde dès lors qu’elle s’inscrit dans une direction. Elle n’est plus simplement subie : elle devient portée . Et ce déplacement change tout.</p>
<hr/>
<h2>Choisir sa souffrance</h2>
<p>Il y a une citation de Sahil Bloom que j’aime beaucoup et qui éclaire ce point de manière directe :</p>
<blockquote><p>Il est difficile de construire des relations profondes et sincères. Mais il est aussi difficile de rester en surface avec tout le monde. Il est difficile de bâtir le corps qu’on désire. Mais il est tout aussi difficile de le voir se détériorer faute d’usage. Il est difficile de créer une vie pleine de sens. Mais vivre sans but est une autre forme de souffrance. Choisis ta souffrance.</p></blockquote>
<p>Ce que cette citation met en lumière, c’est que la souffrance n’est pas une anomalie à corriger. Elle fait partie de la condition humaine. La question n’est donc pas comment l’éviter, mais laquelle choisir et pourquoi .</p>
<p>Une fois qu’on admet ça, la question n’est plus “comment souffrir le moins possible”, mais “est-ce que cette souffrance me sert à construire quelque chose ?” Est-ce qu’elle me rapproche d’une version de moi-même plus accomplie, d’une vie qui correspond davantage à qui je suis, à ce vers quoi je tends ?</p>
<p>Si l’on croit qu’il existe en chacun de nous une ligne idéale à approcher par itérations, alors la souffrance orientée vers cette ligne n’est pas un problème. C’est un passage obligé.</p>
<hr/>
<h2>Quand la douleur devient un carburant</h2>
<p>Ce cadre ne repose pas uniquement sur une intuition philosophique. Il trouve un ancrage neurobiologique dans le fonctionnement du circuit de la récompense.</p>
<p>La dopamine oriente nos comportements en fonction des bénéfices anticipés . Elle ne s’active pas seulement lorsque le plaisir est obtenu, mais surtout lorsqu’il est attendu. Un effort inscrit dans une trajectoire claire : s’entraîner, construire une relation, poursuivre un projet, est perçu par le cerveau comme un chemin vers une récompense. Ce mécanisme rend la douleur, physique ou psychologique, beaucoup plus tolérable. Elle est portée par quelque chose de plus grand qu’elle.</p>
<p>À l’inverse, lorsque la souffrance n’est reliée à aucune finalité, il se produit quelque chose de plus lourd : non seulement la douleur est là, mais la dopamine chute, et avec elle arrive la frustration, le sentiment de manque, l’impression que rien ne vaut la peine. C’est une double peine. On ne souffre plus pour quelque chose : on souffre, et en plus on ressent l’absence de sens comme une douleur supplémentaire.</p>
<p>Ce n’est donc pas la présence de la souffrance qui détermine notre expérience. C’est sa place dans le circuit : comme passage vers un bien, ou comme impasse.</p>
<figure><img alt="Illustration simplifiée du circuit de la récompense" loading="lazy" width="1100" height="733" src="../assets/img/cogito-002-fig2-circuit-recompense.webp"/><figcaption>Illustration simplifiée du circuit de la récompense</figcaption></figure>
<hr/>
<h2>L’éternel insatisfait</h2>
<p>Il y a un danger dans ce raisonnement qu’il faut nommer clairement : celui de l’éternel insatisfait. Cette figure du développement personnel à outrance qui se dit chaque matin qu’il doit faire mieux, aller plus loin, retarder encore le plaisir au profit d’un futur hypothétique. Et qui finit par se demander, à cinquante ans : quand est-ce que je profite, au fond ?</p>
<p>Endurer pour quelque chose de futur est vertueux jusqu’à un certain point. Mais si ce point n’est jamais atteint, si la célébration est toujours remise à plus tard, alors on passe à côté de l’essentiel.</p>
<p>S’entraîner à fond, oui. Mais aussi apprendre à célébrer à fond : une course terminée, un projet livré, une promotion reçue. Passer du temps sans agenda avec les gens qu’on aime. Regarder derrière soi et laisser entrer la fierté. Ces phases ne sont pas des pauses dans la vie : elles en font partie. Elles justifient l’effort, elles lui donnent une saveur. Et cette logique de cycles est la seule qui soit vraiment viable sur le long terme.</p>
<hr/>
<h2>Ma relation personnelle à la souffrance</h2>
<p>Il y a quelques mois, j’ai couru un ultra-trail, une course de plus de 24 heures. Là où l’entraînement et la motivation ont leurs limites, et où quelque chose de plus fondamental prend le relais.</p>
<p>Dans ce type d’épreuve, une question revient inévitablement. Pourquoi je me fais autant de mal ? À quoi ça sert ? Je pourrais être chez moi. C’est une question honnête, et le corps la pose avec une insistance croissante.</p>
<p>Ce qui se passe à ce moment-là est intéressant : on ne peut plus simuler. Il n’y a plus de réponse de façade qui tienne. Les raisons superficielles s’évaporent face à la douleur réelle. Et il ne reste que le pourquoi profond, ce “mental” qu’on a ou qu’on n’a pas.</p>
<p>Dans mon cas, ce pourquoi avait plusieurs visages. Je courais avec mon meilleur ami et cette course était le point d’arrivée d’un an de préparation partagée, la preuve concrète d’une transformation qu’on avait faite ensemble. J’avais des proches sur le parcours qui m’assistaient et m’encourageaient et au fond de moi, je voulais les rendre fiers, inspirer à travers cet effort.</p>
<p>Ces raisons-là ont tenu. Pas parce qu’elles supprimaient la douleur, mais parce qu’elles lui donnaient un sens. Et c’est exactement ce que Frankl avait observé dans les camps, à une échelle infiniment plus grave : le pourquoi change l’expérience du comment . Si on est aligné avec ses raisons profondes, la souffrance devient au service de quelque chose. Et il y a dans cette dynamique quelque chose de presque noble.</p>
<hr/>
<h2>Sisyphe et la question du sens</h2>
<figure><img alt="Illustration de Sisyphe accomplissant son supplice" loading="lazy" width="1100" height="567" src="../assets/img/cogito-002-fig3-sisyphe.webp"/><figcaption>Illustration de Sisyphe accomplissant son supplice</figcaption></figure>
<p>Albert Camus part d’un constat que je partage : ce qui rend la souffrance vraiment insupportable, ce n’est pas son intensité. C’est son absurdité. La question à quoi bon ?, sans réponse, est plus difficile à vivre que la douleur elle-même.</p>
<p>Mais à partir de là, Camus tire une conclusion différente. Pour lui, le monde est fondamentalement absurde, il n’existe pas de sens inscrit dans les choses, pas de direction naturelle de l’existence. Face à cette absurdité, il propose non pas de se leurrer, mais de se révolter. Accepter l’absurde lucidement, refuser le suicide philosophique qui consiste à inventer un sens artificiel, et vivre malgré, intensément, pleinement, sans illusion. Sisyphe pousse son rocher infiniment et Camus nous demande de l’imaginer heureux.</p>
<p>Là où Camus refuse de donner du sens parce que le monde n’en offre pas, je pense qu’on peut choisir d’en construire un volontairement, non pas parce que c’est vrai au sens objectif, mais parce que c’est utile, voire nécessaire. Ce n’est pas de la naïveté. C’est une croyance utile.</p>
<p>Et cet essai est précisément une tentative de justifier pourquoi : inscrire ses épreuves dans une quête, celle de qui l’on est, de ce vers quoi l’on tend, de cette ligne idéale dont je parlais dans <a href="../essais/la-quete-de-notre-destinee.html">le premier Cogito</a>, c’est ce qui transforme la souffrance en carburant plutôt qu’en impasse.</p>
<hr/>
<h2>Le retour du héros</h2>
<p>Toute l’histoire de l’humanité raconte la même chose sous des formes différentes. L’Odyssée, les grands récits mythologiques, les films qui nous marquent, suivent tous la même structure. Un héros part, traverse des épreuves, affronte des monstres, perd parfois, doute, tient quand même, et finit par rentrer transformé.</p>
<p>Ce qui rend la fin belle, ce n’est pas l’arrivée en elle-même. C’est le chemin qu’il a fallu emprunter pour y arriver. Sans le cyclope, sans Charybde et Scylla, sans les années de mer et de tempête, le retour d’Ulysse à Ithaque ne signifie rien.</p>
<figure><img alt="Ulysse attaché au mât pour résister aux sirènes." loading="lazy" width="1100" height="733" src="../assets/img/cogito-002-fig4-ulysse-sirenes.webp"/><figcaption>Ulysse attaché au mât pour résister aux sirènes.</figcaption></figure>
<p>Je crois que chaque existence fonctionne de la même manière. On ne peut être fier de quelque chose qui ne nous a rien coûté. La victoire n’a de saveur que parce qu’il y a eu une difficulté à vaincre. La fierté n’existe que parce qu’il y a eu un moment où l’abandon était possible et qu’on a choisi de continuer.</p>
<p>La souffrance est inévitable. Ce n’est pas une opinion c’est un constat. A partir de là, on peut choisir par moment quelle souffrance endurer et pourquoi.</p>
<p>Lorsqu’elle s’inscrit dans une quête, celle de notre propre Ithaque, elle cesse d’être un obstacle. Elle devient la matière même de l’histoire qu’on est en train d’écrire. Mon amie qui courait ce marathon n’avait pas aboli la souffrance. Elle lui avait simplement donné un nom. Et ce nom avait tout changé.</p>
<p>À bientôt pour de nouvelles réflexions</p>
<p>Elouan</p>"""

COGITO_003_BODY = """<h2>Introduction</h2>
<p>Il y a des citations philosophiques si célèbres qu’elles finissent par se charger d’un sens bien plus étroit que celui qu’elles portaient. Celle-ci en est l’exemple parfait.</p>
<blockquote><p>« Le cœur a ses raisons que la raison ne connaît point. »</p><p><strong>Pascal</strong></p></blockquote>
<p>On y voit généralement un appel à l’amour, une permission de ne pas réfléchir. Mais Pascal, mathématicien, ne parlait pas d’amour mais de foi religieuse. Il a voulu mettre en avant quelque chose de plus fondamental : l’idée que certaines vérités se ressentent avant de se démontrer. Qu’elles sont premières .</p>
<p>C’est cette forme “d’intuition” que j’ai envie de réhabiliter aujourd’hui, non pas comme un don mystérieux réservé à quelques-uns, mais comme quelque chose que l’on peut apprendre à écouter. Et avec elle, une question pratique : comment créer les conditions pour que cette intuition apparaisse ?</p>
<h2>La proposition de Pascal</h2>
<p>Pour comprendre Pascal, il faut comprendre qui il était. C’était un mathématicien qui a posé les bases du calcul des probabilités au XVIIe siècle. Un homme qui pensait en termes de démonstration, de preuve, de structure.</p>
<p>Et c’est justement parce qu’il était mathématicien qu’il a compris une chose que beaucoup refusent d’admettre : tout raisonnement repose sur des fondations qui, elles, ne se démontrent pas.</p>
<p>En mathématiques, on accepte comme évident que deux droites parallèles ne se croiseront jamais. Ce n’est pas démontré, c’est posé. C’est ce que l’on nomme un “axiome”. Et c’est sur ces piliers non démontrables que repose toute la logique mathématique.</p>
<figure><img alt="Schéma illustrant un axiome en mathématiques" loading="lazy" width="1100" height="513" src="../assets/img/cogito-003-fig1-axiome-mathematiques.webp"/></figure>
<p>Pascal dans sa citation dit la même chose de la foi religieuse : elle est cet axiome. On ne peut pas la démontrer et c’est précisément pour ça qu’elle précède la raison. La raison ne fait que confirmer, après coup, ce que le cœur sait déjà. Ainsi, il formule :</p>
<blockquote><p>« Les principes se sentent, les propositions se concluent. »</p></blockquote>
<p>Appliqué à l’amour, puisque c’est ainsi qu’on entend le plus souvent cette phrase, ce raisonnement met en avant que l’on tombe amoureux d’abord.</p>
<p>Ensuite, on cherche à se le rationaliser : ses yeux, son humour, sa façon d’être. Mais ce ne sont pas ces qualités qui causent l’amour. La preuve est simple : si on les énumère à quelqu’un d’autre, cette personne ne tombera pas amoureuse. On ne tombe pas amoureux de qualités. On tombe amoureux de quelque chose de premier et la raison arrive après, pour habiller ce que le cœur savait déjà.</p>
<hr/>
<h2>Le piège de l’intuition</h2>
<p>Mais voilà où ça devient délicat.</p>
<p>Si les vérités du cœur sont des intuitions premières, on pourrait en déduire qu’elles sont toujours immédiatement perceptibles. Que si ta vocation existe, elle s’impose. Que si ce n’est pas évident, c’est qu’elle existe pas.</p>
<p>On imagine tous cet enfant qui sait à huit ans qu’il sera pilote de chasse. Tout est tracé, clair, intuitif. Il ne reste plus qu’à travailler. Et il y a quelque chose d’attrayant dans cette image, un confort, une simplicité que beaucoup envient à l’aune d’une société vidée de sens et de direction.</p>
<figure><img alt="Le Petit Prince, Mark Osborne (2015), d'après Antoine de Saint-Exupéry" loading="lazy" width="960" height="527" src="../assets/img/cogito-003-fig2-petit-prince.webp"/><figcaption>Le Petit Prince, Mark Osborne (2015), d'après Antoine de Saint-Exupéry</figcaption></figure>
<p>La plupart des gens ne sont pas cet enfant. Et pour eux, le raisonnement devient : si ce n’est pas évident, c’est peut-être que ça n’existe pas. Si je ne suis pas passionné d’un sujet ou éperdument amoureux au premier regard alors c’est que ce n’est pas la bonne passion ou la bonne personne.</p>
<p>C’est à mon sens un raisonnement faux et potentiellement dangereux.</p>
<hr/>
<h2>L’intuition en tant que perspective</h2>
<p>A titre personnel, l’exemple de ma pratique sportive illustre bien l’idée d’intuition en tant que perpective.</p>
<p>Voici les sports que j’ai pratiqués dans différents clubs au fil des années : le kayak, le roller, le surf, le VTT, l’athlétisme, la course à pied, le street workout. Ces activités me sont souvent apparues comme variées, sans logique commune apparente.</p>
<p>Avec le recul et une nouvelle perspective, j’ai réalisé récemment qu’un dénominateur commun existait. La nature. Chaque pratique est reliée à un lieu, un élément ou un espace extérieur.</p>
<p>Ce n’est pas que la vérité était absente. C’est qu’il fallait trouver le bon angle pour la voir. A mon sens, si l’intuition n’est pas toujours donnée d’emblée, notre chemin éclairera toujours nos décisions prisent avec le coeur.</p>
<hr/>
<h2>Santiago et le trésor</h2>
<p>Dans L’Alchimiste de Paulo Coelho, un jeune berger andalou nommé Santiago rêve d’un trésor caché au pied des Pyramides d’Égypte. Il quitte tout. Il traverse l’Espagne, puis l’Afrique du Nord, apprend à lire les signes du désert, rencontre des sages, surmonte des épreuves intérieures autant qu’extérieures.</p>
<p>Au bout du voyage, il découvre que le trésor se trouvait là où il avait dormi la première nuit : dans une vieille église en ruines, en Espagne, à des milliers de kilomètres de là.</p>
<figure><img alt="L'Alchimiste, de Paulo Coelho" loading="lazy" width="880" height="346" src="../assets/img/cogito-003-fig3-alchimiste-coelho.webp"/><figcaption>L'Alchimiste, de Paulo Coelho</figcaption></figure>
<p>Ce n’est pas une histoire sur l’inutilité du voyage. C’est l’inverse. Sans la traversée du désert, sans chaque étape arrachée, Santiago n’aurait jamais eu la perspective nécessaire pour voir ce qui avait toujours été là. Le voyage n’était pas un détour. C’était la condition de la révélation.</p>
<p>Les intuitions profondes fonctionnent parfois de la même façon. Elles sont là. Mais elles attendent qu’on ait fait suffisamment de chemin pour les reconnaître.</p>
<p>Je n’entends pas le terme '“chemin” ici comme une période nécessairement longue. On l’associe souvent à l’âge ou l’expérience, mais on peut avoir 60 ans et moins d’intuition qu’un jeune de 30 ans qui a vécu et agit en conscience en décidant d’affronter ses grands questionnements.</p>
<blockquote><p>Tu ne pourras jamais fuir ton cœur. Alors autant écouter ce qu’il a à te dire</p><p><strong>Paulo Coelho, L’alchimiste (1988)</strong></p></blockquote>
<hr/>
<h2>Ce que l’intuition mérite</h2>
<p>Alors que faire quand rien n’est évident ?</p>
<p>D’abord, ne pas conclure trop vite que l’on a pas d’instinct. L’absence d’intuition ne veut pas dire absence de vérité, cela veut dire qu’on n’a peut-être pas encore la bonne perspective.</p>
<p>Pour y accéder, j’ai personnellement une philosophie d’itérations que j’ai développée dans mon premier essai : <a href="../essais/la-quete-de-notre-destinee.html">Cogito #001</a> . Je suis persuadé que l’action et l’inertie nous éclaire sur ce que l’on veut et qui on est.</p>
<p>Ainsi, certaines vérités dites '“du coeur” se sentent avant de se comprendre. Et les ignorer parce qu’elles ne s’expriment pas en langage rationnel, c’est passer à côté de quelque chose d’à mon sens essentiel.</p>
<p>Qui sur son lit de mort regrette d’avoir trop écouté son intuition ?</p>
<p>Alors peut-être qu’il est temps de lui redonner sa force. Travailler sur soi pour qu’elle nous soit audible plus souvent et avoir le courage de l’écouter quand on l’entend.</p>
<p>À bientôt pour de nouvelles réflexions</p>
<p>Elouan</p>"""

COGITO_004_BODY = """<h2>Introduction</h2>
<p>Il y a des idées qui ne s’imposent pas d’un coup. Elles reviennent, sous des formes différentes, à des moments différents.</p>
<p>La première fois que j’ai été confronté au bouddhisme, c’était à travers des échanges avec mon père, dans une période marquée par une épreuve personnelle. Ce qui m’a frappé, ce n’était pas la doctrine : c’était la manière dont cette philosophie semblait offrir une façon différente d’habiter la souffrance. Presque apaisée.</p>
<p>Quelques années plus tard, en Thaïlande, j’ai passé une soirée avec un moine bouddhiste à qui j’ai pu poser toutes mes questions. Ce n’était plus une idée abstraite, mais une manière de vivre incarnée, choisie, cohérente.</p>
<p>Enfin, au Népal, j’ai vécu un mois dans une famille bouddhiste. L’enseignement que j’ai tiré n’était pas dans un discours ou une théorie mais dans des moments de vie.</p>
<p>À chaque fois, le même constat : cette philosophie semblait fonctionner pour ceux qui la vivaient .</p>
<p>C’est cette observation qui est au cœur de cet essai. Le bouddhisme s’organise autour de quatre nobles vérités. Les trois premières sont un diagnostic : la souffrance existe, elle a une origine, elle peut cesser. La quatrième est différente. On l’appelle “la vérité du chemin”. Et c’est cette vérité qui, à titre personnel, m’a le plus marqué et que je souhaite mettre en avant aujourd’hui.</p>
<hr/>
<h2>Les quatre nobles vérités : un diagnostic</h2>
<p>Le bouddhisme pose d’abord un constat que peu de traditions osent formuler aussi directement.</p>
<p>La première noble vérité, dukkha, affirme que l’existence est structurellement marquée par une forme d’insatisfaction. Non pas une souffrance intense au sens dramatique, mais un inconfort diffus, inhérent au fait que rien ne dure.</p>
<p>La deuxième en identifie l’origine : le désir et l’attachement, tanhā . Nous cherchons à fixer ce qui est, par nature, instable : des situations, des relations, des identités.</p>
<p>La troisième affirme qu’une sortie est possible. L’insatisfaction n’est pas une fatalité.</p>
<p>Et la quatrième propose un chemin, le Noble Sentier Octuple qui est fait de huit dimensions : vision juste, intention juste, parole juste, action juste, moyen d’existence juste, effort juste, pleine conscience, concentration.</p>
<p>Cette quatrième vérité est d’une nature différente. Elle ne décrit pas le monde. Elle propose une manière de le traverser. Et elle exige quelque chose que les trois premières n’exigent pas : qu’on la parcoure soi-même.</p>
<figure><img alt="Schéma des quatre nobles vérités du bouddhisme" loading="lazy" width="1100" height="550" src="../assets/img/cogito-004-fig1-quatre-nobles-verites.webp"/></figure>
<hr/>
<h2>Bouddha n’est pas un modèle : il est une preuve</h2>
<p>C’est en Thaïlande que j’ai compris quelque chose qui m’a profondément marqué.</p>
<p>En discutant avec un moine durant une soirée où l’on était coincé dans une auberge suite à un épisode de pluie importante, j’ai pu lui ai posé toutes les questions possibles.</p>
<p>J’avais en particulier envie de comprendre pourquoi on m’a toujours dit que le bouddhisme était une philosophie et pas une religion mais, qu’en deux jours ici, j’ai visité énormément de temples ou tout le monde “priait” Bouddha.</p>
<p>Sa réponse a été simple. Il m’a expliqué que ceux qui prient ne sont pas dans une posture de demande. Ils ne cherchent pas à fléchir une volonté divine ou à modifier le cours des événements. Ils demandent la force à un être éclairé qui a lui-même parcouru son chemin, d’avoir la lucidité de trouver le leur.</p>
<p>Cette distinction m’a beaucoup frappé. Et elle rejoint une conviction que j’ai développée dans mon essai <a href="../essais/la-quete-de-notre-destinee.html">Cogito #001 : La quête de notre destinée</a> . Notre chemin nous est propre. Il ne peut pas être délégué, ni imité, ni copié.</p>
<figure><img alt="Statue de Bouddha, Gandhâra" loading="lazy" width="1100" height="586" src="../assets/img/cogito-004-fig2-statue-bouddha.webp"/><figcaption>Statue de Bouddha, Gandhâra</figcaption></figure>
<h2>Le danger de la voie par défaut</h2>
<p>Cet enseignement a particulièrement résonné avec moi. Dans le cadre de mes études, une voie “par défaut” est clairement tracée pour tous les élèves. Tout pousse vers elle : les classements, les recruteurs, les alumni, la culture ambiante. Si on ne se pose pas activement la question “ est-ce que ce chemin me correspond vraiment ? ”, tout est structuré pour qu’on ne se la pose jamais. Cette pression sociale et ce conformisme sont puissants précisément parce qu’ils ne sont pas explicites. C’est le propre de la manipulation qui repose sur une “illusion de liberté” : personne ne t’obligera jamais à faire tel ou tel choix de carrière.</p>
<p>La prière bouddhiste, dans ce sens, est une pratique de lucidité. Permets-moi de comprendre ce à quoi j’aspire vraiment. Et non : donne-moi ce que je veux. Plutôt : donne-moi la clarté de savoir ce que je dois chercher.</p>
<p>Le Bouddha n’est pas un modèle à imiter. Il est la preuve qu’un chemin est possible. Et que ce chemin, chacun doit l’emprunter lui-même.</p>
<hr/>
<h2>Siddhartha : la sagesse comme expérience</h2>
<p>C’est dans Siddhartha de Hermann Hesse que cette idée prend peut-être sa forme la plus belle.</p>
<p>Le personnage ne trouve justement pas la sagesse en suivant Bouddhac. Il l’entend, il reconnaît sa grandeur, et il part dans la direction opposée. Il traverse l’excès, le plaisir, la richesse, puis l’ascèse la plus radicale. Avant, finalement, de trouver.</p>
<p>Une citation résume ce parcours :</p>
<blockquote><p>Comme il est bon d’avoir appris à ses dépens ce que l’on doit savoir.</p><p><strong>Herman Hesse, Siddhartha</strong></p></blockquote>
<p>Ce n’est pas de la résignation. C’est une reconnaissance : certaines choses ne peuvent pas être enseignées. Elles doivent être vécues.</p>
<figure><img alt="Couverture du livre Siddhartha de Hermann Hesse" loading="lazy" width="1100" height="550" src="../assets/img/cogito-004-fig3-siddhartha-hesse.webp"/><figcaption>Couverture du livre Siddhartha de Hermann Hesse</figcaption></figure>
<p>La tradition zen illustre cela différemment.</p>
<p>Un élève demande à un maître combien de temps il lui faudra pour atteindre la maîtrise. Le maître répond : “Dix ans.” L’élève insiste : “Et si je travaille deux fois plus ?” Le maître répond : “Alors vingt ans.”</p>
<p>La sagesse ne se force pas. Elle se construit. Dans le temps, dans l’expérience, dans ce qu’on accepte de traverser.</p>
<hr/>
<h2>Le mouvement comme nature profonde</h2>
<p>La vérité du chemin repose sur une transformation personnelle. Mais pour accepter de se transformer, il faut d’abord accepter deux choses que le bouddhisme pose comme fondamentales : anattā (non-soi) et anicca (impermanence).</p>
<p>Anattā affirme que ce que nous appelons “moi” n’est pas une entité stable. C’est un agrégat de sensations, de pensées, d’émotions en mouvement constant. Si on croit avoir une identité figée, marcher sur un chemin de transformation devient une menace. Anattā retourne cette logique : tu es déjà un processus en mouvement. Et anicca complète l’idée : rien ne dure. S’accrocher à ce qui change inévitablement, c’est précisément la source de la souffrance décrite par les trois premières vérités.</p>
<p>Cette idée a une résonance scientifique intéressante. Les neurosciences confirment qu’il n’existe pas de “soi central” dans le cerveau : le soi est une construction, un récit que le cerveau se raconte. Et les recherches sur la contagion émotionnelle montrent que nos états internes ne sont pas produits de manière isolée : ils sont en interaction constante avec ce qui nous entourent. Ce que le bouddhisme intuitionne depuis des siècles, la science commence à en décrire les mécanismes.</p>
<p>Concrètement, cela m’a conduit à accorder beaucoup plus d’importance à ce que je laisse entrer dans ma vie : les lieux où l’on passe du temps, les relations, les mots et l’énergie transmise dans nos discours. Si nous ne sommes pas imperméables, alors ce qui nous entoure participe de ce que nous devenons.</p>
<hr/>
<h2>Le piège du détachement</h2>
<p>Frédéric Lenoir, dans Petit traité de vie intérieure, met en avant une limite à cette philosophie que je trouve juste : le non-attachement, poussé jusqu’à son terme logique, peut conduire à une forme de retrait du monde. Bouddha recommande le non-attachement à tous les êtres vivants, y compris ceux qui nous sont les plus proches.</p>
<figure><img alt="Portrait de Frédéric Lenoir, auteur de Petit traité de vie intérieure" loading="lazy" width="1100" height="632" src="../assets/img/cogito-004-fig4-frederic-lenoir.webp"/><figcaption>Portrait de Frédéric Lenoir, auteur de Petit traité de vie intérieure</figcaption></figure>
<p>Lenoir, ayant passé beaucoup de temps dans l’Himalaya, a observé des moines ayant médité parfois vingt ou trente ans, mais qui ont pleuré à la mort de leur maître spirituel. Ils s’étaient profondément attachés à lui. Et il en tire une observation que je partage : l’être humain, pour s’épanouir pleinement, tisse naturellement des liens affectifs forts. L’amour et l’amitié, donnés et reçus, ne sont pas une faiblesse. Ils sont une condition de la vie intérieure.</p>
<p>Je comprends la logique du détachement pour les biens matériels mais je ne souhaite pas l’appliquer de manière absolue. S’attacher, c’est prendre un risque. C’est aussi la condition pour vivre des relations intenses.</p>
<p>Et c’est peut-être là l’enseignement le plus précieux : cette philosophie ne propose pas un modèle unique. Elle propose un chemin. À chacun de décider jusqu’où il va.</p>
<hr/>
<h2>Conclusion</h2>
<p>Le bouddhisme ne m’a pas apporté des réponses définitives.</p>
<p>Il m’a offert quelque chose de plus utile : des cadres. Pour penser l’impermanence sans en être paralysé. Pour distinguer un désir qui construit d’un attachement qui fige. Pour comprendre que la sagesse n’est pas une destination, mais une manière de marcher.</p>
<p>À bientôt pour de nouvelles réflexions</p>
<p>Elouan</p>
<p>PS : En creusant le sujet, je suis tombé sur une vidéo assez intrigante sur les cas de réincarnation documentées. Je vous mets le lien si ça vous intéresse.</p>
<p><a href="https://www.youtube.com/watch?v=WCMZFgDiE0k&t=75s" target="_blank" rel="noopener">RÉINCARNATION : Ces Enfants se souviennent de leur Vie Précédente !</a></p>"""

COGITO_005_BODY = """<p>Il y a une chose qui m’a toujours frappé dans les longues courses d’endurance, c’est à quel point, à un moment donné, le corps ne suit plus seul.</p>
<p>Sur une de mes courses dont j’ai parlé dans <a href="../essais/la-matiere-premiere-du-heros.html">Cogito #002</a>, il y a eu des kilomètres où quelque chose d’autre que les jambes courait. La conviction que l’effort avait un sens, que des personnes m’attendaient plus loin sur le parcours, que cette course était l’aboutissement de quelque chose de plus grand qu’elle. Tout cela a rendu mon corps capable d’aller à des endroits qu’il n’aurait pas atteints seul. Des endroits que je ne pensais pas pouvoir atteindre.</p>
<p>Dernièrement, j’ai pris le départ d’un trail en montagne avec une blessure au genou droit encore récente. Beaucoup d’appréhension. Beaucoup de craintes. Mon discours intérieur était centré autour d’une seule peur : aggraver la blessure, surtout en descente. Il ne faut pas que je force. Abandonner reste une option. Fais attention au genou droit.</p>
<p>J’ai abandonné. Mais pas à cause du genou droit. À cause du genou gauche, celui qui n’avait rien.</p>
<p>Je ne dis pas que j’ai provoqué cette blessure par la pensée. Mais la coïncidence m’a fait réfléchir. Quel aurait été le scénario si j’avais abordé cette course différemment, sans cette peur comme boussole intérieure ?</p>
<p>C’est l’idée que j’ai envie d’explorer dans cet essai. À quel point notre vie intérieure : nos pensées, nos convictions, notre rapport à nous-mêmes façonne notre corps ? Et à l’inverse, dans quelle mesure notre état physiologique produit-il notre philosophie ? Que nous apprend la vie des philosophes sur leur philosophie ? Et quelle est, en définitive, la posture la plus utile pour mieux vivre ?</p>
<hr/>
<h2>Un postulat admis, rarement intériorisé</h2>
<p>L’idée que le corps et l’esprit sont liés n’est pas controversée. Elle est même, à bien y regarder, la position la plus ancienne. Le problème n’est donc pas cognitif. Presque tout le monde admet que l’état du corps influence la pensée, que le manque de sommeil altère le jugement, que l’alimentation agit sur l’humeur, que le sport libère.</p>
<figure><img alt="La création du monde, Michel Ange" loading="lazy" width="1024" height="532" src="../assets/img/cogito-005-fig1-creation-michel-ange.webp"/><figcaption>La création du monde, Michel Ange</figcaption></figure>
<p>Et pourtant.</p>
<p>On estime que 30 à 40 % de la population des pays industrialisés souffre de manque de sommeil chronique. La part d’aliments ultra-transformés dans notre alimentation quotidienne n’a jamais été aussi haute. Ces réalités ne semblent pas vraiment nous inquiéter sur la qualité de la pensée que nous développons.</p>
<p>Nous savons que le corps et l’esprit sont liés. Nous n’en tirons que rarement les conséquences.</p>
<hr/>
<h2>Platon, l’homme aux larges épaules</h2>
<figure><img alt="Les lutteurs, sculpture romaine représentant 2 pancratiastes" loading="lazy" width="1100" height="550" src="../assets/img/cogito-005-fig2-les-lutteurs.webp"/><figcaption>Les lutteurs, sculpture romaine représentant 2 pancratiastes</figcaption></figure>
<p>Le mot “Platon” vient du grec platos : le large, le costaud. Une des questions est de savoir si le surnom est une métaphore de la grandeur de l’esprit ou un constat physique. Les deux sont peut-être vrais. Platon pratiquait le pancrace, l’ancêtre du MMA, un sport de combat complet qui mêlait lutte et frappe.</p>
<p>Il y a dans cette image quelque chose qui dérange notre vision moderne du “philosophe”. Le philosophe athlète, qui plus est dans un sport plutôt violent, n’est pas ce à quoi on nous a habitués. Durant l’Antiquité, c’était la norme.</p>
<p>Les Grecs ne se posaient pas la question de l’articulation entre corps et esprit parce que cette question, pour eux, ne se posait tout simplement pas. Mathema signifiait la connaissance en général. Un philosophe était mathématicien, rhéteur, parfois homme politique, souvent sportif. La sectorisation avec le penseur pâle d’un côté, l’athlète de l’autre, est une dissociation moderne. Et comme chaque changement, il a des avantages, et un coût.</p>
<p>Ce coût, c’est la perte d’une certaine approche holistique. En apprenant à spécialiser et à compartimenter, nous avons parfois oublié que la discipline intellectuelle et la discipline physique ne sont pas deux pratiques parallèles : elles se nourrissent l’une l’autre.</p>
<hr/>
<h2>Schopenhauer, l’architecte de son malheur ?</h2>
<p>Une fois qu’on admet cette interdépendance, vient la question classique de l’œuf et de la poule. Qu’est-ce qui influence quoi en premier : la pensée ou le corps ? La vie de Schopenhauer offre une ébauche de réponse à cette question.</p>
<p>Arthur Schopenhauer est l’un des philosophes les plus pessimistes de l’histoire de la pensée occidentale. Sa formule est connue :</p>
<blockquote><p>La vie oscille entre souffrance et ennui, comme un pendule.</p><p><strong>Schopenhauer, Le monde comme volonté et comme représentation</strong></p></blockquote>
<figure><img alt="Schopenhauer, philosophe pessimiste" loading="lazy" width="1100" height="619" src="../assets/img/cogito-005-fig3-schopenhauer.webp"/><figcaption>Schopenhauer, philosophe pessimiste</figcaption></figure>
<p>On peut le lire comme un génie qui a mis des mots sur quelque chose de vrai. On peut aussi regarder sa biographie.</p>
<p>Schopenhauer ne pratiquait pas d’activité physique : privé, donc, de dopamine.</p>
<p>Il n’aimait pas les gens, évitait le contact social : privé de sérotonine.</p>
<p>On ne lui connaît pas vraiment d’histoire intime : privé d’endorphines.</p>
<p>Ces trois hormones que le langage commun appelle communément “hormones du bonheur” étaient, dans sa vie, absentes.</p>
<p>Il ne s’agit pas de certifier que la cause de son pessimisme vient de cette “carence” hormonale. Ce serait réducteur pour sa pensée. Mais il y a dans ce constat quelque chose qui donne à réfléchir : un corps durablement privé de ce qui le rend heureux tend à produire une pensée qui considère le malheur comme l’état normal des choses. Peut-être que Schopenhauer n’a pas écrit sur le malheur malgré sa manière de vivre. Peut-être qu’il l’a écrit depuis elle.</p>
<hr/>
<h2>Nietzsche, quand la limite forge la pensée</h2>
<p>Nietzsche avait une santé extrêmement fragile. Des migraines chroniques, une constitution défaillante qui l’a contraint à quitter l’Allemagne pour chercher des cieux plus cléments. Et pourtant, c’est lui qui a théorisé la volonté de puissance, le dépassement de soi, la vitalité comme valeur suprême.</p>
<p>Dans le cadre précédent, Nietzsche est un contre-exemple. Un homme malade qui prône la vitalité, voilà de quoi remettre en cause l’idée selon laquelle “on a la philosophie de sa physiologie.”</p>
<p>Mais il y a une autre lecture possible. Précisément parce que son corps le limitait, Nietzsche a peut-être compris quelque chose que ceux en bonne santé ne voient pas toujours : la vitalité est une conquête quotidienne, pas une donnée. Le corps ne s’assume pas, il se travaille.</p>
<p>Et l’inverse est tout aussi juste. Une philosophie aussi sombre que celle de Schopenhauer aurait probablement été destructrice pour un corps déjà aussi fragile que celui de Nietzsche. Avec le pendule de la souffrance comme unique horizon, avec un système de pensée qui ne justifie pas la vie, on peut se demander s’il aurait eu la force de tenir et d’écrire ses plus beaux ouvrages durant ces années de maladie. La philosophie de la vitalité n’était peut-être pas seulement une idée. C’était peut-être aussi un remède.</p>
<figure><img alt="Le Serment des Horaces, Jacques-Louis David (1784)" loading="lazy" width="1100" height="640" src="../assets/img/cogito-005-fig4-serment-horaces.webp"/><figcaption>Le Serment des Horaces, Jacques-Louis David (1784)</figcaption></figure>
<hr/>
<h2>La réalité que nos pensées construisent</h2>
<p>On estime qu’un être humain a entre 40 000 et 60 000 pensées par jour. La plupart sont automatiques, inconscientes, répétitives. Ce que l’on se raconte en boucle finit par façonner nos comportements à travers des milliers de micro-décisions invisibles.</p>
<p>Une personne qui commence chaque journée avec la conviction que “ça ne marchera pas” ne va pas changer de vie par la seule force de la pensée. Mais elle va, imperceptiblement, éviter les risques, souffler, abréger les conversations, lâcher les occasions avant qu’elles n’arrivent.</p>
<p>Elle entre dans un cercle : la critique, le retrait, l’interprétation négative de chaque événement. Ces comportements, répétés des milliers de fois, finissent par construire une réalité qui confirme son pessimisme de départ.</p>
<p>Certains poussent cette conclusion encore plus loin, autour de concepts comme la loi de l’attraction, ou encore les vibrations auxquelles on se met. L’idée n’est pas ici de plonger dans ces notions plus intuitives et spirituelles mais leur pertinence n’est pas pour autant à rejeter. Il est facile d’admettre qu’une personne qui rayonne par sa bonne humeur peut, d’une certaine manière, transposer sa joie de vivre dans le réel et dans ses relations. Elle attire différemment. Elle interprète différemment. Elle crée, autour d’elle, une réalité différente, conforme à son monde intérieur.</p>
<p>Et dans l’autre sens, broyer du noir a des conséquences documentées. En 2001, une étude menée sur des religieuses catholiques connue sous le nom de <a href="https://en.wikipedia.org/wiki/Nun_Study" target="_blank" rel="noopener">Nun Study</a> a montré que celles qui exprimaient le plus d’émotions positives dans leurs écrits autobiographiques à 22 ans vivaient en moyenne 10 ans de plus que celles dont les textes étaient les plus neutres ou négatifs. 10 ans.</p>
<p>Les pensées chroniquement négatives élèvent le cortisol sur la durée, perturbent le sommeil, et favorisent les inflammations chroniques. Ce n’est pas une métaphore. C’est de la biologie.</p>
<hr/>
<h2>Ce que l’expérience m’a confirmé</h2>
<p>Les deux courses évoquées en introduction m’ont rappelé, chacune à leur manière, à quel point le lien entre corps et esprit est concret. Pas théorique. Concret, dans les jambes et dans la tête, au moment où l’on cherche à tenir.</p>
<p>C’est pour ça que j’ai valorisé, notamment en classe préparatoire, mon sommeil et la pratique du sport aussi régulièrement que possible. Dans un environnement où la majorité des étudiants fonctionnaient en déficit de sommeil, renonçant aux séances de sport pour travailler par culpabilité autant que par manque de temps, j’avais la conviction que c’était précisément le contraire qui me permettrait de performer au niveau intellectuel demandé.</p>
<p>Cette conviction, je la dois en grande partie à une discussion que j’ai eue avec un proche avant que j’entre en prépa, il m’avait dit quelque chose de simple :</p>
<blockquote><p>“Les personnes qui réussissent leur prépa ne sont pas celles qui travaillent le plus. Ce sont celles qui prennent soin de leur corps, qui dorment, qui font du sport, et qui savent couper.”</p></blockquote>
<p>J’ai eu la chance que ce conseil arrive au bon moment. J’avais déjà, sans vraiment le formuler, fait ce chemin-là. Il a simplement mis des mots sur une intuition que je pressentais.</p>
<hr/>
<h2>Conclusion</h2>
<p>Je reste convaincu aujourd’hui que la manière dont on perçoit le monde, les intentions qu’on prête aux gens, l’énergie qu’on donne et la façon dont on interprète ce qui nous arrive, est l’essentiel. Nous créons notre réalité à partir de nos pensées.</p>
<p>Si ce cadre est orienté vers une philosophie tournée vers la vie, on peut sincèrement créer la réalité que l’on souhaite.</p>
<p>Se nourrir d’une énergie créative dans la manière de voir le monde est à mon sens essentiel. Malgré tous les arguments rationnels, malgré les constats qui peuvent pousser à l’inverse, il y a une formule d’Antonio Gramsci qui conclut bien cet essai.</p>
<blockquote><p>Le pessimisme de la connaissance n’empêche pas l’optimisme de la volonté.</p><p><strong>Antonio Gramsci</strong></p></blockquote>
<p>À bientôt pour de nouvelles réflexions</p>
<p>Elouan</p>"""

COGITO_006_BODY = """<h2>Introduction</h2>
<p>Il y a quelques semaines, un ami m’a dit : “Ah mais toi, tu es vraiment ultra sociable.”</p>
<p>J’ai souri. Parce que dans un autre cercle, celui de mes années de lycée, j’aurais été décrit exactement à l’inverse. Même personne, mais deux identités a priori contradictoires.</p>
<p>J’ai plusieurs cercles sociaux constitués à des époques différentes : le lycée, la prépa, les études supérieures, le cadre professionnel. Dans chacun, les gens m’ont connu à un âge différent et donc m’ont attribué une identité différente.</p>
<p>Cela pose une question : qu’est-ce que l’identité, au fond ? Qu’est-ce qui reste quand tout change ?</p>
<p>La réponse touche peut-être à quelque chose dont la philosophie ne peut pas résoudre seule. À une question de croyance, presque spirituelle. Croire ou non qu’il existe quelque chose de non matériel, une âme, un fil conducteur qui traverse les années malgré les mutations du corps et de l’esprit.</p>
<p>C’est peut-être une croyance utile. Je ne trancherai pas ici.</p>
<p>La question à laquelle je souhaite répondre aujourd’hui est plus pratique : à quoi est-ce que je m’identifie, consciemment ou non ? Et est-ce que ces choix me servent ?</p>
<h2>L’illusion de permanence</h2>
<p>Héraclite l’avait dit : on ne se baigne jamais deux fois dans le même fleuve. Montaigne, deux millénaires plus tard, a poussé l’image encore plus loin :</p>
<blockquote><p>Car tant plus il serrera et pressera ce qui de sa nature coule par tout, tant plus il perdra ce qu’il vouloit tenir et empoigner.</p><p><strong>Montaigne</strong></p></blockquote>
<p>Vouloir saisir ce que l’on est revient à empoigner de l’eau. Les cellules se régénèrent. La manière de penser évolue.</p>
<p>Le bouddhisme, que j’ai exploré dans <a href="../essais/la-verite-du-chemin.html">Cogito #004</a>, va jusqu’à nier l’existence d’un soi stable : anattā, le non-soi. Et les neurosciences confirment qu’il n’existe pas de “moi central” dans le cerveau. Le soi est une narration que l’esprit construit sur lui-même.</p>
<figure><img alt="Moine bouddhiste en marche." loading="lazy" width="1100" height="631" src="../assets/img/cogito-006-fig1-moine-bouddhiste.webp"/><figcaption>Moine bouddhiste en marche.</figcaption></figure>
<p>Ce paradoxe est au cœur de la question identitaire : tout change, mais on se sent le même. Et si l’identité est une fiction utile, nécessaire peut-être, alors la vraie question n’est pas qu’est-ce que je suis, mais à quoi est-ce que je choisis de m’identifier .</p>
<hr/>
<h2>S’identifier à sa souffrance</h2>
<p>Le premier piège est le plus silencieux.</p>
<p>Chris Williamson le formule avec une précision que j’aime beaucoup :</p>
<blockquote><p>Être touché par ce qu’il t’arrive, ce n’est pas être une victime, c’est être humain. En faire une partie de ton identité, c’est là qu’intervient le terme ‘victimisation’.</p><p><strong>Chris Williamson</strong></p></blockquote>
<p>Vivre une dépression, traverser un échec, porter une blessure, c’est humain. Mais il y a un glissement insidieux entre traverser quelque chose et être quelque chose. “Je traverse une période difficile” et “je suis dépressif” ne mobilisent pas les mêmes ressources. La deuxième formulation inscrit l’état dans la personne. Et une identité ne se quitte pas comme on dépasse une période : elle demande une forme de deuil.</p>
<p>Parce qu’une identité est, par définition, supposée être stable. Cela demande un effort qui va bien au-delà du simple soin.</p>
<p>Ce phénomène se retrouve dans certaines dynamiques de groupe. Certains cercles d’amis ou familiaux, inconsciemment n’ont pas intérêt à ce que l’on change. Notre évolution les confronte à leur propre stagnation. Ils nous ramènent à ce qu’on était, comme des crabes qui tirent vers le bas celui qui tente de sortir du seau. Ce n’est pas toujours de la malveillance. C’est souvent la mécanique de l’identité collective qui cherche à se maintenir.</p>
<hr/>
<h2>S’identifier à ses idées</h2>
<p>Il y a une forme encore plus subtile d’identification dont on parle peu : celle aux idées.</p>
<p>Nietzsche l’a formulé dans Humain, trop humain :</p>
<blockquote><p>Les convictions sont des ennemis de la vérité plus dangereux que les mensonges.</p><p><strong>Nietzsche</strong></p></blockquote>
<figure><img alt="Illustration de l'allégorie de la Caverne, des ombres prises pour la réalité." loading="lazy" width="980" height="546" src="../assets/img/cogito-006-fig2-allegorie-caverne.webp"/><figcaption>Illustration de l'allégorie de la Caverne, des ombres prises pour la réalité.</figcaption></figure>
<p>Un mensonge peut être révélé. Une conviction, non, parce qu’elle n’est pas tenue pour un mensonge. Elle est tenue pour ce que l’on est. La remettre en question, c’est se remettre en question soi-même. Et ça, à nouveau, c’est une opération identitaire, pas intellectuelle.</p>
<p>Simone Weil, philosophe du XXe siècle, l’a décrit dans sa Note sur la suppression générale des partis politiques : on n’adhère pas à un parti parce qu’on a pesé chaque idée de son programme. On adhère parce qu’on veut appartenir à un groupe qui nous ressemble. Ensuite, les idées deviennent secondaires, défendues non parce qu’elles sont justes, mais parce qu’elles sont les nôtres. La loyauté au parti, écrit-elle, entraîne nécessairement une déloyauté envers soi-même. Et à grande échelle : “l’opération de prendre parti a remplacé l’opération de penser.”</p>
<hr/>
<h2>Le langage comme architecture de soi</h2>
<p>Si l’identité est en partie ce qu’on se raconte sur soi-même, le vocabulaire disponible détermine la qualité de ce récit.</p>
<blockquote><p>Tu ne comprendras jamais une culture sans d’abord comprendre sa langue. Et tu ne te comprendras jamais toi-même sans comprendre les mots que tu utilises pour te décrire.</p><p><strong>Chris Williamson</strong></p></blockquote>
<p>Ce n’est pas une intuition vague, c’est documenté. La neuroscientifique Lisa Feldman Barrett a montré que les personnes disposant d’un vocabulaire émotionnel plus riche traversent leurs états intérieurs avec plus de précision et les régulent mieux. Avoir un seul mot pour “ça ne va pas” et en avoir dix : frustration, honte, épuisement, mélancolie, angoisse… Ce n’est pas la même expérience intérieure. Ce n’est pas le même accès à soi-même.</p>
<p>Ce que cela implique pour l’identité : plus on dispose de mots précis pour décrire ce qu’on valorise, ce qu’on refuse, ce qu’on devient, plus on peut choisir consciemment à quoi s’identifier. Et plus on peut repérer, en temps réel, quand on se laisse glisser dans une identification qui ne nous sert pas.</p>
<p>Le discours intérieur ne s’arrête jamais. La question, c’est avec quels mots il tourne et quel niveau de conscience.</p>
<hr/>
<h2>Conclusion</h2>
<p>Je ne prétends pas avoir une réponse définitive à la question de “ce qui reste”. Ce qui “reste” est peut-être indémontrable. C’est peut-être une croyance, un fil narratif que l’esprit tisse pour maintenir la continuité du soi.</p>
<p>Ce qui me paraît certain, en revanche, c’est que nous nous identifions à quelque chose, en permanence. Nous nous racontons une histoire sur nous-mêmes. Et que nous le fassions consciemment ou non, cette histoire a des effets réels.</p>
<p>Dans <a href="../essais/la-quete-de-notre-destinee.html">Cogito #001</a>, j’avais développé l’idée que l’identité se construit par itérations, qu’on l’approche progressivement en agissant, en tentant, en s’ajustant.</p>
<p>Ce processus demande une chose : savoir à quoi on s’identifie en cours de route.</p>
<p>Parce que s’identifier à sa souffrance la rend permanente. S’identifier à ses convictions rend l’honnêteté intellectuelle impossible. Et s’identifier à un groupe qui se définit contre un autre rend la paix impossible.</p>
<p>Ce à quoi tu t’identifies te tient. La question, c’est de savoir si cela te tient debout, ou si cela te tient en cage.</p>
<p>À bientôt pour de nouvelles réflexions</p>
<p>Elouan</p>"""

COGITO_007_BODY = """<h2>Introduction</h2>
<p>Il y a une étude qui m’a frappé quand je l’ai découverte.</p>
<p>Bronnie Ware, infirmière en soins palliatifs australienne, a passé des années au chevet de personnes en fin de vie. Elle leur posait une question simple : qu’est-ce que vous regrettez ? Les réponses, après des centaines de conversations, convergeaient toujours vers les mêmes thèmes. Le premier regret, de loin le plus fréquent : “J’aurais voulu avoir le courage de vivre une vie fidèle à moi-même, et non la vie que les autres attendaient de moi.”</p>
<p>C’est un constat massif, documenté, répété sur des cohortes entières de gens en train de faire le bilan de leur existence. Et pourtant. On connaît cette étude. Elle circule, on la partage, on opine. Et on continue. La plupart des gens avancent dans leurs idées, dans leurs choix moraux, dans leur vision de la réussite sur la voie que l’on a tracée pour eux.</p>
<p>L'objectif de cet essai est de comprendre pourquoi et les dangers qu'il y a à sous-traiter sa pensée, sa morale ou sa vision d’une “vie réussie”.</p>
<h2>Le poids qu'on refuse de porter</h2>
<p>Nous sommes des êtres sociaux. Pendant des millénaires, être rejeté par la tribu signifiait mourir. Ce câblage oriente silencieusement des milliers de nos décisions. Il nous pousse à un certain mimétisme, vers ce qui est accepté, vers ce qui est conforme.</p>
<p>De plus, choisir la voie par défaut c’est aussi moins cher. Suivre une trace déjà tracée par d’autres ne demande aucun effort direct : on avance sans avoir à choisir. Mais ce “sans effort” est trompeur : le poids de la décision ne disparaît pas, il se déplace dans le temps. Il pèse plus tard, en différé, au moment où l’effet boule de neige est trop important…</p>
<figure><img alt="Le coût de la voie par défaut : éviter l'effort ne fait que repousser le fardeau." loading="lazy" width="1100" height="409" src="../assets/img/cogito-007-fig1-cout-voie-par-defaut.webp"/><figcaption>Le coût de la voie par défaut : éviter l'effort ne fait que repousser le fardeau.</figcaption></figure>
<h2>Le courage des idées</h2>
<p>Dans tout groupe social, certaines idées sont faciles à avoir. Elles ne froissent personne. Elles sont acceptées, attendues, elles font partie du cadre implicite. D’autres idées, en revanche, exposent. Tenir une position minoritaire dans un groupe d’amis, en famille, ou en public, c’est prendre un risque social réel.</p>
<p>Et face à ce risque, il est plus confortable d’adhérer. Pas par conviction mais par inertie, pour ne pas “faire de vagues”.</p>
<p>Platon a notamment mis en avant cette idée dans son concept de la doxa : l’opinion commune, le bruit du monde, par opposition à la connaissance réelle. La doxa ne se propage pas parce qu’elle est vraie. Elle se propage parce qu’elle est répétée. Et plus une idée est répétée, plus elle semble normale, légitime, évidente.</p>
<p>En 1784, Kant posait la question directement : “Qu’est-ce que les Lumières ?” Sa réponse: la sortie de l’homme de sa minorité intellectuelle. Et il nommait ce qui y fait obstacle non pas l’intelligence, mais le courage. “Sapere aude” : Aie le courage de te servir de ton propre entendement.</p>
<figure><img alt="Jean Huber, Le Dîner des philosophes (1772)" loading="lazy" width="1100" height="505" src="../assets/img/cogito-007-fig2-diner-philosophes.webp"/><figcaption>Jean Huber, Le Dîner des philosophes (1772)</figcaption></figure>
<p>Ce courage est rare. Solomon Asch l’a mesuré en laboratoire dans les années 1950 : dans une expérience célèbre, des participants devaient comparer des lignes de longueurs évidentes. Quand des complices désignaient unanimement la mauvaise réponse, 75 % des participants finissaient par se ranger à l’avis du groupe contre l’évidence de leurs propres yeux.</p>
<p>Ce n’est pas de la stupidité. C’est de la biologie. Mais en avoir conscience change quelque chose. Cela invite à une forme d’humilité : sur ce que l’on pense savoir, sur les idées qu’on défend sans les avoir vraiment examinées, sur la différence entre une conviction réfléchie et une conviction héritée par osmose sociale.</p>
<h2>Le danger du conformisme moral</h2>
<p>La question morale, ce qui est bien, ce qui est mal, est peut-être le terrain le plus dangereux où s’exerce la voie par défaut.</p>
<p>En 1961, Hannah Arendt assiste au procès d’Adolf Eichmann à Jérusalem. Eichmann était l’un des principaux organisateurs de la déportation des Juifs d’Europe vers les camps d’extermination. Ce que découvre Arendt au tribunal la stupéfie. Elle s’attendait à un monstre. Elle trouve un homme banal : méthodique, obéissant, zélé et incapable de penser au-delà de sa fonction.</p>
<figure><img alt="Photo historique d'Eichmann dans sa cabine de verre, procès de Jérusalem, 1961" loading="lazy" width="1100" height="550" src="../assets/img/cogito-007-fig3-proces-eichmann.webp"/><figcaption>Photo historique d'Eichmann dans sa cabine de verre, procès de Jérusalem, 1961</figcaption></figure>
<p>Il n’avait pas décidé que tuer des millions de personnes était une bonne chose. Il avait simplement exécuté des ordres. Il avait délégué la question morale à l’institution qui l’employait.</p>
<p>Arendt en tire une conclusion simple : “Le mal peut être banal.” Pas le produit d’une cruauté exceptionnelle, mais d’une absence ordinaire de pensée. Ce n’est pas le sadisme qui a rendu possible la Shoah : c’est le conformisme à grande échelle.</p>
<p>Ne pas choisir, c’est déjà choisir. Il n’existe pas de neutralité morale. Chaque inaction est un acte. Ceux qui ont “suivi les ordres” portent une responsabilité réelle précisément parce qu’ils ont renoncé à l’exercer.</p>
<p>Certaines choses sont universellement condamnables. Mais quand on sous-traite la question du bien et du mal à une institution, on perd sa souveraineté morale et l’histoire montre les conséquences terribles que peut avoir cette décision. A nouveau, c’est le manque de courage qui mène à ces situations.</p>
<h2>La réussite par défaut</h2>
<p>Il existe un modèle de réussite sociale. Il est visible, reconnaissable, mesurable. Une situation stable, un salaire respectable, une famille, une belle maison, des vacances... Ces éléments ne sont pas mauvais en soi.</p>
<p>Mais il y a une distinction que j’avais développée dans <a href="../essais/lambition.html">un Intracogito sur l’ambition</a> et que je trouve essentielle ici :</p>
<blockquote><p>Ce n’est pas parce qu’une chose est difficile à obtenir qu’elle a nécessairement de la valeur.</p></blockquote>
<p>On peut passer sa vie à courir après des choses difficiles sans jamais se demander si ce sont les bonnes pour nous. Vouloir ce poste parce qu’il est inaccessible, vouloir ce mode de vie parce qu’il impressionne. C’est parfois une forme de lâcheté déguisée. Elle évite la vraie question : qu’est-ce que je veux vraiment ?</p>
<h2>La voie des écoles de commerce</h2>
<p>En école de commerce, j’ai vite compris à quel point il était facile de suivre une trajectoire sans avoir réellement décidé de la prendre. L’école valorise naturellement les débouchés prestigieux et les salaires de sortie élevés pour leur renommée ; les grands groupes cherchent à attirer le plus grand nombre de candidats possible. Et nous, étudiants, devons faire très tôt des choix qui peuvent structurer toute une carrière, parfois avec le poids d’un crédit contracté pour financer nos études.</p>
<figure><img alt="L'école Supérieure de commerce de Paris, mon école de commerce" loading="lazy" width="1100" height="543" src="../assets/img/cogito-007-fig4-escp.webp"/><figcaption>L'école Supérieure de commerce de Paris, mon école de commerce</figcaption></figure>
<p>Dans ce contexte, certaines voies comme le conseil ou la finance deviennent presque évidentes tant tout semble organisé pour nous y conduire. Pour ceux qui ont une réelle appétence pour ces métiers, c’est une formidable opportunité. Mais pour les autres, le danger est précisément de ne jamais s’être demandé ce qu’ils voulaient vraiment.</p>
<p>S’engager dans une vie professionnelle par défaut reste un choix, même lorsque l’on n’en mesure pas encore la portée. Et c’est parfois plusieurs années plus tard que cette décision se révèle pleinement, lorsque surgissent le mal-être au travail, l’épuisement ou la nécessité de remettre profondément en question une trajectoire.</p>
<h2>Le piège anticonformiste</h2>
<p>Il y a un danger à nommer qui guette précisément les gens qui ont compris tout ce qui précède.</p>
<p>Une fois conscients de la doxa, du conformisme moral, de la réussite programmée, il est tentant de tirer une conclusion symétrique : tout ce que pense la majorité est suspect, tout standard est un piège, toute institution est une manipulation. Et donc : faire l’inverse, systématiquement, c’est penser par soi-même.</p>
<p>Ce n’est pas penser par soi-même. C’est se construire contre quelque chose.</p>
<p>Quelqu’un qui s’appuie contre un mur. Si on enlève le mur, il tombe. Parce que sa posture dépend entièrement de ce contre quoi il se tient. L’anticonformisme systématique est cette posture, une identité construite par réaction, qui n’existe que si l’adversaire existe.</p>
<figure><img alt="Illustration de marionnettes, métaphore du conditionnement" loading="lazy" width="1100" height="550" src="../assets/img/cogito-007-fig5-marionnettes.webp"/></figure>
<p>Le but n’est pas de rejeter les standards, mais de savoir pourquoi on les choisit ou pourquoi on les refuse. Une personne qui examine sa vie et conclut qu’elle veut la stabilité, la famille, la carrière classique et qui les choisit lucidement vit plus librement que celui qui les rejette “par principe”.</p>
<h2>Conclusion</h2>
<p>La voie par défaut mène à une vie par défaut. Et une vie par défaut, c’est une vie de cases cochées par des gens qui ne seront pas là, au moment où vous ferez, vous aussi, le bilan.</p>
<p>C’est tout le vertige de l’étude de Bronnie Ware. On n’a qu’une vie. Il n’existe pas de bouton “rejouer”. Certaines leçons ne peuvent tout simplement pas s’apprendre sur un lit de mort.</p>
<p>À bientôt pour de nouvelles réflexions</p>
<p>Elouan</p>"""

COGITO_008_BODY = """<p>On ne se voit pas vieillir. On ne devient pas proche de quelqu’un à un instant précis. On ne perd pas confiance en soi un mardi matin. Une relation ne se dégrade pas nécessairement le jour d’une dispute parce que la vaisselle n’a pas été lavée.</p>
<p>Et pourtant, toutes ces choses arrivent. Certaines de nos transformations sont aussi celles que l’on perçoit le moins.</p>
<p>Ce sont des “ transformations silencieuses”, elles ont lieu sous nos yeux, mais elles sont trop lentes, trop continues et pas assez quantifiable pour que l’on puisse isoler le moment où quelque chose change. On n’en constate souvent que le résultat.</p>
<p>C’est cette idée que j’ai envie d’explorer ici, avec une question assez simple : si une partie importante de ce qui façonne notre vie agit silencieusement, de quoi s’agit-il vraiment et avons-nous intérêt à apprendre à le percevoir ?</p>
<h2>L’événement et la transformation</h2>
<p>Nous sommes très bons pour voir les événements. Une rencontre. Une rupture. Une promotion. Une blessure. Une victoire.</p>
<p>L’événement possède quelque chose de confortable : il a une date, parfois une cause et un responsable. Il permet de raconter une histoire avec un avant et un après. La transformation fonctionne différemment.</p>
<p>Le philosophe François Jullien oppose dans son essai Les transformations silencieuses, à ce titre l’action et la transformation. L’action est locale, momentanée, visible. Quelqu’un fait quelque chose et cette action produit un résultat. La transformation, elle, est progressive, globale et s’inscrit dans la durée. Elle ne se détache pas suffisamment du cours des choses pour attirer notre attention.</p>
<figure><img alt="François Jullien, auteur de l'essai Les transformations silencieuses" loading="lazy" width="1100" height="495" src="../assets/img/cogito-008-fig1-francois-jullien.webp"/><figcaption>François Jullien, auteur de l'essai Les transformations silencieuses</figcaption></figure>
<p>Cette distinction s’inscrit chez lui dans un écart plus large entre deux traditions de pensée. La pensée grecque s’est construite autour d’une exigence particulièrement puissante : déterminer. Dire ce qu’est une chose, la distinguer d’une autre, identifier un sujet et lui attribuer des propriétés.</p>
<p>Cette structure se retrouve jusque dans notre langage qui est prédicatif : un sujet sert de support auquel viennent s’attribuer différentes qualités. Cette manière de penser est extrêmement efficace pour identifier ce qui est. Elle l’est moins pour saisir ce qui est en train de devenir.</p>
<h2>La force des petits écarts</h2>
<p>Le sport illustre bien cette idée. Une séance de course ne transforme presque rien. Si je vais courir aujourd’hui, je ne serai pas fondamentalement plus endurant demain. Mon corps n’aura pas changé de manière perceptible.</p>
<p>Et pourtant, si je répète cette séance plusieurs centaines de fois, il devient impossible de prétendre qu’il ne s’est rien passé. Quelle séance m’a transformé ? Aucune. Et toutes.</p>
<p>Le problème est que cette logique fonctionne aussi dans l’autre sens. Une mauvaise nuit de sommeil n’est pas très grave. Passer une heure de trop sur son téléphone non plus. Manger mal un soir n’a probablement aucune conséquence importante. Ce soir, ce n’est pas grave. Et c’est vrai.</p>
<figure><img alt="Citation de Naval Ravikant sur les intérêts composés" loading="lazy" width="1100" height="482" src="../assets/img/cogito-008-fig2-citation-naval-ravikant.webp"/></figure>
<p>Les transformations silencieuses, bonnes ou mauvaises, sont toujours constituées de centaines de répétitions qui avec le temps ont de grandes conséquences.</p>
<h2>Le biais du mesurable</h2>
<p>Nous accordons naturellement plus d’attention à ce que nous pouvons isoler et mesurer. L’argent en est probablement l’exemple le plus évident. Un salaire possède un chiffre. Un patrimoine aussi. On peut les comparer, suivre leur évolution, constater précisément si l’on possède plus ou moins qu’un an auparavant.</p>
<p>Le bonheur n’a pas cette propriété. Une amitié non plus. Il n’existe pas de relevé mensuel qui indique que ma relation avec un ami s’est améliorée de 12 % cette année. Pourtant, personne ne prétendrait sérieusement que ces choses comptent moins.Elles sont simplement plus difficiles à saisir.</p>
<p>Le problème apparaît alors lorsque la facilité avec laquelle une chose se mesure a tendance à déterminer l’importance qu’on lui accorde. Un salaire, une note, un chrono, un poids sont faciles à suivre. La qualité d’une relation, notre confiance en nous, notre sérénité ou notre présence sont des choses qui évoluent beaucoup plus silencieusement</p>
<h2>Les relations silencieuses</h2>
<p>C’est probablement dans nos relations que cette idée me frappe le plus. Deux personnes qui « ne s’aiment plus » n’ont pas nécessairement connu d’instant précis où leur amour aurait disparu.</p>
<p>Il y a eu des conversations un peu moins longues. Des gestes qui ont manqué une fois, puis plusieurs fois. Des silences. Des évitements. Une irritation devenue progressivement plus fréquente. François Jullien utilise précisément cet exemple. Ce qui apparaît finalement comme une rupture est l’aboutissement visible d’une érosion beaucoup plus ancienne. La dispute n’est alors pas nécessairement la cause du problème. Elle est la facture, présentée d’un coup après des mois de crédit accumulé sans qu’on en tienne le compte.</p>
<figure><img alt="Edward Hopper, Nighthawks" loading="lazy" width="1100" height="507" src="../assets/img/cogito-008-fig3-nighthawks-hopper.webp"/><figcaption>Edward Hopper, Nighthawks</figcaption></figure>
<p>Mais l’inverse est tout aussi vrai. On ne devient pas profondément ami avec quelqu’un à un instant précis. Une discussion, puis une autre. Une confiance accordée. Un service rendu. Des souvenirs communs. Une présence dans un moment difficile. Et un jour, sans vraiment savoir quand la transformation a eu lieu, cette personne est devenue essentielle.</p>
<h2>Le piège de la lucidité</h2>
<p>Mais il y a un danger dans ce raisonnement qu’il faut nommer. Si tout nous transforme silencieusement, faut-il commencer à tout surveiller ? Analyser chaque interaction. Mesurer son sommeil, son humeur, ses relations. Se demander après chaque décision ce qu’elle est en train de faire de nous.</p>
<p>Je ne le pense pas.</p>
<p>Ce serait même probablement une manière assez pénible de vivre. On ne peut pas vivre et se regarder vivre en permanence. Une amitié a aussi besoin de ne pas être évaluée chaque semaine. Le sport peut être pratiqué simplement parce qu’on aime courir. Certaines expériences ont besoin d’être vécues avant d’être comprises. Surtout, vouloir tout quantifier reviendrait exactement au problème évoqué précédemment : croire qu’une chose ne devient réelle ou importante qu’à partir du moment où elle peut être mesurée.</p>
<figure><img alt="Perfect Days, un film sur les transformations silencieuses du quotidien." loading="lazy" width="1100" height="455" src="../assets/img/cogito-008-fig4-perfect-days.webp"/><figcaption>Perfect Days, un film sur les transformations silencieuses du quotidien.</figcaption></figure>
<h2>Conclusion</h2>
<p>Je ne pense pas qu’il faille essayer de rendre visible tout ce qui ne l’est pas. Certaines choses ont besoin de temps. Certaines ont besoin d’être vécues sans être immédiatement analysées. Et certaines ne pourront probablement jamais être correctement mesurées.</p>
<p>Mais je pense qu’il y a un intérêt à apprendre à éduquer notre attention. À moins regarder uniquement les événements et davantage les trajectoires.</p>
<p>Notre vigilance devrait notamment porter sur les dispositions dans lesquelles nous vivons, sur l’environnement que nous construisons et sur les personnes que nous fréquentons. Sont-ils alignés avec la personne que nous pensons être et avec celle que nous voulons devenir ?</p>
<p>Si nous parvenons à maîtriser cet alignement, alors notre environnement et nos relations forment un écosystème sain. Et cet écosystème nous transforme silencieusement, de la bonne manière.</p>
<p>À bientôt pour de nouvelles réflexions</p>
<p>Elouan</p>"""

AUTHOR_LINKEDIN = "https://www.linkedin.com/in/elouan-noel-248283256/"
AUTHOR_BIO = "Fondateur d'Intracogito. Philosophie appliquée, chaque semaine, pour mieux comprendre ce qu'on vit."

AUTHOR_PHOTO = "assets/img/author-elouan.webp"

def real_article_page(slug, title, chapo, description, cover_path, cover_credit, tags,
                       body_html, word_count, extra_block="", ref="", date_published="2026-10-24",
                       related=None, section="essais", extra_jsonld_blocks=""):
    if not cover_path:
        cover_abs = OG_DEFAULT_IMAGE
    else:
        cover_abs = cover_path if cover_path.startswith("http") else f"{BASE_URL}/{cover_path}"
    cover_rel = img_src(cover_path, "../")
    reading_min = max(1, round(word_count / 200))
    ref_html = f'<span class="hero-eyebrow article-ref">{ref}</span>' if ref else ""
    chapo_html = f'<p class="chapo">{chapo}</p>' if chapo else ""
    tags_html = "\n    ".join(f'<a class="article-tag" href="../{href}">{label}</a>' for (href, label) in tags)
    credit_html = f'<p class="article-credit" style="color:var(--on-dark-muted); text-align:right; padding: .4rem var(--px); position:relative; z-index:1;">{cover_credit}</p>' if cover_credit else ""
    cover_alt = cover_credit if cover_credit else f"Image de couverture, {title}"
    # « À lire aussi » : 3 recommandations justifiées (href, pourquoi), sinon ancien gabarit vide
    if related:
        related_html = "\n      ".join(article_card(ARTICLES_BY_HREF[h], prefix="../", chapo=why) for h, why in related)
    else:
        related_html = "\n      ".join(card("../essais.html", badge=False) for _ in range(3))
    section_label = RUBRIQUES.get(section, {}).get("label", section.capitalize())
    section_href = f"{section}.html"
    jsonld = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {{"@type": "ListItem", "position": 1, "name": "Intracogito", "item": "{BASE_URL}/"}},
    {{"@type": "ListItem", "position": 2, "name": "{section_label}", "item": "{BASE_URL}/{section_href}"}},
    {{"@type": "ListItem", "position": 3, "name": "{title}", "item": "{BASE_URL}/{section}/{slug}.html"}}
  ]
}}
</script>
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "{title}",
  "description": "{description}",
  "image": "{cover_abs}",
  "datePublished": "{date_published}",
  "dateModified": "{date_published}",
  "author": {{"@type": "Person", "name": "Elouan Noël"}},
  "publisher": {{"@type": "Organization", "name": "Intracogito", "logo": {{"@type": "ImageObject", "url": "{BASE_URL}/assets/img/favicon.png"}}}}
}}
</script>{extra_jsonld_blocks}"""
    return f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(f"{title} | Intracogito", description, f"{section}/{slug}.html", og_type="article", extra_jsonld=jsonld, image=cover_abs)}
</head>
<body>

{topbar(prefix="../", on_hero=True)}
<main>

<section class="article-hero">
  {f'<img class="bg-cover-img" src="{cover_rel}" alt="{cover_alt}" loading="eager"{img_wh(cover_path)} />' if cover_path else ''}
  <div class="article-hero-content">
    {ref_html}
    <h1>{title}</h1>
    {chapo_html}
  </div>
</section>
{credit_html}

<div class="wrap article-meta-wrap">
  <div class="article-sub-meta">
    <time datetime="{date_published}">{format_date_fr(date_published)}</time>
    <span>·</span>
    <span>{reading_min} min de lecture</span>
    <span>·</span>
    <span>{word_count} mots</span>
  </div>
</div>

<div class="wrap article-body">
  {with_newsletter(body_html)}
  {extra_block}
  {book_banner("../")}
</div>

<div class="wrap article-end-meta">
  <div class="article-tags">
    {tags_html}
  </div>
  <div class="article-author-row">
    <a class="article-author-avatar" href="{AUTHOR_LINKEDIN}" target="_blank" rel="noopener" aria-label="Profil LinkedIn d'Elouan Noël"><img src="../{AUTHOR_PHOTO}" alt="Elouan Noël" loading="lazy"{img_wh(AUTHOR_PHOTO)} /></a>
    <div>
      <div class="article-author-name">Elouan Noël, fondateur d'Intracogito</div>
    </div>
  </div>
</div>

<div class="article-related">
  <div class="wrap">
    <h2 class="sec-title">À lire aussi</h2>
    <div class="card-grid">
      {related_html}
    </div>
  </div>
</div>

</main>
{footer(prefix="../", newsletter=False)}
{TOGGLE_SCRIPT}
</body>
</html>
"""

cogito_001_html = real_article_page(
    slug="la-quete-de-notre-destinee",
    title="La quête de notre destinée",
    chapo="Entre sens et identité",
    ref="Cogito #001",
    description="Essai Cogito : une réflexion sur l'identité comme itération, entre le concept aristotélicien de puissance et une analogie mathématique du développement limité.",
    cover_path="assets/img/cogito-001-cover.webp",
    cover_credit="Hermann David Salomon Corrodi, Evening on the banks of the Nile (1905)",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_001_BODY,
    word_count=1090,
    date_published="2026-03-18",
    related=[
        ('essais/le-poids-de-lidentite.html', "Approfondit la même question : à quoi choisit-on vraiment de s'identifier."),
        ('essais/la-voie-par-defaut.html', 'Prolonge la réflexion sur le sens : choisir sa vie plutôt que la subir.'),
        ('essais/la-force-de-lintuition.html', "Une autre voie pour trouver sa direction, par l'intuition plutôt que la raison."),
    ],
)


PERSON_JSONLD_MARC_AURELE = """
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "Marc Aurèle",
  "alternateName": "Marcus Aurelius",
  "description": "Empereur romain (121-180) et philosophe stoïcien, auteur des Pensées pour moi-même.",
  "birthDate": "121",
  "deathDate": "180"
}
</script>"""

MARC_AURELE_BODY = '<p>Marc Aurèle écrit ses pensées les plus intimes en grec, pas en latin, la langue de son pouvoir. Plus frappant encore : ce texte n’était destiné à aucun lecteur, il devait même être détruit à sa mort. Il n’a survécu jusqu’à nous que par deux manuscrits, dont l’un a depuis disparu et ne nous est connu qu’à travers une traduction faite avant sa perte. Dix-huit siècles plus tard, ce carnet voué à la destruction est devenu l’un des livres les plus lus de l’histoire : <em>Pensées pour moi-même</em>.</p>\n<p>Entre 170 et 180, l’empereur l’écrit le soir, sous sa tente, entre deux campagnes militaires le long du Danube. Il ne s’adresse à aucun lecteur, à aucune postérité. Il se parle, pour tenir : souviens-toi de ce qui dépend de toi et de ce qui n’en dépend pas, ne t’emporte pas, fais ce que tu as à faire.</p>\n<p>C’est peut-être ce qui rend ce texte différent des grands traités de philosophie. Marc Aurèle n’essaie de convaincre personne. Il essaie de tenir.</p>\n<h2>Un homme qui avait toutes les raisons de craquer</h2>\n<p>Si quelqu’un avait une excuse légitime pour perdre patience, c’était lui. Marc Aurèle règne de 161 à 180, en pleine peste antonine (une épidémie qui tue sans doute plusieurs millions de personnes dans l’empire), en guerre quasi permanente aux frontières, et il perd plusieurs de ses enfants en bas âge. Il est à la fois l’homme le plus puissant du monde connu et quelqu’un d’épuisé, malade, qui écrit pour ne pas sombrer.</p>\n<p>C’est cette tension qui rend ses Pensées utiles aujourd’hui. Elles ne viennent pas d’un philosophe au calme dans son jardin, mais d’un homme en stress constant, qui cherche une méthode concrète pour ne pas y céder. Ce n’est pas un hasard si, presque deux mille ans plus tard, ce texte reste un point de départ si souvent cité sur <a href="../essais/la-paix-interieure.html">la paix intérieure</a>.</p>\n<figure><img alt="Buste de Marc Aurèle, art romain (marbre, domaine public)" loading="lazy" width="1100" height="733" src="../assets/img/philosophe-marc-aurele-fig1.webp"/><figcaption>Buste de Marc Aurèle</figcaption></figure>\n<h2>La seule question qui compte vraiment</h2>\n<p>Toute une partie des Pensées tourne autour d’une seule distinction, que les stoïciens appelleront plus tard la <strong>dichotomie du contrôle</strong> : ce qui dépend de moi (mes jugements, mes réactions, mes choix), et ce qui n’en dépend pas (les événements, les autres, la maladie, la mort).</p>\n<blockquote><p>« Nos troubles ne viennent que de l’idée tout intérieure que nous nous en faisons. [...] Supprime l’idée que tu t’es faite, et, du même coup, tu supprimes aussi ta plainte. Supprime le « Je suis blessé », et, du même coup, la blessure est supprimée également. »</p><p>Marc Aurèle, <em>Pensées pour moi-même</em>, Livre IV, 3 et 7</p></blockquote>\n<p>Ce n’est pas du déni. Marc Aurèle ne dit pas que la douleur n’existe pas : il dit qu’une plainte est un étage ajouté par nous, au-dessus de l’événement brut. Un genou qui cogne une table fait mal, qu’on s’en plaigne ou non. Retirer la plainte ne retire pas le choc. Ce qui disparaît, c’est seulement ce que le jugement y ajoutait.</p>\n<div class="newsletter-insert">\n  <img class="newsletter-insert-photo" src="../assets/img/vitruvian-man.webp" alt="Elouan Noël" loading="lazy" width="56" height="56" />\n  <div class="newsletter-insert-text">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener" class="hero-cta newsletter-insert-cta">S\'abonner →</a>\n</div>\n<h2>Un refuge que personne ne peut te confisquer</h2>\n<p>Marc Aurèle revient souvent à une image : celle d’un refuge intérieur, disponible à tout instant, qu’aucune circonstance extérieure ne peut atteindre.</p>\n<blockquote><p>« Tu peux toujours, quand tu le veux, à ton heure, trouver un asile en toi-même. »</p><p>Marc Aurèle, <em>Pensées pour moi-même</em>, Livre IV, 3</p></blockquote>\n<p>Les stoïciens appellent cette instance l’<strong>hégémonikon</strong> : la part de l’esprit qui juge et qui décide, et qu’aucune force extérieure ne peut contraindre à consentir contre son gré. Le philosophe Pierre Hadot parlera plus tard, à propos de Marc Aurèle précisément, d’une « citadelle intérieure ». Ce n’est pas une image de bien-être : c’est une description technique de ce qui, selon les stoïciens, nous appartient en propre et qu’un empire en guerre ne peut pas nous arracher.</p>\n<figure><img alt="Vallée du Danube dominée par une citadelle en hauteur" loading="lazy" width="1100" height="733" src="../assets/img/philosophe-marc-aurele-fig2.webp"/><figcaption>La frontière du Danube, où Marc Aurèle passa une grande partie de son règne</figcaption></figure>\n<h2>Agir maintenant, pas un jour</h2>\n<p>Les Pensées reviennent aussi, sans relâche, sur l’urgence d’agir.</p>\n<blockquote><p>« À toute heure, songe sérieusement, comme Romain et comme homme, à faire tout ce que tu as en mains [...] tu t’en débarrasseras si tu accomplis chacun de tes actes comme le dernier de ta vie. [...] Ne te conduis pas comme si tu devais vivre des millions d’années. »</p><p>Marc Aurèle, <em>Pensées pour moi-même</em>, Livre II, 5 et Livre IV, 17</p></blockquote>\n<p>Ce rappel n’est pas un conseil de productivité : c’est un réflexe proprement stoïcien, hérité de Chrysippe puis d’Épictète avant lui, qui consiste à juger chaque acte en lui-même, indépendamment de ce qui suit. Rome elle-même n’est, à l’échelle du temps, qu’un épisode : Marc Aurèle le sait, et c’est précisément ce qui, selon lui, rend chaque geste présent plus sérieux, pas moins.</p>\n<h2>Un stoïcien parmi d’autres</h2>\n<p>Marc Aurèle n’a jamais voulu fonder une école : il reprend, pour lui-même, une discipline déjà posée par Zénon de Citium trois siècles plus tôt, puis par Chrysippe, puis par Épictète, dont il a lu le Manuel, et par <a href="../essais/la-sagesse.html">Sénèque</a> un siècle avant lui. Ce qui rend ses Pensées particulières dans cette lignée n’est pas la doctrine, déjà fixée avant lui : c’est qu’elles la montrent appliquée en direct, par quelqu’un qui n’écrit pour aucun public et qui a tout à perdre s’il se trompe.</p>\n<p>Le philosophe Pierre Hadot, qui a consacré un livre entier à Marc Aurèle (<em>La Citadelle intérieure</em>), montre que cette discipline stoïcienne se décline en trois gestes : juger, désirer, agir. Les trois sections précédentes de cette page en sont, presque malgré elles, une illustration : accepter ce qui ne dépend pas de nous, trouver refuge dans ce qui nous appartient en propre, continuer d’agir sans attendre. Ce n’est pas l’<strong>ataraxie</strong> des épicuriens, qui vise l’absence de trouble, ni l’<strong>apatheia</strong> au sens où on l’entend parfois, l’indifférence : c’est une discipline qui n’élimine rien, mais qui apprend à agir juste au milieu de ce qu’on ne contrôle pas.</p>\n<figure><img alt="Manuscrit grec ancien, page manuscrite enluminée" loading="lazy" width="1100" height="498" src="../assets/img/philosophe-marc-aurele-fig3.webp"/><figcaption>Manuscrit grec ancien, langue dans laquelle Marc Aurèle écrivait ses Pensées</figcaption></figure>\n<p>Les Pensées n’ont été publiées qu’après sa mort. Marc Aurèle écrivait pour un lecteur unique, qui n’était autre que lui-même, en train d’essayer, sans certitude d’y parvenir, de rester cet homme qu’il décrit page après page. Dix-huit siècles plus tard, ce carnet privé se lit encore, non parce qu’il a réussi, mais parce qu’il a continué à écrire alors même qu’il n’en était pas sûr.</p>\n<h2>En bref</h2>\n<p style="margin-bottom:.6rem;">📌 <strong>Marc Aurèle (121-180) était un empereur romain et philosophe stoïcien</strong>, à la tête de l’Empire de 161 à 180. Il écrivait les <em>Pensées pour moi-même</em> en grec, et non en latin la langue de son pouvoir, pour lui seul, le soir sous sa tente, entre deux campagnes militaires sur le Danube.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Son concept central est la dichotomie du contrôle</strong> : distinguer ce qui dépend de nous (nos jugements, nos réactions) de ce qui n’en dépend pas (les événements, les autres), pour agir sur le premier sans s’épuiser à vouloir changer le second.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Il prolonge une lignée stoïcienne</strong> qui va de Zénon de Citium à Chrysippe, puis Épictète, dont il avait lu le Manuel, et Sénèque avant lui. Le philosophe Pierre Hadot y voit une discipline en trois gestes : juger, désirer, agir.</p>'

philosophe_marc_aurele_html = real_article_page(
    slug="marc-aurele",
    title="Marc Aurèle : les pensées d\'un empereur",
    chapo="Un empereur qui écrivait, seul le soir, pour apprendre à se gouverner avant de gouverner Rome.",
    ref="Philosophe",
    description="Marc Aurèle, empereur romain et philosophe stoïcien : ce que ses Pensées pour moi-même enseignent sur le contrôle de soi et le calme intérieur.",
    cover_path="assets/img/philosophe-marc-aurele-cover.webp",
    cover_credit="Nymphée antique (peinture néo-classique, domaine public)",
    tags=[("philosophes.html", "Philosophes")],
    body_html=MARC_AURELE_BODY,
    word_count=1209,
    date_published="2026-10-29",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_MARC_AURELE,
    related=[
        ("essais/la-paix-interieure.html", "Approfondit la paix intérieure, l\'objectif concret derrière la dichotomie du contrôle de Marc Aurèle."),
        ("essais/la-sagesse.html", "Sénèque, autre grande voix du stoïcisme, sur ce que la sagesse exige vraiment."),
        ("essais/la-peur.html", "La même discipline intérieure appliquée à une émotion différente : la peur."),
    ],
)


PERSON_JSONLD_SENEQUE = '\n<script type="application/ld+json">\n{\n  "@context": "https://schema.org",\n  "@type": "Person",\n  "name": "Sénèque",\n  "alternateName": "Lucius Annaeus Seneca",\n  "description": "Philosophe stoïcien romain (v. 4 av. J.-C. - 65 ap. J.-C.), précepteur puis conseiller de l’empereur Néron, auteur de De la brièveté de la vie et des Lettres à Lucilius.",\n  "birthDate": "-4",\n  "deathDate": "65"\n}\n</script>'

SENEQUE_BODY = '<p>Sénèque écrit <em>De la brièveté de la vie</em> pour convaincre un autre homme de prendre sa retraite, pas pour parler de la sienne. Le destinataire, Paulinus, son beau-père, dirige depuis des années l’approvisionnement en blé de Rome, une charge écrasante. Sénèque le presse de tout quitter pour vivre enfin, tant qu’il en a le temps.</p>\n<p>Lui-même n’en fera jamais rien. Précepteur puis conseiller de Néron, l’un des hommes les plus riches de Rome malgré des traités entiers sur le détachement vis-à-vis de l’argent, il reste au centre du pouvoir impérial jusqu’à ce que ce pouvoir finisse, en 65, par exiger sa mort.</p>\n<p>Cette tension entre ce qu’il écrit et ce qu’il vit est peut-être ce qui rend Sénèque si lisible aujourd’hui : ce n’est pas un sage retiré du monde, c’est un homme pris dedans, qui essaie malgré tout de penser clairement.</p>\n<h2>Ce n’est pas le temps qui manque, c’est nous qui le gaspillons</h2>\n<p>La thèse centrale de <em>De la brièveté de la vie</em> tient en une idée, posée dès les premières lignes : nous ne manquons pas de temps, nous en perdons beaucoup.</p>\n<blockquote><p>« Nous n’avons pas reçu une vie brève, nous l’avons rendue telle. »</p><p>Sénèque, <em>De la brièveté de la vie</em>, I</p></blockquote>\n<p>Sénèque ne parle pas d’un manque objectif : une vie humaine, dit-il, suffit largement pour accomplir ce qui compte vraiment, à condition de bien l’employer. Le problème n’est donc pas la durée, c’est l’usage : la dispersion, la procrastination, l’attente d’un moment plus favorable pour enfin vivre.</p>\n<figure><img alt="Buste antique dit de Sénèque (marbre)" loading="lazy" width="1100" height="733" src="../assets/img/philosophe-seneque-fig1.webp"/><figcaption>Buste antique dit de Sénèque (marbre)</figcaption></figure>\n<h2>Les occupati : ceux qui existent sans jamais vivre</h2>\n<p>Sénèque distingue deux mots qu’on confond trop souvent : exister et vivre. Les <strong>occupati</strong>, les affairés, sont de son point de vue les plus exposés à cette confusion : pris dans les dossiers, les obligations sociales, la poursuite d’une carrière, ils laissent filer leur vie sans jamais vraiment l’habiter.</p>\n<blockquote><p>« Une grande partie de notre vie s’écoule à mal agir, la plus grande part à ne rien faire, et la vie tout entière à faire autre chose que ce qu’il faudrait. »</p><p>Sénèque, <em>De la brièveté de la vie</em>, I</p></blockquote>\n<p>Ce n’est qu’au moment de mourir, remarque Sénèque, que ces hommes-là s’aperçoivent à quel point leur vie a été courte : non pas parce qu’elle l’était réellement, mais parce qu’ils ne l’ont pour ainsi dire jamais vécue, seulement traversée.</p>\n<div class="newsletter-insert">\n  <img class="newsletter-insert-photo" src="../assets/img/vitruvian-man.webp" alt="Elouan Noël" loading="lazy" width="56" height="56" />\n  <div class="newsletter-insert-text">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener" class="hero-cta newsletter-insert-cta">S’abonner →</a>\n</div>\n<h2>Reprendre le temps qu’on donne aux autres</h2>\n<p>Sénèque ne se contente pas de décrire le problème : il en cherche la cause. Selon lui, nous protégeons farouchement nos biens matériels, mais nous distribuons notre temps sans y penser, à quiconque le demande.</p>\n<p>Personne n’accepterait de céder sa maison ou son argent au premier venu ; presque tout le monde accepte pourtant de céder ses heures, ses journées, à des obligations qu’il n’a jamais vraiment choisies. Le temps, parce qu’il est invisible, semble ne rien coûter, jusqu’à ce qu’il n’en reste plus.</p>\n<figure><img alt="Cadran solaire de poche en laiton, avec boussole" loading="lazy" width="1100" height="825" src="../assets/img/philosophe-seneque-fig2.webp"/><figcaption>Cadran solaire de poche en laiton, avec boussole</figcaption></figure>\n<h2>Sénèque et les stoïciens</h2>\n<p>Sénèque appartient à la génération romaine du stoïcisme, trois siècles après que Zénon de Citium a fondé l’école à Athènes et que Chrysippe l’a systématisée. Contrairement à eux, il n’écrit pas de traités théoriques : il préfère la lettre et l’essai, adressés à des proches, pour faire de la philosophie un exercice concret plutôt qu’un système.</p>\n<p>C’est cette même discipline qu’on retrouvera, un siècle plus tard, chez <a href="../philosophes/marc-aurele.html">Marc Aurèle</a>, qui cite lui aussi Sénèque parmi ses prédécesseurs. Une autre de ses pensées, sur l’<strong>accessibilité de la sagesse</strong>, est déjà commentée dans l’édition Intracogito n°011, <a href="../essais/la-sagesse.html">La sagesse</a>.</p>\n<blockquote><p>« La sagesse est offerte à tous, elle est accessible, encore faut-il la désirer. »</p><p>Sénèque</p></blockquote>\n<figure><img alt="Le Panthéon de Rome, exemple d’architecture de la Rome antique" loading="lazy" width="1100" height="660" src="../assets/img/philosophe-seneque-fig3.webp"/><figcaption>Le Panthéon de Rome, exemple d’architecture de la Rome antique</figcaption></figure>\n<h2>Pourquoi le lire aujourd’hui</h2>\n<p>L’argument de Sénèque n’a pas vieilli : un agenda saturé, des notifications qui réclament l’attention en continu, l’idée qu’on « vivra vraiment » plus tard, une fois tel objectif atteint. Il ne propose pas de méthode de productivité : il propose de se demander, régulièrement, à qui et à quoi on donne vraiment ses heures, et si c’est bien ce qu’on aurait choisi.</p>\n<h2>En bref</h2>\n<p style="margin-bottom:.6rem;">📌 <strong>Sénèque (v. 4 av. J.-C. - 65 ap. J.-C.) était un philosophe stoïcien romain</strong>, précepteur puis conseiller de l’empereur Néron, qui finira par le contraindre au suicide malgré des années de loyauté.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Dans De la brièveté de la vie, il soutient que nous ne manquons pas de temps</strong>, mais que nous le gaspillons : la vie suffit à ce qui compte vraiment, à condition de ne pas la céder sans y penser à des obligations qu’on n’a jamais choisies.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Il distingue exister et vivre</strong> : les occupati, pris dans les affaires et les obligations sociales, ne s’aperçoivent de la brièveté de leur vie qu’au moment de mourir, faute de l’avoir vraiment habitée avant.</p>'

philosophe_seneque_html = real_article_page(
    slug="seneque",
    title="S\u00e9n\u00e8que : la bri\u00e8vet\u00e9 de la vie",
    chapo="Pr\u00e9cepteur puis conseiller de N\u00e9ron, l\u2019un des hommes les plus riches de Rome, S\u00e9n\u00e8que passe sa vie enti\u00e8re au centre du pouvoir. Dans De la bri\u00e8vet\u00e9 de la vie, il explique que nous ne manquons pas de temps : nous le perdons, en vivant comme si nous avions l\u2019\u00e9ternit\u00e9 devant nous.",
    ref="Philosophe",
    description="S\u00e9n\u00e8que, philosophe sto\u00efcien et conseiller de N\u00e9ron : pourquoi nous ne manquons pas de temps selon lui, mais le gaspillons, dans De la bri\u00e8vet\u00e9 de la vie.",
    cover_path="assets/img/philosophe-seneque-cover.webp",
    cover_credit="Vue de Venise, San Giorgio Maggiore au crépuscule",
    tags=[("philosophes.html", "Philosophes")],
    body_html=SENEQUE_BODY,
    word_count=863,
    date_published="2026-11-01",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_SENEQUE,
    related=[
        ("essais/le-temps.html", "Approfondit le rapport au temps, au c\u0153ur de tout l\u2019argument de S\u00e9n\u00e8que sur la bri\u00e8vet\u00e9 de la vie."),
        ("essais/la-responsabilite.html", "Le m\u00eame geste sto\u00efcien appliqu\u00e9 \u00e0 nos choix : assumer ce qui d\u00e9pend vraiment de nous, plut\u00f4t que de le subir."),
        ("essais/les-priorites.html", "Pour aller plus loin : comment choisir ce qui m\u00e9rite vraiment le temps qu\u2019on lui donne."),
    ],
)

# ---------------------------------------------------------------------------
# PAGES PILIERS (Philosophes / Concepts / Comparatifs / Mouvements) : source
# unique pour le stock de pages pretes. Ajouter une page ici (avec sa date de
# publication, en phase avec le date_published passe a real_article_page plus
# haut) suffit a la faire apparaitre partout le jour venu : fichier genere,
# carte de rubrique, lien de sous-theme, index de recherche, sitemap. Avant
# cette date : rien de tout ca n'existe, la page est en stock, prete, invisible.
# Pour ajouter une future page pilier : l'ecrire comme marc-aurele/seneque
# ci-dessus (real_article_page), puis ajouter une entree ici.
# ---------------------------------------------------------------------------
PILIER_PAGES = [
    {
        "category": "philosophes", "subtopic": "Marc Aurèle", "date": "2026-10-29",
        "href": "philosophes/marc-aurele.html", "title": "Marc Aurèle",
        "chapo": "Garder son calme face à ce qu'on ne contrôle pas",
        "img": "assets/img/philosophe-marc-aurele-cover.webp", "html": philosophe_marc_aurele_html,
    },
    {
        "category": "philosophes", "subtopic": "Sénèque", "date": "2026-11-01",
        "href": "philosophes/seneque.html", "title": "Sénèque",
        "chapo": "Pourquoi nous ne manquons pas de temps, mais le gaspillons",
        "img": "assets/img/philosophe-seneque-cover.webp", "html": philosophe_seneque_html,
    },
]

PILIER_FILES = {}
PILIER_PAGES_FOR_SEARCH = []
HOME_PILIERS = []  # pages piliers en ligne, ajoutées à la grille de l'accueil et à la page Essais

def _register_pilier_page(p):
    """Enregistre une page pilier due : fichier, carte de rubrique, lien de
    sous-thème, entrée ARTICLES_BY_HREF (pour related=[...] d'une page suivante),
    index de recherche. Une page pilier qui doit en référencer une autre via
    related=[...] doit être définie et enregistrée APRÈS celle-ci (ARTICLES_BY_HREF
    se remplit au fur et à mesure, pas à l'avance)."""
    if not is_due(p["date"]):
        print(f"[en stock] {p['title']} ({p['category']}) : prevu le {p['date']}, pas encore en ligne")
        _remove_stale_file(p['href'])
        return
    cat = RUBRIQUES[p["category"]]
    cat.setdefault("real_cards", []).append({
        "href": p["href"], "meta": cat["label"], "title": p["title"],
        "chapo": p["chapo"], "author": "Elouan Noël", "img": p["img"], "date": p["date"],
    })
    HOME_PILIERS.append({"href": p["href"], "meta": cat["label"], "title": p["title"], "chapo": p["chapo"], "img": p["img"], "date": p["date"]})
    if p.get("subtopic"):
        cat.setdefault("subtopic_links", {})[p["subtopic"]] = p["href"]
    ARTICLES_BY_HREF[p["href"]] = {"href": p["href"], "meta": cat["label"], "title": p["title"], "chapo": p["chapo"], "img": p["img"], "date": p["date"]}
    PILIER_FILES[p["href"]] = p["html"]
    PILIER_PAGES_FOR_SEARCH.append({
        "href": p["href"], "meta": cat["label"], "chapo": cat["label"], "title": p["title"], "img": p["img"],
    })

for _p in PILIER_PAGES:
    _register_pilier_page(_p)


CONCEPT_ASCESE_BODY = '<p>Dans une lettre à son ami Lucilius, <a href="../philosophes/seneque.html">Sénèque</a> raconte une habitude qu’il s’impose volontairement, quelques jours par mois : manger la nourriture la plus grossière, porter des vêtements rêches, dormir sur une paillasse dure, et se demander, chaque soir : « Est-ce vraiment cela que je redoutais ? » Il n’est pourtant pas pauvre. C’est l’un des hommes les plus riches de Rome. Il s’entraîne, délibérément, à ce qu’il craint.</p>\n<p>Ce que Sénèque pratique a un nom : l’<strong>ascèse</strong>.</p>\n<h2>Askesis : l’entraînement, pas la punition</h2>\n<p>Le mot grec <em>askesis</em> ne désigne, à l’origine, rien de religieux ni de douloureux : c’est le terme qu’on emploie pour l’entraînement d’un athlète. S’exercer, répéter un geste jusqu’à ce qu’il devienne une seconde nature. Les philosophes grecs, d’abord les cyniques puis les stoïciens, reprennent ce mot pour désigner un entraînement du même ordre, mais appliqué au jugement et au désir plutôt qu’au corps.</p>\n<p>C’est une nuance importante, qu’on perd souvent aujourd’hui : l’ascèse philosophique n’est pas l’<strong>ascétisme</strong> au sens où on l’entend parfois, une privation subie comme une punition ou un sacrifice religieux. C’est un exercice choisi, borné dans le temps, qu’on peut arrêter quand on veut. La différence n’est pas cosmétique : c’est justement parce qu’elle est choisie et temporaire que l’ascèse philosophique renforce, là où la privation subie, elle, épuise.</p>\n<figure><img alt="Pain et verre d’eau sur une table en bois, repas frugal" loading="lazy" width="1100" height="660" src="../assets/img/concept-ascese-fig1.webp"/><figcaption>Pain et verre d’eau sur une table en bois, repas frugal</figcaption></figure>\n<h2>Diogène, l’ascèse poussée à l’extrême</h2>\n<p>Si Sénèque pratique l’ascèse par courtes périodes, le cynique <strong>Diogène de Sinope</strong> en fait un mode de vie permanent : il possède à peine plus qu’un manteau et une écuelle, dort dans un tonneau, et mendie sa nourriture, convaincu que chaque besoin dont on se libère est une parcelle de liberté gagnée sur la dépendance aux choses.</p>\n<blockquote><p>« Ôte-toi de mon soleil. »</p><p>Diogène de Sinope, répondant à Alexandre le Grand venu lui demander ce qu’il pouvait faire pour lui (anecdote rapportée par Diogène Laërce)</p></blockquote>\n<p>L’homme le plus puissant du monde connu lui propose n’importe quelle faveur ; Diogène ne lui demande que de ne pas lui faire d’ombre. L’anecdote a sans doute été enjolivée au fil des siècles, mais elle illustre exactement ce que l’ascèse cynique visait : posséder si peu qu’aucun pouvoir extérieur n’a plus de prise sur vous.</p>\n<figure><img alt="Alexandre le Grand venant trouver Diogène assis près de son tonneau" loading="lazy" width="1100" height="790" src="../assets/img/concept-ascese-fig2.webp"/><figcaption>Alexandre le Grand venant trouver Diogène assis près de son tonneau</figcaption></figure>\n<h2>Pourquoi s’imposer volontairement un manque</h2>\n<p>Le mécanisme derrière l’ascèse est presque une idée d’exposition : on s’habitue à une situation redoutée en la vivant un peu, à dose choisie, pour en mesurer le poids réel. La plupart du temps, ce poids est plus léger qu’on ne l’imaginait. Ce n’est pas le manque qui inquiète le plus, au fond, c’est la peur du manque : en s’y frottant volontairement, on désamorce une part de cette peur, et on découvre qu’on dépend de bien moins de choses qu’on ne le pensait pour aller bien.</p>\n<p>C’est aussi, d’une autre manière, ce que Sénèque développe ailleurs sur le renoncement à ce qui ne dépend pas vraiment de nous : on retrouve cette même logique, appliquée au temps plutôt qu’aux biens matériels, dans l’essai Cogito sur <a href="../essais/le-renoncement.html">le renoncement</a>.</p>\n<div class="newsletter-insert">\n  <img class="newsletter-insert-photo" src="../assets/img/vitruvian-man.jpg" alt="Elouan Noël" loading="lazy" width="56" height="56" />\n  <div class="newsletter-insert-text">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener" class="hero-cta newsletter-insert-cta">S’abonner →</a>\n</div>\n<h2>Ce que ce n’est pas</h2>\n<p>L’ascèse philosophique n’est pas une compétition avec soi-même, ni une façon détournée de se punir ou de se priver par culpabilité. Ce n’est pas non plus l’esthétique du minimalisme qu’on affiche pour montrer qu’on sait s’en passer : l’exercice n’a de sens que s’il reste discret, sans spectateur, fait pour soi. Et ce n’est surtout pas une affaire de restriction alimentaire ou de performance physique : le point n’est jamais le manque lui-même, c’est ce qu’il révèle sur ce dont on a vraiment besoin.</p>\n<figure><img alt="Ermitage perché au sommet d’un piton rocheux" loading="lazy" width="1100" height="619" src="../assets/img/concept-ascese-fig3.webp"/><figcaption>Ermitage perché au sommet d’un piton rocheux</figcaption></figure>\n<p>Un ermitage juché au sommet d’un piton rocheux, visible à des kilomètres à la ronde, résume bien cette dérive\xa0: se retirer du monde de façon si spectaculaire que tout le monde est censé le remarquer. Ce n’est plus un exercice, c’est une mise en scène, et une mise en scène a besoin d’un public, exactement ce que l’ascèse, bien pratiquée, cherche à ne pas être.</p>\n<h2>L’exercice au quotidien</h2>\n<p>Pas besoin d’imiter Diogène pour en retenir quelque chose d’utile. Choisir, un jour ou une semaine, de se passer d’un confort qu’on utilise sans y penser : la livraison à domicile, les notifications, la voiture pour un trajet qu’on pourrait marcher, les achats impulsifs. L’idée n’est pas de souffrir, c’est de vérifier, concrètement, à quel point on dépend réellement de ce dont on croit dépendre.</p>\n<h2>En bref</h2>\n<p style="margin-bottom:.6rem;">📌 <strong>L’ascèse (du grec <em>askesis</em>, « entraînement ») désigne à l’origine l’exercice d’un athlète</strong>, un sens repris par les philosophes grecs pour désigner un entraînement du jugement et du désir, pas du corps.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Elle ne doit pas être confondue avec l’ascétisme religieux ou la privation subie</strong> : c’est un exercice choisi et borné dans le temps, que l’on peut arrêter quand on veut, ce qui renforce plutôt que n’épuise.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Son principe est de désamorcer la peur du manque en s’y frottant volontairement</strong>, à dose choisie, pour découvrir qu’on dépend souvent de bien moins de choses qu’on ne l’imaginait pour aller bien.</p>'

concept_ascese_html = real_article_page(
    slug="ascese",
    title="Ascèse : s’imposer une discipline qu’on choisit",
    chapo="Quelques jours par mois, Sénèque, l’un des hommes les plus riches de Rome, mangeait comme un pauvre et dormait à même le sol. Ce qu’il pratiquait a un nom : l’ascèse.",
    ref="Concept",
    description="L’ascèse expliquée simplement : son origine grecque (l’entraînement, pas la punition), la pratique de Sénèque et de Diogène, pourquoi s’imposer un manque volontaire fonctionne, et comment l’exercer au quotidien.",
    cover_path="assets/img/concept-ascese-cover.webp",
    cover_credit="Promeneur solitaire au bord de l’eau, au crépuscule",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_ASCESE_BODY,
    word_count=875,
    date_published="2026-11-01",
    section="concepts",
    related=[
        ("philosophes/seneque.html", "Le philosophe romain dont la lettre à Lucilius sur la pauvreté volontaire ouvre cette page."),
        ("essais/le-renoncement.html", "La même logique du détachement choisi, appliquée au temps plutôt qu’aux biens matériels."),
        ("essais/la-liberte.html", "Ce qu’on gagne en réduisant ce dont on dépend : une autre définition possible de la liberté."),
    ],
)
_PILIER_ASCESE = {
    "category": "concepts", "date": "2026-11-08",
    "href": "concepts/ascese.html", "title": "Ascèse",
    "chapo": "Pourquoi s'imposer volontairement un manque",
    "img": "assets/img/concept-ascese-cover.webp", "html": concept_ascese_html,
}
PILIER_PAGES.append(_PILIER_ASCESE)
_register_pilier_page(_PILIER_ASCESE)


COMPARATIF_STOICISME_EPICURISME_BODY = '<p>À quelques années d’écart, dans la même ville, deux écoles ouvrent leurs portes. Vers 306 avant notre ère, Épicure achète un jardin à Athènes et y installe une communauté de disciples, hommes, femmes et esclaves confondus, fait rarissime pour l’époque. Une décennie plus tard, Zénon de Citium commence à enseigner sous un portique peint, à quelques centaines de mètres de là.</p>\n<p>Les deux écoles naissent dans le même contexte : la mort d’Alexandre le Grand a fait éclater son empire, les cités grecques ont perdu leur autonomie politique, et le monde paraît soudain beaucoup plus instable qu’il ne l’était du temps de Platon et d’Aristote. Stoïciens et épicuriens répondent à la même question, celle de la tranquillité dans un monde incertain, par deux voies presque opposées.</p>\n<table>\n<thead><tr><th></th><th>Stoïcisme</th><th>Épicurisme</th></tr></thead>\n<tbody>\n<tr><td>Fondateur</td><td>Zénon de Citium</td><td>Épicure</td></tr>\n<tr><td>Le seul vrai bien</td><td>La vertu</td><td>Le plaisir, bien compris</td></tr>\n<tr><td>Rapport au monde</td><td>S’engager, agir selon son devoir</td><td>Se retirer, « vivre caché »</td></tr>\n<tr><td>Rapport à la douleur</td><td>L’affronter avec discernement</td><td>L’éviter par une vie simple</td></tr>\n<tr><td>Objectif final</td><td>La tranquillité par la vertu</td><td>La tranquillité par le plaisir mesuré</td></tr>\n</tbody>\n</table>\n<h2>Qu’est-ce que le stoïcisme</h2>\n<p>Pour les stoïciens, le seul vrai bien, c’est la <strong>vertu</strong> : agir avec justice et discernement, quelles que soient les circonstances. Tout le reste, la santé, la richesse, la réputation, est « indifférent » : ni bon ni mauvais en soi. La pratique centrale, la <a href="../philosophes/marc-aurele.html">dichotomie du contrôle</a>, consiste à distinguer ce qui dépend de nous de ce qui n’en dépend pas, et à n’investir son énergie que dans la première catégorie. C’est une philosophie de l’engagement : on reste dans le monde, on agit, on assume des responsabilités publiques, et on travaille son jugement plutôt que les circonstances elles-mêmes. Le détail de cette doctrine est développé sur la page consacrée au <a href="../mouvements/stoicisme.html">stoïcisme</a>.</p>\n<h2>Qu’est-ce que l’épicurisme</h2>\n<p>Pour Épicure, le seul vrai bien, c’est le <strong>plaisir</strong>, mais pas au sens où on l’entend d’ordinaire. Le plaisir épicurien, c’est d’abord l’absence de douleur physique, l’<em>aponia</em>, et de trouble de l’âme, l’<em>ataraxie</em>, pas l’accumulation d’expériences intenses. Un repas simple apaise la faim aussi bien qu’un banquet ; au-delà, on n’ajoute que des désirs superflus, source de nouvelles inquiétudes.</p>\n<blockquote><p>« Ne crains pas Dieu, ne t’inquiète pas de la mort ; ce qui est bon est facile à se procurer, et ce qui est terrible est facile à supporter. »</p><p>Épicure, résumé en quatre points connu sous le nom de <em>Tétrapharmakos</em></p></blockquote>\n<p>Cette sérénité passe par le retrait plutôt que par l’action : Épicure recommandait de <strong>vivre caché</strong>, loin des ambitions politiques et de leurs déceptions, entouré d’un petit cercle d’amis choisis, qu’il considérait comme le plus sûr des plaisirs.</p>\n<figure><img alt="Le Jardin d’Épicure, à l’écart de l’agitation de la cité" loading="lazy" width="1024" height="743" src="../assets/img/comparatif-stoicisme-vs-epicurisme-fig1.webp"/><figcaption>Le Jardin d’Épicure, à l’écart de l’agitation de la cité</figcaption></figure>\n<h2>Ce qui les rapproche</h2>\n<p>Les deux écoles visent exactement le même état intérieur, que les deux appellent d’ailleurs par le même mot : l’<strong>ataraxie</strong>, l’absence de trouble. Toutes deux rejettent la peur superstitieuse des dieux et de la mort comme un obstacle à une vie tranquille. Toutes deux sont des philosophies pratiques avant d’être des systèmes théoriques : on ne les étudie pas, on les exerce, au jour le jour, par de petits ajustements répétés plutôt que par une conversion soudaine.</p>\n<figure><img alt="Le Portique peint de l’agora d’Athènes, où Zénon enseignait en public" loading="lazy" width="1024" height="743" src="../assets/img/comparatif-stoicisme-vs-epicurisme-fig2.webp"/><figcaption>Le Portique peint de l’agora d’Athènes, où Zénon enseignait en public</figcaption></figure>\n<h2>Ce qui les oppose vraiment</h2>\n<p>La vraie ligne de fracture n’est pas le plaisir contre la vertu, c’est <strong>l’engagement contre le retrait</strong>. Le stoïcien reste dans la cité, prend des responsabilités, affronte directement ce qui le dérange, convaincu que la vertu ne se prouve que dans l’action. L’épicurien se retire d’un monde jugé trop instable pour qu’on y investisse son bonheur, et cultive un espace réduit mais maîtrisé : son jardin, ses amis, ses besoins simplifiés.</p>\n<p>Ce n’est pas un hasard si le stoïcisme a produit un empereur, <a href="../philosophes/marc-aurele.html">Marc Aurèle</a>, pendant que l’épicurisme a surtout produit des communautés retirées : les deux philosophies restent fidèles, jusque dans leurs résultats concrets, à ce qu’elles prêchent.</p>\n<div class="newsletter-insert">\n  <img class="newsletter-insert-photo" src="../assets/img/vitruvian-man.jpg" alt="Elouan Noël" loading="lazy" width="56" height="56" />\n  <div class="newsletter-insert-text">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener" class="hero-cta newsletter-insert-cta">S’abonner →</a>\n</div>\n<figure><img alt="Un repas simple entre amis, l’idéal épicurien du plaisir mesuré" loading="lazy" width="1100" height="733" src="../assets/img/comparatif-stoicisme-vs-epicurisme-fig3.webp"/><figcaption>Un repas simple entre amis, l’idéal épicurien du plaisir mesuré</figcaption></figure>\n<h2>Lequel choisir au quotidien</h2>\n<p>Face à une contrariété, un stoïcien se demande d’abord ce qui, dans la situation, dépend encore de lui, pour continuer d’agir malgré tout. Un épicurien se demande plutôt si le désir ou l’ambition à l’origine de cette contrariété était vraiment nécessaire, et s’il ne vaudrait pas mieux le laisser tomber. Les deux questions sont utiles, et rien n’empêche de les poser toutes les deux : garder l’exigence stoïcienne pour ce qu’on a choisi d’assumer, et la simplicité épicurienne pour tout ce qu’on pourrait simplement cesser de vouloir.</p>\n<h2>En bref</h2>\n<p style="margin-bottom:.6rem;">📌 <strong>Même objectif, deux chemins opposés.</strong> Stoïciens et épicuriens visent tous les deux la tranquillité intérieure, mais le stoïcien l’atteint en s’engageant dans le monde et en travaillant son jugement, l’épicurien en se retirant d’un monde jugé trop instable.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>La vraie opposition n’est pas plaisir contre vertu.</strong> C’est l’engagement contre le retrait : l’un reste et agit, l’autre se protège en réduisant ses besoins et son exposition au monde.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Les deux se pratiquent, elles ne s’étudient pas.</strong> Que ce soit par la dichotomie du contrôle ou par le tri entre désirs nécessaires et désirs superflus, les deux écoles proposent un exercice quotidien, pas une théorie à connaître.</p>'

comparatif_stoicisme_vs_epicurisme_html = real_article_page(
    slug="stoicisme-vs-epicurisme",
    title="Stoïcisme vs épicurisme : quelles différences ?",
    chapo="Nées à quelques années et quelques rues d’écart, à Athènes, ces deux écoles visent le même calme intérieur par deux voies presque opposées : l’engagement contre le retrait.",
    ref="Comparatif",
    description="Stoïcisme et épicurisme comparés : leurs fondateurs, leurs doctrines, ce qui les rapproche (l’ataraxie) et ce qui les oppose vraiment (l’engagement contre le retrait), avec une application concrète au quotidien.",
    cover_path="assets/img/comparatif-stoicisme-vs-epicurisme-cover.webp",
    cover_credit="Côte rocheuse de la Méditerranée",
    tags=[("comparatifs.html", "Comparatifs")],
    body_html=COMPARATIF_STOICISME_EPICURISME_BODY,
    word_count=918,
    date_published="2026-11-17",
    section="comparatifs",
    related=[
        ("philosophes/marc-aurele.html", "La dichotomie du contrôle, l’exercice stoïcien central, appliquée à une vie d’empereur."),
        ("philosophes/seneque.html", "Un stoïcien romain qui cite pourtant régulièrement Épicure avec admiration dans ses lettres."),
        ("essais/le-bonheur.html", "Un angle plus personnel sur la même question : qu’est-ce qui rend vraiment heureux."),
    ],
)

MOUVEMENT_STOICISME_BODY = '<p>Zénon de Citium est un marchand phénicien qui fait naufrage près du Pirée, au large d’Athènes, vers 300 avant notre ère. Sa cargaison entière de pourpre coule avec le bateau. En attendant de refaire sa vie, il entre par hasard dans une librairie d’Athènes et tombe sur un livre consacré à Socrate. Il demande au libraire où l’on peut rencontrer des hommes comme celui-là. Un passant qui traverse la rue au même moment, un philosophe nommé Cratès : le libraire le lui montre. Zénon le suit. Il ne quittera plus jamais la philosophie.</p>\n<p>Il fonde son école quelques années plus tard, sous un portique peint d’Athènes, la <em>Stoa Poikile</em>, qui donnera son nom au mouvement : le stoïcisme.</p>\n<p>L’anecdote est rapportée par Diogène Laërce, plusieurs siècles après les faits, et a sans doute été enjolivée avec le temps. Mais le mot qu’on prête à Zénon, repensant au naufrage qui a tout changé pour lui, résume déjà l’esprit de l’école qu’il allait fonder : « Je viens de faire un bon voyage, puisque j’ai fait naufrage. »</p>\n<h2>Vivre selon la raison, pas selon l’humeur</h2>\n<p>Le stoïcisme part d’une idée simple : l’univers est traversé par un ordre rationnel, une raison, le <em>logos</em>, et la sagesse consiste à vivre en accord avec lui plutôt qu’à lutter contre. Ce qui dépend de nous, c’est notre jugement sur les choses, nos désirs, nos actions. Ce qui n’en dépend pas, c’est à peu près tout le reste : la santé, la réputation, la météo, les décisions des autres.</p>\n<p>Le seul vrai bien, pour un stoïcien, c’est la <strong>vertu</strong> : agir avec justice, courage, tempérance et discernement, quelles que soient les circonstances. Pas la richesse, pas le confort, pas même la bonne réputation : ce sont des choses « indifférentes », ni bonnes ni mauvaises en soi, qu’on peut préférer sans en dépendre.</p>\n<blockquote><p>« N’explique pas ta philosophie. Incarne-la. »</p><p>Épictète</p></blockquote>\n<p>Ce n’est pas un hasard si cette phrase vient d’Épictète, un esclave affranchi devenu professeur de philosophie : chez les stoïciens, une idée ne vaut que par ce qu’elle change dans une vie réellement vécue, jamais par sa seule cohérence sur le papier.</p>\n<figure><img alt="Athènes et son Portique peint, berceau du stoïcisme vers 300 avant notre ère" loading="lazy" width="1024" height="748" src="../assets/img/mouvement-stoicisme-fig1.webp"/><figcaption>Athènes et son Portique peint, berceau du stoïcisme vers 300 avant notre ère</figcaption></figure>\n<h2>Ce qui dépend de nous, ce qui n’en dépend pas</h2>\n<p>Cette distinction, les stoïciens l’appellent la <strong>dichotomie du contrôle</strong>. Elle structure toute la pratique stoïcienne : trier, à chaque instant, ce qu’on peut réellement changer de ce qu’on ne peut que subir, et n’investir son énergie que dans la première catégorie. Elle est déjà développée en détail, geste par geste, sur la page consacrée à <a href="../philosophes/marc-aurele.html">Marc Aurèle</a>, qui en a fait l’exercice central de sa vie d’empereur.</p>\n<h2>De Zénon aux empereurs : une philosophie qui traverse les siècles</h2>\n<p>Après Zénon, l’école passe à Cléanthe puis à Chrysippe, qui la systématise au point qu’on dira de lui : « sans Chrysippe, pas de Portique. » Mais c’est trois siècles plus tard, à Rome, que le stoïcisme trouve le visage qu’on lui connaît le mieux aujourd’hui, incarné par trois hommes aux conditions opposées : un esclave affranchi, Épictète, un conseiller impérial immensément riche, <a href="../philosophes/seneque.html">Sénèque</a>, et un empereur, <a href="../philosophes/marc-aurele.html">Marc Aurèle</a>. La même discipline s’applique aux trois, quel que soit leur rang : ce qui dépend de nous ne change pas selon qu’on possède tout ou rien.</p>\n<figure><img alt="Sous une tente, sur le front du Danube, Marc Aurèle écrit ses Pensées pour lui-même" loading="lazy" width="1024" height="748" src="../assets/img/mouvement-stoicisme-fig2.webp"/><figcaption>Sous une tente, sur le front du Danube, Marc Aurèle écrit ses Pensées pour lui-même</figcaption></figure>\n<div class="newsletter-insert">\n  <img class="newsletter-insert-photo" src="../assets/img/vitruvian-man.jpg" alt="Elouan Noël" loading="lazy" width="56" height="56" />\n  <div class="newsletter-insert-text">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href="https://elouannoel.substack.com/" target="_blank" rel="noopener" class="hero-cta newsletter-insert-cta">S’abonner →</a>\n</div>\n<h2>Ce que le stoïcisme n’est pas</h2>\n<p>Dans le langage courant, être « stoïque » veut dire encaisser sans broncher, ne rien ressentir. Ce n’est pas ce que les stoïciens appelaient l’<em>apatheia</em> : non pas l’absence d’émotion, mais l’absence des passions destructrices qui naissent d’un jugement faux sur ce qui compte vraiment. Un stoïcien peut aimer, s’inquiéter pour un proche, ressentir de la joie : ce qu’il travaille à éviter, c’est de se laisser submerger par une émotion fondée sur une erreur de jugement, comme croire qu’un évènement extérieur peut, à lui seul, détruire sa vie.</p>\n<p>Cette nuance le distingue aussi de l’autre grande école née au même siècle à Athènes : l’épicurisme, qui vise lui aussi une forme de tranquillité, l’<em>ataraxie</em>, mais par une voie presque opposée, le retrait plutôt que l’engagement dans le monde. Le détail de cette opposition fait l’objet d’une page à part, <a href="../comparatifs/stoicisme-vs-epicurisme.html">stoïcisme contre épicurisme</a>.</p>\n<figure><img alt="Le forum romain : pour les stoïciens, la sagesse se pratique aussi au milieu des autres" loading="lazy" width="1100" height="733" src="../assets/img/mouvement-stoicisme-fig3.webp"/><figcaption>Le forum romain : pour les stoïciens, la sagesse se pratique aussi au milieu des autres</figcaption></figure>\n<h2>L’appliquer au quotidien</h2>\n<p>Trois exercices stoïciens, documentés depuis l’Antiquité, tiennent encore aujourd’hui sans aucun aménagement.</p>\n<p>Le matin, anticiper calmement ce qui peut mal tourner dans la journée, non pour s’angoisser à l’avance, mais pour ne pas être pris au dépourvu le moment venu. Le soir, repasser la journée écoulée sans complaisance ni culpabilité excessive : qu’ai-je bien fait, qu’ai-je raté, qu’aurais-je pu faire autrement. Et, à chaque contrariété, se poser une seule question avant de réagir : est-ce que ceci dépend vraiment de moi ?</p>\n<h2>En bref</h2>\n<p style="margin-bottom:.6rem;">📌 <strong>Le stoïcisme est une école philosophique fondée à Athènes vers 300 av. J.-C. par Zénon de Citium</strong>, qui enseignait sous un portique peint (la Stoa), d’où le nom de l’école.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Sa doctrine centrale tient dans la dichotomie du contrôle</strong> : distinguer ce qui dépend de nous (jugements, désirs, actions) de ce qui n’en dépend pas, et ne placer sa tranquillité que dans la première catégorie.</p>\n<p style="margin-bottom:.6rem;">📌 <strong>Être stoïque ne veut pas dire ne rien ressentir</strong> : l’apatheia stoïcienne vise à se libérer des passions nées d’un jugement faux, pas à supprimer les émotions elles-mêmes.</p>'

mouvement_stoicisme_html = real_article_page(
    slug="stoicisme",
    title="Stoïcisme : une philosophie à mettre en pratique",
    chapo="Né d’un naufrage et d’une ruine financière, le stoïcisme n’a jamais été conçu comme une théorie à réciter, mais comme une discipline à exercer, jour après jour.",
    ref="Mouvement",
    description="Le stoïcisme expliqué simplement : son origine avec Zénon de Citium, sa doctrine centrale (la dichotomie du contrôle), ce qu’il n’est pas, et comment l’appliquer concrètement au quotidien.",
    cover_path="assets/img/mouvement-stoicisme-cover.webp",
    cover_credit="Phare dans la tempête, sous la lune",
    tags=[("mouvements.html", "Mouvements")],
    body_html=MOUVEMENT_STOICISME_BODY,
    word_count=981,
    date_published="2026-11-17",
    section="mouvements",
    related=[
        ("philosophes/marc-aurele.html", "La dichotomie du contrôle expliquée en détail, appliquée à une vie d’empereur."),
        ("philosophes/seneque.html", "Un autre visage romain du stoïcisme, sur la gestion du temps plutôt que du contrôle."),
        ("essais/la-philosophie.html", "La citation d’Épictète commentée dans son contexte original, édition Intracogito n°024."),
    ],
)

_PILIER_STOICISME_VS_EPICURISME = {
    # NON PLANIFIEE : date placeholder, jamais une vraie date sans confirmation
    # explicite d'Elouan (Regle permanente). Reste en stock sur le vrai site tant
    # qu'aucune date reelle n'est fixee ; visible dans l'Artifact de preview via
    # PREVIEW_ALL=1 uniquement. Illustrations Paper World intégrées le 17/11 ; miniature à fournir par Elouan.
    "category": "comparatifs", "date": "2026-11-17",
    "href": "comparatifs/stoicisme-vs-epicurisme.html", "title": "Stoïcisme vs épicurisme",
    "chapo": "L'engagement contre le retrait",
    "img": "assets/img/comparatif-stoicisme-vs-epicurisme-cover.webp", "html": comparatif_stoicisme_vs_epicurisme_html,
}
PILIER_PAGES.append(_PILIER_STOICISME_VS_EPICURISME)
_register_pilier_page(_PILIER_STOICISME_VS_EPICURISME)

_PILIER_STOICISME = {
    # NON PLANIFIEE, voir note ci-dessus.
    "category": "mouvements", "date": "2026-11-17",
    "href": "mouvements/stoicisme.html", "title": "Stoïcisme",
    "chapo": "Une philosophie à mettre en pratique",
    "img": "assets/img/mouvement-stoicisme-cover.webp", "html": mouvement_stoicisme_html,
}
PILIER_PAGES.append(_PILIER_STOICISME)
_register_pilier_page(_PILIER_STOICISME)


# ---------------------------------------------------------------------------
# LIVRAISONS CHATGPT INTÉGRÉES LE 05/11/2026 : toutes en stock (9999-12-31),
# en relecture dans Suivi > Site (images, retours, statut).
# ---------------------------------------------------------------------------

PERSON_JSONLD_EPICTETE_MANUEL = "\n<script type=\"application/ld+json\">\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Person\",\n  \"name\": \"Épictète\",\n  \"alternateName\": \"Epictetus\",\n  \"description\": \"Philosophe stoïcien grec (v. 50 - v. 135), ancien esclave devenu maître d’une école à Nicopolis, dont l’enseignement est rassemblé dans le Manuel et les Entretiens.\",\n  \"birthDate\": \"50\",\n  \"deathDate\": \"135\"\n}\n</script>"

PHILOSOPHE_EPICTETE_MANUEL_BODY = "<p>Le Manuel d’Épictète est court, mais il ne se lit pas comme un livre que l’on referme après en avoir retenu quelques idées. Il ressemble davantage à une série de rappels destinés à interrompre nos réflexes : se plaindre, accuser, vouloir contrôler l’incontrôlable, confondre un événement avec le jugement que l’on porte sur lui.</p>\n<p>Épictète n’a pas écrit lui-même le texte que nous appelons aujourd’hui le Manuel. Son élève Arrien a mis par écrit une partie de ses enseignements, probablement à partir de cours et de notes. Cette origine explique le ton direct de l’ouvrage : il ne cherche pas à construire un système, mais à rendre une pensée utilisable.</p>\n<p>Le mot grec <em>encheiridion</em>, souvent traduit par « Manuel », peut aussi évoquer ce que l’on garde sous la main. Le livre est donc un outil de poche pour les moments où la théorie ne suffit plus. Son sujet n’est pas la perfection du sage, mais le prochain jugement que tu vas former et le prochain geste que tu peux choisir.</p>\n<h2>Épictète Manuel : commencer par distinguer ce qui dépend de toi</h2>\n<p>Le premier chapitre donne la clé de tout le reste. Certaines choses dépendent de nous, d’autres n’en dépendent pas. Nos jugements, nos choix, nos refus et notre manière de répondre appartiennent à la première catégorie. Le corps, la réputation, les possessions, la carrière et les décisions des autres appartiennent à la seconde, au moins en grande partie.</p>\n<blockquote><p>« Des choses les unes dépendent de nous, les autres ne dépendent pas de nous. »</p><p>Épictète, <em>Manuel</em>, chapitre 1 (traduction de Charles Thurot)</p></blockquote>\n<p>Cette distinction ne signifie pas que tu dois devenir indifférent. Elle t’invite à dépenser ton énergie au bon endroit. Tu peux préparer un entretien, parler avec sincérité et travailler sérieusement. Tu ne peux pas forcer un recruteur à t’apprécier, ni garantir le résultat d’une décision. La liberté commence quand tu sépares ton engagement du résultat qui lui échappe.</p>\n<figure><img alt=\"Ce qui dépend de nous et ce qui n’en dépend pas : la distinction qui ouvre le Manuel\" loading=\"lazy\" width=\"1024\" height=\"651\" src=\"../assets/img/philosophe-epictete-manuel-fig1.webp\"/><figcaption>Ce qui dépend de nous et ce qui n’en dépend pas : la distinction qui ouvre le Manuel</figcaption></figure>\n<h2>Ne pas confondre l’événement et ton jugement</h2>\n<p>Une même situation peut produire des réactions très différentes. Un message sans réponse devient une offense pour l’un, un simple contretemps pour l’autre. Une erreur professionnelle devient la preuve d’une incapacité définitive pour quelqu’un, un signal à examiner pour quelqu’un d’autre.</p>\n<p>Épictète ne nie pas le fait initial. Le message n’est pas arrivé, l’erreur a bien eu lieu, la maladie ou la rupture peuvent réellement faire souffrir. Ce qu’il examine, c’est la seconde couche : l’histoire que tu ajoutes à l’événement, puis la conclusion que tu tires sur toi-même, les autres ou l’avenir. Cette attention rejoint la réflexion sur <a href=\"../essais/les-emotions.html\">les émotions</a>, qui montre pourquoi une réaction mérite parfois d’être examinée avant d’être suivie.</p>\n<p>Cette discipline demande de ralentir. Avant de dire « cette situation est insupportable », tu peux demander : qu’est-ce qui s’est effectivement passé ? Qu’est-ce que j’en déduis ? Quelle part de ma réaction vient d’un fait, et quelle part vient d’une interprétation ? Ce détour ne supprime pas l’émotion, mais il évite qu’elle conduise seule.</p>\n<h2>Vouloir les choses telles qu’elles arrivent</h2>\n<p>Le stoïcisme d’Épictète ne consiste pas seulement à accepter les événements après coup. Il propose de transformer notre manière de vouloir. Nous souffrons souvent parce que nous exigeons que le réel corresponde à un scénario précis : que les autres soient justes, que nos efforts soient récompensés, que notre corps reste en bonne santé, que nos projets suivent leur calendrier.</p>\n<p>Lorsque le scénario se brise, nous ajoutons une seconde souffrance à la difficulté première. Nous ne rencontrons plus seulement un obstacle, nous protestons contre le fait qu’il existe. Épictète invite alors à vouloir que les choses arrivent comme elles arrivent, non par goût de la passivité, mais pour retrouver une action possible à l’intérieur de la situation.</p>\n<p>Cela ne veut pas dire approuver une injustice ou renoncer à agir. Si une décision est mauvaise, tu peux la contester. Si une relation te blesse, tu peux poser une limite. Mais tu ne gagnes rien à exiger mentalement que le passé n’ait pas eu lieu. Accepter le fait est le point de départ de la réponse, pas sa fin. Cette idée prolonge la question de <a href=\"../essais/la-liberte.html\">la liberté</a> : que peux-tu encore choisir quand les circonstances ont déjà réduit tes options ?</p>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>La philosophie comme entraînement quotidien</h2>\n<p>Le Manuel ne demande pas d’admirer Épictète. Il demande de s’exercer. Une idée n’a de valeur que si elle modifie une réaction concrète : attendre avant de répondre à un message agressif, reconnaître une erreur sans se condamner, préparer un projet sans confondre préparation et garantie de réussite.</p>\n<p>Tu peux commencer par une question simple le matin : qu’est-ce qui risque aujourd’hui de m’échapper ? La réponse peut concerner la circulation, l’humeur d’un collègue, un résultat médical ou la décision d’une personne aimée. Puis demande-toi quelle attitude reste néanmoins à ta portée. Cette préparation ne prédit pas la journée, elle t’empêche de découvrir trop tard que tu avais abandonné ton calme au premier imprévu. Elle rejoint aussi la discipline de <a href=\"../essais/la-responsabilite.html\">la responsabilité</a>, qui consiste à répondre de ses actes sans prétendre maîtriser tout ce qui les entoure.</p>\n<p>Le soir, le même exercice devient un examen sans tribunal. Où ai-je confondu influence et contrôle ? Où ai-je laissé le regard d’autrui décider de ma valeur ? Où ai-je agi selon mes principes, même imparfaitement ? La philosophie devient alors une pratique de correction, pas une nouvelle raison de se juger.</p>\n<figure><img alt=\"Le soir, relire calmement sa journée, à la manière des stoïciens\" loading=\"lazy\" width=\"1024\" height=\"651\" src=\"../assets/img/philosophe-epictete-manuel-fig2.webp\"/><figcaption>Le soir, relire calmement sa journée, à la manière des stoïciens</figcaption></figure>\n<h2>Ce que le Manuel ne dit pas</h2>\n<p>On caricature parfois Épictète en sage qui demanderait de tout supporter en silence. Ce n’est pas la conséquence nécessaire de sa pensée. Distinguer ce qui dépend de toi ne revient pas à laisser les autres agir sans limite. Tu peux choisir de partir, de protester, de demander de l’aide ou de changer de travail. Ces décisions sont précisément des actes qui relèvent de ta capacité de jugement.</p>\n<p>Le stoïcisme ne promet pas non plus une vie sans tristesse, sans peur ni colère. Il cherche plutôt à éviter que ces émotions deviennent des ordres. La peur peut signaler un danger, la colère une blessure ou une injustice. Aucune ne doit pourtant décider seule de ce que tu vas faire.</p>\n<p>Cette nuance rend le Manuel plus exigeant qu’un simple discours de résignation. Il ne te demande pas de trouver une excuse à tout. Il te demande de rester responsable de ta réponse, même lorsque tu ne choisis pas la situation de départ.</p>\n<h2>Lire Épictète aujourd’hui</h2>\n<p>Le Manuel est utile dans les périodes où tu cherches une prise immédiate : changement professionnel, conflit, attente, échec ou incertitude. Il ne remplace ni une décision concrète ni un soutien extérieur. Il fournit une méthode pour ne pas ajouter de confusion à ce qui est déjà difficile.</p>\n<p>Tu peux le lire lentement, un chapitre à la fois, en choisissant une phrase à tester dans la journée. La question décisive n’est pas « suis-je devenu stoïcien ? », mais « quel jugement puis-je rendre plus juste maintenant ? ». Pour Épictète, la liberté n’est pas l’obtention de tout ce que tu veux. C’est la capacité de ne pas remettre ton esprit entre les mains de ce qui ne dépend pas de toi.</p>\n<figure><img alt=\"Le Manuel, un petit livre fait pour être gardé à portée de main\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/philosophe-epictete-manuel-fig3.webp\"/><figcaption>Le Manuel, un petit livre fait pour être gardé à portée de main</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le Manuel d’Épictète commence par une distinction essentielle.</strong> Ce qui dépend de toi concerne tes jugements et tes choix, pas les résultats ni les décisions des autres.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Un événement n’est pas encore un jugement.</strong> En séparant le fait de l’histoire que tu lui ajoutes, tu récupères une marge de liberté.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le stoïcisme est un entraînement, pas une résignation.</strong> Il t’aide à agir avec justesse dans une situation que tu ne contrôles pas entièrement.</p>"

philosophe_epictete_manuel_html = real_article_page(
    slug="epictete-manuel",
    title="Épictète et le Manuel : l’essentiel à retenir aujourd’hui",
    chapo="Le Manuel d’Épictète n’est pas un traité abstrait, mais un guide pour reprendre prise sur sa vie. En distinguant ce qui dépend de toi de ce qui n’en dépend pas, Épictète propose une discipline simple pour penser plus clairement, agir avec justesse et traverser les épreuves.",
    ref="Philosophe",
    description="Épictète et le Manuel : découvre l’essentiel de sa pensée stoïcienne pour distinguer ce qui dépend de toi et vivre plus librement.",
    cover_path="assets/img/philosophe-epictete-manuel-cover.webp",
    cover_credit="Arche en ruine dans un jardin méditerranéen",
    tags=[("philosophes.html", "Philosophes")],
    body_html=PHILOSOPHE_EPICTETE_MANUEL_BODY,
    word_count=1233,
    date_published="2026-11-17",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_EPICTETE_MANUEL,
    related=[
        ("philosophes/marc-aurele.html", "montre comment un autre stoïcien transforme la philosophie en exercice quotidien de maîtrise de soi."),
        ("essais/la-liberte.html", "prolonge la réflexion sur la liberté intérieure face aux circonstances."),
        ("essais/la-responsabilite.html", "approfondit le lien entre ce qui dépend de nous et la responsabilité de nos choix."),
    ],
)
_PILIER_PHILOSOPHE_EPICTETE_MANUEL = {
    # EN STOCK (livraison ChatGPT intégrée le 05/11/2026) : date placeholder,
    # jamais une vraie date sans confirmation explicite d'Elouan. Relecture et
    # images dans Suivi > Site.
    "category": "philosophes", "subtopic": "Épictète", "date": "2026-11-17",
    "href": "philosophes/epictete-manuel.html", "title": "Épictète",
    "chapo": "Ce que le Manuel peut changer dans ta manière de vivre",
    "img": "assets/img/philosophe-epictete-manuel-cover.webp", "html": philosophe_epictete_manuel_html,
}
PILIER_PAGES.append(_PILIER_PHILOSOPHE_EPICTETE_MANUEL)
_register_pilier_page(_PILIER_PHILOSOPHE_EPICTETE_MANUEL)


PERSON_JSONLD_SARTRE = "\n<script type=\"application/ld+json\">\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Person\",\n  \"name\": \"Jean-Paul Sartre\",\n  \"alternateName\": \"Jean-Paul Charles Aymard Sartre\",\n  \"description\": \"Philosophe et écrivain français (1905 - 1980), figure majeure de l’existentialisme, auteur de L’Être et le Néant et de L’existentialisme est un humanisme.\",\n  \"birthDate\": \"1905\",\n  \"deathDate\": \"1980\"\n}\n</script>"

PHILOSOPHE_SARTRE_BODY = "<p>Sartre est souvent résumé par une formule : « l’existence précède l’essence ». Elle peut sembler abstraite, mais elle touche une question très concrète : sommes-nous déjà quelqu’un avant d’agir, ou devenons-nous quelqu’un à travers nos actes ? Pour Sartre, tu ne reçois pas une identité complète qu’il te suffirait de découvrir. Tu la construis dans le temps.</p>\n<p>Cette idée ne signifie pas que tu peux devenir n’importe quoi sans contrainte. Tu as un corps, une histoire, une époque, des relations et des conditions matérielles. Sartre ne nie pas ces données. Il affirme plutôt qu’elles ne suffisent jamais à décider entièrement de ce que tu vas en faire.</p>\n<p>Sa philosophie est exigeante parce qu’elle retire plusieurs excuses confortables. Tu ne peux pas attribuer toute ta vie à ton caractère, à ton milieu ou à une étiquette. Même lorsque tes choix sont difficiles, tu participes encore à la manière dont tu les assumes.</p>\n<h2>Sartre : l’existence précède l’essence</h2>\n<p>Pour comprendre la formule, imagine un objet fabriqué, comme un couteau. Son créateur sait à quoi il doit servir avant de le produire. Son essence, sa fonction, précède son existence concrète. Sartre applique le raisonnement à l’être humain, mais en inverse la direction : il n’existe pas de modèle humain fixé d’avance qui déterminerait le sens de chaque vie.</p>\n<blockquote><p>« L’existence précède l’essence. »</p><p>Jean-Paul Sartre, <em>L’existentialisme est un humanisme</em></p></blockquote>\n<p>Tu apparais dans le monde avant de savoir qui tu seras. Ton identité n’est pas un trésor caché au fond de toi, intact depuis l’enfance. Elle se forme par tes engagements, tes refus, tes habitudes et les décisions que tu répètes. Même ne pas choisir peut devenir une manière de choisir, lorsque tu laisses une situation décider à ta place.</p>\n<figure><img alt=\"Jean-Paul Sartre, assis devant une bibliothèque.\" loading=\"lazy\" width=\"1100\" height=\"734\" src=\"../assets/img/philosophe-sartre-fig1.webp\"/><figcaption>Jean-Paul Sartre, assis devant une bibliothèque.</figcaption></figure>\n<h2>La liberté n’est pas l’absence de contraintes</h2>\n<p>On comprend mal Sartre si l’on imagine une liberté sans obstacles. Tu ne choisis pas ta naissance, ton corps, certaines blessures de ton histoire ou les décisions déjà prises par les autres. Cette situation constitue ce que Sartre appelle parfois la facticité : tout ce qui est déjà là et que tu dois prendre en compte.</p>\n<p>Mais une contrainte ne devient pas automatiquement une destinée. Deux personnes peuvent recevoir la même limite et lui donner une suite différente. L’une renonce immédiatement, l’autre cherche une adaptation, une contestation ou un détour. La liberté ne consiste pas à choisir les cartes de départ, mais à participer au jeu à partir de ces cartes.</p>\n<blockquote><p>« L’homme est condamné à être libre. »</p><p>Jean-Paul Sartre, <em>L’existentialisme est un humanisme</em></p></blockquote>\n<p>Le mot « condamné » est important. Cette liberté n’est pas toujours ressentie comme un cadeau. Décider signifie aussi ne plus pouvoir se cacher derrière une règle parfaite ou une autorité qui choisirait à ta place. C’est pourquoi la liberté peut produire de l’angoisse : elle révèle que ton prochain geste n’est pas entièrement écrit.</p>\n<h2>L’angoisse devant la décision</h2>\n<p>L’angoisse sartrienne n’est pas seulement une peur précise. C’est le vertige qui apparaît lorsque tu comprends qu’aucune garantie extérieure ne peut supprimer complètement ta responsabilité. Tu peux demander conseil, comparer les options et écouter tes proches. À un moment, pourtant, quelqu’un doit décider.</p>\n<p>Cette angoisse devient particulièrement visible dans les choix professionnels, amoureux ou politiques. Tu cherches parfois la bonne réponse comme si elle existait déjà, prête à être découverte. Sartre t’oblige à reconnaître qu’une décision n’est pas toujours correcte avant d’être prise. Elle le devient aussi par la manière dont tu l’assumes et les actes que tu poses ensuite.</p>\n<p>Cela ne veut pas dire qu’il faut décider vite ou refuser toute prudence. Cela signifie que l’absence de certitude n’est pas une preuve que tu dois rester immobile. Tu peux choisir avec des informations incomplètes, puis corriger ta direction.</p>\n<p>Cette approche rejoint <a href=\"../essais/le-choix.html\">le choix</a> : une décision ne se réduit pas à l’instant où tu prononces oui ou non. Elle engage une manière de vivre avec ce que tu as retenu et ce que tu as laissé de côté.</p>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>La mauvaise foi : se raconter qu’on n’a pas le choix</h2>\n<p>Sartre appelle mauvaise foi la manière dont nous fuyons parfois notre liberté en nous identifiant complètement à un rôle. Une personne peut dire : « Je suis comme ça », « Je ne peux pas faire autrement » ou « C’est mon travail, je n’ai pas le choix ». Ces phrases contiennent peut-être une part de vérité, mais elles peuvent aussi servir à interrompre la réflexion.</p>\n<p>Le rôle existe pourtant. Un salarié a des obligations, un parent a des responsabilités, une personne anxieuse rencontre de vraies difficultés. La mauvaise foi ne consiste pas à nier ces réalités. Elle consiste à transformer une situation en identité totale, jusqu’à oublier la marge de réponse qui subsiste.</p>\n<p>Tu peux tester cette idée avec une question : qu’est-ce qui est impossible, et qu’est-ce qui est seulement coûteux ? Refuser une demande peut avoir un prix. Quitter une relation peut faire souffrir. Dire la vérité peut fragiliser une position. Mais le coût d’un choix ne prouve pas que le choix est impossible.</p>\n<figure><img alt=\"Cinq masques différents se détachent sur un fond sombre.\" loading=\"lazy\" width=\"1024\" height=\"557\" src=\"../assets/img/philosophe-sartre-fig2.webp\"/><figcaption>Cinq masques différents se détachent sur un fond sombre.</figcaption></figure>\n<h2>Être responsable de soi sans se croire tout-puissant</h2>\n<p>La philosophie de Sartre peut sembler accablante si on la transforme en injonction à tout contrôler. Ce n’est pas son objectif. Être responsable ne signifie pas être la cause de tout ce qui arrive. Tu n’es pas responsable d’une maladie, d’une injustice ou du comportement d’une autre personne. Tu es en revanche responsable de la réponse que tu construis à partir de cette situation.</p>\n<p>Cette distinction permet d’éviter deux erreurs opposées. La première consiste à dire « tout est de ma faute », ce qui transforme la responsabilité en culpabilité permanente. La seconde consiste à dire « je n’y peux rien », ce qui abandonne toute possibilité d’action. Entre les deux, il existe un espace plus juste : reconnaître ce qui ne dépend pas de toi, puis choisir ce que tu peux encore faire.</p>\n<p>Cela donne à <a href=\"../essais/la-responsabilite.html\">la responsabilité</a> un sens plus actif. Elle ne consiste pas à porter seul le poids du monde, mais à ne pas abandonner les décisions qui sont effectivement les tiennes. Tu peux demander de l’aide et rester responsable. Tu peux changer d’avis et rester cohérent.</p>\n<h2>Ce que Sartre peut changer dans ta vie</h2>\n<p>Lire Sartre aujourd’hui ne signifie pas répéter que tout est libre. Cela signifie observer les phrases qui ferment trop vite ton avenir. « Je suis mauvais dans ce domaine », « je dois rester fidèle à l’image que les autres ont de moi », « j’ai toujours été comme ça » : chacune peut décrire une difficulté, mais aucune ne devrait devenir une prison sans examen.</p>\n<p>Tu peux commencer par repérer un rôle auquel tu t’identifies. Puis demande-toi ce qu’il t’autorise à faire, ce qu’il t’interdit et ce que tu pourrais modifier sans nier ton histoire. La liberté ne naît pas d’une réinvention spectaculaire. Elle commence parfois par une petite action qui contredit l’image figée que tu avais de toi.</p>\n<p>Sartre ne promet pas que choisir rendra la vie simple. Il rappelle plutôt qu’une vie humaine reste ouverte tant que tu continues à agir. Ton passé explique une partie de ta trajectoire, mais il ne peut pas parler à ta place pour toujours.</p>\n<figure><img alt=\"Jean-Paul Sartre écrit devant une bibliothèque.\" loading=\"lazy\" width=\"1100\" height=\"600\" src=\"../assets/img/philosophe-sartre-fig3.webp\"/><figcaption>Jean-Paul Sartre écrit devant une bibliothèque.</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Pour Sartre, l’existence précède l’essence.</strong> Tu ne reçois pas une identité définitive, tu la construis à travers tes actes et tes engagements.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La liberté existe à l’intérieur des contraintes.</strong> Tu ne choisis pas toutes les circonstances, mais tu participes à la réponse que tu leur donnes.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La mauvaise foi consiste à transformer une situation en destin.</strong> Reconnaître ta marge de choix ne signifie pas tout contrôler, mais ne pas abandonner ce qui dépend encore de toi.</p>"

philosophe_sartre_html = real_article_page(
    slug="sartre",
    title="Sartre : l’existence précède l’essence, expliqué simplement",
    chapo="Pour Sartre, tu n’es pas défini une fois pour toutes par ton caractère, ton passé ou le regard des autres. L’existence précède l’essence : tu te construis par tes choix, dans un monde qui ne te fournit ni mode d’emploi ni garantie de sens.",
    ref="Philosophe",
    description="Sartre expliqué simplement : découvre pourquoi l’existence précède l’essence et ce que sa philosophie change dans tes choix quotidiens.",
    cover_path="assets/img/philosophe-sartre-cover.webp",
    cover_credit="Rue animée bordée de boutiques et de passants",
    tags=[("philosophes.html", "Philosophes")],
    body_html=PHILOSOPHE_SARTRE_BODY,
    word_count=1235,
    date_published="2026-11-23",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_SARTRE,
    related=[
        ("essais/la-liberte.html", "approfondit la question de la liberté comme capacité de choisir et d’agir."),
        ("essais/le-choix.html", "prolonge la réflexion sur les décisions qui construisent une trajectoire."),
        ("essais/la-responsabilite.html", "éclaire le lien sartrien entre liberté et responsabilité."),
    ],
)
_PILIER_PHILOSOPHE_SARTRE = {
    "category": "philosophes", "date": "2026-11-23",
    "href": "philosophes/sartre.html", "title": "Sartre",
    "chapo": "Comprendre la liberté et la responsabilité selon Sartre",
    "img": "assets/img/philosophe-sartre-cover.webp", "html": philosophe_sartre_html,
}
PILIER_PAGES.append(_PILIER_PHILOSOPHE_SARTRE)
_register_pilier_page(_PILIER_PHILOSOPHE_SARTRE)


CONCEPT_AMOR_FATI_BODY = "<p>Amor fati est une formule latine que l’on traduit par « amour du destin ». Elle ne demande pas seulement d’accepter ce qui arrive. Accepter peut signifier supporter une situation à contrecœur, en attendant de pouvoir enfin la quitter. L’amor fati va plus loin : il cherche à intégrer l’événement à sa vie sans le traiter comme une erreur qui aurait dû ne jamais exister.</p>\n<p>La formule est associée à Nietzsche, qui en fait une attitude de pleine affirmation. Elle ne promet pas que tout événement est bon en lui-même. Une maladie, une injustice ou une perte peuvent rester douloureuses et révoltantes. Elle pose une autre question : que vas-tu faire de ce qui est désormais arrivé, et comment éviter que le refus du passé ne détruise aussi ton présent ?</p>\n<p>L’amor fati est donc une discipline de transformation. Il ne change pas les faits, mais le rapport que tu entretiens avec eux. Il ne supprime ni le deuil ni la colère. Il cherche à empêcher ces expériences de devenir les seules phrases capables de raconter ton existence.</p>\n<h2>Amor fati : aimer le réel, pas tout approuver</h2>\n<p>Le mot « amour » peut tromper. Il ne s’agit pas de trouver agréable chaque événement, ni de prétendre qu’une épreuve était nécessaire ou juste. Aimer son destin signifie plutôt vouloir sa vie entière, avec ses détours, au lieu de ne conserver que les épisodes qui confirment l’image que l’on avait de soi.</p>\n<blockquote><p>« Je veux apprendre toujours plus à voir dans la nécessité des choses le beau : je serai ainsi l’un de ceux qui embellissent les choses. »</p><p>Friedrich Nietzsche, <em>Le Gai Savoir</em>, §276 (traduction de Patrick Wotling)</p></blockquote>\n<p>Cette phrase ne transforme pas une contrainte en plaisir immédiat. Elle propose un apprentissage : regarder la nécessité sans ajouter une seconde lutte à la première. Tu peux désapprouver une décision, chercher réparation ou quitter une situation tout en reconnaissant qu’elle appartient désormais à ton histoire.</p>\n<p>L’amor fati n’est donc pas une approbation morale de tout ce qui existe. Il ressemble davantage à une décision de ne pas vivre en procès permanent contre le réel.</p>\n<figure><img alt=\"Après le virage et la pluie, la route continue\" loading=\"lazy\" width=\"1024\" height=\"727\" src=\"../assets/img/concept-amor-fati-fig1.webp\"/><figcaption>Après le virage et la pluie, la route continue</figcaption></figure>\n<h2>La différence entre amor fati et résignation</h2>\n<p>La résignation dit souvent : « Je ne peux rien changer, il faut subir. » L’amor fati répond : « Voilà ce qui est arrivé. Quelle force puis-je encore exercer ici ? » La première ferme l’avenir, la seconde cherche une manière de l’habiter.</p>\n<p>Supposons que tu aies perdu un emploi. La résignation peut te conduire à conclure que tout effort est inutile. L’amor fati ne rend pas la perte heureuse, mais il refuse d’en faire une preuve définitive de ton incapacité. Tu peux examiner ce que cette période révèle, modifier ta manière de travailler, apprendre une compétence ou choisir une autre direction.</p>\n<p>Cette attitude ne garantit pas une réussite rapide. Elle rend simplement l’action à nouveau possible. Tu ne dépenses plus toute ton énergie à imaginer la version du passé dans laquelle la perte n’aurait pas eu lieu. Tu peux consacrer cette énergie à la suite.</p>\n<h2>Aimer son destin sans devenir fataliste</h2>\n<p>Le fatalisme affirme que tout est écrit et que les décisions humaines ne changent rien. L’amor fati n’a pas besoin de cette croyance. Il peut s’appliquer à une vie où les choix ont des conséquences réelles, précisément parce qu’il commence par les faits déjà présents.</p>\n<p>Tu ne contrôles pas toujours l’événement initial, mais tu participes à ce qu’il devient. Une critique peut nourrir le ressentiment ou préciser un travail. Une rupture peut te fermer ou t’obliger à reconnaître une relation qui ne te convenait plus. Un échec peut devenir une étiquette ou une information.</p>\n<p>Ce choix n’est pas instantané. Il peut demander du temps, du soutien et plusieurs tentatives. Dire « je choisis ce que je fais maintenant » ne signifie pas que la douleur a disparu. Cela signifie que la douleur n’a plus le droit de décider seule de ton avenir.</p>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Amor fati et rapport au passé</h2>\n<p>Le passé exerce parfois son pouvoir par les regrets. Tu revis une conversation, une décision ou une occasion manquée en espérant modifier mentalement ce qui ne peut plus l’être. <a href=\"../essais/les-regrets.html\">Les regrets</a> peuvent alors devenir une forme d’attachement à une vie alternative.</p>\n<p>L’amor fati ne demande pas d’oublier tes erreurs. Il t’invite à les regarder comme des éléments de ta formation, sans les transformer en identité. Tu peux dire « j’ai mal choisi » sans conclure « je suis incapable de choisir ». Tu peux reconnaître une faute sans consacrer le reste de ta vie à la punition.</p>\n<p>Ce rapport au passé n’est pas une excuse. Si une réparation est possible, elle reste nécessaire. Si une personne a été blessée, l’acceptation de l’événement peut conduire à présenter des excuses et à modifier son comportement. Aimer son destin ne consiste pas à se blanchir, mais à faire de la lucidité une force utilisable.</p>\n<figure><img alt=\"Relire ce qui est arrivé, puis écrire la suite\" loading=\"lazy\" width=\"1024\" height=\"727\" src=\"../assets/img/concept-amor-fati-fig2.webp\"/><figcaption>Relire ce qui est arrivé, puis écrire la suite</figcaption></figure>\n<h2>Transformer l’épreuve en matière de création</h2>\n<p>L’amor fati devient concret lorsque tu cesses de demander à ton histoire d’être différente avant de commencer à vivre. Une difficulté peut devenir une limite à respecter, une compétence à développer, une relation à réévaluer ou une question à transmettre. Elle ne devient pas automatiquement féconde. Il faut encore le travail de l’interprétation et de l’action.</p>\n<p>Cette transformation n’a rien d’une obligation à tirer une leçon de chaque souffrance. Certaines épreuves restent absurdes, injustes ou sans réponse claire. Tu n’as pas à leur inventer un sens immédiat pour avoir le droit d’avancer. Tu peux simplement décider qu’elles ne définiront pas toute la place disponible dans ta vie.</p>\n<p>Dans ce mouvement, <a href=\"../essais/le-choix.html\">le choix</a> ne signifie pas choisir l’événement. Il signifie choisir la relation que tu vas entretenir avec lui, les gestes que tu vas poser et les valeurs que tu vas protéger. Le destin devient alors moins une chaîne qu’une matière difficile à travailler.</p>\n<h2>Comment pratiquer l’amor fati au quotidien</h2>\n<p>Quand quelque chose contrarie ton plan, commence par nommer le fait sans commentaire : « cette décision a été refusée », « cette relation est terminée », « ce projet prend du retard ». Puis distingue ce que tu aurais voulu de ce qui est désormais réel. Cette séparation évite de confondre douleur et impossibilité d’agir.</p>\n<p>Demande-toi ensuite ce que l’événement t’oblige à voir. Une limite, une dépendance, une erreur de préparation ou un désir devenu trop important ? Enfin, choisis un geste qui ne nie pas le passé mais qui ouvre une suite : appeler quelqu’un, corriger un document, poser une limite ou renoncer à une bataille inutile.</p>\n<blockquote><p>« Ma formule pour la grandeur chez l’homme est amor fati : ne rien vouloir d’autre que ce qui est, ni en avant, ni en arrière, ni pour l’éternité. »</p><p>Friedrich Nietzsche, <em>Ecce Homo</em>, « Pourquoi je suis si avisé », §10 (traduit de l’allemand)</p></blockquote>\n<p>La grandeur évoquée ici ne tient pas à une invulnérabilité. Elle tient à la capacité de ne pas attendre que la vie soit conforme à nos plans pour lui dire oui. Ce oui n’est pas une soumission. C’est la condition pour recommencer à agir avec le réel tel qu’il est.</p>\n<figure><img alt=\"Laisser les bagages inutiles et regarder devant\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/concept-amor-fati-fig3.webp\"/><figcaption>Laisser les bagages inutiles et regarder devant</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Amor fati signifie « amour du destin ».</strong> Il s’agit d’intégrer ce qui est arrivé à sa vie, pas de trouver chaque événement agréable ou juste.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’amor fati se distingue de la résignation.</strong> Il ne ferme pas l’action : il cherche la réponse encore possible à l’intérieur d’une situation réelle.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Aimer son destin ne consiste pas à embellir la souffrance.</strong> Tu peux reconnaître une épreuve, la réparer si nécessaire, puis refuser qu’elle raconte toute ton existence.</p>"

concept_amor_fati_html = real_article_page(
    slug="amor-fati",
    title="Amor fati : définition et application concrète",
    chapo="Amor fati signifie « amour du destin ». L’idée ne consiste pas à tout approuver ni à renoncer à agir, mais à cesser de gaspiller ton énergie contre ce qui a déjà eu lieu. Tu peux alors transformer les événements en matière de décision, d’apprentissage et de construction.",
    ref="Concept",
    description="Amor fati : découvre la définition de cette formule et comment l’appliquer sans confondre amour du destin, résignation et fatalisme.",
    cover_path="assets/img/concept-amor-fati-cover.webp",
    cover_credit="Trois-mâts toutes voiles dehors à l’entrée d’un port",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_AMOR_FATI_BODY,
    word_count=1216,
    date_published="2026-11-17",
    section="concepts",
    related=[
        ("essais/les-regrets.html", "approfondit la manière dont le passé continue de peser sur nos décisions."),
        ("essais/le-choix.html", "prolonge la réflexion sur la capacité à choisir une direction à partir de ce qui arrive."),
        ("essais/la-responsabilite.html", "montre comment distinguer ce qui ne dépend pas de nous de la réponse que nous construisons."),
    ],
)
_PILIER_CONCEPT_AMOR_FATI = {
    # EN STOCK (livraison ChatGPT intégrée le 05/11/2026) : date placeholder,
    # jamais une vraie date sans confirmation explicite d'Elouan. Relecture et
    # images dans Suivi > Site.
    "category": "concepts", "date": "2026-11-17",
    "href": "concepts/amor-fati.html", "title": "Amor fati",
    "chapo": "Transformer ce qui arrive en matière de vie",
    "img": "assets/img/concept-amor-fati-cover.webp", "html": concept_amor_fati_html,
}
PILIER_PAGES.append(_PILIER_CONCEPT_AMOR_FATI)
_register_pilier_page(_PILIER_CONCEPT_AMOR_FATI)


CONCEPT_STOICISME_AU_TRAVAIL_BODY = "<p>Le travail est un terrain idéal pour observer nos réactions. Un message sec suffit à gâcher une matinée, une réunion déplacée devient une preuve de mépris, une erreur prend la forme d’un verdict sur toute une carrière. Nous ne souffrons pas seulement de ce qui arrive, mais de la vitesse à laquelle nous lui donnons un sens.</p>\n<p>Le stoïcisme au travail propose une autre discipline. Il ne demande pas de devenir froid, de renoncer à ses ambitions ou de supporter n’importe quelle organisation. Il invite à séparer les faits, les jugements et les choix, afin de retrouver une action possible même lorsque la situation reste imparfaite.</p>\n<p>Cette méthode est utile parce que l’entreprise mélange en permanence ce qui dépend de toi et ce qui t’échappe : tu peux préparer un dossier, mais pas décider seul de son adoption ; tu peux parler clairement, mais pas contrôler la réaction d’un client ; tu peux travailler avec sérieux, mais pas garantir la reconnaissance.</p>\n<h2>Stoïcisme au travail : distinguer action et résultat</h2>\n<p>La première question stoïcienne est simple : qu’est-ce qui est réellement sous mon contrôle ? Ton travail, ta préparation, ta ponctualité, la qualité de ton attention et la manière dont tu réponds à une difficulté sont de ton ressort. Le budget, la décision d’un supérieur, le calendrier d’un projet ou l’opinion d’un collègue ne le sont pas entièrement.</p>\n<blockquote><p>« Ce qui dépend de nous, ce sont nos jugements, nos tendances, nos désirs, nos aversions, en un seul mot tout ce qui est opération de notre âme. »</p><p>Épictète, <em>Manuel</em>, chapitre 1 (traduction de Charles Thurot)</p></blockquote>\n<p>Cette distinction ne réduit pas ton implication. Elle la rend plus précise. Au lieu de mesurer ta journée uniquement à la réussite d’un projet, tu peux évaluer la qualité de ce que tu as effectivement fait : les risques identifiés, les informations transmises, les décisions prises à temps. Le résultat compte, mais il ne doit pas être le seul juge de ta conduite.</p>\n<figure><img alt=\"Des personnages réunis autour de Socrate dans une scène peinte.\" loading=\"lazy\" width=\"1024\" height=\"673\" src=\"../assets/img/concept-stoicisme-au-travail-fig1.webp\"/><figcaption>Des personnages réunis autour de Socrate dans une scène peinte.</figcaption></figure>\n<h2>Répondre aux urgences sans leur obéir</h2>\n<p>Une urgence professionnelle réclame souvent une réaction immédiate. Pourtant, tout ce qui est urgent n’est pas important, et tout ce qui est important ne se présente pas avec une alarme. Le stoïcisme commence par un espace très court entre le signal et la réponse.</p>\n<p>Quand un message arrive avec une demande pressante, tu peux identifier trois éléments : le fait précis, la conséquence réelle si tu attends, puis la prochaine action utile. Cette séquence évite de répondre à l’anxiété plutôt qu’au problème. Elle transforme « il faut tout régler maintenant » en « voici ce qui doit être fait en premier ».</p>\n<p>Cela ne signifie pas ignorer les délais. Cela signifie ne pas ajouter de panique à la contrainte. Une réponse calme peut être plus rapide qu’une réponse précipitée, parce qu’elle évite les malentendus, les corrections et les engagements impossibles à tenir.</p>\n<h2>Recevoir une critique sans remettre sa valeur en jeu</h2>\n<p>Une critique touche rarement le seul travail concerné. Elle semble parfois parler de ton intelligence, de ton sérieux ou de ta place dans l’équipe. Le stoïcisme t’aide à ramener le jugement à une question vérifiable : y a-t-il ici une information qui peut améliorer mon action ?</p>\n<p>Si la remarque est juste, tu peux la transformer en correction. Si elle est vague, tu peux demander un exemple. Si elle est injuste, tu peux répondre sur les faits et poser une limite. Dans les trois cas, tu évites de confondre le contenu d’une critique avec une définition de ta personne.</p>\n<p>Cette attitude rejoint <a href=\"../essais/la-peur.html\">la peur</a> : le regard des autres devient moins menaçant quand tu cesses de lui donner le pouvoir de fixer ta valeur. Tu peux vouloir être reconnu sans faire dépendre ton équilibre de chaque signe d’approbation.</p>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Travailler avec ambition sans s’y perdre</h2>\n<p>Le stoïcisme n’est pas une philosophie de la médiocrité. Il ne dit pas que l’ambition est mauvaise, mais qu’elle devient dangereuse lorsqu’elle exige un résultat précis pour autoriser la satisfaction. Tu peux viser une promotion, défendre une idée ou lancer une activité sans considérer l’issue comme une dette que le monde devrait payer.</p>\n<p>Cette nuance change la manière de préparer un objectif. Tu peux te demander quel effort serait digne de toi même si personne ne l’applaudissait. Tu peux aussi prévoir les obstacles, non pour les attirer, mais pour ne pas être surpris par leur existence. La préparation stoïcienne ne refroidit pas le désir : elle le rend plus robuste.</p>\n<blockquote><p>« Ce n’est pas parce que les choses sont difficiles que nous n’osons pas, c’est parce que nous n’osons pas qu’elles sont difficiles. »</p><p>Sénèque, <em>Lettres à Lucilius</em>, lettre 104, 26</p></blockquote>\n<p>La phrase est souvent citée pour encourager l’action. Elle doit toutefois être maniée avec prudence : oser ne suffit pas à rendre une tâche facile. Son intérêt est ailleurs, dans l’idée que l’anticipation de l’échec peut rendre l’obstacle plus grand qu’il ne l’est réellement.</p>\n<figure><img alt=\"Une personne regarde la ville depuis un belvédère.\" loading=\"lazy\" width=\"980\" height=\"653\" src=\"../assets/img/concept-stoicisme-au-travail-fig2.webp\"/><figcaption>Une personne regarde la ville depuis un belvédère.</figcaption></figure>\n<h2>Faire de la cohérence une boussole</h2>\n<p>Au travail, les décisions ne sont pas toujours spectaculaires. Elles concernent souvent une information que tu pourrais retenir, une promesse que tu pourrais faire sans pouvoir la tenir, un crédit que tu pourrais prendre ou une erreur que tu pourrais dissimuler. Le stoïcisme situe la réussite dans la qualité de ces choix ordinaires.</p>\n<p>Tu peux choisir la transparence sans être naïf, la fermeté sans devenir agressif, l’entraide sans te rendre disponible à toute heure. Cette recherche d’équilibre rejoint <a href=\"../essais/la-coherence.html\">la cohérence</a> : tes principes ne servent pas seulement à décrire la personne que tu voudrais être, mais à orienter le prochain geste quand personne ne te regarde.</p>\n<p>La cohérence ne supprime pas les compromis. Elle t’oblige à savoir ce que tu es en train de sacrifier et pourquoi. Une décision professionnelle peut être imparfaite tout en restant honnête, à condition de ne pas la présenter comme juste uniquement parce qu’elle est avantageuse.</p>\n<h2>Une pratique pour la fin de journée</h2>\n<p>Le soir, prends quelques minutes pour revenir sur trois moments. Quel événement t’a fait perdre ton calme ? Quelle part de ta réaction dépendait de toi ? Quel choix pourrais-tu refaire demain, avec plus de précision ? Cet examen ne sert pas à établir une note morale. Il sert à repérer les endroits où tu confonds encore influence et contrôle.</p>\n<p>Tu peux également noter une réussite qui ne dépendait pas du résultat : avoir formulé un désaccord clairement, avoir refusé une promesse impossible, avoir demandé de l’aide au bon moment. Ces actes discrets construisent une stabilité plus solide que l’accumulation de victoires visibles.</p>\n<p>Le stoïcisme au travail ne promet ni une entreprise juste, ni une carrière sans échec, ni des collègues toujours raisonnables. Il t’offre une manière de rester engagé sans être absorbé, ambitieux sans être dépendant, et responsable sans te croire tout-puissant.</p>\n<figure><img alt=\"Un homme s’éloigne dans un couloir.\" loading=\"lazy\" width=\"1100\" height=\"346\" src=\"../assets/img/concept-stoicisme-au-travail-fig3.webp\"/><figcaption>Un homme s’éloigne dans un couloir.</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le stoïcisme au travail sépare l’action du résultat.</strong> Tu peux répondre de ta préparation et de tes choix, pas garantir les décisions ou les réactions des autres.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Une urgence mérite une réponse, pas forcément de la panique.</strong> Quelques secondes pour distinguer les faits, le risque et la prochaine action évitent souvent d’aggraver le problème.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La réussite stoïcienne tient à la cohérence.</strong> Travailler selon tes principes te donne une mesure de progrès qui ne dépend pas entièrement de la reconnaissance.</p>"

concept_stoicisme_au_travail_html = real_article_page(
    slug="stoicisme-au-travail",
    title="Stoïcisme au travail : rester maître de soi au quotidien",
    chapo="Le stoïcisme au travail ne consiste pas à tout accepter sans réagir. Il t’apprend à distinguer ce que tu peux réellement influencer, à agir avec constance et à ne pas confier ta valeur aux résultats, aux urgences ou au regard de tes collègues.",
    ref="Concept",
    description="Stoïcisme au travail : découvre comment appliquer la philosophie stoïcienne aux urgences, aux critiques, aux échecs et aux décisions professionnelles.",
    cover_path="assets/img/concept-stoicisme-au-travail-cover.webp",
    cover_credit="Clair de lune sur une côte rocheuse",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_STOICISME_AU_TRAVAIL_BODY,
    word_count=1175,
    date_published="2026-11-24",
    section="concepts",
    related=[
        ("essais/la-responsabilite.html", "approfondit la part de responsabilité qui reste la nôtre dans nos décisions professionnelles."),
        ("essais/la-coherence.html", "prolonge la réflexion sur l’accord entre nos principes et nos actes."),
        ("essais/la-peur.html", "aide à comprendre les réactions de crainte face au jugement et à l’incertitude."),
    ],
)
_PILIER_CONCEPT_STOICISME_AU_TRAVAIL = {
    "category": "concepts", "date": "2026-11-24",
    "href": "concepts/stoicisme-au-travail.html", "title": "Stoïcisme au travail",
    "chapo": "Une méthode concrète pour travailler avec plus de calme",
    "img": "assets/img/concept-stoicisme-au-travail-cover.webp", "html": concept_stoicisme_au_travail_html,
}
PILIER_PAGES.append(_PILIER_CONCEPT_STOICISME_AU_TRAVAIL)
_register_pilier_page(_PILIER_CONCEPT_STOICISME_AU_TRAVAIL)


COMPARATIF_EPICURISME_VS_HEDONISME_BODY = "<p>Épicurisme contre hédonisme : la comparaison semble simple, puisque les deux mots renvoient au plaisir. Elle devient pourtant nécessaire dès que l’épicurisme est réduit à l’image d’une vie de fête et de plaisirs sans limite. Épicure ne conseille pas de multiplier les expériences agréables. Il cherche les conditions d’une vie sans trouble inutile.</p>\n<p>L’hédonisme, de son côté, n’est pas une doctrine unique. Le mot désigne plus largement les philosophies qui font du plaisir un bien important, ou qui considèrent la douleur comme un mal. Selon les auteurs, ce plaisir peut être immédiat, réfléchi, individuel, collectif, physique ou intellectuel.</p>\n<p>La différence ne se joue donc pas entre plaisir et absence de plaisir. Elle se joue dans la manière de le définir, de le mesurer et de lui donner une place dans une vie complète.</p>\n<h2>Épicurisme contre hédonisme : deux sens du plaisir</h2>\n<p>L’épicurisme part d’une idée nette : le plaisir est le bien, mais tous les plaisirs ne se valent pas et tous ne doivent pas être choisis. Un plaisir immédiat peut produire une souffrance plus grande. Une privation momentanée peut au contraire éviter une dépendance ou une inquiétude durable.</p>\n<blockquote><p>« Le plaisir est le commencement et la fin de la vie bienheureuse. »</p><p>Épicure, <em>Lettre à Ménécée</em></p></blockquote>\n<p>Cette phrase ne suffit pas à faire d’Épicure un défenseur de la consommation permanente. Pour lui, le plaisir le plus sûr est souvent l’absence de douleur du corps et de trouble de l’âme. Manger quand on a faim, dormir, parler avec des amis, ne pas craindre les dieux ni la mort : ces biens simples comptent davantage que l’accumulation de sensations fortes.</p>\n<p>Dans l’hédonisme, le plaisir peut aussi être recherché pour lui-même, mais il n’existe pas une seule réponse à la question « quel plaisir ? ». Certains hédonistes privilégient l’intensité, d’autres la durée, d’autres encore le calcul des conséquences pour le plus grand nombre. Le terme est donc plus vaste que la caricature du plaisir immédiat.</p>\n<figure><img alt=\"Désirs naturels et nécessaires, naturels seulement, ou vains : la classification d’Épicure\" loading=\"lazy\" width=\"1024\" height=\"499\" src=\"../assets/img/comparatif-epicurisme-vs-hedonisme-fig1.webp\"/><figcaption>Désirs naturels et nécessaires, naturels seulement, ou vains : la classification d’Épicure</figcaption></figure>\n<h2>Épicure ne recommande pas de tout satisfaire</h2>\n<p>L’une des idées les plus pratiques d’Épicure est sa classification des désirs. Certains sont naturels et nécessaires, comme boire lorsqu’on a soif. D’autres sont naturels mais non nécessaires, comme rechercher une nourriture raffinée. D’autres enfin sont vains, comme vouloir une richesse illimitée ou une réputation sans fin.</p>\n<p>Cette distinction permet de comprendre pourquoi l’épicurisme ne ressemble pas à une course au plaisir. Il ne demande pas d’interdire tous les désirs, mais de savoir ce qu’ils coûtent et ce qu’ils apportent. Un désir qui promet une satisfaction rapide tout en créant une dépendance mérite d’être examiné avant d’être suivi.</p>\n<p>Le problème n’est pas le plaisir en lui-même. C’est la situation dans laquelle tu dois toujours augmenter la dose pour retrouver la même satisfaction. Une soirée agréable devient une obligation, un achat devient une habitude, une réussite devient le minimum attendu. Épicure cherche le seuil où le plaisir suffit, plutôt que le mouvement qui pousse toujours à en vouloir davantage.</p>\n<h2>L’hédonisme n’est pas forcément l’excès</h2>\n<p>Confondre hédonisme et excès empêche de comprendre sa vraie portée. Un hédoniste peut soutenir qu’il faut choisir les plaisirs avec intelligence, éviter les douleurs inutiles et prendre en compte les conséquences. Dans cette perspective, une vie agréable ne se résume pas à l’intensité du moment.</p>\n<p>Le philosophe britannique Jeremy Bentham, par exemple, associe le plaisir et l’absence de douleur à une réflexion sur les conséquences des actions. Son approche ne demande pas seulement ce qui me plaît maintenant, mais ce qui augmente le bien-être global. Elle déplace la question du plaisir personnel vers les effets d’une décision sur les autres.</p>\n<p>L’hédonisme reste néanmoins une famille de pensées, pas une réponse unique. Il peut servir à défendre la qualité de l’existence, mais il peut aussi être réduit à une justification commode de toutes les envies. Tout dépend du critère retenu : plaisir immédiat, plaisir durable, équilibre, conséquences ou liberté de choisir.</p>\n<figure><img alt=\"Entre la table qui déborde et le repas partagé, que choisir ?\" loading=\"lazy\" width=\"1024\" height=\"499\" src=\"../assets/img/comparatif-epicurisme-vs-hedonisme-fig2.webp\"/><figcaption>Entre la table qui déborde et le repas partagé, que choisir ?</figcaption></figure>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Ce que les deux philosophies ont en commun</h2>\n<p>L’épicurisme et l’hédonisme refusent tous deux de traiter la souffrance comme une preuve que la vie doit être entièrement austère. Ils rappellent que le corps, les sensations, le repos, l’amitié et la joie font partie d’une existence humaine réussie. À ce titre, ils s’opposent aux morales qui mépriseraient systématiquement le plaisir.</p>\n<p>Les deux approches peuvent aussi inviter à examiner nos croyances. Pourquoi penses-tu avoir besoin de ce nouvel objet, de cette validation ou de cette expérience plus intense ? Le plaisir annoncé vient-il d’un besoin réel, ou de la peur de manquer quelque chose ? Cette attention rejoint <a href=\"../essais/le-desir.html\">le désir</a>, qui montre comment une aspiration peut devenir un moteur aussi bien qu’une source de trouble.</p>\n<p>La différence apparaît ensuite dans la priorité donnée à la tranquillité. L’épicurisme considère que le plaisir stable d’une vie simple vaut souvent mieux que les satisfactions brillantes mais fragiles. Un hédonisme plus général peut accepter de rechercher davantage d’intensité, à condition d’assumer le coût et les conséquences.</p>\n<h2>Quelle philosophie choisir selon ta situation ?</h2>\n<p>Si tu te sens pris dans la comparaison, l’accumulation ou la peur de manquer, l’épicurisme offre une boussole particulièrement utile. Il t’aide à réduire les besoins artificiels, à apprécier ce qui suffit et à retrouver du temps pour les relations qui comptent. Sa sobriété n’est pas un appauvrissement, mais une manière de rendre le bonheur moins vulnérable.</p>\n<p>Si tu cherches plutôt à interroger la place du plaisir dans tes décisions personnelles ou collectives, l’hédonisme fournit un cadre plus large. Il oblige à demander quel plaisir est recherché, pour qui, pendant combien de temps et à quel prix. Il ne donne pas toujours une réponse unique, mais il évite de traiter le bien-être comme une question secondaire.</p>\n<p>Dans les deux cas, le meilleur critère est la liberté gagnée. Un plaisir qui te laisse plus calme, plus présent et plus capable de choisir est probablement fécond. Un plaisir qui exige toujours davantage, t’isole ou te rend anxieux ressemble davantage à une dépendance qu’à une vie heureuse. Tu peux approfondir cette question dans <a href=\"../essais/le-bonheur.html\">Le bonheur</a>, qui examine les conditions d’une joie moins dépendante des apparences.</p>\n<figure><img alt=\"Un plaisir stable : du temps, des amis, presque rien\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/comparatif-epicurisme-vs-hedonisme-fig3.webp\"/><figcaption>Un plaisir stable : du temps, des amis, presque rien</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’épicurisme fait du plaisir un bien, mais privilégie le plaisir stable.</strong> Il cherche surtout l’absence de douleur et de trouble, avec des désirs mesurés.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’hédonisme est une famille plus large de philosophies.</strong> Il place le plaisir au centre, mais peut privilégier l’intensité, la durée, les conséquences ou le bien-être collectif.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La bonne question n’est pas de choisir entre plaisir et austérité.</strong> Demande-toi plutôt si le plaisir te rend plus libre ou plus dépendant.</p>"

comparatif_epicurisme_vs_hedonisme_html = real_article_page(
    slug="epicurisme-vs-hedonisme",
    title="Épicurisme contre hédonisme : quelle différence ?",
    chapo="L’épicurisme et l’hédonisme sont souvent confondus parce qu’ils parlent tous deux du plaisir. Pourtant, l’épicurisme cherche surtout une vie sobre, paisible et libérée des peurs, tandis que l’hédonisme désigne une famille plus large de doctrines qui donnent au plaisir une place centrale.",
    ref="Comparatif",
    description="Épicurisme contre hédonisme : découvre la différence entre ces deux philosophies du plaisir et laquelle peut t’aider à vivre plus sereinement.",
    cover_path="assets/img/comparatif-epicurisme-vs-hedonisme-cover.webp",
    cover_credit="Pause partagée sur les rochers, au bord du chemin",
    tags=[("comparatifs.html", "Comparatifs")],
    body_html=COMPARATIF_EPICURISME_VS_HEDONISME_BODY,
    word_count=1065,
    date_published="2026-12-02",
    section="comparatifs",
    related=[
        ("essais/le-bonheur.html", "prolonge la comparaison par une réflexion sur ce qui rend une vie heureuse."),
        ("essais/le-desir.html", "approfondit la manière dont nos désirs orientent ou troublent notre existence."),
        ("essais/la-paix-interieure.html", "montre le lien entre plaisir mesuré, équilibre et tranquillité."),
    ],
)
_PILIER_COMPARATIF_EPICURISME_VS_HEDONISME = {
    "category": "comparatifs", "date": "2026-12-02",
    "href": "comparatifs/epicurisme-vs-hedonisme.html", "title": "Épicurisme ou hédonisme",
    "chapo": "Deux philosophies du plaisir, deux manières de vivre",
    "img": "assets/img/comparatif-epicurisme-vs-hedonisme-cover.webp", "html": comparatif_epicurisme_vs_hedonisme_html,
}
PILIER_PAGES.append(_PILIER_COMPARATIF_EPICURISME_VS_HEDONISME)
_register_pilier_page(_PILIER_COMPARATIF_EPICURISME_VS_HEDONISME)


COMPARATIF_REMORDS_VS_REGRET_BODY = "<p>Remords contre regret : les deux mots sont souvent utilisés comme des synonymes, alors qu’ils ne désignent pas la même blessure intérieure. Tu peux regretter d’avoir refusé une occasion, choisi le mauvais appartement ou quitté une ville. Tu éprouves alors la douleur d’une possibilité perdue ou d’une décision dont tu n’aimes plus les conséquences.</p>\n<p>Le remords contient une dimension supplémentaire. Tu ne penses pas seulement : « j’aurais voulu que les choses se passent autrement ». Tu penses aussi : « j’ai mal agi ». Le remords concerne une faute réelle ou supposée, et il implique souvent une autre personne qui a été blessée, trompée ou abandonnée.</p>\n<p>Cette distinction compte parce que les deux sentiments n’appellent pas la même réponse. Le regret peut demander un deuil, une acceptation ou une nouvelle décision. Le remords peut demander des excuses, une réparation et une modification concrète de son comportement. Dans les deux cas, la lucidité est utile, mais la punition infinie ne l’est pas.</p>\n<h2>Remords contre regret : deux rapports au passé</h2>\n<p>Le regret regarde une bifurcation. Il compare la vie réelle avec une vie imaginée : si j’avais accepté ce poste, si j’avais parlé plus tôt, si j’étais resté dans cette relation, tout serait peut-être différent. Cette comparaison peut éclairer un désir actuel, mais elle repose souvent sur une version idéalisée de ce qui n’a pas eu lieu.</p>\n<p>Le remords regarde davantage l’action elle-même. Il revient sur un mensonge, une trahison, une parole cruelle, une lâcheté ou une omission. La question n’est plus seulement « qu’aurais-je préféré ? », mais « qu’ai-je fait à quelqu’un, et que puis-je faire maintenant ? »</p>\n<blockquote><p>« Le Resserrement de conscience est une Tristesse qu’accompagne l’idée d’une chose passée arrivée inespérément. »</p><p>Baruch Spinoza, <em>Éthique</em>, partie III, définitions des affections, XVII (traduction de Charles Appuhn)</p></blockquote>\n<p>Le mot latin de Spinoza, <em>conscientiae morsus</em>, est souvent traduit par « remords ». Pourtant, ce qu’il décrit ressemble à ce que nous appelons aujourd’hui un regret : la tristesse d’un passé qui a tourné autrement qu’espéré, sans idée de faute. Pour la tristesse liée à un acte que l’on se reproche, Spinoza emploie un autre mot, le repentir. Le regret peut donc exister sans faute morale. Tu peux avoir pris une décision raisonnable et la regretter ensuite. Le remords, lui, signale une tension entre ton acte et l’idée que tu te fais de ce que tu devais faire.</p>\n<figure><img alt=\"Le regard tourné vers ce qui aurait pu être\" loading=\"lazy\" width=\"1024\" height=\"733\" src=\"../assets/img/comparatif-remords-vs-regret-fig1.webp\"/><figcaption>Le regard tourné vers ce qui aurait pu être</figcaption></figure>\n<h2>Le regret d’une occasion et le regret d’une erreur</h2>\n<p>Tout regret ne se ressemble pas. Le regret d’une occasion manquée concerne ce que tu n’as pas fait : partir, répondre, proposer, tenter. Il peut devenir une indication sur ce que tu souhaites désormais oser. Le regret d’une erreur concerne ce que tu as fait et dont tu mesures mal les conséquences.</p>\n<p>Dans les deux cas, il faut se méfier du rétroviseur déformant. Tu connais aujourd’hui le résultat de ton choix, mais tu oublies souvent les informations dont tu disposais au moment de décider. Tu te reproches alors de ne pas avoir su ce que tu ne pouvais pas encore savoir.</p>\n<p>Une question peut ramener le passé à sa juste place : avec les informations, les peurs et les ressources de l’époque, quelle autre décision était réellement accessible ? Elle ne sert pas à t’absoudre automatiquement. Elle permet de distinguer la faute évitable de la déception née d’une incertitude normale.</p>\n<h2>Le remords implique une responsabilité</h2>\n<p>Le remords peut être pénible, mais il contient parfois une information morale précieuse. Il montre que tu ne veux pas réduire l’autre à un dommage collatéral de tes décisions. Tu reconnais qu’une parole, un silence ou un geste a eu un poids pour quelqu’un, même si tu n’avais pas mesuré ce poids sur le moment.</p>\n<p>La responsabilité ne consiste pas à se déclarer mauvais pour toujours. Elle consiste à regarder précisément ce qui s’est passé : qu’ai-je dit ? Qu’ai-je caché ? Quelle conséquence pouvais-je raisonnablement prévoir ? Quelle réparation est encore possible ? Plus les questions sont concrètes, moins le remords reste une brume qui envahit toute l’identité.</p>\n<p>Une excuse utile ne cherche pas d’abord à soulager celui qui la prononce. Elle nomme le tort, reconnaît l’impact et n’exige pas que l’autre pardonne immédiatement. Si la relation ne peut pas être restaurée, l’engagement à ne pas répéter l’acte reste une forme de réparation.</p>\n<p>Cette approche donne à <a href=\"../essais/la-responsabilite.html\">la responsabilité</a> un sens différent de la culpabilité. La culpabilité peut enfermer dans la question « quel genre de personne suis-je ? ». La responsabilité demande plutôt « que vais-je faire de ce que j’ai compris ? »</p>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Quand le remords devient une punition inutile</h2>\n<p>Le remords cesse d’être utile lorsqu’il ne produit plus ni vérité, ni excuse, ni changement. Tu peux alors répéter la scène pendant des années, imaginer toutes les réponses possibles et te condamner chaque matin à la même peine. Cette répétition ressemble à une réparation, mais elle ne rend rien à la personne blessée.</p>\n<blockquote><p>« Nous souffrons plus souvent en imagination qu’en réalité. »</p><p>Sénèque, <em>Lettres à Lucilius</em>, lettre 13, 4</p></blockquote>\n<p>La phrase ne nie pas la gravité d’une faute. Elle rappelle que l’esprit peut prolonger une douleur au-delà de ce qu’exige la situation. Si tu as présenté des excuses, réparé ce qui pouvait l’être et modifié ton comportement, continuer à te faire souffrir ne prouve pas que tu prends davantage la faute au sérieux.</p>\n<p>Il faut parfois accepter que la réparation ne donne pas le résultat espéré. L’autre peut refuser de revenir, la confiance peut rester brisée, et ton image de toi ne redeviendra pas exactement la même. La responsabilité accepte cette limite. Elle agit sans exiger que le passé soit annulé.</p>\n<figure><img alt=\"Transformer le reproche en une action concrète\" loading=\"lazy\" width=\"1024\" height=\"733\" src=\"../assets/img/comparatif-remords-vs-regret-fig2.webp\"/><figcaption>Transformer le reproche en une action concrète</figcaption></figure>\n<h2>Transformer le regret en décision</h2>\n<p>Le regret devient fécond lorsqu’il quitte le mode hypothétique. Au lieu de demander sans fin ce qui se serait passé, demande-toi ce que cette expérience t’apprend sur tes priorités. Tu as peut-être compris que tu retardes les conversations difficiles, que tu choisis trop souvent la sécurité ou que tu accordes trop de poids au regard extérieur.</p>\n<p>Une leçon n’a de valeur que si elle modifie une pratique. Tu peux appeler plus tôt, formuler une limite, vérifier une information ou accepter une occasion raisonnable au lieu d’attendre une certitude impossible. Le passé ne devient pas heureux pour autant. Il devient utile.</p>\n<p>Ce travail suppose aussi de renoncer à une illusion : celle d’une décision parfaite. Toute décision ferme certaines portes. Regretter ne signifie pas toujours que tu as mal choisi. Cela peut simplement signifier que tu découvres le prix réel d’un choix, prix que tu ne pouvais pas connaître entièrement avant de le vivre.</p>\n<h2>Que faire selon ce que tu ressens ?</h2>\n<p>Si tu regrettes une occasion ou une direction, commence par reconnaître la perte. Tu n’as pas besoin de minimiser ce que tu aurais aimé vivre. Puis cherche la part de ce désir qui reste accessible aujourd’hui. Il est peut-être trop tard pour reprendre exactement l’ancien chemin, mais pas pour répondre au besoin qu’il révélait.</p>\n<p>Si tu éprouves du remords, cherche d’abord la vérité précise. Si quelqu’un a été blessé, demande-toi ce qui peut être reconnu, réparé ou changé. Ne confonds pas l’exigence de responsabilité avec l’obligation de rester éternellement puni. Le meilleur hommage à une prise de conscience est un comportement différent.</p>\n<p>Dans les deux cas, <a href=\"../essais/la-lucidite.html\">la lucidité</a> aide à sortir du brouillard. Elle ne rend pas le passé moins réel, mais elle empêche le passé de devenir l’unique autorité sur ton avenir. Le regret peut t’indiquer une direction. Le remords peut t’obliger à réparer. Aucun des deux ne doit t’interdire de recommencer.</p>\n<figure><img alt=\"Fermer le carnet d’hier, ouvrir une page neuve\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/comparatif-remords-vs-regret-fig3.webp\"/><figcaption>Fermer le carnet d’hier, ouvrir une page neuve</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le regret concerne surtout une possibilité perdue ou une conséquence décevante.</strong> Il dit : « j’aurais voulu que les choses se passent autrement ».</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le remords ajoute une dimension morale.</strong> Il dit : « j’ai mal agi », et peut appeler des excuses, une réparation et un changement.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La souffrance ne suffit pas à réparer.</strong> Une fois la faute reconnue, la vraie responsabilité consiste à agir autrement sans transformer le passé en condamnation perpétuelle.</p>"

comparatif_remords_vs_regret_html = real_article_page(
    slug="remords-vs-regret",
    title="Remords contre regret : quelle différence ?",
    chapo="Le remords et le regret parlent tous deux du passé, mais ils ne désignent pas la même expérience. Le regret porte sur ce que tu aurais voulu faire ou obtenir. Le remords ajoute la conscience d’avoir mal agi, souvent envers quelqu’un, et appelle une forme de réparation.",
    ref="Comparatif",
    description="Remords contre regret : comprends la différence entre ces deux sentiments et découvre comment les transformer en lucidité plutôt qu’en punition.",
    cover_path="assets/img/comparatif-remords-vs-regret-cover.webp",
    cover_credit="Lac gelé et château sous la neige",
    tags=[("comparatifs.html", "Comparatifs")],
    body_html=COMPARATIF_REMORDS_VS_REGRET_BODY,
    word_count=1289,
    date_published="2026-11-25",
    section="comparatifs",
    related=[
        ("essais/les-regrets.html", "approfondit la manière dont les occasions manquées continuent de peser sur le présent."),
        ("essais/la-responsabilite.html", "prolonge la question de la faute et de la réponse à apporter à ses actes."),
        ("essais/la-lucidite.html", "aide à transformer le retour sur soi en compréhension plutôt qu’en condamnation."),
    ],
)
_PILIER_COMPARATIF_REMORDS_VS_REGRET = {
    "category": "comparatifs", "date": "2026-11-25",
    "href": "comparatifs/remords-vs-regret.html", "title": "Remords ou regret",
    "chapo": "Distinguer la douleur d’un choix de la faute morale",
    "img": "assets/img/comparatif-remords-vs-regret-cover.webp", "html": comparatif_remords_vs_regret_html,
}
PILIER_PAGES.append(_PILIER_COMPARATIF_REMORDS_VS_REGRET)
_register_pilier_page(_PILIER_COMPARATIF_REMORDS_VS_REGRET)


MOUVEMENT_NIHILISME_BODY = "<p>Le nihilisme commence souvent par une phrase qui ressemble à une évidence : « À quoi bon ? » Elle peut surgir après une déception, une rupture avec une croyance, une crise politique ou l’impression que les efforts ne produisent aucun sens durable. Mais le nihilisme philosophique ne se réduit pas à un moment de découragement. Il concerne la perte de confiance dans les valeurs qui donnaient une direction à la vie.</p>\n<p>Le mot vient du latin <em>nihil</em>, qui signifie « rien ». Le nihilisme affirme, ou ressent parfois, que rien n’a de valeur véritable, que la vérité n’est qu’une construction commode et que les buts humains ne reposent sur aucun fondement solide. Cette position peut être théorique, morale ou existentielle.</p>\n<p>Elle peut être une période de transition, lorsque les anciennes réponses ne convainquent plus et que les nouvelles n’existent pas encore.</p>\n<h2>Nihilisme : quand les anciennes valeurs perdent leur force</h2>\n<p>Pour Nietzsche, le nihilisme apparaît lorsque les valeurs suprêmes cessent d’organiser réellement l’existence. Une personne peut continuer à parler de réussite, de morale ou de vérité, tout en ne croyant plus intérieurement à ce qu’elle répète. Le mot ne désigne donc pas seulement l’absence de croyance, mais le décalage entre les valeurs affichées et leur pouvoir réel.</p>\n<blockquote><p>« Dieu est mort ! Dieu reste mort ! Et c’est nous qui l’avons tué ! »</p><p>Friedrich Nietzsche, <em>Le Gai Savoir</em>, §125</p></blockquote>\n<p>La formule ne signifie pas seulement que Nietzsche annonce la disparition d’une croyance religieuse. Elle décrit le bouleversement provoqué par la perte d’un centre commun capable de fixer le vrai, le bien et le but de l’existence. Si l’ancien fondement s’effondre, il ne suffit pas de constater le vide. Il faut aussi comprendre ce que ce vide rend possible et dangereux.</p>\n<p>Le nihilisme peut alors prendre deux formes. Dans la première, il dévalue toute action : puisque rien n’a de sens, autant ne rien tenter. Dans la seconde, il ouvre une tâche : si les valeurs ne sont pas données une fois pour toutes, il faut examiner celles que l’on veut réellement faire vivre.</p>\n<figure><img alt=\"Regarder la fissure sans détourner les yeux\" loading=\"lazy\" width=\"1024\" height=\"757\" src=\"../assets/img/mouvement-nihilisme-fig1.webp\"/><figcaption>Regarder la fissure sans détourner les yeux</figcaption></figure>\n<h2>Nihilisme, pessimisme et désespoir : ne pas tout confondre</h2>\n<p>Le pessimisme affirme que la vie comporte beaucoup de souffrance ou que les conditions d’existence sont mauvaises. Il peut conduire à une critique lucide, sans conclure que toute valeur est impossible. Le nihilisme va plus loin : il met en doute la possibilité même d’une valeur qui ne soit pas une illusion.</p>\n<p>Le désespoir, lui, décrit souvent un état affectif. Tu peux être désespéré parce qu’une situation te semble sans issue, tout en continuant à croire que la vie a une valeur. Inversement, une personne peut défendre une théorie nihiliste sans ressentir de tristesse particulière.</p>\n<p>Ces distinctions comptent dans la vie quotidienne. Dire « je ne vois plus de sens à ce que je fais » ne signifie pas nécessairement « rien n’a de sens ». La première phrase décrit une expérience présente. La seconde transforme cette expérience en verdict général. Entre les deux, il existe un espace pour enquêter.</p>\n<p>Cette enquête rejoint <a href=\"../essais/la-lucidite.html\">la lucidité</a>. Regarder une perte de sens sans l’embellir est utile. La prendre immédiatement pour une vérité définitive peut, au contraire, empêcher de comprendre ce qui a réellement disparu : un projet, un lien, une reconnaissance ou une manière de se raconter.</p>\n<h2>Le nihilisme passif et la tentation de ne plus agir</h2>\n<p>Le nihilisme passif transforme l’absence de garantie en permission de ne plus s’engager. Si aucun but n’est éternel, pourquoi choisir celui-ci ? Si toute morale peut être discutée, pourquoi respecter une règle ? Si l’effort finit par disparaître, pourquoi commencer ?</p>\n<p>Ces questions sont cohérentes jusqu’à un certain point, mais elles contiennent souvent une exigence impossible : elles demandent à chaque action une justification absolue avant de l’autoriser. Or tu agis déjà sans posséder une certitude totale. Tu fais confiance, tu promets, tu apprends et tu aimes sans preuve que ces gestes seront éternels.</p>\n<p>Refuser d’agir tant qu’aucune valeur n’est garantie revient alors à laisser l’absence de certitude décider à ta place. Tu ne deviens pas neutre. Tu choisis l’immobilité, souvent au profit des habitudes, de la pression sociale ou des événements qui imposent leur rythme.</p>\n<p>Le premier antidote n’est pas une grande théorie. C’est un engagement limité et vérifiable : prendre soin d’une personne, terminer un travail, défendre une règle que tu juges juste, consacrer du temps à une pratique qui te rend plus attentif. Le sens peut commencer comme une fidélité concrète avant de devenir une conviction générale.</p>\n<figure><img alt=\"Allumer une petite lumière et construire sa propre direction\" loading=\"lazy\" width=\"1024\" height=\"757\" src=\"../assets/img/mouvement-nihilisme-fig2.webp\"/><figcaption>Allumer une petite lumière et construire sa propre direction</figcaption></figure>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Construire du sens sans prétendre le découvrir partout</h2>\n<p>Sortir du nihilisme ne consiste pas forcément à retrouver une vérité ancienne qui répondrait à toutes les questions. Tu peux aussi reconnaître que le sens se construit dans des actes, des relations et des engagements. Cela ne le rend pas fictif. Une promesse n’est pas éternelle, mais elle peut être réelle et décisive pour ceux qui la tiennent.</p>\n<p>Le sens n’a pas besoin d’être immense pour être exigeant. Enseigner, rester présent auprès d’un proche, créer une œuvre, résoudre un problème ou transmettre une attention peuvent orienter une vie. La valeur d’un geste ne dépend pas uniquement du nombre de personnes qui le verront ni de sa durée dans l’histoire.</p>\n<p>Cette perspective demande de renoncer à une confusion fréquente : si le sens n’est pas garanti de l’extérieur, il ne serait qu’une invention arbitraire. Entre la vérité imposée et le cap choisi au hasard, il existe le travail du jugement. Tu peux confronter tes valeurs à leurs conséquences, à la souffrance qu’elles produisent ou évitent, et à la personne qu’elles te font devenir.</p>\n<p>Ce travail rejoint <a href=\"../essais/le-sens.html\">le sens</a>, non comme une réponse unique à trouver, mais comme une direction à éprouver dans la durée.</p>\n<h2>Comment traverser une période nihiliste</h2>\n<p>Commence par préciser ce qui a perdu son sens. Est-ce ton travail, ta relation, une croyance, une ambition ou l’idée que tu te faisais de toi ? Plus la question reste générale, plus le vide paraît absolu. Un « rien n’a de sens » peut cacher plusieurs pertes distinctes, qui ne demandent pas toutes la même réponse.</p>\n<p>Ensuite, distingue la valeur d’un projet de sa visibilité. Une activité peut compter sans produire de prestige. Une relation peut être essentielle sans être parfaite. Un effort peut être juste même s’il ne donne pas immédiatement le résultat espéré. Cette distinction protège contre l’idée que seul ce qui est reconnu mérite d’être poursuivi.</p>\n<p>Enfin, choisis un engagement assez concret pour être tenu. <a href=\"../essais/le-choix.html\">Le choix</a> ne suppose pas de connaître toute la suite. Il consiste parfois à dire oui à une prochaine étape, puis à observer ce qu’elle transforme. Le sens n’arrive pas toujours avant l’action. Il apparaît souvent dans la manière dont une action répétée organise peu à peu la vie.</p>\n<p>Le nihilisme peut signaler l’effondrement d’une réponse devenue trop étroite. Il devient dangereux lorsqu’il se présente comme la seule réponse possible. Tu n’as pas besoin de croire que tout est parfait pour décider que certaines choses valent encore ton temps, ton courage et ta fidélité.</p>\n<figure><img alt=\"Avancer vers l’aube, sans carte toute faite\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mouvement-nihilisme-fig3.webp\"/><figcaption>Avancer vers l’aube, sans carte toute faite</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le nihilisme est une crise des valeurs et du sens.</strong> Il apparaît lorsque les buts qui orientaient la vie ne semblent plus reposer sur rien de solide.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Il ne faut pas le confondre avec le pessimisme.</strong> Le pessimisme critique la vie ou ses conditions, tandis que le nihilisme met en doute la valeur même des buts et des vérités.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Sortir du nihilisme commence par un engagement concret.</strong> Le sens n’a pas besoin d’être éternel pour devenir réel dans une relation, une œuvre ou une action fidèle.</p>"

mouvement_nihilisme_html = real_article_page(
    slug="nihilisme",
    title="Nihilisme : définition et comment ne pas y sombrer",
    chapo="Le nihilisme ne signifie pas simplement être triste ou pessimiste. Il désigne une crise plus profonde : l’impression que les valeurs, les vérités et les buts qui guidaient la vie ne reposent plus sur rien. Comprendre cette crise aide à ne pas la confondre avec une conclusion définitive.",
    ref="Mouvement",
    description="Nihilisme : définition simple, origine de la perte de sens et pistes philosophiques pour ne pas confondre lucidité, pessimisme et désespoir.",
    cover_path="assets/img/mouvement-nihilisme-cover.webp",
    cover_credit="Vagues se brisant au pied d’une forteresse",
    tags=[("mouvements.html", "Mouvements")],
    body_html=MOUVEMENT_NIHILISME_BODY,
    word_count=1226,
    date_published="2026-11-26",
    section="mouvements",
    related=[
        ("essais/le-sens.html", "approfondit la question de ce qui donne une direction à l’existence."),
        ("essais/la-lucidite.html", "prolonge la réflexion sur le regard lucide porté sur les illusions et les choix."),
        ("essais/le-choix.html", "montre comment une direction peut être construite même en l’absence de certitude absolue."),
    ],
)
_PILIER_MOUVEMENT_NIHILISME = {
    "category": "mouvements", "date": "2026-11-26",
    "href": "mouvements/nihilisme.html", "title": "Nihilisme",
    "chapo": "Comprendre la perte de sens et ce qu’elle peut révéler",
    "img": "assets/img/mouvement-nihilisme-cover.webp", "html": mouvement_nihilisme_html,
}
PILIER_PAGES.append(_PILIER_MOUVEMENT_NIHILISME)
_register_pilier_page(_PILIER_MOUVEMENT_NIHILISME)


MOUVEMENT_EXISTENTIALISME_BODY = "<p>L’existentialisme est souvent associé à des cafés parisiens, à Sartre, à Simone de Beauvoir et à une atmosphère sombre. Cette image ne suffit pas à définir le courant. L’existentialisme est d’abord une manière de partir de l’existence concrète : une personne située dans une époque, un corps, une histoire, des relations et des choix qu’elle ne peut pas déléguer entièrement.</p>\n<p>Il ne propose pas une recette pour devenir heureux. Il pose une question plus exigeante : que fais-tu de ta liberté quand aucune autorité ne peut décider à ta place du sens de ta vie ? La réponse ne se trouve pas seulement dans les idées que tu défends, mais dans les actes qui les rendent visibles.</p>\n<p>Le courant rassemble des penseurs différents, parfois éloignés les uns des autres. Ils partagent surtout des problèmes : l’angoisse, la liberté, la responsabilité, l’absurde et la nécessité de vivre sans garantie absolue.</p>\n<h2>Existentialisme : partir de l’existence réelle</h2>\n<p>Une philosophie classique peut commencer par demander ce qu’est l’être humain en général. L’existentialisme commence souvent par la situation vécue : que signifie choisir quand tu es déjà engagé dans une famille, une société, une histoire et un corps ? Que signifie être libre quand certaines possibilités sont fermées et que d’autres ont un coût ?</p>\n<p>Cette attention au concret évite de parler de « l’homme » comme d’une abstraction séparée du monde. Tu n’existes pas en dehors d’un contexte. Tu es né quelque part, tu as reçu une langue, des habitudes et des limites. Mais ces données ne forment pas automatiquement une essence définitive. Elles constituent le point de départ à partir duquel tu peux interpréter et orienter ta vie.</p>\n<blockquote><p>« L’existence précède l’essence. »</p><p>Jean-Paul Sartre, <em>L’existentialisme est un humanisme</em></p></blockquote>\n<p>La formule signifie que tu n’es pas entièrement défini avant d’avoir agi. Tes engagements et tes refus contribuent à te construire, sans transformer ton passé en verdict final.</p>\n<figure><img alt=\"Exister, c’est d’abord se trouver jeté dans une situation concrète\" loading=\"lazy\" width=\"1024\" height=\"732\" src=\"../assets/img/mouvement-existentialisme-fig1.webp\"/><figcaption>Exister, c’est d’abord se trouver jeté dans une situation concrète</figcaption></figure>\n<h2>Une liberté située, pas une toute-puissance</h2>\n<p>L’existentialisme ne prétend pas que tu peux obtenir tout ce que tu désires. Une maladie, une injustice, une crise économique ou la décision d’une autre personne peuvent réduire fortement tes possibilités. La liberté n’est donc pas l’absence d’obstacle. Elle désigne la manière dont tu réponds à une situation que tu n’as pas choisie entièrement.</p>\n<p>Tu ne choisis pas toujours l’événement, mais tu participes à la réponse. Tu peux demander de l’aide, résister, partir, négocier, attendre ou changer de stratégie. Certaines réponses sont meilleures que d’autres, et certaines sont presque impossibles dans les conditions présentes. L’existentialisme ne demande pas de nier ces différences. Il invite à chercher la marge réelle plutôt qu’à imaginer une liberté magique.</p>\n<blockquote><p>« L’homme est condamné à être libre. »</p><p>Jean-Paul Sartre, <em>L’existentialisme est un humanisme</em></p></blockquote>\n<p>Le mot « condamné » souligne le poids de cette situation. Tu ne peux pas éviter complètement de choisir : même laisser les autres décider ou suivre une habitude constitue une manière de te rapporter à ta vie. Cette liberté peut être une chance, mais aussi une source d’angoisse.</p>\n<p>Cette conception rejoint <a href=\"../essais/la-liberte.html\">la liberté</a> : ne pas confondre l’obstacle avec une identité définitive.</p>\n<h2>L’angoisse et l’absence de garantie</h2>\n<p>L’angoisse existentialiste n’est pas simplement la peur d’un danger précis. Elle apparaît lorsque tu comprends qu’aucune règle ne peut supprimer entièrement la nécessité de décider. Tu peux consulter des proches et t’appuyer sur des valeurs. Pourtant, il reste un moment où tu dois engager ta responsabilité.</p>\n<p>Cette expérience peut survenir lors d’un changement de métier, d’une rupture, d’un déménagement ou d’une prise de position publique. Tu cherches alors la décision qui serait objectivement parfaite, comme si elle pouvait garantir l’avenir. Mais aucune décision humaine ne fournit ce type de sécurité. Tu peux seulement choisir avec les informations disponibles, puis répondre des conséquences.</p>\n<p>L’angoisse n’est donc pas toujours un signal qui dit « arrête ». Elle peut signaler que le choix compte et qu’aucune solution ne te permettra de rester complètement extérieur à ses effets. La réduire à zéro n’est pas forcément possible. Apprendre à agir avec elle peut l’être.</p>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Le sens se construit dans l’engagement</h2>\n<p>Si aucune essence ne fixe ton rôle à l’avance, le sens n’est pas toujours quelque chose que tu dois simplement découvrir. Il se forme à travers des engagements. Tu accordes du temps à une personne, tu défends une cause, tu crées, tu apprends ou tu prends soin d’un lieu. Ces actes donnent une direction à ton existence parce qu’ils organisent ce que tu acceptes de privilégier.</p>\n<p>Le sens ne devient pas faux parce qu’il est construit. Une promesse n’est pas éternelle, mais elle peut orienter réellement une relation. Une œuvre ne dure pas toujours, mais elle peut modifier la vie de ceux qui la rencontrent. Le courant existentialiste demande surtout de ne pas attendre une justification parfaite avant de commencer à vivre.</p>\n<p>Cette approche ne transforme pas chaque activité en mission grandiose. Elle permet aussi de reconnaître la valeur d’un geste ordinaire lorsqu’il correspond à une décision assumée. <a href=\"../essais/le-sens.html\">Le sens</a> peut se vérifier dans la durée, par la cohérence entre ce que tu déclares important et ce que tu continues effectivement à nourrir.</p>\n<figure><img alt=\"Des engagements concrets : un travail, des outils, des proches\" loading=\"lazy\" width=\"1024\" height=\"732\" src=\"../assets/img/mouvement-existentialisme-fig2.webp\"/><figcaption>Des engagements concrets : un travail, des outils, des proches</figcaption></figure>\n<h2>La mauvaise foi et les rôles que l’on joue</h2>\n<p>L’existentialisme s’intéresse aussi aux façons dont nous fuyons notre liberté. Tu peux te réduire à un rôle : le salarié obéissant, l’enfant raisonnable, la personne toujours forte, l’ami disponible. Le rôle existe, mais il ne résume pas tout ce que tu peux encore faire.</p>\n<p>Dire « je suis comme ça » peut parfois décrire une limite réelle. Mais cette phrase peut aussi éviter une décision coûteuse. Tu ne veux pas décevoir, alors tu présentes ton silence comme un trait de caractère. Tu as peur de changer, alors tu appelles fidélité le fait de rester immobile. La mauvaise foi commence lorsque l’identité devient une excuse pour ne plus examiner ses possibilités.</p>\n<p>Se libérer d’un rôle ne demande pas de le nier brutalement. Tu peux reconnaître tes obligations tout en modifiant ta manière de les vivre. Tu peux aimer ta famille sans accepter toutes ses attentes. Tu peux être professionnel sans faire de ton emploi toute ta valeur. Tu peux être prudent sans renoncer à toute prise de risque.</p>\n<h2>Ce que l’existentialisme peut changer au quotidien</h2>\n<p>Tu peux utiliser cette philosophie chaque fois que tu te surprends à chercher une identité définitive ou une garantie avant d’agir. Demande-toi quelles données tu ne choisis pas, quelle marge existe encore et quel engagement tu veux rendre visible par un acte concret.</p>\n<p><a href=\"../essais/le-choix.html\">Le choix</a> ne consiste pas toujours à prendre une décision spectaculaire. Il peut s’agir de dire la vérité, de demander de l’aide, de renoncer à une image ou de commencer une pratique que tu veux réellement faire durer. L’existentialisme ne promet pas que cette décision supprimera l’incertitude. Il t’aide à ne pas confondre l’incertitude avec l’impossibilité de vivre.</p>\n<p>Ce courant est exigeant, mais il n’est pas nécessairement sombre. Il prend au sérieux la possibilité d’une vie choisie et engagée. Tu ne reçois peut-être pas un sens tout fait, mais tu peux répondre de la direction que tu donnes à tes journées.</p>\n<figure><img alt=\"Ouvrir la porte malgré l’incertitude\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mouvement-existentialisme-fig3.webp\"/><figcaption>Ouvrir la porte malgré l’incertitude</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’existentialisme part de l’existence concrète.</strong> Tu vis dans une histoire et des contraintes, mais celles-ci ne déterminent pas entièrement ce que tu peux devenir.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La liberté est située et responsable.</strong> Elle ne signifie pas tout contrôler, mais répondre à une situation par des choix qui t’engagent.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le sens se construit dans l’engagement.</strong> Tu n’as pas besoin d’une garantie absolue pour donner de la valeur à une relation, une œuvre ou une action fidèle.</p>"

mouvement_existentialisme_html = real_article_page(
    slug="existentialisme",
    title="Existentialisme : définition et idées clés au quotidien",
    chapo="L’existentialisme part d’une expérience simple et difficile : tu dois vivre et choisir sans disposer d’un mode d’emploi absolu. Ce courant philosophique ne promet pas de supprimer l’angoisse, mais il t’aide à comprendre comment la liberté, la responsabilité et le sens se construisent dans une existence réelle.",
    ref="Mouvement",
    description="Existentialisme : définition simple, liberté, responsabilité et sens de la vie. Découvre les idées clés de ce courant philosophique au quotidien.",
    cover_path="assets/img/mouvement-existentialisme-cover.webp",
    cover_credit="Chemin de village entre les arbres",
    tags=[("mouvements.html", "Mouvements")],
    body_html=MOUVEMENT_EXISTENTIALISME_BODY,
    word_count=1225,
    date_published="2026-12-03",
    section="mouvements",
    related=[
        ("essais/la-liberte.html", "approfondit la liberté comme capacité d’agir malgré les contraintes."),
        ("essais/le-choix.html", "prolonge la réflexion sur les décisions qui donnent une direction à l’existence."),
        ("essais/le-sens.html", "explore la manière dont une vie construit une orientation sans réponse toute faite."),
    ],
)
_PILIER_MOUVEMENT_EXISTENTIALISME = {
    "category": "mouvements", "date": "2026-12-03",
    "href": "mouvements/existentialisme.html", "title": "Existentialisme",
    "chapo": "Une philosophie de la liberté, du choix et de l’engagement",
    "img": "assets/img/mouvement-existentialisme-cover.webp", "html": mouvement_existentialisme_html,
}
PILIER_PAGES.append(_PILIER_MOUVEMENT_EXISTENTIALISME)
_register_pilier_page(_PILIER_MOUVEMENT_EXISTENTIALISME)


MOUVEMENT_CYNISME_BODY = "<p>Le cynisme n’a pas toujours désigné quelqu’un qui ne croit plus en rien. Dans l’Antiquité, il renvoie à une manière de vivre qui conteste les besoins artificiels, les apparences sociales et les règles que l’on suit sans les examiner. Le cynique cherche moins à construire un grand système qu’à mettre sa philosophie à l’épreuve de chaque geste.</p>\n<p>Le courant est associé à Antisthène, puis à Diogène de Sinope, dont la vie a été entourée d’anecdotes parfois difficiles à vérifier. Ce que ces récits transmettent n’est pas seulement le portrait d’un provocateur. Ils montrent une pensée qui veut rendre visible l’écart entre ce que les personnes prétendent valoriser et ce qu’elles font réellement pour obtenir du prestige, du confort ou l’approbation des autres.</p>\n<p>Le cynisme antique peut sembler excessif, et il l’est souvent volontairement. Sa force vient précisément de cette exagération : il transforme une question discrète en scène publique. De quoi as-tu réellement besoin ? Quelle convention acceptes-tu par choix, et laquelle par peur ? À quel moment ton confort commence-t-il à décider de ta vie ?</p>\n<h2>Cynisme : vivre selon la nature plutôt que selon les apparences</h2>\n<p>Les cyniques défendent une existence plus simple et plus indépendante. Ils se méfient des besoins fabriqués par la société : richesse, réputation, vêtements luxueux, position sociale ou accumulation de biens. Leur objectif n’est pas de souffrir pour souffrir, mais de réduire ce qui rend la liberté dépendante de circonstances fragiles.</p>\n<p>Cette simplicité n’est pas une esthétique minimaliste destinée à être photographiée. Elle est un entraînement. Si tu as besoin de moins de choses pour te sentir en sécurité, moins de choses peuvent aussi te faire chanter, t’impressionner ou te retenir. Le cynisme mesure la liberté par la diminution des dépendances, pas par le nombre d’options affichées.</p>\n<blockquote><p>« Je cherche un homme. »</p><p>Diogène de Sinope, anecdote rapportée par Diogène Laërce, <em>Vies et doctrines des philosophes illustres</em>, VI, 41</p></blockquote>\n<p>Le récit raconte que Diogène aurait parcouru la ville avec une lanterne en plein jour, en affirmant chercher un homme véritable. Qu’elle soit exacte ou reconstruite par les sources, l’anecdote résume une critique : occuper une place sociale ne suffit pas à devenir humain au sens exigeant du terme. Il faut encore vivre selon une exigence que l’on reconnaît comme sienne.</p>\n<figure><img alt=\"Passer devant les vitrines sans s’y arrêter\" loading=\"lazy\" width=\"1024\" height=\"737\" src=\"../assets/img/mouvement-cynisme-fig1.webp\"/><figcaption>Passer devant les vitrines sans s’y arrêter</figcaption></figure>\n<h2>Les conventions ne sont pas toutes des vérités</h2>\n<p>Le cynisme distingue ce qui vient de la nature et ce qui vient de la convention. Une convention peut être utile, comme une règle de circulation ou une organisation commune. Mais elle peut aussi devenir une croyance collective que personne n’ose questionner : réussir signifie gagner beaucoup, être respectable signifie ne jamais déplaire, vivre bien signifie consommer davantage.</p>\n<p>Le cynique ne rejette pas automatiquement toute règle. Il demande à quoi elle sert, qui elle protège et ce qu’elle exige en échange. Cette question peut déranger parce qu’elle retire aux habitudes leur apparence d’évidence. Une norme semble naturelle tant qu’elle n’a jamais été nommée.</p>\n<p>Dans ta vie, tu peux appliquer ce regard à des obligations apparemment incontestables. Pourquoi dois-tu répondre immédiatement à tous les messages ? Pourquoi ton métier devrait-il occuper toute ton identité ? Pourquoi une relation qui t’épuise serait-elle nécessairement plus respectable qu’une solitude choisie ? La question ne fournit pas toujours une solution, mais elle rend le choix visible.</p>\n<p>Cette critique rejoint <a href=\"../essais/la-compromission.html\">la compromission</a> : certaines concessions sont nécessaires, d’autres te demandent de renoncer peu à peu à ce que tu disais vouloir défendre.</p>\n<h2>Diogène et la provocation comme méthode</h2>\n<p>Les cyniques ne se contentent pas de donner des conseils. Ils utilisent l’exemple, la parole directe et parfois le scandale pour exposer les contradictions. Leur comportement public rend impossible une philosophie qui resterait enfermée dans des phrases admirables mais sans conséquence.</p>\n<blockquote><p>« Ôte-toi de mon soleil. »</p><p>Diogène de Sinope à Alexandre le Grand, anecdote rapportée par Diogène Laërce, <em>Vies et doctrines des philosophes illustres</em>, VI, 38 (et par Plutarque, <em>Vie d’Alexandre</em>, 14)</p></blockquote>\n<p>La célèbre rencontre avec Alexandre le Grand est souvent racontée comme une scène de liberté parfaite : le souverain propose d’accorder un désir à Diogène, qui lui demande simplement de ne pas lui cacher le soleil. Le récit a peut-être été embelli, mais sa structure est claire. La puissance politique ne vaut pas automatiquement plus que le besoin concret d’un homme qui ne souhaite pas être possédé par ses faveurs.</p>\n<p>La provocation cynique a toutefois une limite. Choquer ne suffit pas à dire vrai. Une parole peut dénoncer les conventions tout en devenant une nouvelle posture, recherchée pour son attention et son prestige. Le cynique doit donc aussi se méfier de son propre personnage.</p>\n<figure><img alt=\"La simplicité face au pouvoir, comme Diogène face à Alexandre\" loading=\"lazy\" width=\"1024\" height=\"737\" src=\"../assets/img/mouvement-cynisme-fig2.webp\"/><figcaption>La simplicité face au pouvoir, comme Diogène face à Alexandre</figcaption></figure>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Une philosophie de la cohérence</h2>\n<p>Le cynisme antique accorde une place centrale à l’accord entre les paroles et les actes. Si tu affirmes que l’argent ne compte pas, mais que toute ta conduite dépend de l’accumulation, ton discours perd sa force. Si tu critiques les apparences tout en recherchant constamment l’approbation, tu restes soumis à ce que tu dénonces.</p>\n<p>Cette exigence ne demande pas une pureté parfaite. Elle invite à repérer les contradictions importantes et à décider lesquelles tu veux réduire. <a href=\"../essais/la-coherence.html\">La cohérence</a> ne consiste pas à ne jamais changer d’avis. Elle consiste à ne pas présenter comme un principe ce qui n’est qu’une habitude avantageuse.</p>\n<p>Tu peux commencer par une question simple : quelle valeur est-ce que je revendique le plus souvent, et quel comportement concret la contredit ? La réponse peut concerner le temps, le travail, la consommation ou les relations. Une philosophie devient vivante quand elle permet de modifier une journée ordinaire, pas seulement de commenter celle des autres.</p>\n<h2>Ce que le cynisme peut changer aujourd’hui</h2>\n<p>Tu n’as pas besoin de vivre dans une jarre ou de provoquer chaque passant pour reprendre quelque chose du cynisme. Tu peux commencer par identifier une dépendance que tu entretiens sans l’avoir choisie : un achat destiné à calmer une inquiétude, une image professionnelle impossible à tenir, une disponibilité qui te fait perdre toute limite.</p>\n<p>Puis teste une réduction concrète. Passe une journée sans chercher à impressionner. Refuse une demande qui n’est pas réellement la tienne. Utilise ce que tu possèdes déjà. Dis ce que tu penses avec précision, sans transformer la franchise en brutalité. Ces exercices ne servent pas à devenir supérieur aux autres. Ils servent à mesurer ce qui reste de toi lorsque tu retires un peu de décor.</p>\n<p>La liberté cynique n’est pas une indépendance absolue. Elle consiste à ne pas être entièrement gouverné par les signes de réussite, les habitudes collectives ou la peur du jugement. Elle demande du courage, car une vie moins conforme ne reçoit pas toujours une récompense immédiate.</p>\n<p>Cette orientation rejoint <a href=\"../essais/la-liberte.html\">la liberté</a> : réduire les dépendances pour pouvoir choisir davantage, plutôt que multiplier les possessions tout en restant incapable de dire non.</p>\n<figure><img alt=\"Ne repartir qu’avec l’essentiel\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mouvement-cynisme-fig3.webp\"/><figcaption>Ne repartir qu’avec l’essentiel</figcaption></figure>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le cynisme antique critique les besoins artificiels.</strong> Il cherche une vie plus libre en réduisant la dépendance au prestige, à la richesse et au regard social.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La provocation cynique sert à révéler les contradictions.</strong> Elle confronte les discours aux actes, mais doit aussi éviter de devenir une simple posture.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le cynisme n’est pas le mépris systématique des autres.</strong> Il exige d’abord de soumettre sa propre vie aux valeurs que l’on prétend défendre.</p>"

mouvement_cynisme_html = real_article_page(
    slug="cynisme",
    title="Cynisme : définition, idées clés et application au quotidien",
    chapo="Le cynisme antique ne désigne pas d’abord une attitude méfiante ou désabusée. C’est un courant qui cherche une vie plus libre en réduisant les besoins artificiels, en critiquant les conventions et en rapprochant les paroles des actes. Son radicalisme peut encore interroger ta manière de vivre.",
    ref="Mouvement",
    description="Cynisme : découvre la définition du courant antique, ses idées clés et ce que Diogène peut encore nous apprendre sur la liberté et les conventions.",
    cover_path="assets/img/mouvement-cynisme-cover.webp",
    cover_credit="Seuil d’une maison simple, au bord de l’eau",
    tags=[("mouvements.html", "Mouvements")],
    body_html=MOUVEMENT_CYNISME_BODY,
    word_count=1177,
    date_published="2026-12-17",
    section="mouvements",
    related=[
        ("essais/la-liberte.html", "approfondit la liberté comme réduction des dépendances et capacité de choisir."),
        ("essais/la-compromission.html", "prolonge la critique des concessions faites contre ses convictions."),
        ("essais/la-coherence.html", "montre pourquoi l’accord entre les paroles et les actes donne une force particulière à une pensée."),
    ],
)
_PILIER_MOUVEMENT_CYNISME = {
    # EN STOCK (livraison ChatGPT intégrée le 05/11/2026) : date placeholder,
    # jamais une vraie date sans confirmation explicite d'Elouan. Relecture et
    # images dans Suivi > Site.
    "category": "mouvements", "date": "2026-12-17",
    "href": "mouvements/cynisme.html", "title": "Cynisme",
    "chapo": "Une philosophie antique contre les conventions inutiles",
    "img": "assets/img/mouvement-cynisme-cover.webp", "html": mouvement_cynisme_html,
}
PILIER_PAGES.append(_PILIER_MOUVEMENT_CYNISME)
_register_pilier_page(_PILIER_MOUVEMENT_CYNISME)


MOUVEMENT_EPICURISME_BODY = "<p>L’épicurisme est souvent réduit à une invitation à profiter de la vie. L’image est trompeuse. Épicure ne conseille pas de multiplier les fêtes, les achats ou les sensations fortes. Il cherche plutôt à comprendre ce qui rend le plaisir durable et ce qui transforme une satisfaction en dépendance.</p>\n<p>Son école se développe à Athènes autour du Jardin, un lieu où l’on discute et où l’on apprend à vivre avec moins de peurs. L’épicurisme n’est pas seulement une théorie sur le plaisir. C’est une pratique : examiner ses croyances, distinguer ses désirs, prendre soin de ses relations et retrouver une mesure qui rende le bonheur moins fragile.</p>\n<p>Cette philosophie peut sembler modeste face aux ambitions de grandeur. Elle pose pourtant une question radicale : combien de ce que tu poursuis est réellement nécessaire pour vivre bien ? Si tu réduis les besoins fabriqués par la comparaison et l’angoisse, tu récupères du temps, de l’attention et une capacité de choix.</p>\n<h2>Épicurisme : le plaisir comme absence de trouble</h2>\n<p>Pour Épicure, le plaisir est bien, mais il ne se mesure pas seulement à l’intensité d’une sensation. Une vie agréable peut être une vie où le corps n’est pas accablé par la douleur et où l’esprit n’est pas agité par des peurs permanentes. Le plaisir stable compte souvent davantage que l’excitation qui retombe vite.</p>\n<blockquote><p>« Le plaisir est le commencement et la fin de la vie bienheureuse. »</p><p>Épicure, <em>Lettre à Ménécée</em></p></blockquote>\n<p>Cette phrase ne défend pas un « toujours plus ». Elle invite à examiner les conséquences d’un plaisir. Une soirée peut être agréable et laisser une fatigue raisonnable. Une habitude peut offrir une satisfaction immédiate tout en augmentant l’anxiété, la dette ou la dépendance. Le choix épicurien tient compte de ce qui vient après.</p>\n<p>La sagesse ne consiste donc pas à refuser le plaisir, mais à ne pas lui abandonner la direction de la vie. Tu peux apprécier un bon repas sans croire qu’un repas plus cher rendra nécessairement l’existence meilleure.</p>\n<figure><img alt=\"Du pain, des fruits, de l’eau : les plaisirs simples suffisent\" loading=\"lazy\" width=\"1024\" height=\"741\" src=\"../assets/img/mouvement-epicurisme-fig1.webp\"/><figcaption>Du pain, des fruits, de l’eau : les plaisirs simples suffisent</figcaption></figure>\n<h2>Les désirs naturels et les désirs vains</h2>\n<p>Épicure distingue plusieurs catégories de désirs. Certains sont naturels et nécessaires, comme manger, boire, dormir ou disposer d’un abri. D’autres sont naturels mais non indispensables, comme rechercher une nourriture raffinée. D’autres enfin sont vains : ils naissent de croyances sans limite sur la richesse, le prestige ou la domination.</p>\n<p>Cette classification ne sert pas à établir une liste d’interdictions. Elle permet de poser une question avant de poursuivre un objectif : ce désir répond-il à un besoin réel, ou cherche-t-il à calmer une inquiétude que rien ne pourra satisfaire durablement ?</p>\n<p>Un désir de reconnaissance peut devenir illimité. Tu obtiens un compliment, puis tu en veux un autre, puis tu interprètes le silence comme une menace. Une possession peut suivre la même logique : elle ne résout pas un manque, elle déplace le seuil de ce qui te semble nécessaire.</p>\n<p>Cette analyse rejoint <a href=\"../essais/le-desir.html\">le désir</a>. Le désir n’est pas l’ennemi de la vie épicurienne, mais il doit être compris pour ne pas devenir le maître de celui qui le ressent.</p>\n<h2>La peur des dieux et de la mort</h2>\n<p>L’épicurisme s’attaque à deux grandes sources d’angoisse : la peur d’une intervention divine qui punirait chaque geste, et la peur de la mort comme expérience à subir après la vie. Épicure ne cherche pas seulement à donner une opinion théorique. Il veut libérer l’esprit d’une inquiétude qui empêche de vivre le présent.</p>\n<blockquote><p>« Le plus effroyable des maux, la mort, n’est rien pour nous, étant donné, précisément, que quand nous sommes, la mort n’est pas présente. »</p><p>Épicure, <em>Lettre à Ménécée</em></p></blockquote>\n<p>L’argument est simple : tant que tu vis, tu n’es pas mort ; lorsque la mort arrive, l’expérience que tu appelles « moi » n’est plus là pour la ressentir. Cela ne rend pas la mort plus facile à accepter, ni le deuil moins douloureux. La réflexion déplace plutôt la peur d’un futur imaginé vers la qualité de la vie présente.</p>\n<p>L’épicurisme ne demande pas de nier la finitude. Il demande de ne pas laisser un événement futur et inévitable dévorer chaque journée actuelle. La conscience de la mort peut alors rendre plus attentive la manière dont tu utilises ton temps.</p>\n<figure><img alt=\"Ne plus craindre la mort, pour mieux goûter le jour présent\" loading=\"lazy\" width=\"1024\" height=\"741\" src=\"../assets/img/mouvement-epicurisme-fig2.webp\"/><figcaption>Ne plus craindre la mort, pour mieux goûter le jour présent</figcaption></figure>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>L’amitié comme condition du bonheur</h2>\n<p>On présente parfois l’épicurisme comme une recherche individuelle du confort. Pourtant, l’amitié occupe une place centrale dans le Jardin. Une vie paisible ne dépend pas seulement de la maîtrise de ses pensées. Elle a besoin de relations dans lesquelles tu peux parler, être accueilli et partager des joies simples.</p>\n<p>L’amitié épicurienne n’est pas un réseau de contacts utiles. Elle ne se mesure pas au nombre de personnes qui te suivent ou aux invitations qui renforcent ton statut. Elle repose sur la confiance et la réciprocité, avec des proches auprès desquels tu n’as pas besoin de défendre en permanence une image de réussite.</p>\n<p>Cette idée donne une dimension collective à une philosophie souvent décrite comme retirée du bruit du monde. Se protéger de la compétition sociale ne signifie pas se couper des autres. Cela peut signifier choisir des relations qui rendent la vie plus libre au lieu d’augmenter la comparaison.</p>\n<figure><img alt=\"L’amitié, que l’épicurisme place au cœur d’une vie heureuse\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mouvement-epicurisme-fig3.webp\"/><figcaption>L’amitié, que l’épicurisme place au cœur d’une vie heureuse</figcaption></figure>\n<h2>Comment appliquer l’épicurisme au quotidien</h2>\n<p>Tu peux commencer par noter trois désirs qui occupent actuellement ton esprit. Pour chacun, demande-toi s’il répond à un besoin naturel, s’il apporte un plaisir durable et quel prix il réclame. Cette observation ne vise pas à éliminer l’ambition. Elle sert à distinguer une aspiration choisie d’une course alimentée par la comparaison.</p>\n<p>Réserve aussi un moment sans stimulation permanente : un repas partagé, une marche, une conversation ou une lecture. Le but n’est pas de produire une nouvelle performance de simplicité. Il s’agit de vérifier si ton attention peut revenir vers une expérience présente sans réclamer immédiatement davantage.</p>\n<p>Enfin, protège une relation qui n’est pas fondée sur le statut. L’épicurisme rappelle que la paix intérieure n’est pas une construction solitaire. Elle dépend aussi de la qualité des liens dans lesquels tu peux être sincère, aider et être aidé.</p>\n<p>L’école d’Épicure ne promet pas de supprimer toutes les douleurs. Elle propose de ne pas ajouter à la vie des peurs et des besoins fabriqués. En réduisant ce qui te rend dépendant, tu ne vis pas moins. Tu rends simplement ton bonheur plus difficile à confisquer.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’épicurisme ne prône pas l’excès.</strong> Il cherche un plaisir stable, lié à l’absence de trouble, à la mesure des désirs et à la qualité des relations.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Les désirs doivent être examinés.</strong> Distinguer le nécessaire du vain aide à réduire la dépendance au prestige, à la comparaison et à l’accumulation.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le bonheur épicurien est simple mais exigeant.</strong> Il repose sur la prudence, l’amitié, la liberté intérieure et la capacité à apprécier ce qui suffit.</p>"

mouvement_epicurisme_html = real_article_page(
    slug="epicurisme",
    title="Épicurisme : définition et idées clés pour vivre mieux",
    chapo="L’épicurisme ne prône ni la débauche ni la recherche de plaisirs sans limite. Cette école antique cherche une vie heureuse en réduisant les peurs, en choisissant les désirs avec discernement et en accordant une place centrale à l’amitié, à la simplicité et à la tranquillité.",
    ref="Mouvement",
    description="Épicurisme : découvre la définition de cette école antique, ses idées clés et comment elle peut aider à vivre avec moins de peur et de désir inutile.",
    cover_path="assets/img/mouvement-epicurisme-cover.webp",
    cover_credit="Halte à l’ombre d’un olivier, la mer au loin",
    tags=[("mouvements.html", "Mouvements")],
    body_html=MOUVEMENT_EPICURISME_BODY,
    word_count=1094,
    date_published="2026-12-24",
    section="mouvements",
    related=[
        ("essais/le-bonheur.html", "approfondit la question d’une vie heureuse et de ses conditions réelles."),
        ("essais/le-desir.html", "prolonge l’analyse des désirs qui libèrent ou rendent dépendant."),
        ("essais/la-paix-interieure.html", "explore la tranquillité recherchée par la pratique épicurienne."),
    ],
)
_PILIER_MOUVEMENT_EPICURISME = {
    # EN STOCK (livraison ChatGPT intégrée le 05/11/2026) : date placeholder,
    # jamais une vraie date sans confirmation explicite d'Elouan. Relecture et
    # images dans Suivi > Site.
    "category": "mouvements", "date": "2026-12-24",
    "href": "mouvements/epicurisme.html", "title": "Épicurisme",
    "chapo": "Une philosophie du plaisir simple, de l’amitié et de la paix",
    "img": "assets/img/mouvement-epicurisme-cover.webp", "html": mouvement_epicurisme_html,
}
PILIER_PAGES.append(_PILIER_MOUVEMENT_EPICURISME)
_register_pilier_page(_PILIER_MOUVEMENT_EPICURISME)


MOUVEMENT_HEDONISME_BODY = "<p>L’hédonisme est souvent employé comme une accusation : une personne hédoniste serait égoïste, excessive ou incapable de renoncer. En philosophie, le mot est plus précis. Il désigne une famille de pensées qui considère le plaisir comme un élément central du bien et la douleur comme un mal à prendre au sérieux.</p>\n<p>Cette définition ne suffit pas à dire quel plaisir rechercher, combien de temps il doit durer ou comment arbitrer entre plaisir personnel et bien-être collectif. C’est pourquoi il existe plusieurs hédonismes. Certains valorisent l’expérience présente, d’autres recommandent de calculer les conséquences, d’autres encore défendent la qualité de plaisirs plus calmes et plus durables.</p>\n<p>L’hédonisme pose donc une question simple, mais difficile : si tu dois choisir entre plusieurs manières de vivre, quelle place donnes-tu à ce qui rend l’existence agréable, supportable et désirable ? La réponse peut transformer ta manière de travailler, de consommer, d’aimer et de décider.</p>\n<h2>Hédonisme : le plaisir comme critère de la vie bonne</h2>\n<p>Dire que le plaisir compte ne signifie pas que chaque envie doit être satisfaite. Une philosophie hédoniste doit encore expliquer comment comparer les plaisirs, comment prendre en compte la douleur future et comment éviter qu’un plaisir ne détruise les conditions d’un bien-être plus stable.</p>\n<blockquote><p>« La nature a placé l’humanité sous le gouvernement de deux maîtres souverains, la peine et le plaisir. »</p><p>Jeremy Bentham, <em>Introduction aux principes de morale et de législation</em>, chapitre 1</p></blockquote>\n<p>Chez Bentham, le plaisir et la peine deviennent des repères pour évaluer les conséquences d’une action. Une décision agréable pour une personne peut produire de la souffrance pour beaucoup d’autres. Il faut donc élargir le calcul au nombre de personnes concernées, à la durée et à l’intensité des effets.</p>\n<p>Cette approche ne résout pas toutes les difficultés. Comment mesurer une amitié, une liberté ou une dignité ? Peut-on vraiment comparer la joie d’une personne et la souffrance d’une autre ? L’intérêt de l’hédonisme est aussi de rendre ces questions visibles : une décision morale ne devrait pas traiter le bien-être comme une donnée négligeable.</p>\n<figure><img alt=\"Choisir parmi les plaisirs possibles, en pesant leurs conséquences\" loading=\"lazy\" width=\"1024\" height=\"743\" src=\"../assets/img/mouvement-hedonisme-fig1.webp\"/><figcaption>Choisir parmi les plaisirs possibles, en pesant leurs conséquences</figcaption></figure>\n<h2>L’hédonisme n’est pas la recherche de l’excès</h2>\n<p>Un plaisir intense n’est pas automatiquement un plaisir important. Il peut être bref, fragile ou suivi d’une douleur qui annule ce qu’il avait apporté. Une soirée peut réjouir, mais une habitude qui détruit le sommeil, la santé ou les relations ne constitue pas forcément une vie agréable dans son ensemble.</p>\n<p>L’hédonisme demande alors de distinguer l’envie et le bien-être. Une envie réclame quelque chose maintenant. Le bien-être désigne une expérience plus large, qui inclut le lendemain, les autres personnes et la capacité à continuer de choisir. Tu peux renoncer à une satisfaction immédiate sans renoncer au plaisir comme valeur.</p>\n<p>Cette distinction est utile face à la consommation. Acheter, manger, voyager ou se distraire peuvent être des sources de joie. Mais si chaque plaisir devient une compensation automatique à la fatigue ou à l’ennui, il cesse de répondre à un choix clair. Il devient un réflexe qui demande toujours une nouvelle dose. <a href=\"../essais/le-desir.html\">Le désir</a> aide à comprendre ce mouvement de satisfaction et de relance.</p>\n<p>L’hédonisme ne fournit pas nécessairement une méthode pour sortir de cette dépendance. Il oblige néanmoins à poser la bonne question : ce que je poursuis augmente-t-il réellement mon bien-être, ou apaise-t-il seulement un malaise pendant quelques minutes ?</p>\n<h2>Différence entre hédonisme et épicurisme</h2>\n<p>L’épicurisme est souvent présenté comme un hédonisme, puisque la philosophie d’Épicure fait du plaisir un bien. Mais il en propose une version très particulière. Épicure privilégie les plaisirs stables, la réduction des peurs, la mesure des désirs et l’amitié. Le plaisir le plus précieux peut être l’absence de trouble plutôt qu’une sensation intense.</p>\n<p>L’hédonisme est plus large. Il peut inclure l’épicurisme, mais aussi des doctrines qui évaluent les plaisirs selon leur intensité, leur durée ou leurs conséquences collectives. Il n’impose donc pas une seule manière de vivre simplement.</p>\n<p>La différence se voit dans la question posée. L’épicurisme demande souvent : de quoi ai-je réellement besoin pour vivre sans trouble ? L’hédonisme demande plus largement : quelles expériences augmentent le plaisir et diminuent la souffrance, pour moi ou pour les personnes concernées ? Les deux questions peuvent se rejoindre, sans être identiques.</p>\n<p>Cette distinction évite de transformer toute vie agréable en épicurisme, et tout épicurien en partisan de l’excès. Les deux courants accordent une place au plaisir, mais ne le définissent ni ne l’organisent de la même façon.</p>\n<figure><img alt=\"Deux conceptions du plaisir, deux chemins\" loading=\"lazy\" width=\"1024\" height=\"743\" src=\"../assets/img/mouvement-hedonisme-fig2.webp\"/><figcaption>Deux conceptions du plaisir, deux chemins</figcaption></figure>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Le plaisir présent et le plaisir futur</h2>\n<p>Un choix hédoniste exige souvent de comparer des temporalités. Une sieste peut être agréable maintenant et utile plus tard. Une dépense peut procurer une excitation immédiate tout en créant une inquiétude durable. Un effort peut être pénible aujourd’hui et rendre possibles des plaisirs futurs.</p>\n<p>Cette comparaison ne transforme pas la vie en tableau comptable. Elle rappelle seulement que l’instant présent n’est pas le seul moment qui existe. Le plaisir futur reste une hypothèse, mais il peut être raisonnablement anticipé. Tu peux choisir une action difficile parce que tu estimes qu’elle rendra ta vie plus libre, plus saine ou plus riche en possibilités.</p>\n<p>Le danger inverse consiste à sacrifier constamment le présent à un bonheur reporté. « Quand j’aurai fini ce projet », « quand je gagnerai davantage », « quand je serai enfin reconnu » : ces promesses peuvent transformer toute joie actuelle en simple attente. Une philosophie du plaisir doit donc protéger à la fois le présent et l’avenir.</p>\n<p>Cette tension rejoint <a href=\"../essais/le-bonheur.html\">le bonheur</a>. Une vie heureuse ne consiste ni à saisir chaque plaisir immédiat ni à remettre toute satisfaction à plus tard. Elle demande de savoir ce qui mérite d’être vécu maintenant et ce qui mérite un effort différé.</p>\n<h2>Comment vivre avec une sagesse hédoniste</h2>\n<p>Tu peux commencer par observer les plaisirs qui te rendent plus présent, plus libre et plus disponible pour les autres. Ils ne sont pas nécessairement les plus chers ni les plus impressionnants. Une conversation, une promenade, un repas préparé avec attention ou une activité créative peuvent compter davantage qu’une stimulation rapide qui te laisse vide.</p>\n<p>Puis regarde le coût de tes plaisirs habituels. Que se passe-t-il après ? Gagnes-tu de l’énergie, du lien et du temps, ou dois-tu réparer une fatigue, une dette ou une tension ? Cette observation ne vise pas à culpabiliser chaque envie. Elle permet de rendre tes choix plus conscients.</p>\n<p>Enfin, protège une place pour le plaisir sans justification productive. Tout n’a pas besoin d’améliorer ton CV ou de servir un objectif. Une vie hédoniste cohérente peut reconnaître la valeur d’une joie gratuite, tout en refusant que la recherche permanente de sensations décide de tout.</p>\n<figure><img alt=\"Savourer pleinement un moment simple\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mouvement-hedonisme-fig3.webp\"/><figcaption>Savourer pleinement un moment simple</figcaption></figure>\n<p>L’hédonisme rappelle que le bien-être n’est pas un détail honteux de l’existence. Mais il devient plus intéressant lorsqu’il cesse de confondre plaisir et impulsion. La question n’est pas seulement « qu’est-ce qui me fait envie ? », mais « quelle manière de vivre rend le plaisir possible sans me rendre dépendant ? »</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’hédonisme place le plaisir au centre de la réflexion morale.</strong> Il cherche à comprendre ce qui augmente le bien-être et ce qui produit de la souffrance.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Il ne se réduit pas à l’excès.</strong> Un plaisir doit être évalué selon sa durée, ses conséquences et la liberté qu’il laisse après lui.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’hédonisme est plus large que l’épicurisme.</strong> L’épicurisme privilégie la tranquillité et les désirs mesurés, tandis que l’hédonisme rassemble plusieurs philosophies du plaisir.</p>"

mouvement_hedonisme_html = real_article_page(
    slug="hedonisme",
    title="Hédonisme : définition et philosophie du plaisir",
    chapo="L’hédonisme est une famille de philosophies qui donnent au plaisir une place centrale dans la vie bonne. Il ne se résume pas à l’excès ni à la consommation. Selon les auteurs, il peut inviter à savourer le présent, à calculer les conséquences ou à chercher une forme durable de bien-être.",
    ref="Mouvement",
    description="Hédonisme : définition simple, idées clés et différence avec l’épicurisme. Comprends les philosophies qui placent le plaisir au centre de la vie bonne.",
    cover_path="assets/img/mouvement-hedonisme-cover.webp",
    cover_credit="Vergers en fleurs autour d’un hameau",
    tags=[("mouvements.html", "Mouvements")],
    body_html=MOUVEMENT_HEDONISME_BODY,
    word_count=1188,
    date_published="2026-12-31",
    section="mouvements",
    related=[
        ("essais/le-bonheur.html", "approfondit la question de ce qui rend une vie heureuse au-delà des plaisirs immédiats."),
        ("essais/le-desir.html", "explore les désirs qui orientent la recherche du plaisir et peuvent aussi la déformer."),
        ("essais/la-paix-interieure.html", "prolonge la réflexion sur le plaisir durable et l’équilibre intérieur."),
    ],
)
_PILIER_MOUVEMENT_HEDONISME = {
    # EN STOCK (livraison ChatGPT intégrée le 05/11/2026) : date placeholder,
    # jamais une vraie date sans confirmation explicite d'Elouan. Relecture et
    # images dans Suivi > Site.
    "category": "mouvements", "date": "2026-12-31",
    "href": "mouvements/hedonisme.html", "title": "Hédonisme",
    "chapo": "Comprendre le plaisir comme critère de vie heureuse",
    "img": "assets/img/mouvement-hedonisme-cover.webp", "html": mouvement_hedonisme_html,
}
PILIER_PAGES.append(_PILIER_MOUVEMENT_HEDONISME)
_register_pilier_page(_PILIER_MOUVEMENT_HEDONISME)


MOUVEMENT_ABSURDISME_BODY = "<p>L’absurdisme commence par une expérience que beaucoup connaissent sans lui donner ce nom. Tu travailles, tu poursuis des projets, tu fais des promesses et tu cherches une direction. Puis une perte, une injustice ou une répétition fait apparaître une question : tout cela mène-t-il quelque part, ou est-ce toi qui demandes au monde une réponse qu’il ne peut pas donner ?</p>\n<p>Pour Camus, l’absurde ne se trouve ni uniquement dans le monde ni uniquement dans l’esprit humain. Il naît de leur rencontre. L’être humain veut comprendre, relier et donner une cohérence. Le monde, lui, reste silencieux, changeant et parfois indifférent. Le sentiment d’absurdité apparaît dans cet écart.</p>\n<p>L’absurdisme ne propose pas de combler ce silence avec une certitude fabriquée. Il cherche une manière de vivre après cette découverte, sans conclure que toute action est inutile.</p>\n<h2>Absurdisme : le choc entre la demande de sens et le silence du monde</h2>\n<p>Tu peux vouloir que ta souffrance ait une raison, que tes efforts soient récompensés ou que la justice finisse toujours par l’emporter. Ces attentes ne sont pas ridicules. Elles expriment un besoin humain de cohérence. Mais le monde ne promet pas que chaque événement sera compréhensible, juste ou proportionné à tes mérites.</p>\n<p>L’absurde apparaît lorsque tu refuses de faire semblant que cette promesse existe. Une maladie frappe sans explication satisfaisante. Une personne honnête échoue. Un projet important disparaît malgré le travail fourni. La lucidité ne transforme pas ces faits en sagesse immédiate. Elle reconnaît seulement que le réel ne se conforme pas toujours à notre besoin d’ordre.</p>\n<blockquote><p>« Il n’y a qu’un problème philosophique vraiment sérieux : c’est le suicide. »</p><p>Albert Camus, <em>Le Mythe de Sisyphe</em>, « Un raisonnement absurde »</p></blockquote>\n<p>Camus ouvre son essai par cette formule pour poser la question de la valeur de la vie. Il ne s’agit pas d’une invitation à désespérer, mais d’un refus de contourner le problème. Si la vie n’a pas de sens garanti, faut-il en conclure qu’elle ne vaut pas la peine d’être vécue ? L’absurdisme examine cette question avant de chercher une réponse praticable.</p>\n<figure><img alt=\"Face au silence du monde, la question du sens reste ouverte\" loading=\"lazy\" width=\"1024\" height=\"738\" src=\"../assets/img/mouvement-absurdisme-fig1.webp\"/><figcaption>Face au silence du monde, la question du sens reste ouverte</figcaption></figure>\n<h2>L’absurde n’est pas le nihilisme</h2>\n<p>Le nihilisme affirme ou ressent que rien n’a de valeur. L’absurdisme part d’une absence de réponse, mais il ne déduit pas automatiquement que tout se vaut. Le fait que le monde ne fournisse pas un sens absolu ne signifie pas que l’amitié, la justice, la beauté ou la solidarité deviennent indifférentes.</p>\n<p>La différence tient à la réaction. Le nihilisme peut conduire à l’inaction : si rien n’a de sens, pourquoi choisir ? L’absurdisme conserve la tension. Il reconnaît que nos valeurs ne sont pas garanties par une explication universelle, puis il demande comment les vivre malgré cette fragilité.</p>\n<p>Cette position n’est pas une solution confortable. Elle interdit de croire qu’une théorie va définitivement résoudre la contradiction entre notre besoin de sens et le silence du monde. Mais elle interdit aussi de se servir de cette contradiction comme excuse pour ne plus répondre de ses actes.</p>\n<p>Tu peux approfondir cette distinction dans <a href=\"../essais/le-sens.html\">Le sens</a> : une direction n’a pas besoin d’être éternelle pour orienter réellement une existence.</p>\n<h2>La révolte, la liberté et la solidarité</h2>\n<p>Pour Camus, la réponse à l’absurde passe par la révolte. Le mot ne désigne pas une colère permanente. Il désigne le refus de consentir à ce qui détruit l’humain, même lorsque tu sais que ton action ne produira pas une victoire définitive.</p>\n<p>La révolte affirme une limite : jusque-là, pas plus loin. Elle peut concerner une injustice publique, une humiliation ordinaire ou une habitude par laquelle tu te trahis. Elle ne promet pas que le monde deviendra juste. Elle affirme que ton comportement peut encore exprimer une exigence de justice.</p>\n<p>Cette révolte devient solidaire lorsqu’elle cesse de chercher seulement une affirmation personnelle. Si tu refuses d’être humilié, tu peux comprendre que personne ne devrait l’être. Si tu défends ta liberté, tu dois reconnaître celle des autres. L’absurdisme ne conduit donc pas nécessairement à l’individualisme. Il peut fonder une solidarité sans promesse de salut final.</p>\n<p>La liberté n’est pas alors la possibilité de faire n’importe quoi. Elle est la capacité de choisir une conduite dans un monde qui ne garantit pas le résultat. <a href=\"../essais/le-choix.html\">Le choix</a> devient une manière de donner une forme à son existence, pas une preuve que tout dépend de soi.</p>\n<div class=\"newsletter-insert\">\n  <img class=\"newsletter-insert-photo\" src=\"../assets/img/vitruvian-man.webp\" alt=\"Elouan Noël\" loading=\"lazy\" width=\"56\" height=\"56\" />\n  <div class=\"newsletter-insert-text\">\n    <h3>Rejoins la newsletter</h3>\n    <p>Une édition par semaine, 4 à 5 citations commentées.</p>\n  </div>\n  <a href=\"https://elouannoel.substack.com/\" target=\"_blank\" rel=\"noopener\" class=\"hero-cta newsletter-insert-cta\">S’abonner →</a>\n</div>\n<h2>Vivre sans appel et profiter du présent</h2>\n<p>Camus associe l’absurde à une forme de liberté. Si aucun destin écrit ne fixe entièrement ta valeur, tu n’as pas besoin d’attendre une validation finale pour vivre. Tu peux aimer, créer, voyager, travailler et aider sans transformer chaque geste en investissement destiné à produire une récompense éternelle.</p>\n<p>Vivre sans appel ne signifie pas vivre sans règle. Cela signifie ne pas demander à une autorité extérieure de garantir que ton existence est justifiée avant de l’habiter. Tu peux choisir une valeur parce qu’elle rend la vie plus digne, plus lucide ou plus solidaire, non parce qu’elle t’assure une victoire absolue.</p>\n<p>Le présent n’est pas seulement un refuge contre l’avenir. Il est le seul lieu où une réponse peut prendre forme. Une conversation, un effort ou un geste de soin ne perd pas toute valeur parce qu’il finira. Sa finitude peut au contraire rendre son existence plus précieuse.</p>\n<h2>Le mythe de Sisyphe : recommencer sans illusion</h2>\n<p>Sisyphe pousse éternellement un rocher qui retombe avant le sommet. Camus en fait une image de la condition humaine : nous recommençons des tâches, nous affrontons des limites et nous savons que tout effort sera un jour interrompu. La question n’est pas de trouver une sortie magique du cycle, mais de comprendre ce que signifie y être présent.</p>\n<blockquote><p>« La lutte elle-même vers les sommets suffit à remplir un cœur d’homme. »</p><p>Albert Camus, <em>Le Mythe de Sisyphe</em>, conclusion</p></blockquote>\n<p>La formule ne transforme pas la répétition en victoire. Elle affirme que la valeur peut se trouver dans la manière d’accomplir l’effort, et pas seulement dans l’obtention finale du résultat. Une tâche quotidienne peut devenir vide si tu la subis entièrement, mais elle peut aussi exprimer une fidélité, un soin ou une compétence que tu choisis de continuer.</p>\n<p>L’absurdisme ne demande pas d’aimer toutes les corvées. Il t’invite à regarder ce que tu fais lorsque le résultat est incertain, retardé ou impossible à conserver. <a href=\"../essais/la-peur.html\">La peur</a> perd parfois une partie de son pouvoir lorsque tu cesses d’exiger une garantie avant d’avancer.</p>\n<figure><img alt=\"Continuer à monter, sans sommet définitif\" loading=\"lazy\" width=\"1024\" height=\"738\" src=\"../assets/img/mouvement-absurdisme-fig2.webp\"/><figcaption>Continuer à monter, sans sommet définitif</figcaption></figure>\n<h2>Comment vivre avec l’absurde</h2>\n<p>Commence par reconnaître la question exacte qui te poursuit. Le monde n’a-t-il plus de sens, ou est-ce un projet précis qui ne t’en donne plus ? As-tu perdu une croyance, une relation, une direction ou une image de l’avenir ? Un sentiment global peut contenir plusieurs pertes concrètes.</p>\n<p>Ensuite, choisis une action qui ne dépend pas d’une réponse finale. Appelle quelqu’un, termine une tâche, protège une limite, crée quelque chose ou participe à une cause. L’action ne prouve pas que tout est résolu. Elle montre seulement que le silence du monde ne décide pas entièrement de ta prochaine parole.</p>\n<p>L’absurdisme n’est ni une promesse de bonheur ni une invitation au désespoir. C’est une manière de rester au contact du réel sans renoncer à la liberté de répondre. Tu peux ne pas savoir pourquoi le monde existe et choisir malgré tout comment tu veux y être.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’absurde naît d’un décalage.</strong> L’être humain cherche un sens, tandis que le monde ne fournit pas nécessairement de réponse définitive.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’absurdisme ne se confond pas avec le nihilisme.</strong> Il refuse les faux absolus sans conclure que toute valeur ou toute action est inutile.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Vivre avec l’absurde signifie agir sans garantie finale.</strong> La révolte, la solidarité, la création et l’attention donnent une forme concrète à cette liberté.</p>"

mouvement_absurdisme_html = real_article_page(
    slug="absurdisme",
    title="Absurdisme : définition et comment vivre avec l’absurde",
    chapo="L’absurdisme part d’un décalage : tu cherches un sens au monde, mais le monde ne fournit pas de réponse définitive. Inspiré notamment par Camus, ce courant ne conclut pas qu’il faut renoncer. Il invite à vivre lucidement, à refuser les faux absolus et à créer une réponse dans l’action.",
    ref="Mouvement",
    description="Absurdisme : définition simple, différence avec le nihilisme et pistes de Camus pour vivre avec l’absurde sans renoncer à agir.",
    cover_path="assets/img/mouvement-absurdisme-cover.webp",
    cover_credit="Cerf seul dans la neige",
    tags=[("mouvements.html", "Mouvements")],
    body_html=MOUVEMENT_ABSURDISME_BODY,
    word_count=1252,
    date_published="2026-11-05",
    section="mouvements",
    related=[
        ("essais/le-sens.html", "approfondit la question de la direction que l’on construit lorsque le sens n’est pas donné."),
        ("essais/la-peur.html", "prolonge la réflexion sur les réactions face à l’incertitude et à l’absence de garantie."),
        ("essais/le-choix.html", "montre comment une action reste possible même sans certitude absolue."),
    ],
)
_PILIER_MOUVEMENT_ABSURDISME = {
    # EN STOCK (livraison ChatGPT intégrée le 05/11/2026) : date placeholder,
    # jamais une vraie date sans confirmation explicite d'Elouan. Relecture et
    # images dans Suivi > Site.
    "category": "mouvements", "date": "9999-12-31",
    "href": "mouvements/absurdisme.html", "title": "Absurdisme",
    "chapo": "Répondre à l’absence de sens sans renoncer à vivre",
    "img": "assets/img/mouvement-absurdisme-cover.webp", "html": mouvement_absurdisme_html,
}
PILIER_PAGES.append(_PILIER_MOUVEMENT_ABSURDISME)
_register_pilier_page(_PILIER_MOUVEMENT_ABSURDISME)


MYTHOLOGIE_ORPHEE_EURYDICE_BODY = "<p>Tu connais peut-être ce moment. Tout va bien avec quelqu’un, et pourtant tu ressens le besoin d’en être sûr. Tu relis un message pour y chercher un signe. Tu poses une question dont tu connais déjà la réponse. Tu vérifies. Et c’est souvent ce geste, plus que le danger que tu redoutais, qui abîme ce à quoi tu tiens.</p>\n<p>Le mythe d’Orphée et Eurydice raconte exactement cela. Orphée n’a pas perdu Eurydice parce qu’il l’aimait mal. Il l’a perdue parce qu’il n’a pas supporté, quelques secondes de trop, de ne pas savoir si elle était encore là.</p>\n<h2>Le mythe d’Orphée et Eurydice</h2>\n<p>Orphée est le plus grand musicien de la mythologie grecque. Le jour de ses noces, sa femme Eurydice est mordue au talon par un serpent et meurt. Fou de douleur, Orphée fait ce que personne n’ose faire : il descend vivant aux Enfers pour la réclamer.</p>\n<p>Devant Hadès et Perséphone, les souverains des morts, il chante. Sa musique est si belle que les ombres pleurent et que les damnés oublient un instant leurs supplices. Les dieux cèdent. Eurydice peut remonter avec lui, à une seule condition : Orphée doit marcher devant et ne pas se retourner avant d’avoir quitté le royaume des morts.</p>\n<figure><img alt=\"Orphée chante devant les souverains des Enfers pour qu’ils lui rendent Eurydice.\" loading=\"lazy\" width=\"1100\" height=\"813\" src=\"../assets/img/mythologie-orphee-eurydice-fig1.webp\"/><figcaption>Orphée chante devant les souverains des Enfers pour qu’ils lui rendent Eurydice.</figcaption></figure>\n<p>Commence alors la remontée. Le chemin est raide, sombre, silencieux. Orphée n’entend plus les pas d’Eurydice derrière lui. À quelques mètres de la lumière, il se retourne. Il a juste le temps de la voir : elle est aussitôt aspirée en arrière, tend les bras, murmure un adieu et disparaît. Cette fois, pour toujours.</p>\n<h2>Pourquoi Orphée se retourne</h2>\n<p>On résume souvent le mythe à une désobéissance : on lui avait dit de ne pas regarder, il a regardé. Le récit d’Ovide, dans les <em>Métamorphoses</em>, dit quelque chose de plus troublant.</p>\n<blockquote><p>« Orphée eut peur qu’Eurydice ne l’abandonnât et, avide de la voir, amoureux, il tourna les yeux. »</p><p>Ovide, <em>Métamorphoses</em>, livre X (trad. A.-M. Boxus et J. Poucet)</p></blockquote>\n<p>Orphée ne se retourne ni par curiosité ni par défi. Il se retourne par amour et par peur à la fois. Il a peur qu’elle ne suive plus, et il a besoin de la voir pour en être sûr. Il ne supporte pas l’incertitude des derniers pas. Et c’est ce besoin de certitude, pas l’amour, qui détruit ce qu’il venait de sauver.</p>\n<figure><img alt=\"Eurydice suit Orphée dans le passage qui les ramène vers la lumière.\" loading=\"lazy\" width=\"1100\" height=\"814\" src=\"../assets/img/mythologie-orphee-eurydice-fig2.webp\"/><figcaption>Eurydice suit Orphée dans le passage qui les ramène vers la lumière.</figcaption></figure>\n<h2>On abîme ce qu’on aime à force de vouloir en être sûr</h2>\n<p>Pense à quelqu’un qui doute de son couple. Rien de grave ne s’est passé, mais une inquiétude s’installe. Alors il regarde l’heure de dernière connexion de l’autre. Il lui demande où il était, avec qui, pourquoi il a mis du temps à répondre. Il finit par jeter un œil à son téléphone posé sur la table. Chaque vérification le rassure une minute, puis le doute revient, un peu plus fort.</p>\n<p>Le problème, c’est que l’autre le sent. Il se sait surveillé, il commence à peser ses mots, à se justifier, parfois à cacher des choses anodines pour éviter une scène. La relation devient plus tendue, plus distante. Celui qui voulait s’assurer que l’amour était toujours là a fini par créer la distance qu’il redoutait.</p>\n<figure><img alt=\"Une main s’éloigne d’un téléphone posé près de la fenêtre.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mythologie-orphee-eurydice-fig3.webp\"/><figcaption>Une main s’éloigne d’un téléphone posé près de la fenêtre.</figcaption></figure>\n<p>C’est le piège d’Orphée. La preuve qu’on réclame change la chose qu’on voulait vérifier. On ne peut pas regarder sans toucher à ce qu’on regarde.</p>\n<h2>Le même geste avec ceux qu’on protège</h2>\n<p>Le mécanisme ne concerne pas que l’amour. Un parent peut le vivre avec un adolescent qu’il aime et pour qui il s’inquiète. Il veut savoir où il est, à quelle heure il rentre, ce qu’il écrit, qui il voit. Chaque contrôle se justifie. Mais à force d’être vérifié, l’adolescent apprend surtout une chose : on ne lui fait pas confiance. Il finit par mentir pour respirer, et le parent perd précisément ce qu’il cherchait à garder, le lien et la vérité.</p>\n<p>Dans les deux cas, ce qu’on aime a besoin d’une part d’ombre pour vivre : un espace où l’autre n’est pas regardé, et où il peut choisir de rester. Exiger de tout voir, c’est lui retirer ce choix.</p>\n<h2>Ne pas se retourner, concrètement</h2>\n<p>Le mythe ne dit pas qu’il faut tout accepter les yeux fermés. Il dit que l’inquiétude n’est pas une raison suffisante pour se retourner. Trois questions peuvent t’aider au moment où l’envie de vérifier monte.</p>\n<p>D’abord, as-tu un signe réel ou seulement une angoisse ? Une promesse rompue ou un mensonge avéré méritent une conversation. Un silence de deux heures, non.</p>\n<p>Ensuite, que feras-tu de la réponse ? Si tu ne peux rien en faire, la vérification ne servira qu’à calmer ton inquiétude un instant, au prix de la confiance de l’autre.</p>\n<p>Enfin, peux-tu dire ce que tu ressens au lieu de contrôler ? « Je suis inquiet en ce moment, j’ai besoin qu’on se parle » ouvre une porte. Fouiller la ferme. C’est toute la différence entre douter et faire de <a href=\"../essais/le-doute.html\">son doute</a> une enquête. Et c’est peut-être la définition la plus simple de <a href=\"../essais/la-confiance.html\">la confiance</a> : continuer à marcher sans se retourner, en acceptant de ne pas tout savoir.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Orphée ne perd pas Eurydice par désobéissance.</strong> Chez Ovide, il se retourne par peur qu’elle ne le suive plus et par besoin de la voir.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>On abîme ce qu’on aime à force de vouloir en être sûr.</strong> La vérification de trop crée la distance qu’on redoutait.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Ne pas se retourner, c’est faire confiance.</strong> Dis ton inquiétude plutôt que de contrôler, et garde les questions pour les vrais signes.</p>"

mythologie_orphee_eurydice_html = real_article_page(
    slug="orphee-eurydice",
    title="Le mythe d’Orphée et Eurydice : pourquoi on gâche ce qu’on aime",
    chapo="Orphée obtient des dieux le droit de ramener Eurydice des Enfers. À quelques pas de la lumière, il se retourne et la perd. Ce mythe raconte une faiblesse très humaine : on abîme ce qu’on aime à force de vouloir en être sûr.",
    ref="Mythologie",
    description="Le mythe d’Orphée et Eurydice raconté simplement : pourquoi Orphée se retourne, et ce que son geste dit de notre façon d’abîmer ce qu’on aime.",
    cover_path="assets/img/mythologie-orphee-eurydice-cover.webp",
    cover_credit="Ravin boisé traversé par une trouée de lumière",
    tags=[("mythologie.html", "Mythologie")],
    body_html=MYTHOLOGIE_ORPHEE_EURYDICE_BODY,
    word_count=913,
    date_published="2026-11-20",
    section="mythologie",
    related=[
        ("essais/la-confiance.html", "approfondit la place qu’on laisse à l’autre quand on ne peut pas tout vérifier."),
        ("essais/la-mort.html", "prolonge la question que le récit d’Ovide pose dès sa première scène, celle de la place des morts parmi les vivants."),
        ("essais/lamour.html", "élargit le récit à ce que nos gestes font aux liens auxquels nous tenons."),
    ],
)
_PILIER_MYTHOLOGIE_ORPHEE_EURYDICE = {
    # Publication du 20/11/2026 confirmée par Elouan.
    "category": "mythologie", "date": "2026-11-20",
    "href": "mythologie/orphee-eurydice.html", "title": "Orphée et Eurydice",
    "chapo": "Ce qu’Orphée perd en voulant vérifier qu’Eurydice le suit.",
    "img": "assets/img/mythologie-orphee-eurydice-cover.webp", "html": mythologie_orphee_eurydice_html,
}
PILIER_PAGES.append(_PILIER_MYTHOLOGIE_ORPHEE_EURYDICE)
_register_pilier_page(_PILIER_MYTHOLOGIE_ORPHEE_EURYDICE)


PERSON_JSONLD_PHILOSOPHE_PIERRE_HADOT = "\n<script type=\"application/ld+json\">\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Person\",\n  \"name\": \"Pierre Hadot\",\n  \"description\": \"Philosophe français et historien de la pensée antique, auteur de La Citadelle intérieure.\",\n  \"birthDate\": \"1922\",\n  \"deathDate\": \"2010\"\n}\n</script>"

PHILOSOPHE_PIERRE_HADOT_BODY = "<p>Tu peux souligner une phrase sur la colère à huit heures du matin et envoyer un message sec à neuf heures. Tu reconnais la justesse de la phrase. Tu te rappelles même où elle se trouve dans le livre. Au moment de répondre, il te manque pourtant le geste qui lui donnerait une place dans ta journée.</p>\n<p>Pierre Hadot s’est intéressé à ce que les philosophes antiques faisaient de cet écart. Pour eux, un texte pouvait servir à préparer une conversation, à examiner une décision ou à remettre un souci à sa juste taille. On lisait pour avoir quelque chose à faire avec ce qu’on venait de comprendre.</p>\n<h2>Qui était Pierre Hadot ?</h2>\n<p>Pierre Hadot naît à Paris en 1922 et meurt en 2010. Il travaille au CNRS, puis dirige des études à l’École pratique des hautes études. De 1982 à 1990, il tient au Collège de France la chaire d’Histoire de la pensée hellénistique et romaine. Il consacre des travaux à Plotin et à <a href=\"../philosophes/marc-aurele.html\">Marc Aurèle</a>, auquel il dédie <em>La Citadelle intérieure</em>. Le Collège de France donne le détail de <a href=\"https://www.college-de-france.fr/fr/chaire/pierre-hadot-histoire-de-la-pensee-hellenistique-et-romaine-chaire-statutaire/biography\">son parcours et de ses publications</a>.</p>\n<figure><img alt=\"Deux livres ouverts près d’une fenêtre pour lire les Anciens à la lumière du jour.\" loading=\"lazy\" width=\"1100\" height=\"815\" src=\"../assets/img/philosophe-pierre-hadot-fig1.webp\"/><figcaption>Deux livres ouverts près d’une fenêtre pour lire les Anciens à la lumière du jour.</figcaption></figure>\n<p>Les exercices spirituels de Pierre Hadot répondent d’abord à une question de lecture. Pourquoi un auteur répète-t-il des conseils qu’il connaît déjà ? Pourquoi l’empereur romain Marc Aurèle revient-il si souvent sur le temps qui passe ? À lire ses <em>Pensées</em> comme un traité, tu pourrais prendre ces retours pour des redites. Si tu les lis comme l’effort de quelqu’un qui tâche de se rendre un principe présent, chaque reprise a son utilité. La difficulté revient, la phrase revient avec elle.</p>\n<h2>Qu’est-ce qu’un exercice spirituel ?</h2>\n<blockquote><p>« une pratique susceptible de provoquer une transformation d’ordre existentiel et moral dans le sujet qui la pratique. »</p><p>Pierre Hadot, <em>L’Enseignement des antiques, l’enseignement des modernes</em>, intervention sur les exercices spirituels</p></blockquote>\n<p>Le mot « spirituel » désigne ici une pratique qui engage ta manière de vivre. Tu peux y faire travailler ta mémoire, ton imagination et tes jugements. Prends une maxime que tu comprends très bien quand tu es seul. Essaie de la retrouver quand quelqu’un t’interrompt ou te contredit. L’exercice commence précisément là où la maxime devient difficile à appliquer.</p>\n<p>Hadot parle de pratiques au pluriel. Une école peut t’inviter à réexaminer ce que tu appelles un malheur. Une autre peut te demander combien de choses il te faut vraiment pour passer une bonne journée. Dans les deux cas, une certaine idée de la vie bonne commande l’exercice. Pour tirer quelque chose d’une pratique, demande-toi quel jugement ou quelle habitude elle cherche à former. Tu comprendras mieux comment l’utiliser et quand elle atteint ses limites.</p>\n<h2>Le regard d’en haut change l’échelle d’un problème</h2>\n<p>Tu attends un retour sur un travail. Une remarque embarrassante de la veille occupe toute ta matinée. Imagine la scène depuis la rue, puis depuis le quartier. Ton bureau est une pièce dans un immeuble. D’autres gens entament leur journée, se rendent à un rendez-vous ou attendent eux aussi un appel. Prolonge le mouvement dans le temps : que pourrait signifier cette remarque dans la semaine, puis dans l’année ?</p>\n<figure><img alt=\"Depuis le belvédère, les maisons et les chemins reprennent leur place dans le paysage.\" loading=\"lazy\" width=\"1100\" height=\"819\" src=\"../assets/img/philosophe-pierre-hadot-fig2.webp\"/><figcaption>Depuis le belvédère, les maisons et les chemins reprennent leur place dans le paysage.</figcaption></figure>\n<p>Hadot s’intéresse à ce changement d’échelle chez les Anciens. Chez Marc Aurèle, le regard peut embrasser une multitude de vies et de situations. L’intérêt de l’exercice tient à ce qui se passe quand tu redescends. Au lieu de ruminer une phrase entière, tu peux repérer le problème précis qu’elle te signale. Peut-être faut-il demander un exemple, reprendre un passage ou laisser passer une remarque sans conséquence. Les <a href=\"../mouvements/stoicisme.html\">stoïciens</a> donnent à cette distinction un usage pratique : repérer ce sur quoi tu peux agir ici.</p>\n<p>Si la remarque révèle une injustice qui se répète, élargir le cadre peut aussi t’aider à la voir. Tu découvres que d’autres ont reçu le même traitement et qu’une réponse collective serait possible. Prendre de la hauteur peut diminuer l’importance que tu accordes à une vexation et augmenter celle que tu accordes à un fait.</p>\n<h2>Revenir au présent sans renoncer à prévoir</h2>\n<p>Dans le train du retour, tu répètes une réponse pour une réunion de demain. Tu l’as déjà notée. Tu la répètes encore, en imaginant cette fois une objection, puis une deuxième. Tu peux prendre un instant pour voir ce qui t’occupe : as-tu découvert un point à préparer, ou es-tu en train de rejouer une conversation dont tu ne connais encore aucun mot ?</p>\n<figure><img alt=\"Un carnet fermé sur la tablette laisse le regard revenir au paysage.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/philosophe-pierre-hadot-fig3.webp\"/><figcaption>Un carnet fermé sur la tablette laisse le regard revenir au paysage.</figcaption></figure>\n<p>À la première question, réponds en écrivant ce point et en décidant quand tu le traiteras. Ensuite, remarque une sensation concrète, le siège sous tes jambes ou la lumière qui change sur la vitre. Tu as réservé à la réunion sa place dans ta journée. Il te reste le trajet. Cette attention rejoint un exercice que Hadot relève chez les stoïciens : revenir à l’action et à la situation présentes quand les événements absents accaparent l’esprit.</p>\n<p>Tu peux faire la même chose en lisant. Garde une phrase du <a href=\"../philosophes/epictete-manuel.html\"><em>Manuel</em> d’Épictète</a> et choisis un moment précis où tu essaieras de t’en souvenir. Par exemple, avant de répondre à une demande que tu trouves injuste, distingue ce que la personne a dit de l’intention que tu lui prêtes. Le soir, regarde simplement si ce délai t’a donné une autre réponse possible. Certaines journées, tu te rappelleras la phrase après coup. Cela t’indique au moins à quel moment elle pourrait te servir demain.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Une idée s’exerce.</strong> Pierre Hadot lit les textes antiques comme des moyens de travailler sur sa conduite.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Change d’échelle.</strong> Le regard d’en haut aide à mesurer la place d’un souci avant de décider quoi faire.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Choisis un moment précis.</strong> Une phrase devient un exercice quand tu sais dans quelle situation tu tenteras de l’appliquer.</p>"

philosophe_pierre_hadot_html = real_article_page(
    slug="pierre-hadot",
    title="Pierre Hadot et les exercices spirituels des philosophes",
    chapo="Pour Pierre Hadot, les exercices spirituels des Anciens font passer la philosophie du livre à la journée ordinaire. Découvre ce que ce chercheur a lu chez Marc Aurèle et comment essayer deux de ces pratiques, le regard d’en haut et l’attention au présent.",
    ref="Philosophe",
    description="Pierre Hadot explique les exercices spirituels des philosophes antiques. Essaie le regard d’en haut et l’attention au présent dans ta journée.",
    cover_path="assets/img/philosophe-pierre-hadot-cover.webp",
    cover_credit="Bourg aux toits serrés au pied de montagnes bleues",
    tags=[("philosophes.html", "Philosophes")],
    body_html=PHILOSOPHE_PIERRE_HADOT_BODY,
    word_count=930,
    date_published="2026-11-30",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_PHILOSOPHE_PIERRE_HADOT,
    related=[
        ("concepts/ascese.html", "prolonge l’idée d’un entraînement qui transforme la conduite par la répétition."),
        ("philosophes/marc-aurele.html", "présente l’auteur des Pensées auxquelles Hadot a consacré La Citadelle intérieure."),
        ("essais/la-presence.html", "élargit la réflexion à la place que l’on donne au présent dans une journée ordinaire."),
    ],
)
_PILIER_PHILOSOPHE_PIERRE_HADOT = {
    "category": "philosophes", "subtopic": "Pierre Hadot", "date": "2026-11-30",
    "href": "philosophes/pierre-hadot.html", "title": "Pierre Hadot",
    "chapo": "Deux exercices antiques pour faire de la philosophie au quotidien.",
    "img": "assets/img/philosophe-pierre-hadot-cover.webp", "html": philosophe_pierre_hadot_html,
}
PILIER_PAGES.append(_PILIER_PHILOSOPHE_PIERRE_HADOT)
_register_pilier_page(_PILIER_PHILOSOPHE_PIERRE_HADOT)


CONCEPT_DETACHEMENT_BODY = "<p>Tu as postulé à un poste qui te tient à cœur. Depuis, tu regardes tes mails toutes les dix minutes, tu relis ta lettre en y cherchant des fautes, tu imagines déjà la réponse. Tu ne peux plus rien changer au dossier, et pourtant il occupe toutes tes pensées. Le détachement, c’est la capacité de faire ta part à fond, puis de lâcher ce qui ne dépend plus de toi.</p>\n<p>Ce n’est pas de l’indifférence. Celui qui est détaché tient toujours à ce qu’il veut. Simplement, il ne laisse pas le résultat décider de son humeur, de sa valeur ou de sa journée.</p>\n<h2>Qu’est-ce que le détachement en philosophie ?</h2>\n<p>En philosophie, le détachement désigne une manière de tenir aux choses sans en être prisonnier. Tu peux désirer un résultat et y travailler sérieusement, tout en restant libre si les choses tournent autrement. On l’appelle aussi non-attachement. L’idée traverse deux grandes traditions, le stoïcisme et le bouddhisme, qui y arrivent par des chemins différents.</p>\n<figure><img alt=\"Tu peux donner de la lumière à la plante, puis lui laisser le temps de pousser.\" loading=\"lazy\" width=\"1100\" height=\"819\" src=\"../assets/img/concept-detachement-fig1.webp\"/><figcaption>Tu peux donner de la lumière à la plante, puis lui laisser le temps de pousser.</figcaption></figure>\n<h2>La version stoïcienne : faire ta part, lâcher le reste</h2>\n<p>Pour le stoïcien Épictète, tout commence par un tri.</p>\n<blockquote><p>« Il y a des choses qui dépendent de nous, et il y en a qui ne dépendent pas de nous. »</p><p>Épictète, <em>Manuel</em>, I (trad. Henri Joly)</p></blockquote>\n<p>Tes efforts, tes choix, tes jugements dépendent de toi. Le verdict d’un recruteur, l’avis des autres, le hasard, non. Le détachement stoïcien consiste à mettre toute ton énergie dans la première colonne et à accepter que la seconde t’échappe. C’est l’image du jardinier : il peut arroser, choisir le bon pot, mettre la plante à la lumière. Il ne peut pas la faire pousser plus vite en tirant sur les feuilles.</p>\n<h2>La version bouddhiste : ne pas s’identifier à ce qui passe</h2>\n<p>Le bouddhisme va plus loin. Il observe que tout change : nos possessions, nos relations, notre corps, nos humeurs. Exiger de ces choses qu’elles restent comme on le veut, c’est se condamner à souffrir. Le non-attachement consiste à les aimer en sachant qu’elles passent, et à ne pas confondre ce qu’on vit avec ce qu’on est.</p>\n<p>Un exemple simple : tu rentres d’une journée pénible, de mauvaise humeur, et tu annules un dîner avec des amis que tu attendais depuis une semaine. Tu as laissé une humeur de passage prendre une décision qui comptait. Le non-attachement, ici, c’est te dire : « je suis agacé ce soir, mais ce n’est pas moi », et décider du dîner pour lui-même.</p>\n<h2>Ce que le détachement n’est pas</h2>\n<p>Le mot fait peur parce qu’on le confond avec la froideur. Se détacher ne veut pas dire ne plus rien vouloir, ni se protéger de toute déception en renonçant d’avance. Celui qui ne postule plus nulle part pour ne pas être refusé n’est pas détaché : il est attaché à l’idée de ne jamais échouer.</p>\n<figure><img alt=\"Sur la place, le dossier est prêt à passer entre d’autres mains.\" loading=\"lazy\" width=\"1100\" height=\"822\" src=\"../assets/img/concept-detachement-fig2.webp\"/><figcaption>Sur la place, le dossier est prêt à passer entre d’autres mains.</figcaption></figure>\n<p>Le détachement n’interdit pas non plus d’être déçu. Si la réponse est négative, tu as le droit d’être triste. La différence est ailleurs : tu ne conclus pas de ce refus que tu ne vaux rien. Tu en tires ce qu’il dit réellement, c’est-à-dire une information sur une candidature, et tu passes à la suivante. C’est un entraînement, au sens que les Grecs donnaient à l’<a href=\"../concepts/ascese.html\">ascèse</a> : le geste devient plus facile à force d’être répété.</p>\n<h2>Se détacher sans s’éloigner des autres</h2>\n<p>C’est dans les relations que le détachement est le plus utile, et le plus mal compris. Imagine un ami qui traverse une période difficile. Tu lui proposes de passer le voir, il refuse et préfère rester seul. Tu peux insister jusqu’à l’agacer, ou te vexer et ne plus rien proposer. Ou tu peux lui dire que tu es là, lui laisser la porte ouverte, et prendre de ses nouvelles quelques jours plus tard.</p>\n<figure><img alt=\"Une main se tend et laisse à l’autre le choix de s’approcher.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/concept-detachement-fig3.webp\"/><figcaption>Une main se tend et laisse à l’autre le choix de s’approcher.</figcaption></figure>\n<p>Dans ce dernier cas, tu tiens toujours à ton ami. Tu as fait ta part. Mais tu respectes que sa réponse lui appartienne. Aimer quelqu’un sans chercher à décider à sa place, c’est peut-être la forme la plus exigeante du détachement.</p>\n<p>Pour t’y exercer, essaie ceci la prochaine fois qu’un souci tourne en boucle : écris ce à quoi tu tiens, puis le prochain geste concret que tu peux faire. Fais-le. Ensuite, chaque fois que la pensée revient sans rien apporter de neuf, reprends ce que tu faisais. Tu y reviendras quand une nouvelle action sera possible.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le détachement n’est pas l’indifférence.</strong> Tu tiens à ce que tu veux, sans laisser le résultat décider de ta valeur.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Fais ta part, lâche le reste.</strong> Les stoïciens trient ce qui dépend de toi ; les bouddhistes rappellent que tout passe.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Agis, puis laisse aller.</strong> Fais le prochain geste utile et ne rumine pas ce qui ne dépend plus de toi.</p>"

concept_detachement_html = real_article_page(
    slug="detachement",
    title="Le détachement en philosophie : tenir aux choses autrement",
    chapo="Le détachement en philosophie invite à prendre soin de ce qui compte tout en gardant une marge de liberté quand le résultat t’échappe. Épictète et un texte bouddhique éclairent deux façons de s’y exercer, au travail comme dans tes relations.",
    ref="Concept",
    description="Le détachement en philosophie, expliqué à partir d’Épictète et du bouddhisme. Apprends à faire ta part et à laisser de la place aux décisions des autres.",
    cover_path="assets/img/concept-detachement-cover.webp",
    cover_credit="Barque au bord d’une prairie et d’un rideau d’arbres",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_DETACHEMENT_BODY,
    word_count=793,
    date_published="2026-12-01",
    section="concepts",
    related=[
        ("concepts/ascese.html", "montre ce que la répétition d’un geste change dans la manière de réagir."),
        ("philosophes/epictete-manuel.html", "revient au texte stoïcien où Épictète distingue les choses qui dépendent de nous."),
        ("essais/la-confiance.html", "étend cette réflexion à la liberté que tu laisses à un proche."),
    ],
)
_PILIER_CONCEPT_DETACHEMENT = {
    "category": "concepts", "date": "2026-12-01",
    "href": "concepts/detachement.html", "title": "Détachement",
    "chapo": "Prendre soin de ce qui compte quand le résultat t’échappe.",
    "img": "assets/img/concept-detachement-cover.webp", "html": concept_detachement_html,
}
PILIER_PAGES.append(_PILIER_CONCEPT_DETACHEMENT)
_register_pilier_page(_PILIER_CONCEPT_DETACHEMENT)


MYTHOLOGIE_ULYSSE_SIRENES_BODY = "<p>Tu sais exactement ce qui va se passer. Ce soir, tu te promets de dormir tôt. À 23 h, ton téléphone est sur l’oreiller, et une vidéo en entraîne une autre. Tu n’es pas faible : simplement, la personne qui décide à 23 h n’est pas celle qui a pris la bonne résolution à 18 h.</p>\n<p>Le mythe d’Ulysse et des sirènes part de ce constat. Ulysse ne compte pas sur sa volonté au moment du danger. Il sait qu’elle lâchera. Alors il décide avant, et il s’arrange pour que sa décision tienne même quand il voudra la trahir.</p>\n<h2>Le mythe d’Ulysse et les sirènes</h2>\n<p>Au chant XII de l’<em>Odyssée</em>, la magicienne Circé prévient Ulysse. Sur sa route vers Ithaque, il passera près des sirènes. Leur chant est irrésistible : ceux qui l’entendent s’arrêtent et ne rentrent jamais chez eux. Autour d’elles, sur le rivage, s’entassent les ossements des marins qui les ont écoutées.</p>\n<p>Ulysse veut entendre ce chant malgré tout. Il prépare donc un plan. Il bouche les oreilles de ses compagnons avec de la cire, pour qu’ils n’entendent rien. Puis il se fait attacher debout au mât et leur donne un ordre précis : si je vous supplie de me détacher, serrez plus fort.</p>\n<figure><img alt=\"Au-dessus des falaises, les sirènes appellent les navigateurs qui passent à portée de voix.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mythologie-ulysse-sirenes-fig2.webp\"/><figcaption>Au-dessus des falaises, les sirènes appellent les navigateurs qui passent à portée de voix.</figcaption></figure>\n<p>Le navire approche. Les sirènes l’appellent par son nom et lui promettent de tout lui apprendre, y compris ce qui s’est passé à Troie. Ulysse se débat et fait signe à ses hommes de le libérer. Ils obéissent à l’ordre donné avant : deux d’entre eux se lèvent et resserrent ses liens. Le navire passe. Quand le chant ne porte plus, on le détache.</p>\n<blockquote><p>« Redoublez-en le nombre impitoyablement. »</p><p>Homère, <em>Odyssée</em>, chant XII (trad. Ulysse de Séguier)</p></blockquote>\n<h2>Que veut dire « écouter le chant des sirènes » ?</h2>\n<p>L’expression désigne une tentation séduisante dont on ne voit pas le prix au moment où elle se présente. Le détail important, c’est que les sirènes ne chantent pas n’importe quoi. Elles promettent à Ulysse exactement ce qu’il désire le plus : savoir. La tentation la plus forte est toujours celle qui vise ton point faible.</p>\n<figure><img alt=\"Ulysse écoute, attaché au mât, pendant que ses compagnons continuent à ramer.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mythologie-ulysse-sirenes-fig1.webp\"/><figcaption>Ulysse écoute, attaché au mât, pendant que ses compagnons continuent à ramer.</figcaption></figure>\n<h2>La vraie leçon : se lier les mains avant le moment difficile</h2>\n<p>On présente parfois Ulysse comme un modèle de volonté. C’est le contraire. Il est lucide sur sa faiblesse, et c’est ce qui le sauve. Il ne se demande pas comment résister au chant. Il organise les choses pour ne pas avoir besoin de résister.</p>\n<p>Le philosophe norvégien Jon Elster a fait de cette scène le cœur de son livre <em>Ulysses and the Sirens</em> (1979). Il appelle ce geste le pré-engagement : prendre aujourd’hui, à froid, une décision qui limite ce que tu pourras faire demain, quand tu seras sous l’emprise de la tentation. Ulysse n’est pas plus fort que les autres marins. Il est plus malin, parce qu’il sait qu’il ne sera pas le même homme dans une heure.</p>\n<p>Le mythe ajoute un détail qu’on oublie : Ulysse ne s’attache pas seul. Il confie la décision à d’autres, qui ne l’entendront pas supplier. Un engagement tient mieux quand quelqu’un d’autre en est le gardien.</p>\n<h2>Trouver ton mât, concrètement</h2>\n<p>Revenons au téléphone. Le pré-engagement, ce n’est pas te promettre de résister ce soir. C’est laisser le téléphone dans le couloir avant de te coucher, ou programmer un mode nuit qui bloque les applications à partir de 22 h 30. À 23 h, quand l’envie viendra, il faudra te lever. Ce petit obstacle suffit souvent.</p>\n<figure><img alt=\"Le téléphone reste dans le couloir, à quelques pas du bureau.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mythologie-ulysse-sirenes-fig3.webp\"/><figcaption>Le téléphone reste dans le couloir, à quelques pas du bureau.</figcaption></figure>\n<p>Le même principe vaut pour l’argent : un virement automatique vers ton épargne le jour de la paie, avant d’avoir le temps de dépenser. Ou pour le sport : un rendez-vous fixé avec un ami, que tu n’oseras pas annuler. Dans chaque cas, tu ne comptes plus sur ta volonté du moment. Tu as attaché la corde quand tu étais au calme, et parfois tu as confié le nœud à quelqu’un d’autre.</p>\n<p>Une précision, pour ne pas transformer le mât en prison : les marins détachent Ulysse une fois les sirènes passées. Un bon engagement a une durée et un objet précis. Une soirée sans écran, un mois sans achats impulsifs. Ce n’est pas une punition à vie, c’est une manière de traverser le moment où tu sais que tu vas flancher. C’est aussi une façon de protéger ton <a href=\"../essais/lattention.html\">attention</a>, la ressource que les sirènes modernes convoitent le plus.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Ulysse ne compte pas sur sa volonté.</strong> Il sait qu’il voudra céder, alors il décide avant et se fait attacher au mât.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>C’est le pré-engagement.</strong> Une décision prise à froid limite ce que tu pourras faire sous l’emprise de la tentation.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Trouve ton mât.</strong> Éloigne la tentation, automatise le bon choix, confie l’engagement à quelqu’un, pour une durée précise.</p>"

mythologie_ulysse_sirenes_html = real_article_page(
    slug="ulysse-sirenes",
    title="Le mythe d’Ulysse et les sirènes : décider avant de céder",
    chapo="Dans le mythe d’Ulysse et les sirènes, le héros veut écouter le chant sans y laisser sa vie. Les cordes du mât lui permettent de tenir une décision prise au calme. Jon Elster en tire une idée à essayer quand tu sais déjà ce qui risque de te faire céder.",
    ref="Mythologie",
    description="Le mythe d’Ulysse et les sirènes, raconté d’après Homère. Découvre le sens du chant et comment le pré-engagement aide à tenir une décision face à la tentation.",
    cover_path="assets/img/mythologie-ulysse-sirenes-cover.webp",
    cover_credit="Moulins au bord de l’eau sous un ciel chargé",
    tags=[("mythologie.html", "Mythologie")],
    body_html=MYTHOLOGIE_ULYSSE_SIRENES_BODY,
    word_count=792,
    date_published="2026-11-27",
    section="mythologie",
    related=[
        ("essais/lattention.html", "prolonge la réflexion sur les choses auxquelles on laisse le pouvoir de nous interrompre."),
        ("essais/la-matiere-premiere-du-heros.html", "retrouve Ulysse attaché au mât dans un essai sur la conduite du héros."),
        ("essais/le-choix.html", "élargit la question à ce que tu engages chaque fois que tu choisis."),
    ],
)
_PILIER_MYTHOLOGIE_ULYSSE_SIRENES = {
    "category": "mythologie", "date": "2026-11-27",
    "href": "mythologie/ulysse-sirenes.html", "title": "Ulysse et les sirènes",
    "chapo": "Pourquoi Ulysse choisit de se lier avant d’entendre les sirènes.",
    "img": "assets/img/mythologie-ulysse-sirenes-cover.webp", "html": mythologie_ulysse_sirenes_html,
}
PILIER_PAGES.append(_PILIER_MYTHOLOGIE_ULYSSE_SIRENES)
_register_pilier_page(_PILIER_MYTHOLOGIE_ULYSSE_SIRENES)


PERSON_JSONLD_PHILOSOPHE_SPINOZA = "\n<script type=\"application/ld+json\">\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Person\",\n  \"name\": \"Baruch Spinoza\",\n  \"description\": \"Philosophe né à Amsterdam et auteur de l’Éthique, publiée après sa mort.\",\n  \"birthDate\": \"1632\",\n  \"deathDate\": \"1677\"\n}\n</script>"

PHILOSOPHE_SPINOZA_BODY = "<p>Tu arrives à une répétition avec une mélodie que tu n’arrives jamais à finir. Quelqu’un trouve les accords qui manquaient et tu reprends. Quelques minutes plus tard, vous jouez un morceau que ni l’un ni l’autre n’aurait joué seul. Tu peux encore sentir cette joie en rentrant, même si la répétition est terminée.</p>\n<p>Spinoza donne à cette expérience un nom précis. Quelque chose a changé dans ce que tu étais capable de faire. Sans cette idée, la joie passe facilement pour une récompense qu’on reçoit à la fin d’un effort. Dans sa philosophie, elle renseigne sur ce qui arrive à ta puissance d’agir pendant l’effort lui-même.</p>\n<h2>Spinoza et une philosophie des affects</h2>\n<p>Baruch Spinoza naît à Amsterdam en 1632 dans une famille juive séfarade. Il vit par la suite à Rijnsburg puis à Voorburg et à La Haye, où il meurt en 1677. L’<em>Éthique</em> paraît dans ses œuvres posthumes la même année. Les propositions et démonstrations de l’<em>Éthique</em> peuvent impressionner. Pourtant, au cœur de l’ouvrage, tu trouves des expériences aussi ordinaires que l’amour, la crainte ou la jalousie.</p>\n<figure><img alt=\"Un canal bordé de maisons à pignons évoque les Pays-Bas où Spinoza a vécu.\" loading=\"lazy\" width=\"1100\" height=\"826\" src=\"../assets/img/philosophe-spinoza-fig1.webp\"/><figcaption>Un canal bordé de maisons à pignons évoque les Pays-Bas où Spinoza a vécu.</figcaption></figure>\n<p>Pourquoi ces expériences ont-elles tant de force ? Pour Spinoza, tu fais partie de la nature. Tes désirs et tes colères ont des causes, comme les autres choses qui s’y produisent. Tu peux donc les étudier. Commence par une contrariété récente : note ce qui s’est passé et ce que tu as cru qu’il se passait. Dès que tu les distingues, tu as deux choses à examiner. Tu peux agir sur certaines causes extérieures et mettre à l’épreuve ton interprétation.</p>\n<h2>La joie comme augmentation de ta puissance d’agir</h2>\n<blockquote><p>« La joie est le passage d’une moindre perfection à une perfection plus grande. »</p><p>Spinoza, <em>Éthique</em>, III, définitions des affects, II, trad. Émile Saisset</p></blockquote>\n<p>Le mot « perfection » peut faire penser à un bulletin de notes. Dans ce passage de l’<a href=\"https://spinozaetnous.org/wiki/%C3%89thique_III\"><em>Éthique</em></a>, il désigne le changement dans la capacité d’exister et d’agir. La joie est le passage lui-même. Si tu apprends à écouter la partie de l’autre musicien en jouant la tienne, votre morceau est devenu possible. Tu découvres cette possibilité en même temps que tu l’exerces.</p>\n<figure><img alt=\"Deux musiciens découvrent ce que chacun peut jouer en écoutant l’autre.\" loading=\"lazy\" width=\"1100\" height=\"815\" src=\"../assets/img/philosophe-spinoza-fig2.webp\"/><figcaption>Deux musiciens découvrent ce que chacun peut jouer en écoutant l’autre.</figcaption></figure>\n<p>La tristesse désigne le mouvement inverse, quand ta puissance est diminuée ou empêchée. Essaie d’y repenser après une journée où tu as perdu tes moyens. Une conversation a occupé tout ton esprit. Les tâches les plus simples semblaient plus difficiles. La question devient alors concrète : qu’est-ce qui t’a rendu certaines actions moins accessibles ? Tu peux parfois répondre en regardant le sommeil, le rythme de travail ou les relations, avant de porter un jugement sur ton caractère.</p>\n<p>Un plaisir immédiat peut t’aider à souffler ou absorber toute ton attention. Regarde ce qu’il te rend possible ensuite. Une soirée où tu te sens enfin écouté peut te rendre plus libre de parler le lendemain. Une soirée entière à guetter une réaction peut te laisser avec une seule chose à faire, guetter encore. Que la chose soit agréable sur le moment te donne une information. L’étendue de ce qu’elle te permet de faire en donne une autre.</p>\n<h2>Comprendre un affect pour retrouver une possibilité d’agir</h2>\n<p>Tu présentes une idée en réunion. Une collègue dit qu’elle soulève un problème. Tu sens monter une colère et prépares une réplique. Avant de répondre, il y a plusieurs causes à démêler : les mots exacts, ce que tu sais du dossier, ta fatigue et la crainte d’être jugé devant l’équipe. Le même propos, dans un autre contexte, aurait peut-être suscité une question.</p>\n<figure><img alt=\"Un cahier ouvert pour distinguer les faits, les causes et les suppositions.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/philosophe-spinoza-fig3.webp\"/><figcaption>Un cahier ouvert pour distinguer les faits, les causes et les suppositions.</figcaption></figure>\n<p>Dans la cinquième partie de l’<em>Éthique</em>, Spinoza explique qu’un affect passif cesse d’être une passion lorsque nous en formons une idée claire et distincte. Prendre ce passage au sérieux demande davantage que coller une étiquette sur une émotion. Si tu tiens pour certain que la collègue cherche à te rabaisser, tu peux demander de quel problème elle parle avant d’accorder autant de poids à cette hypothèse.</p>\n<p>Comprendre la situation peut également te conduire à poser une limite ou à demander du soutien. Si tu observes que le même comportement se répète, tu as découvert une cause que tu peux discuter avec l’équipe. Le travail sur soi rejoint ici ce que l’essai sur <a href=\"../essais/les-emotions.html\">les émotions</a> invite à explorer : les circonstances dans lesquelles une émotion devient lisible et aide à orienter la suite.</p>\n<h2>Choisir ce qui augmente ta capacité de faire</h2>\n<p>Pendant une semaine, remarque une rencontre ou une activité qui t’a donné davantage de prise sur ta journée. Écris le verbe le plus concret que tu trouves. As-tu pu parler, apprendre, finir, demander, jouer ? Cherche ensuite ce qui a rendu cette action possible. Une personne t’a peut-être prêté du temps, une pièce calme t’a aidé à lire ou une tâche a retrouvé sa taille réelle quand tu l’as découpée avec quelqu’un.</p>\n<p>Tu peux alors t’exercer à créer de nouveau ces conditions. Cela rejoint l’idée d’<a href=\"../concepts/ascese.html\">ascèse</a> comme entraînement, avec une question propre à Spinoza : quelles relations te permettent de faire plus de choses et de mieux comprendre ce que tu fais ? Au lieu de chercher à être joyeux à heure fixe, donne un peu plus de place à ce qui rend cette joie possible.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La joie est un passage.</strong> Tu la sens lorsque ta capacité d’agir augmente.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Un affect a des causes.</strong> Comprendre comment il est né ouvre parfois une réponse que tu n’avais pas vue.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Regarde ce qu’une rencontre rend possible.</strong> Un lien se juge aussi aux actions qui deviennent accessibles grâce à lui.</p>"

philosophe_spinoza_html = real_article_page(
    slug="spinoza",
    title="Spinoza et sa philosophie : la joie comme puissance d’agir",
    chapo="Dans la philosophie de Spinoza, la joie indique que ta capacité d’agir augmente. En partant de l’Éthique, découvre ce qui distingue la joie d’un plaisir immédiat et comment comprendre les causes d’un affect peut te donner plus de liberté dans tes réponses.",
    ref="Philosophe",
    description="La philosophie de Spinoza expliquée par la joie et la puissance d’agir. Découvre comment comprendre les causes de tes affects élargit tes possibilités.",
    cover_path="assets/img/philosophe-spinoza-cover.webp",
    cover_credit="Village au pied d’une église, près de l’eau",
    tags=[("philosophes.html", "Philosophes")],
    body_html=PHILOSOPHE_SPINOZA_BODY,
    word_count=917,
    date_published="2026-12-14",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_PHILOSOPHE_SPINOZA,
    related=[
        ("essais/les-emotions.html", "prolonge l’examen des émotions dans les circonstances qui les suscitent."),
        ("essais/la-philosophie.html", "replace la lecture d’un philosophe dans la pratique plus large du questionnement."),
        ("concepts/ascese.html", "permet de comparer la puissance d’agir à ce que l’on acquiert par l’entraînement."),
    ],
)
_PILIER_PHILOSOPHE_SPINOZA = {
    # EN STOCK (préconstruit par Codex le 19/11/2026) : relecture dans Suivi > Site.
    "category": "philosophes", "subtopic": "Baruch Spinoza", "date": "2026-12-14",
    "href": "philosophes/spinoza.html", "title": "Spinoza",
    "chapo": "Comprendre tes affects et reconnaître ce qui accroît ta puissance d’agir.",
    "img": "assets/img/philosophe-spinoza-cover.webp", "html": philosophe_spinoza_html,
}
PILIER_PAGES.append(_PILIER_PHILOSOPHE_SPINOZA)
_register_pilier_page(_PILIER_PHILOSOPHE_SPINOZA)


CONCEPT_ALLEGORIE_DE_LA_CAVERNE_BODY = "<p>Tu vois passer une vidéo de quinze secondes. Une personne interrompt quelqu’un au milieu d’une phrase. Tu classes aussitôt la scène : elle méprise son interlocuteur. Le lendemain, tu entends la conversation entière. C’était la fin d’une plaisanterie commencée deux minutes plus tôt. Les images étaient les mêmes. Tout ce qui leur donnait un sens était hors du cadre.</p>\n<p>La caverne de Platon commence avec des gens qui connaissent parfaitement ce que leur cadre leur permet de voir. Ils peuvent nommer les ombres et en prévoir le passage. Pour découvrir d’où elles viennent, il faudrait pouvoir se retourner. Lorsque cette possibilité s’ouvre enfin, la première chose que l’un d’eux éprouve est une douleur aux yeux.</p>\n<h2>Que raconte l’allégorie de la caverne ?</h2>\n<p>L’allégorie de la caverne ouvre le livre VII de <a href=\"https://fr.wikisource.org/wiki/La_R%C3%A9publique_%28trad._Chambry%29/Livre_VII\"><em>La République</em></a> de Platon. Socrate demande à Glaucon d’imaginer des prisonniers attachés depuis l’enfance, face à une paroi. Derrière eux brûle un feu. Entre eux et le feu, des gens avancent derrière un muret en portant des objets qui en dépassent. Le feu projette leurs ombres sur la paroi. Un écho peut même donner l’impression que les ombres parlent.</p>\n<figure><img alt=\"Derrière le muret, des objets passent devant le feu et deviennent des ombres sur la paroi.\" loading=\"lazy\" width=\"1100\" height=\"821\" src=\"../assets/img/concept-allegorie-de-la-caverne-fig1.webp\"/><figcaption>Derrière le muret, des objets passent devant le feu et deviennent des ombres sur la paroi.</figcaption></figure>\n<p>Dans ce dispositif, les prisonniers jugent avec les seuls indices auxquels ils ont accès. Ils discutent de ce qu’ils voient et admirent ceux qui se rappellent le mieux l’ordre des apparitions. Leur savoir leur sert à prévoir les ombres. Il ne leur permet pas encore de savoir ce qui les produit.</p>\n<blockquote><p>« la réalité ne saurait être autre chose que les ombres des objets confectionnés. »</p><p>Platon, <em>La République</em>, VII, 515c, trad. Émile Chambry</p></blockquote>\n<h2>Se retourner demande de réapprendre à voir</h2>\n<p>On détache un prisonnier et on le force à regarder les objets puis la lumière. Il est ébloui. Les ombres lui paraissent d’abord plus nettes que les choses dont elles proviennent. Dehors, il s’habitue par étapes, en regardant les ombres, les reflets dans l’eau, puis les choses elles-mêmes. Il peut ensuite lever les yeux vers le ciel et finit par regarder le soleil.</p>\n<figure><img alt=\"À la sortie de la grotte, le prisonnier lève le bras pour se protéger de la lumière.\" loading=\"lazy\" width=\"1100\" height=\"821\" src=\"../assets/img/concept-allegorie-de-la-caverne-fig2.webp\"/><figcaption>À la sortie de la grotte, le prisonnier lève le bras pour se protéger de la lumière.</figcaption></figure>\n<p>Platon donne à cette progression une portée philosophique. Socrate rapproche la montée de l’orientation de l’âme vers ce que l’intelligence peut comprendre. Le soleil figure le Bien, qui rend possible la connaissance et oriente l’action. L’éducation prend alors la forme d’un changement de direction. La personne a déjà une faculté de connaître. Elle apprend à porter cette faculté sur des objets et des raisons qu’elle négligeait.</p>\n<p>Tu peux éprouver une version très simple de cette gêne quand tu essaies de comprendre un désaccord. Un témoignage contredit ce que tout ton entourage répète. Au début, tu sais surtout répondre au témoignage dans le vocabulaire que tu connais déjà. Avant de trancher, essaie de formuler ce qu’il faudrait vérifier pour lui donner raison. Ce travail donne un objet au <a href=\"../essais/le-doute.html\">doute</a>. Tu peux le mener sans croire tout ce que tu viens de lire.</p>\n<h2>Pourquoi le prisonnier redescend</h2>\n<p>Platon poursuit l’histoire après la sortie. Si l’homme revient immédiatement à son ancienne place, ses yeux réhabitués au jour distinguent mal les ombres. Ses compagnons trouvent qu’il a perdu la vue en montant. Socrate imagine même qu’ils tueraient celui qui tenterait de les détacher, s’ils pouvaient s’en saisir. La scène est rude parce qu’elle donne aux prisonniers une raison de repousser leur libérateur : ce qu’ils peuvent constater leur suggère que la sortie lui a fait du tort.</p>\n<p>Le retour devient ensuite une question politique. Dans la cité que Socrate décrit, les philosophes formés à contempler le Bien devront redescendre et prendre leur part des affaires communes. Apprendre les rend responsables de ce qu’ils feront de leur savoir auprès des autres. L’effort du retour fait donc partie de l’histoire, jusque dans le temps qu’il leur faut pour voir de nouveau sous une lumière plus faible.</p>\n<h2>Qu’est-ce que ton fil d’actualité laisse hors du cadre ?</h2>\n<p>Un fil d’actualité ressemble à la paroi par un trait bien précis : tu vois une suite de choses, et la manière dont elles ont été choisies ou découpées est souvent hors champ. Devant une vidéo qui te met en colère, cherche ce qui précède et ce qui suit. Devant une statistique étonnante, cherche la question posée et les personnes interrogées. Ces gestes te font remonter de ce qui est montré à la façon dont la chose s’est retrouvée sous tes yeux.</p>\n<figure><img alt=\"Deux personnes regardent le même document avant de discuter de ce qu’elles en comprennent.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/concept-allegorie-de-la-caverne-fig3.webp\"/><figcaption>Deux personnes regardent le même document avant de discuter de ce qu’elles en comprennent.</figcaption></figure>\n<p>Il reste le retour. Tu as retrouvé la conversation entière. Un ami partage encore l’extrait. Avant de lui expliquer ce qu’il devrait en penser, montre-lui le passage qui t’a fait changer d’avis et demande-lui ce qu’il y entend. S’il pointe un détail que tu avais manqué, tu peux le regarder à ton tour. Ce geste prolonge un aspect de la <a href=\"../essais/la-lucidite.html\">lucidité</a> : garder sous les yeux les raisons de tes jugements, même quand tu aimerais surtout convaincre.</p>\n<p>Choisis une affirmation que tu as répétée récemment. Remonte jusqu’à la source la plus proche du fait et demande-toi ce que tu pourrais montrer à quelqu’un pour reproduire ton raisonnement. Tu sauras alors ce que tu as vu, ce qu’on t’a dit, et où il te manque encore un morceau. Revenir sur cette affirmation devant la personne à qui tu l’as racontée fait partie de l’exercice.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Les ombres ont une origine.</strong> Les comprendre suppose de regarder les objets et le dispositif qui les projettent.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Voir autrement prend du temps.</strong> Le prisonnier traverse l’éblouissement avant de pouvoir examiner ce qui l’entoure.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le retour compte.</strong> Ce que tu as compris change la façon dont tu peux parler et agir avec les autres.</p>"

concept_allegorie_de_la_caverne_html = real_article_page(
    slug="allegorie-de-la-caverne",
    title="L’allégorie de la caverne de Platon : en sortir et y revenir",
    chapo="Dans l’allégorie de la caverne, Platon imagine des prisonniers qui ont toujours pris des ombres pour le monde. Découvre pourquoi la lumière fait mal à celui qui sort, pourquoi son retour compte autant, et comment relire le récit à l’heure des fils d’actualité.",
    ref="Concept",
    description="L’allégorie de la caverne de Platon expliquée simplement. Comprends le sens des ombres, de la sortie et du retour, puis leur écho dans nos fils d’actualité.",
    cover_path="assets/img/concept-allegorie-de-la-caverne-cover.webp",
    cover_credit="Chemin de campagne bordé de grands arbres sombres",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_ALLEGORIE_DE_LA_CAVERNE_BODY,
    word_count=909,
    date_published="2026-12-15",
    section="concepts",
    related=[
        ("essais/le-doute.html", "prolonge l’exercice consistant à mettre ses certitudes à l’épreuve."),
        ("essais/les-mythes.html", "explore ce que les récits et les images rendent visible dans un raisonnement."),
        ("essais/la-technologie.html", "élargit la réflexion aux outils qui modifient ce qui arrive jusqu’à notre attention."),
    ],
)
_PILIER_CONCEPT_ALLEGORIE_DE_LA_CAVERNE = {
    # EN STOCK (préconstruit par Codex le 19/11/2026) : relecture dans Suivi > Site.
    "category": "concepts", "date": "2026-12-15",
    "href": "concepts/allegorie-de-la-caverne.html", "title": "La caverne de Platon",
    "chapo": "Pourquoi sortir de la caverne oblige aussi à y revenir.",
    "img": "assets/img/concept-allegorie-de-la-caverne-cover.webp", "html": concept_allegorie_de_la_caverne_html,
}
PILIER_PAGES.append(_PILIER_CONCEPT_ALLEGORIE_DE_LA_CAVERNE)
_register_pilier_page(_PILIER_CONCEPT_ALLEGORIE_DE_LA_CAVERNE)


COMPARATIF_STOICISME_VS_BOUDDHISME_BODY = "<p>Le message commence par « Nous avons le regret ». Tu comprends que tu n’es pas pris. Pendant quelques secondes, tu sens seulement ta poitrine se serrer. Puis arrivent les commentaires : tu aurais dû mieux répondre, le jury t’a trouvé ridicule, tu n’auras jamais de place. À la fin, un seul refus ressemble à un jugement sur les dix prochaines années.</p>\n<p>Le stoïcisme et le bouddhisme donnent chacun des moyens de regarder cette suite d’événements. Épictète s’intéresse aux jugements que tu ajoutes au fait. Un discours bouddhique invite à observer ce que tu fais de la première douleur. Les deux exercices peuvent s’essayer le même soir, entre la lecture du message et le moment où tu décides quoi faire.</p>\n<h2>Ce que le stoïcisme et le bouddhisme ont en commun</h2>\n<p>Dans les deux traditions, la première réaction peut devenir un objet d’attention. Le message te déçoit. Cet état a une suite, et tu peux apprendre à reconnaître comment elle se forme. L’entraînement concerne autant ta manière de répondre et de parler que ce que tu éprouves sur le moment. Une formule lue à froid sert surtout si elle peut revenir quand tu viens de recevoir une mauvaise nouvelle.</p>\n<p>Les deux voies proposent une discipline plus large qu’un exercice isolé. Dans le <a href=\"../mouvements/stoicisme.html\">stoïcisme</a>, la conduite juste compte davantage que le succès extérieur. Dans le discours bouddhique de la <a href=\"https://suttacentral.net/sn56.11/en/bodhi?highlight=false&amp;lang=en\">mise en mouvement de la roue du Dharma</a>, le chemin enseigné inclut la parole, l’action et les moyens d’existence, en plus de l’attention et de la concentration. L’apaisement peut rendre ces choix plus praticables. Il prend sa place dans une façon de vivre entière.</p>\n<h2>Le stoïcisme examine le jugement</h2>\n<blockquote><p>« Ce qui trouble les hommes, ce ne sont pas les choses, ce sont les jugements qu’ils portent sur les choses. »</p><p>Épictète, <em>Manuel</em>, V, trad. François Thurot</p></blockquote>\n<p>Épictète invite à examiner le sens que tu donnes à l’événement. Le fait vérifiable tient en une phrase : ta candidature a été refusée. « Je n’arriverai jamais à rien » est un jugement que le fait ne suffit pas à établir. Tu peux le laisser en suspens et choisir une action que tu peux réellement mener : demander un retour, chercher une autre formation, aider un ami qui attend encore sa réponse.</p>\n<figure><img alt=\"Sous le portique, un homme regarde tomber une pluie qui échappe à sa décision.\" loading=\"lazy\" width=\"1100\" height=\"821\" src=\"../assets/img/comparatif-stoicisme-vs-bouddhisme-fig1.webp\"/><figcaption>Sous le portique, un homme regarde tomber une pluie qui échappe à sa décision.</figcaption></figure>\n<p>Chez les stoïciens, la liberté se travaille dans l’usage que tu fais de tes impressions. Dire qu’une décision extérieure échappe à ton choix laisse beaucoup de travail en vue. Tu peux protester si la procédure est injuste, en demandant des explications ou en contestant la décision. La réponse que tu recevras ne t’appartient pas entièrement. La manière dont tu interviens reste l’objet de ton effort. Le <a href=\"../philosophes/epictete-manuel.html\"><em>Manuel</em> d’Épictète</a> revient régulièrement sur cette distinction.</p>\n<h2>Le bouddhisme observe la douleur et l’attachement</h2>\n<p>Dans le discours bouddhique des deux flèches, le premier trait figure la douleur physique. Le second représente la souffrance mentale qui peut s’y ajouter. Le discours s’intéresse aussi à l’aversion envers le pénible et à la recherche d’un plaisir pour s’en échapper. Il invite à comprendre comment ces réactions apparaissent et disparaissent.</p>\n<figure><img alt=\"Les deux flèches figurent la douleur et la souffrance qui vient s’y ajouter.\" loading=\"lazy\" width=\"1100\" height=\"820\" src=\"../assets/img/comparatif-stoicisme-vs-bouddhisme-fig2.webp\"/><figcaption>Les deux flèches figurent la douleur et la souffrance qui vient s’y ajouter.</figcaption></figure>\n<p>Le refus de candidature est une application de l’image, qui parle dans le texte d’une douleur du corps. Tu peux remarquer le serrement de poitrine et l’envie immédiate d’ouvrir une application pour penser à autre chose. Regarde ce qui change si tu restes quelques instants avec la sensation, les pieds au sol, avant de rouvrir le message. Les commentaires sur ton avenir peuvent revenir. Tu peux encore observer à quel moment tu t’y accroches et ce que cela fait à ton attention.</p>\n<p>Le cadre est plus ample que cette scène. Le discours de la roue du Dharma relie <em>dukkha</em>, terme qui recouvre la souffrance et l’insatisfaction, à la soif qui pousse à saisir une expérience ou à vouloir l’écarter. Il présente la cessation de cette soif et le chemin qui y mène. L’exercice d’observation donne un aperçu de ce que ce vocabulaire désigne dans une expérience précise.</p>\n<h2>Le même refus, deux façons de reprendre pied</h2>\n<p>Tu peux ouvrir un carnet et demander, avec Épictète, ce que le jury a véritablement décidé. La page te permet de séparer ce résultat du verdict que tu prononces sur toi. Il devient possible d’écrire un courriel clair ou de prendre une décision pour la prochaine candidature.</p>\n<figure><img alt=\"L’ordinateur fermé, il reste un instant pour regarder ce que le refus a déclenché.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/comparatif-stoicisme-vs-bouddhisme-fig3.webp\"/><figcaption>L’ordinateur fermé, il reste un instant pour regarder ce que le refus a déclenché.</figcaption></figure>\n<p>Tu peux aussi fermer l’ordinateur et remarquer le cycle qui s’enclenche : une gêne, l’envie de la chasser, le retour à la boîte mail, une gêne accrue. L’observer un instant te donne une chance de voir à quel moment ton attention s’est retrouvée enfermée dans ce mouvement. Tu peux ensuite revenir au problème avec le même carnet, sans avoir à chasser au préalable tout ce que tu ressens.</p>\n<h2>Lequel essayer selon ta situation ?</h2>\n<p>Si une affirmation te bloque, commence par l’examen stoïcien. Écris ce que tu sais et le prochain geste qui dépend de toi. Si tu comprends déjà le problème et que tu continues à sentir monter l’envie de fuir ou de retenir une sensation, commence par observer ce mouvement quelques instants. Pour aller plus loin, lis les textes dans leur contexte. Les exercices ont une apparence voisine et se rattachent à des idées différentes de ce qu’est une vie libre.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le stoïcisme examine le jugement.</strong> Épictète t’invite à distinguer le fait de ce que tu en conclus.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le bouddhisme observe l’attachement.</strong> Le discours des deux flèches montre comment une douleur peut entraîner une souffrance supplémentaire.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Pars de la difficulté du moment.</strong> Examine une affirmation qui te bloque ou observe la sensation à laquelle tu réagis.</p>"

comparatif_stoicisme_vs_bouddhisme_html = real_article_page(
    slug="stoicisme-vs-bouddhisme",
    title="Stoïcisme et bouddhisme : deux façons d’aborder la souffrance",
    chapo="Le stoïcisme et le bouddhisme proposent deux façons de regarder ce qui arrive après une mauvaise nouvelle. Épictète examine le jugement que tu formes. Le discours des deux flèches observe la souffrance qui s’ajoute à la douleur et la manière dont tu t’y attaches.",
    ref="Comparatif",
    description="Stoïcisme et bouddhisme face à la souffrance : compare leurs façons d’examiner le jugement ou l’attachement, puis essaie-les sur une mauvaise nouvelle.",
    cover_path="assets/img/comparatif-stoicisme-vs-bouddhisme-cover.webp",
    cover_credit="Maisons au bord d’un cours d’eau dans une vallée enneigée",
    tags=[("comparatifs.html", "Comparatifs")],
    body_html=COMPARATIF_STOICISME_VS_BOUDDHISME_BODY,
    word_count=910,
    date_published="2026-12-16",
    section="comparatifs",
    related=[
        ("essais/le-desir.html", "approfondit la place de ce que l’on veut retenir ou voir disparaître."),
        ("philosophes/epictete-manuel.html", "retrouve les exercices du texte stoïcien cité dans le comparatif."),
        ("essais/la-presence.html", "élargit le sujet à la disponibilité que l’on peut retrouver dans des moments ordinaires."),
    ],
)
_PILIER_COMPARATIF_STOICISME_VS_BOUDDHISME = {
    # EN STOCK (préconstruit par Codex le 19/11/2026) : relecture dans Suivi > Site.
    "category": "comparatifs", "date": "2026-12-16",
    "href": "comparatifs/stoicisme-vs-bouddhisme.html", "title": "Stoïcisme vs bouddhisme",
    "chapo": "Deux façons de reprendre pied après une mauvaise nouvelle.",
    "img": "assets/img/comparatif-stoicisme-vs-bouddhisme-cover.webp", "html": comparatif_stoicisme_vs_bouddhisme_html,
}
PILIER_PAGES.append(_PILIER_COMPARATIF_STOICISME_VS_BOUDDHISME)
_register_pilier_page(_PILIER_COMPARATIF_STOICISME_VS_BOUDDHISME)


MYTHOLOGIE_ICARE_BODY = "<p>Tout le monde connaît la chute d’Icare : il vole trop près du soleil, la cire de ses ailes fond, il tombe dans la mer. On en tire une leçon simple, ne pas être trop ambitieux. Mais dans le récit, son père Dédale lui a donné deux conseils, pas un. Ne monte pas trop haut. Et ne descends pas trop bas.</p>\n<p>Ce second conseil, presque tout le monde l’oublie. Il change pourtant le sens du mythe : la leçon d’Icare n’est pas « vise bas », c’est « trouve la bonne hauteur ».</p>\n<h2>Le mythe d’Icare et Dédale</h2>\n<p>Dédale est un inventeur génial, prisonnier en Crète avec son fils Icare. Le roi Minos contrôle la terre et la mer. Il reste une seule issue : le ciel. Dédale fabrique alors deux paires d’ailes avec des plumes, du fil et de la cire. Pendant qu’il travaille, Icare joue avec les plumes et pétrit la cire entre ses doigts, sans se douter de rien.</p>\n<figure><img alt=\"Dans son atelier crétois, Dédale assemble les plumes sous les yeux d’Icare.\" loading=\"lazy\" width=\"1100\" height=\"820\" src=\"../assets/img/mythologie-icare-fig1.webp\"/><figcaption>Dans son atelier crétois, Dédale assemble les plumes sous les yeux d’Icare.</figcaption></figure>\n<p>Avant le départ, Dédale prévient son fils.</p>\n<blockquote><p>« Icare, je te conseille de voler sur une ligne médiane. »</p><p>Ovide, <em>Métamorphoses</em>, livre VIII (trad. A.-M. Boxus et J. Poucet)</p></blockquote>\n<p>Trop bas, l’humidité de la mer alourdira les plumes. Trop haut, la chaleur du soleil fera fondre la cire. Ils s’envolent. Icare sent la vitesse, l’ivresse du vol, et quitte son père pour monter toujours plus haut. La cire fond, les plumes se détachent, il tombe et se noie. Dédale ne retrouve que des plumes flottant sur l’eau.</p>\n<h2>Le conseil oublié : la mer est aussi un danger</h2>\n<p>On lit souvent ce mythe comme une leçon contre l’orgueil. C’est vrai, mais incomplet. Dédale n’est pas un père prudent qui refuse le risque : c’est lui qui a eu l’idée folle de s’enfuir en volant. Il ne dit pas à son fils de rester au sol. Il lui dit de voler, et de voler à la bonne hauteur.</p>\n<figure><img alt=\"Dédale vole devant son fils entre la mer et le soleil.\" loading=\"lazy\" width=\"1100\" height=\"821\" src=\"../assets/img/mythologie-icare-fig2.webp\"/><figcaption>Dédale vole devant son fils entre la mer et le soleil.</figcaption></figure>\n<p>Voler trop bas tue aussi. Raser les vagues, c’est la tentation inverse de celle d’Icare : ne jamais prendre de risque, rester près de ce qui est sûr, de peur de tomber. Sauf que cette prudence-là a son propre prix. Les plumes s’alourdissent, et on finit dans l’eau quand même, sans avoir vu le ciel.</p>\n<h2>Les deux façons de tomber</h2>\n<p>Pense à quelqu’un qui veut changer de métier. Il peut voler trop haut : tout quitter du jour au lendemain, sans économies ni plan, sur un coup d’enthousiasme. C’est la chute d’Icare. Il peut aussi voler trop bas : attendre le moment parfait, se dire chaque année que ce n’est pas encore le bon moment, et rester dix ans dans un travail qui l’éteint. C’est la chute qu’on ne raconte jamais, plus lente mais aussi réelle.</p>\n<p>La ligne médiane, ici, ce serait de tester avant de sauter : suivre une formation le soir, faire un premier projet à côté, parler à des gens qui exercent déjà ce métier. Prendre de l’altitude, mais avec des ailes qu’on sait tenir. Il faut du <a href=\"../essais/le-courage.html\">courage</a> pour s’envoler, et de la lucidité pour ne pas monter trop vite.</p>\n<figure><img alt=\"Au-dessus de l’eau, un chemin se poursuit entre la montée vers la crête et la descente vers les vagues.\" loading=\"lazy\" width=\"1100\" height=\"733\" src=\"../assets/img/mythologie-icare-fig3.webp\"/><figcaption>Au-dessus de l’eau, un chemin se poursuit entre la montée vers la crête et la descente vers les vagues.</figcaption></figure>\n<h2>La juste mesure n’est pas le milieu</h2>\n<p>Aristote, dans l’<em>Éthique à Nicomaque</em>, fait de cette idée le cœur de sa morale : la vertu se tient entre deux excès. Le courage, par exemple, se situe entre la lâcheté et la témérité. Mais il précise que ce juste milieu n’est pas une moyenne mathématique. Il dépend de la personne et de la situation.</p>\n<p>C’est la même chose pour Icare. La bonne hauteur n’est pas la même pour tout le monde ni à chaque moment de la vie. Elle dépend de ce que tes ailes peuvent porter : ton expérience, tes ressources, les gens qui comptent sur toi. Trouver ta ligne médiane, c’est connaître ces limites, puis oser voler jusqu’à elles.</p>\n<h2>Que désigne le « syndrome d’Icare » ?</h2>\n<p>L’expression désigne une <a href=\"../essais/lambition.html\">ambition</a> qui ne voit pas le risque de chute : celui qui monte toujours plus haut, grisé par le succès, jusqu’à tout perdre. Le psychologue américain Henry A. Murray a été l’un des premiers à parler d’un « complexe d’Icare ». Mais l’usage courant oublie la moitié du mythe. Il existe aussi, en miroir, ceux qui ne quittent jamais la surface de l’eau par peur de tomber.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Dédale donne deux conseils.</strong> Ne vole ni trop haut, à cause du soleil, ni trop bas, à cause de la mer.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Il y a deux façons de tomber.</strong> L’excès d’ambition, et l’excès de prudence qui empêche de jamais prendre son envol.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La bonne hauteur dépend de tes ailes.</strong> Connais tes limites, puis ose voler jusqu’à elles.</p>"

mythologie_icare_html = real_article_page(
    slug="icare",
    title="Le mythe d’Icare : pourquoi Dédale lui dit de voler plus haut",
    chapo="Le mythe d’Icare garde en mémoire un vol trop près du soleil. Dédale avait aussi prévenu son fils du danger de raser la mer. Ce second conseil aide à comprendre la juste mesure et le risque qu’on prend parfois en voulant trop se protéger.",
    ref="Mythologie",
    description="Le mythe d’Icare raconté d’après Ovide. Pourquoi Dédale lui conseille-t-il de voler loin du soleil et des vagues ? Découvre ce que change ce double conseil.",
    cover_path="assets/img/mythologie-icare-cover.webp",
    cover_credit="Paysage de collines et chemin au bord d’une étendue d’eau",
    tags=[("mythologie.html", "Mythologie")],
    body_html=MYTHOLOGIE_ICARE_BODY,
    word_count=773,
    date_published="2026-12-04",
    section="mythologie",
    related=[
        ("essais/lambition.html", "prolonge la question de ce que tu veux atteindre et du prix que tu acceptes d’y mettre."),
        ("essais/les-mythes.html", "revient sur la façon dont une scène mythologique rend une idée reconnaissable."),
        ("essais/le-courage.html", "élargit la réflexion au prix que l’on peut payer pour éviter tout risque."),
    ],
)
_PILIER_MYTHOLOGIE_ICARE = {
    "category": "mythologie", "date": "2026-12-04",
    "href": "mythologie/icare.html", "title": "Icare",
    "chapo": "Le conseil oublié de Dédale sur le danger de voler trop bas.",
    "img": "assets/img/mythologie-icare-cover.webp", "html": mythologie_icare_html,
}
PILIER_PAGES.append(_PILIER_MYTHOLOGIE_ICARE)
_register_pilier_page(_PILIER_MYTHOLOGIE_ICARE)

# ---------------------------------------------------------------------------
# PAGES PILIERS RÉDIGÉES PAR CLAUDE LE 13/12/2026 (programme 14/12 -> 06/01) :
# en stock, images Paper World générées par Codex puis assemblées par Claude.
# ---------------------------------------------------------------------------

PHILOSOPHE_CAMUS_BODY = "<p>Il y a des jours où tout semble tourner à vide. Tu te lèves, tu prends le même métro, tu fais le même travail, tu rentres, tu dors. Et une question surgit, presque sans prévenir : à quoi bon ? Albert Camus a construit toute sa pensée sur cette question. Sa réponse tient en une idée : la vie n’a pas de sens donné d’avance, et c’est justement pour cela qu’il faut la vivre pleinement.</p>\n<p>Camus ne se disait pas philosophe de métier. Il était romancier, journaliste, homme de théâtre. Mais peu d’auteurs ont parlé aussi directement de ce que l’on ressent quand le monde nous paraît étranger.</p>\n<h2>Qui était Albert Camus ?</h2>\n<p>Albert Camus naît en 1913 en Algérie, dans une famille très pauvre. Son père meurt à la guerre quand il a un an. Il grandit avec une mère presque sourde qui ne sait pas lire, et doit ses études à un instituteur qui le repère. Journaliste, résistant pendant l’Occupation, il devient célèbre avec <em>L’Étranger</em> en 1942. Il reçoit le prix Nobel de littérature en 1957 et meurt dans un accident de voiture en 1960, à 46 ans.</p>\n<p>Cette origine compte. Camus ne pense pas depuis une bibliothèque mais depuis la lumière de la Méditerranée, le corps, la mer, le soleil. Sa philosophie aime la vie avant de l’interroger.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Sur une plage d’Algérie, la lumière écrasante de midi. Fichier suggéré : assets/img/philosophe-camus-fig2.webp</p>\n<h2>L’absurde : quand le monde ne répond pas</h2>\n<p>Pour Camus, l’absurde n’est ni dans l’homme ni dans le monde. Il naît de leur rencontre. D’un côté, nous voulons comprendre, trouver une raison à ce qui nous arrive. De l’autre, le monde reste muet. Une maladie frappe sans raison, un accident brise une vie, et personne ne vient nous expliquer pourquoi.</p>\n<p>Face à ce silence, Camus repère deux fuites. La première consiste à renoncer à vivre. La seconde, plus discrète, consiste à se réfugier dans une croyance qui promet un sens caché, ce qu’il appelle le suicide philosophique. Lui refuse les deux. Il propose de garder les yeux ouverts : reconnaître l’absurde, et continuer.</p>\n<h2>Il faut imaginer Sisyphe heureux</h2>\n<p>Pour illustrer cette attitude, Camus prend un mythe grec. Sisyphe est condamné par les dieux à pousser un rocher en haut d’une montagne. Arrivé au sommet, le rocher redescend, et tout recommence, pour l’éternité. C’est l’image parfaite d’une tâche sans fin et sans but.</p>\n<blockquote><p>« La lutte elle-même vers les sommets suffit à remplir un cœur d’homme. Il faut imaginer Sisyphe heureux. »</p><p>Albert Camus, <em>Le Mythe de Sisyphe</em></p></blockquote>\n<p>Camus s’intéresse au moment où Sisyphe redescend vers son rocher. Il sait ce qui l’attend. Il ne se ment pas. Et c’est cette lucidité qui le rend supérieur à son sort. Le bonheur n’est pas au sommet, il est dans l’effort assumé, dans le fait de faire sienne une vie que personne n’a justifiée.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un homme pousse son rocher en haut d’une pente, le visage tourné vers la lumière du matin. Fichier suggéré : assets/img/philosophe-camus-fig1.webp</p>\n<h2>De l’absurde à la révolte</h2>\n<p>Dans <em>L’Homme révolté</em>, en 1951, Camus va plus loin. Si la vie n’a pas de sens donné, il ne s’ensuit pas que tout est permis. Quand quelqu’un dit non à une injustice, il affirme du même coup une valeur : il y a une limite qu’on ne doit pas franchir. La révolte est donc à la fois un refus et un oui.</p>\n<blockquote><p>« Je me révolte, donc nous sommes. »</p><p>Albert Camus, <em>L’Homme révolté</em></p></blockquote>\n<p>Cette révolte n’est pas solitaire. Elle relie les hommes entre eux. Dans <em>La Peste</em>, le docteur Rieux ne combat pas l’épidémie au nom d’une grande cause. Il soigne parce que c’est son métier et que des gens souffrent. Pour Camus, l’héroïsme ressemble à cela : faire correctement ce qu’on a à faire, à côté des autres, sans attendre de récompense.</p>\n<h2>Ce que Camus peut changer dans ta vie</h2>\n<p>Prends ce lundi où tout te paraît vide. Camus ne te dirait pas de chercher un sens caché à ton travail, ni de tout plaquer. Il te dirait de regarder la situation en face, puis de choisir comment l’habiter. Le même trajet peut devenir le moment où tu lis, le même travail celui où tu aides vraiment quelqu’un. Le sens ne tombe pas du ciel, il se fabrique dans la manière de faire.</p>\n<p>Pense aussi à quelqu’un qui perd un proche ou traverse une maladie. Aucune explication ne rendra la chose juste. Camus offre une autre ressource que l’explication : continuer à aimer la vie malgré tout, à goûter le soleil, la mer, l’amitié, sans attendre que le monde se justifie. C’est ce qu’il appelle la mesure, une manière d’être fidèle à la vie sans lui demander plus qu’elle ne peut donner.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Une ville ordinaire où chacun reprend son travail, un jour de plus. Fichier suggéré : assets/img/philosophe-camus-fig3.webp</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’absurde naît d’un désaccord.</strong> Nous cherchons du sens, et le monde reste silencieux.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Il faut imaginer Sisyphe heureux.</strong> La lucidité et l’effort assumé valent mieux que la fuite ou l’illusion.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La révolte crée des valeurs.</strong> Dire non à l’injustice, c’est affirmer ce qui compte, avec les autres.</p>"
PERSON_JSONLD_CAMUS = "\n<script type=\"application/ld+json\">\n" + "{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Person\",\n  \"name\": \"Albert Camus\",\n  \"description\": \"Écrivain et philosophe français (1913 - 1960), auteur du Mythe de Sisyphe, de L’Étranger et de L’Homme révolté, prix Nobel de littérature en 1957.\",\n  \"birthDate\": \"1913\",\n  \"deathDate\": \"1960\"\n}" + "\n</script>"
philosophe_camus_html = real_article_page(
    slug="camus",
    title="Albert Camus : la philosophie de l’absurde et de la révolte",
    chapo="Albert Camus part d’un constat sans illusion : le monde ne répond pas à notre besoin de sens. Plutôt que de désespérer ou de se réfugier dans une croyance, il propose de vivre ce désaccord à fond, avec lucidité, révolte et mesure.",
    ref="Philosophe",
    description="Albert Camus et sa philosophie expliqués simplement : l’absurde, Sisyphe heureux, la révolte, et ce que sa pensée change dans ta façon de vivre.",
    cover_path="assets/img/philosophe-camus-cover.webp",
    cover_credit="Baie méditerranéenne, voiliers et tour au soleil",
    tags=[("philosophes.html", "Philosophes")],
    body_html=PHILOSOPHE_CAMUS_BODY,
    word_count=805,
    date_published="9999-12-31",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_CAMUS,
    related=[
        ("essais/le-sens.html", "prolonge la question que Camus pose au point de départ : que faire quand la vie ne donne pas de sens tout fait."),
        ("philosophes/sartre.html", "présente l’autre grande figure de l’époque, proche de Camus puis en désaccord avec lui."),
        ("essais/le-courage.html", "éclaire le courage de continuer sans garantie, au cœur de la révolte camusienne."),
    ],
)
_PILIER_PHILOSOPHE_CAMUS = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "philosophes", "subtopic": "Camus", "date": "9999-12-31",
    "href": "philosophes/camus.html", "title": "Camus",
    "chapo": "Vivre pleinement dans un monde qui ne répond pas",
    "img": "assets/img/philosophe-camus-cover.webp", "html": philosophe_camus_html,
}
PILIER_PAGES.append(_PILIER_PHILOSOPHE_CAMUS)
_register_pilier_page(_PILIER_PHILOSOPHE_CAMUS)

PHILOSOPHE_NIETZSCHE_BODY = "<p>Tu as peut-être déjà eu cette impression : suivre une vie qui n’est pas vraiment la tienne. Les études qu’on attendait de toi, le métier qui rassure, les opinions de ton milieu. Rien de tout cela n’est faux, mais rien n’a été vraiment choisi. Friedrich Nietzsche a consacré son œuvre à cette question : comment vivre une vie à soi quand les valeurs reçues ne tiennent plus ?</p>\n<p>Sa réponse dérange, parce qu’elle ne propose aucune règle de remplacement. Elle demande de créer ses propres valeurs. C’est exigeant, mais c’est aussi une forme de liberté rare.</p>\n<h2>Qui était Nietzsche ?</h2>\n<p>Friedrich Nietzsche naît en 1844 en Allemagne, fils de pasteur. Brillant, il devient professeur de philologie à Bâle à 24 ans. Malade, il quitte l’université dix ans plus tard et mène une vie d’errance entre la Suisse, l’Italie et la Côte d’Azur, en écrivant ses grands livres : <em>Le Gai Savoir</em>, <em>Ainsi parlait Zarathoustra</em>, <em>Par-delà bien et mal</em>. En 1889, il s’effondre à Turin et ne retrouve jamais la raison. Il meurt en 1900.</p>\n<p>Après sa mort, sa sœur a déformé son œuvre au profit d’idées nationalistes et antisémites qu’il méprisait. Il faut le lire dans ses propres textes, pas à travers cette récupération.</p>\n<h2>Dieu est mort : la fin des valeurs toutes faites</h2>\n<p>La formule la plus célèbre de Nietzsche, « Dieu est mort », n’est pas un cri de victoire. C’est un constat inquiet. Pendant des siècles, la religion a fourni aux Européens un sens et une morale. Cette base s’effrite, et Nietzsche craint ce qui vient après : le nihilisme, l’impression que plus rien n’a de valeur.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un temple ancien dont les colonnes se défont, et devant lui un jeune arbre qui pousse. Fichier suggéré : assets/img/philosophe-nietzsche-fig2.webp</p>\n<p>Pour lui, il n’y a que deux issues. Soit on s’installe dans ce vide, en se contentant d’un petit confort sans ambition. Soit on accepte de devenir créateur de valeurs. C’est cette seconde voie qu’il défend.</p>\n<h2>Deviens ce que tu es</h2>\n<p>Nietzsche reprend une formule du poète grec Pindare et en fait le cœur de sa pensée.</p>\n<blockquote><p>« Que dit ta conscience ? Tu dois devenir celui que tu es. »</p><p>Friedrich Nietzsche, <em>Le Gai Savoir</em>, § 270</p></blockquote>\n<p>Devenir ce que l’on est ne veut pas dire découvrir une identité cachée, déjà toute prête. Cela veut dire donner forme à ce qu’on porte en soi, comme un sculpteur dégage une statue du bloc de pierre. On ne se trouve pas, on se construit, en choisissant ce qu’on cultive et ce qu’on laisse tomber.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un sculpteur qui dégage une forme de la pierre. Fichier suggéré : assets/img/philosophe-nietzsche-fig3.webp</p>\n<p>Pense à quelqu’un qui a toujours voulu écrire, ou monter un projet, et qui repousse depuis dix ans parce que « ce n’est pas raisonnable ». Nietzsche ne lui dirait pas d’être déraisonnable. Il lui demanderait : de qui vient cette raison ? De toi, ou de la peur de décevoir ?</p>\n<h2>La volonté de puissance, ce n’est pas dominer les autres</h2>\n<p>La « volonté de puissance » est souvent mal comprise. Nietzsche ne parle pas d’écraser autrui. Il parle de la force qui pousse tout ce qui vit à grandir, à se dépasser, à s’affirmer. Un arbre qui pousse vers la lumière exprime une volonté de puissance. Un artiste qui reprend son œuvre jusqu’à la rendre juste aussi.</p>\n<p>Cette idée change la façon de voir les difficultés. Une épreuve n’est pas seulement un obstacle, c’est une occasion de devenir plus fort.</p>\n<blockquote><p>« Ce qui ne me fait pas mourir me rend plus fort. »</p><p>Friedrich Nietzsche, <em>Crépuscule des idoles</em></p></blockquote>\n<p>La formule a été répétée jusqu’à devenir un slogan. Chez Nietzsche, elle n’est pas une promesse que tout finira bien. C’est une manière de transformer ce qui arrive en matière pour grandir.</p>\n<h2>Ce que Nietzsche peut changer dans ta vie</h2>\n<p>Commence par repérer une valeur que tu suis sans l’avoir choisie. « Il faut avoir un CDI à trente ans. » « Il faut être raisonnable. » Demande-toi si elle te fait grandir ou si elle te rassure seulement. Nietzsche n’interdit pas de la garder, mais il veut qu’elle devienne vraiment la tienne.</p>\n<p>Ensuite, regarde tes épreuves autrement. Un échec, une rupture, un projet raté ne disent pas ce que tu vaux. Ils te donnent de quoi te construire, à condition de ne pas les fuir. C’est ce que Nietzsche appelle l’<a href=\"../concepts/amor-fati.html\">amor fati</a> : aimer jusqu’à ce qui t’a fait mal, parce que cela fait partie de qui tu deviens.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Sur un sentier de montagne, un marcheur seul avance vers les sommets. Fichier suggéré : assets/img/philosophe-nietzsche-fig1.webp</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La mort de Dieu est un défi.</strong> Quand les valeurs reçues s’effondrent, il faut en créer de nouvelles plutôt que sombrer dans le vide.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Deviens ce que tu es.</strong> On ne se découvre pas tout fait, on se construit en choisissant ce qu’on cultive.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La volonté de puissance est une force de croissance.</strong> Elle pousse à se dépasser, pas à dominer les autres.</p>"
PERSON_JSONLD_NIETZSCHE = "\n<script type=\"application/ld+json\">\n" + "{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Person\",\n  \"name\": \"Friedrich Nietzsche\",\n  \"description\": \"Philosophe allemand (1844 - 1900), auteur de Ainsi parlait Zarathoustra, du Gai Savoir et de Par-delà bien et mal.\",\n  \"birthDate\": \"1844\",\n  \"deathDate\": \"1900\"\n}" + "\n</script>"
philosophe_nietzsche_html = real_article_page(
    slug="nietzsche",
    title="Nietzsche : sa philosophie expliquée simplement",
    chapo="Nietzsche est souvent réduit à quelques formules choc. Derrière elles se trouve une question très concrète : comment vivre une vie à soi, quand les valeurs reçues ne tiennent plus ? Sa réponse est exigeante, mais elle parle à quiconque veut cesser de vivre par habitude.",
    ref="Philosophe",
    description="Nietzsche expliqué simplement : la mort de Dieu, deviens ce que tu es, l’amor fati et la volonté de puissance, appliqués à ta vie de tous les jours.",
    cover_path="assets/img/philosophe-nietzsche-cover.webp",
    cover_credit="Paysage boisé au pied de pics rocheux",
    tags=[("philosophes.html", "Philosophes")],
    body_html=PHILOSOPHE_NIETZSCHE_BODY,
    word_count=786,
    date_published="9999-12-31",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_NIETZSCHE,
    related=[
        ("concepts/amor-fati.html", "développe l’idée nietzschéenne d’aimer son destin, qu’on ne fait qu’effleurer ici."),
        ("mouvements/nihilisme.html", "explique le vide que Nietzsche voyait venir après l’effondrement des anciennes valeurs."),
        ("essais/le-courage.html", "prolonge l’exigence de Nietzsche : oser devenir soi-même."),
    ],
)
_PILIER_PHILOSOPHE_NIETZSCHE = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "philosophes", "subtopic": "Nietzsche", "date": "9999-12-31",
    "href": "philosophes/nietzsche.html", "title": "Nietzsche",
    "chapo": "Devenir qui l’on est, sans morale toute faite",
    "img": "assets/img/philosophe-nietzsche-cover.webp", "html": philosophe_nietzsche_html,
}
PILIER_PAGES.append(_PILIER_PHILOSOPHE_NIETZSCHE)
_register_pilier_page(_PILIER_PHILOSOPHE_NIETZSCHE)

PHILOSOPHE_SOCRATE_BODY = "<p>Tu as sûrement déjà défendu une idée avec assurance, avant de réaliser, au détour d’une question, que tu ne savais pas vraiment pourquoi tu la pensais. Ce moment un peu gênant, Socrate en avait fait une méthode. Pour lui, la sagesse commence exactement là : quand on découvre qu’on ne sait pas ce qu’on croyait savoir.</p>\n<p>Socrate n’a laissé aucun écrit. On le connaît surtout par les dialogues de son élève Platon. Mais sa manière de vivre et de mourir a fait de lui la figure fondatrice de la philosophie.</p>\n<h2>Qui était Socrate ?</h2>\n<p>Socrate vit à Athènes au Ve siècle avant notre ère. Fils d’un sculpteur et d’une sage-femme, il passe ses journées sur l’agora, la place publique, à discuter avec tous ceux qu’il croise : artisans, politiciens, jeunes gens. Il ne fait pas payer ses leçons et se dit ignorant. En 399 avant notre ère, il est accusé de corrompre la jeunesse et de ne pas honorer les dieux de la cité. Il est condamné à mort.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Sur l’agora d’Athènes, Socrate interroge un jeune homme au milieu des passants. Fichier suggéré : assets/img/philosophe-socrate-fig1.webp</p>\n<h2>Ce que je ne sais pas, je ne crois pas le savoir</h2>\n<p>Un jour, raconte Platon, l’oracle de Delphes affirme que personne n’est plus sage que Socrate. Étonné, Socrate va interroger ceux qui passent pour savants. Il découvre qu’ils croient tous savoir des choses qu’ils ignorent. Lui, au moins, sait qu’il ne sait pas. C’est là sa seule supériorité.</p>\n<p>On résume souvent cela par « je sais que je ne sais rien ». La formule n’est pas de Socrate mot pour mot, mais elle traduit bien l’esprit de la scène. Il ne s’agit pas de douter de tout, mais de distinguer ce qu’on sait vraiment de ce qu’on répète.</p>\n<h2>La maïeutique : faire accoucher les esprits</h2>\n<p>Socrate comparait son travail à celui de sa mère, sage-femme. Il ne transmet pas de savoir tout fait. Il pose des questions qui aident l’autre à faire naître ses propres idées, et à voir celles qui ne tiennent pas. On appelle cette méthode la maïeutique, de l’art de faire accoucher.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Une sage-femme tend un nouveau-né, image de la maïeutique. Fichier suggéré : assets/img/philosophe-socrate-fig3.webp</p>\n<p>Concrètement, Socrate demande des définitions. Qu’est-ce que le courage ? Un général répond : ne pas fuir au combat. Socrate lui rappelle qu’une retraite peut être courageuse. La définition s’effondre, et la discussion repart plus loin. On ne trouve pas toujours la réponse, mais on sort de la conversation moins sûr de ses certitudes, et plus près de la vérité.</p>\n<h2>Une vie sans examen ne vaut pas d’être vécue</h2>\n<p>Lors de son procès, Socrate refuse de renoncer à philosopher pour sauver sa vie.</p>\n<blockquote><p>« Une vie sans examen ne vaut pas la peine d’être vécue. »</p><p>Platon, <em>Apologie de Socrate</em>, 38a</p></blockquote>\n<p>Condamné, il attend la mort en prison. Ses amis organisent son évasion. Il refuse : il a vécu toute sa vie sous les lois d’Athènes, il ne les fuira pas au moment où elles le frappent. Il boit la ciguë, entouré de ses amis, en continuant à parler de l’âme. Ce refus de fuir est peut-être sa leçon la plus forte : être cohérent jusqu’au bout entre ce qu’on pense et ce qu’on fait.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Dans sa prison, Socrate refuse de s’enfuir malgré la porte ouverte. Fichier suggéré : assets/img/philosophe-socrate-fig2.webp</p>\n<h2>Ce que Socrate peut changer dans ta vie</h2>\n<p>Essaie la méthode socratique sur une de tes certitudes. Tu penses qu’il faut gagner beaucoup d’argent pour être heureux ? Demande-toi ce que tu entends par heureux, puis cherche un exemple qui contredit ton idée. Tu ne changeras peut-être pas d’avis, mais tu sauras pourquoi tu le penses. C’est déjà une forme de liberté.</p>\n<p>Fais de même dans une dispute. Au lieu de répéter ton point de vue plus fort, pose une vraie question à l’autre : qu’est-ce que tu veux dire exactement ? Bien souvent, le désaccord se déplace, et parfois il disparaît. Socrate nous apprend que bien interroger vaut mieux que vouloir avoir raison.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Savoir qu’on ne sait pas est le début de la sagesse.</strong> Il faut distinguer ce qu’on sait vraiment de ce qu’on répète.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La maïeutique fait naître les idées.</strong> De bonnes questions valent mieux que des réponses toutes faites.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Vivre ce qu’on pense.</strong> Socrate a préféré mourir que trahir sa manière de vivre.</p>"
PERSON_JSONLD_SOCRATE = "\n<script type=\"application/ld+json\">\n" + "{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Person\",\n  \"name\": \"Socrate\",\n  \"description\": \"Philosophe grec d’Athènes (vers 470 - 399 av. J.-C.), maître de Platon, connu par les dialogues de ses disciples.\"\n}" + "\n</script>"
philosophe_socrate_html = real_article_page(
    slug="socrate",
    title="Socrate : sa philosophie et ce qu’elle t’apprend aujourd’hui",
    chapo="Socrate n’a rien écrit, et pourtant toute la philosophie occidentale part de lui. Sa méthode tient en peu de choses : poser des questions, reconnaître ce qu’on ignore, et vivre en accord avec ce qu’on pense, jusqu’au bout.",
    ref="Philosophe",
    description="Socrate expliqué simplement : « connais-toi toi-même », savoir qu’on ne sait rien, la maïeutique et sa mort, et ce que sa philosophie t’apprend aujourd’hui.",
    cover_path="assets/img/philosophe-socrate-cover.webp",
    cover_credit="Ruines antiques au-dessus d’une plaine au couchant",
    tags=[("philosophes.html", "Philosophes")],
    body_html=PHILOSOPHE_SOCRATE_BODY,
    word_count=682,
    date_published="9999-12-31",
    section="philosophes",
    extra_jsonld_blocks=PERSON_JSONLD_SOCRATE,
    related=[
        ("essais/la-verite.html", "prolonge la quête de vérité que Socrate menait par ses questions."),
        ("essais/le-courage.html", "éclaire le courage de rester fidèle à ses idées, que Socrate a poussé jusqu’à la mort."),
        ("essais/la-lucidite.html", "rejoint l’exigence socratique de ne pas se mentir sur ce que l’on sait."),
    ],
)
_PILIER_PHILOSOPHE_SOCRATE = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "philosophes", "subtopic": "Socrate", "date": "9999-12-31",
    "href": "philosophes/socrate.html", "title": "Socrate",
    "chapo": "Savoir qu’on ne sait pas, et ne pas fuir",
    "img": "assets/img/philosophe-socrate-cover.webp", "html": philosophe_socrate_html,
}
PILIER_PAGES.append(_PILIER_PHILOSOPHE_SOCRATE)
_register_pilier_page(_PILIER_PHILOSOPHE_SOCRATE)

CONCEPT_EUDAIMONIA_BODY = "<p>Si on te demande si tu es heureux, tu réponds sans doute en pensant à ta semaine : bonne ou mauvaise humeur, moments agréables ou non. Les Grecs posaient la question autrement. Pour Aristote, le bonheur, qu’ils appelaient eudaimonia, ne se mesure pas à ce qu’on ressent sur le moment, mais à la manière dont on vit sa vie entière. Être heureux, c’est s’épanouir, pas seulement se sentir bien.</p>\n<p>Cette différence a l’air d’une nuance. Elle change pourtant ce qu’on cherche quand on cherche le bonheur.</p>\n<h2>Que veut dire eudaimonia ?</h2>\n<p>Le mot grec <em>eudaimonia</em> associe <em>eu</em>, « bien », et <em>daimon</em>, une sorte d’esprit ou de destin. On le traduit par bonheur, mais aussi par épanouissement ou vie réussie. Pour Aristote, au IVe siècle avant notre ère, c’est le but ultime de toute vie humaine : tout ce que nous faisons, nous le faisons pour autre chose, sauf le bonheur, que nous voulons pour lui-même.</p>\n<p>Encore faut-il savoir en quoi il consiste. Le plaisir, l’argent, les honneurs ? Aristote répond non. Ce sont des moyens, ou des choses fragiles qui dépendent des autres.</p>\n<h2>Bien vivre, c’est développer ce qu’on a de meilleur</h2>\n<p>Pour Aristote, chaque chose a sa fonction propre. Un bon couteau coupe bien, un bon musicien joue bien. L’être humain, lui, a pour fonction de vivre selon la raison et les vertus : le courage, la justice, la générosité, la sagesse pratique. Être heureux, c’est exercer ces qualités pleinement, comme un artisan exerce son art.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un luthier qui façonne un instrument avec patience. Fichier suggéré : assets/img/concept-eudaimonia-fig2.webp</p>\n<p>C’est pourquoi l’eudaimonia n’est pas un état qu’on possède, mais une activité. On ne devient pas courageux en lisant sur le courage, mais en agissant courageusement, encore et encore. Les vertus s’acquièrent comme un instrument de musique : par l’exercice.</p>\n<h2>Une hirondelle ne fait pas le printemps</h2>\n<p>Aristote ajoute une précision qui va contre nos habitudes.</p>\n<blockquote><p>« Une hirondelle ne fait pas le printemps, ni non plus un seul jour : et ainsi la félicité et le bonheur ne sont pas davantage l’œuvre d’une seule journée, ni d’un bref espace de temps. »</p><p>Aristote, <em>Éthique à Nicomaque</em>, livre I</p></blockquote>\n<p>Une bonne journée ne fait pas une vie heureuse. Le bonheur se juge sur la durée, sur la forme que prend une existence. Cela allège un peu la pression : une mauvaise semaine ne te rend pas malheureux, et un moment d’euphorie ne suffit pas à te rendre heureux.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Une hirondelle seule dans un ciel encore froid, au-dessus d’un village. Fichier suggéré : assets/img/concept-eudaimonia-fig1.webp</p>\n<h2>Eudaimonia et plaisir : la différence</h2>\n<p>Prends deux soirées. Dans la première, tu enchaînes les épisodes d’une série, seul, jusqu’à deux heures du matin. C’est agréable sur le moment. Dans la seconde, tu prépares un repas pour des amis, tu discutes longtemps, tu aides l’un d’eux à réfléchir à une décision. C’est plus fatigant, peut-être moins confortable. Mais le lendemain, c’est la seconde qui te laisse le sentiment d’avoir vraiment vécu.</p>\n<p>Le plaisir n’est pas l’ennemi d’Aristote. Il accompagne naturellement une activité réussie. Mais il ne suffit pas à faire une vie heureuse. L’eudaimonia demande quelque chose de plus : que ce que tu fais engage ce que tu as de meilleur, et te relie aux autres. Aristote insiste beaucoup sur l’amitié, sans laquelle, dit-il, personne ne voudrait vivre.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Des amis rassemblés autour d’une table, une soirée simple. Fichier suggéré : assets/img/concept-eudaimonia-fig3.webp</p>\n<h2>Viser l’eudaimonia au quotidien</h2>\n<p>Trois questions peuvent servir de boussole. Est-ce que ce que je fais développe une qualité que j’estime, comme la patience, le courage ou la générosité ? Est-ce que je le fais bien, ou à moitié ? Et est-ce que cela me relie aux autres ? Une journée qui coche ces trois cases n’est pas toujours agréable, mais elle va dans le sens d’une vie épanouie.</p>\n<p>Inutile de tout révolutionner. Aristote croit aux habitudes. Choisis une qualité à exercer cette semaine, dans un domaine précis. Le bonheur, pour lui, se construit comme le reste : par la répétition de bons gestes.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’eudaimonia est un épanouissement.</strong> Être heureux, c’est développer pleinement ce qu’on a de meilleur.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le bonheur se juge sur la durée.</strong> Une hirondelle ne fait pas le printemps, ni une bonne journée une vie heureuse.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le plaisir ne suffit pas.</strong> Il accompagne une vie réussie, mais ne la remplace pas.</p>"
concept_eudaimonia_html = real_article_page(
    slug="eudaimonia",
    title="Eudaimonia : le bonheur selon Aristote, défini simplement",
    chapo="Eudaimonia est le mot grec qu’on traduit souvent par bonheur. Mais chez Aristote, il désigne moins une émotion agréable qu’une vie réussie : le fait de développer pleinement ce qu’on a de meilleur, jour après jour.",
    ref="Concept",
    description="Eudaimonia : définition simple du bonheur selon Aristote, la différence avec le plaisir, et comment viser une vie épanouie au quotidien.",
    cover_path="assets/img/concept-eudaimonia-cover.webp",
    cover_credit="Maison au bord d’un lac, promeneurs au repos dans les fleurs",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_EUDAIMONIA_BODY,
    word_count=687,
    date_published="9999-12-31",
    section="concepts",
    related=[
        ("essais/le-bonheur.html", "développe la question du bonheur sous l’angle d’Intracogito."),
        ("comparatifs/epicurisme-vs-hedonisme.html", "montre une autre façon antique de penser la vie heureuse, centrée sur le plaisir bien compris."),
        ("concepts/ascese.html", "prolonge l’idée d’entraînement : les vertus se forgent par l’exercice."),
    ],
)
_PILIER_CONCEPT_EUDAIMONIA = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "concepts", "date": "9999-12-31",
    "href": "concepts/eudaimonia.html", "title": "Eudaimonia",
    "chapo": "Le bonheur comme épanouissement, pas comme plaisir",
    "img": "assets/img/concept-eudaimonia-cover.webp", "html": concept_eudaimonia_html,
}
PILIER_PAGES.append(_PILIER_CONCEPT_EUDAIMONIA)
_register_pilier_page(_PILIER_CONCEPT_EUDAIMONIA)

CONCEPT_EPOCHE_BODY = "<p>Un message arrive. Ton collègue répond sèchement à ta proposition. En quelques secondes, ton esprit a tout décidé : il ne t’apprécie pas, il veut te faire passer pour incompétent, la journée est fichue. Tu n’as pourtant qu’une seule phrase sous les yeux. Les philosophes sceptiques de l’Antiquité avaient un mot pour l’attitude inverse : l’épochè, la suspension du jugement.</p>\n<p>Suspendre son jugement, ce n’est pas ne rien penser. C’est s’abstenir de conclure tant qu’on n’a pas de raison suffisante. Et pour les sceptiques, c’était le chemin le plus sûr vers la paix intérieure.</p>\n<h2>Que veut dire épochè ?</h2>\n<p>Le mot grec <em>épochè</em> signifie « arrêt » ou « suspension ». Il vient de l’école sceptique fondée par Pyrrhon d’Élis, au IVe siècle avant notre ère, et que l’on connaît surtout par les écrits de Sextus Empiricus, plusieurs siècles plus tard. Le principe est simple : pour presque toute affirmation, on peut trouver un argument contraire d’égale force. Faute de pouvoir trancher, le sceptique suspend son jugement.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Une balance parfaitement en équilibre, deux plateaux chargés d’arguments. Fichier suggéré : assets/img/concept-epoche-fig1.webp</p>\n<p>Cela ne l’empêche pas de vivre. Il mange quand il a faim, suit les usages de sa cité, exerce un métier. Il se fie aux apparences pour agir, sans prétendre savoir ce que sont les choses au fond.</p>\n<h2>De la suspension à la tranquillité</h2>\n<p>Le plus surprenant chez les sceptiques, c’est ce qu’ils promettent. Sextus Empiricus raconte que le sceptique cherchait d’abord la vérité pour être tranquille. N’arrivant pas à trancher, il a suspendu son jugement, et la tranquillité est venue d’elle-même, comme une ombre suit un corps. Les Grecs l’appelaient ataraxie, l’absence de trouble.</p>\n<p>L’idée est profonde. Une bonne part de notre agitation vient moins des faits que des conclusions que nous en tirons. Le message sec de ton collègue n’est qu’un message. C’est l’histoire que tu te racontes autour qui gâche ta journée. Suspendre ce récit, c’est retirer une grande partie de la douleur.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Quelqu’un pose son téléphone retourné sur la table, une tasse à côté. Fichier suggéré : assets/img/concept-epoche-fig3.webp</p>\n<h2>Que sais-je ?</h2>\n<p>Au XVIe siècle, Montaigne reprend l’esprit sceptique et en fait sa devise.</p>\n<blockquote><p>« Que sais-je ? »</p><p>Montaigne, <em>Essais</em>, livre II, chapitre 12</p></blockquote>\n<p>Ce n’est pas une question de découragement. C’est une manière de rester ouvert, curieux, prêt à réviser son avis. Montaigne observe combien nos certitudes changent selon les pays, les époques et les humeurs. Il en tire une leçon de modestie, et une grande liberté d’esprit.</p>\n<h2>Suspendre son jugement au quotidien</h2>\n<p>Revenons au message du collègue. Suspendre son jugement, c’est se dire : je ne sais pas encore pourquoi il a répondu ainsi. Peut-être est-il pressé, fatigué, ou contrarié par autre chose. Au lieu de réagir dans la minute, tu poses le téléphone et tu attends d’en savoir plus. Souvent, une conversation de deux minutes suffit à dissiper le malentendu.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un voyageur qui s’arrête au milieu d’un pont dans la brume, sans choisir de rive. Fichier suggéré : assets/img/concept-epoche-fig2.webp</p>\n<p>Même chose face à une information choquante sur les réseaux. Avant de la partager ou de t’indigner, demande-toi ce que tu sais vraiment. Qui l’affirme ? Avec quelles preuves ? Est-ce que tu manques d’éléments pour conclure ? Ne pas avoir d’avis tout de suite n’est pas une faiblesse. C’est souvent la position la plus honnête.</p>\n<p>Attention toutefois à ne pas en faire une excuse pour ne jamais décider. L’épochè vaut pour les jugements, pas pour les actions urgentes. Tu peux suspendre ton avis sur les intentions de quelqu’un tout en agissant prudemment. C’est ce que faisaient les sceptiques : douter beaucoup, vivre quand même.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’épochè est la suspension du jugement.</strong> On s’abstient de conclure tant qu’on n’a pas de raison suffisante.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Elle mène à la tranquillité.</strong> Une grande part de nos troubles vient des conclusions hâtives, pas des faits.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Douter n’empêche pas d’agir.</strong> On peut suspendre son avis et vivre prudemment en attendant d’en savoir plus.</p>"
concept_epoche_html = real_article_page(
    slug="epoche",
    title="Épochè : suspendre son jugement, définition et usage",
    chapo="L’épochè est un mot grec qui désigne la suspension du jugement. Les sceptiques antiques en faisaient le chemin vers la tranquillité de l’esprit. Aujourd’hui, savoir ne pas conclure trop vite reste une compétence rare et précieuse.",
    ref="Concept",
    description="Épochè : définition simple de la suspension du jugement chez les sceptiques grecs, et comment suspendre son jugement au quotidien pour gagner en sérénité.",
    cover_path="assets/img/concept-epoche-cover.webp",
    cover_credit="Pêcheurs sur un ponton, lac au soleil couchant",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_EPOCHE_BODY,
    word_count=611,
    date_published="9999-12-31",
    section="concepts",
    related=[
        ("essais/le-doute.html", "prolonge l’épochè : le doute comme outil plutôt que comme faiblesse."),
        ("essais/la-lucidite.html", "rejoint l’idée de reconnaître qu’on n’a pas encore les informations pour conclure."),
        ("concepts/detachement.html", "propose une autre manière de desserrer l’emprise de nos pensées."),
    ],
)
_PILIER_CONCEPT_EPOCHE = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "concepts", "date": "9999-12-31",
    "href": "concepts/epoche.html", "title": "Épochè",
    "chapo": "L’art de suspendre son jugement pour gagner en paix",
    "img": "assets/img/concept-epoche-cover.webp", "html": concept_epoche_html,
}
PILIER_PAGES.append(_PILIER_CONCEPT_EPOCHE)
_register_pilier_page(_PILIER_CONCEPT_EPOCHE)

CONCEPT_SURHOMME_BODY = "<p>Le mot fait sourire, ou inquiète. Surhomme évoque un héros en cape, ou pire, les délires racistes qui ont récupéré Nietzsche au XXe siècle. Rien de cela ne correspond à ce qu’il voulait dire. Le surhomme, chez Nietzsche, désigne une direction plutôt qu’un être : celle de quelqu’un qui cesse de vivre selon des valeurs héritées et devient créateur de sa propre vie.</p>\n<p>Mieux le comprendre permet de garder ce que l’idée a de fort, sans ses contresens.</p>\n<h2>D’où vient l’idée du surhomme ?</h2>\n<p>Le surhomme apparaît dans <em>Ainsi parlait Zarathoustra</em>, que Nietzsche publie entre 1883 et 1885. Son héros, Zarathoustra, descend de sa montagne pour annoncer aux hommes une nouvelle idée. Dans le prologue, il voit un funambule traverser une place sur une corde, et s’en sert comme d’une image.</p>\n<blockquote><p>« L’homme est une corde tendue entre la bête et le surhomme, une corde sur un abîme. »</p><p>Friedrich Nietzsche, <em>Ainsi parlait Zarathoustra</em>, prologue</p></blockquote>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un funambule sur une corde tendue au-dessus d’un précipice. Fichier suggéré : assets/img/concept-surhomme-fig1.webp</p>\n<p>L’homme n’est donc pas un point d’arrivée, mais un passage. Ce qu’il a de grand, dit Zarathoustra, c’est d’être un pont et non un but.</p>\n<h2>Ce que le surhomme n’est pas</h2>\n<p>Le surhomme n’est pas un être biologiquement supérieur. Nietzsche détestait le nationalisme allemand et l’antisémitisme de son époque. C’est sa sœur, après sa mort, qui a tordu ses textes pour les rapprocher de ces idées, que le nazisme a ensuite reprises. Le surhomme n’est pas non plus quelqu’un qui domine les autres par la force. Le dépassement dont parle Nietzsche est d’abord un dépassement de soi.</p>\n<h2>Ce qu’il est : un créateur de valeurs</h2>\n<p>Pour comprendre le surhomme, il faut partir de la mort de Dieu. Quand les anciennes valeurs perdent leur force, deux attitudes sont possibles. Le « dernier homme », que Zarathoustra décrit avec mépris, se contente d’un petit confort tranquille, sans grande ambition. Le surhomme, lui, accepte de créer ses propres valeurs et de les vivre pleinement.</p>\n<p>Nietzsche décrit ce chemin par trois métamorphoses. L’esprit devient d’abord chameau, qui porte les devoirs qu’on lui impose. Puis lion, qui dit non à ces devoirs. Enfin enfant, qui dit oui et invente un monde nouveau, comme un jeu. Le surhomme ressemble à cet enfant : libre, créateur, sans ressentiment.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un enfant joue avec des blocs et invente un monde. Fichier suggéré : assets/img/concept-surhomme-fig2.webp</p>\n<h2>Se dépasser soi-même, concrètement</h2>\n<p>Pense à quelqu’un qui a quitté un métier choisi par ses parents pour devenir artisan, cuisinier ou enseignant. Il a d’abord porté les attentes des autres, puis il a dit non, puis il a construit autre chose, avec ses propres critères de réussite. Il n’est pas devenu un surhomme, personne ne l’est. Mais il a fait un pas dans cette direction.</p>\n<p>Le surhomme est un horizon, pas une étape qu’on atteint. Chaque fois qu’on croit être arrivé, une nouvelle crête apparaît. C’est cette dynamique qui compte : ne jamais s’installer dans ce qu’on est devenu, continuer à se dépasser. Nietzsche relie d’ailleurs cette idée à l’<a href=\"../concepts/amor-fati.html\">amor fati</a> : vouloir sa vie telle qu’elle est, au point d’accepter de la revivre éternellement.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un randonneur dépasse un sommet et découvre d’autres crêtes plus loin. Fichier suggéré : assets/img/concept-surhomme-fig3.webp</p>\n<h2>Un idéal exigeant, à manier avec prudence</h2>\n<p>L’idée a ses limites. Prise trop au sérieux, elle peut nourrir l’orgueil ou le mépris des autres, que Nietzsche lui-même affichait parfois. Il vaut mieux la garder comme une question que comme une identité : qu’est-ce que je répète par habitude, et que je pourrais choisir vraiment ? Où est-ce que je m’installe dans le confort du dernier homme ? Posées sans mépris, ces questions font avancer.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le surhomme est une direction, pas un être supérieur.</strong> Il désigne celui qui crée ses propres valeurs.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le dépassement est d’abord un dépassement de soi.</strong> Rien à voir avec la domination des autres.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’homme est un pont, pas un but.</strong> On ne devient jamais surhomme, on avance dans cette direction.</p>"
concept_surhomme_html = real_article_page(
    slug="surhomme",
    title="Le surhomme de Nietzsche : définition et vrai sens",
    chapo="Le surhomme est l’une des idées les plus célèbres et les plus mal comprises de Nietzsche. Il ne s’agit ni d’un héros de bande dessinée, ni d’une race supérieure, mais d’un idéal : celui qui crée ses propres valeurs et ne cesse de se dépasser.",
    ref="Concept",
    description="Le surhomme de Nietzsche expliqué simplement : ce qu’il est vraiment, les contresens à éviter, et ce que cette idée peut t’apprendre aujourd’hui.",
    cover_path="assets/img/concept-surhomme-cover.webp",
    cover_credit="Volcan enneigé dominant une vaste vallée",
    tags=[("concepts.html", "Concepts")],
    body_html=CONCEPT_SURHOMME_BODY,
    word_count=623,
    date_published="9999-12-31",
    section="concepts",
    related=[
        ("concepts/amor-fati.html", "présente l’autre grande idée de Nietzsche, aimer son destin, que le surhomme incarne."),
        ("mouvements/nihilisme.html", "explique le vide de sens auquel le surhomme est censé répondre."),
        ("essais/levolution-personnelle.html", "rejoint l’idée de se dépasser jour après jour."),
    ],
)
_PILIER_CONCEPT_SURHOMME = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "concepts", "date": "9999-12-31",
    "href": "concepts/surhomme.html", "title": "Surhomme",
    "chapo": "Se dépasser soi-même, pas dominer les autres",
    "img": "assets/img/concept-surhomme-cover.webp", "html": concept_surhomme_html,
}
PILIER_PAGES.append(_PILIER_CONCEPT_SURHOMME)
_register_pilier_page(_PILIER_CONCEPT_SURHOMME)

COMPARATIF_ATARAXIE_VS_APATHIE_BODY = "<p>Quand on dit de quelqu’un qu’il est apathique, ce n’est pas un compliment. On pense à une personne éteinte, sans énergie, indifférente à tout. Pourtant, pour les stoïciens, l’apatheia était un idéal de sagesse. Et à côté, les épicuriens défendaient l’ataraxie, la tranquillité de l’âme. Ces deux mots grecs parlent de paix intérieure, mais ils ne disent pas la même chose, et aucun ne signifie ne plus rien ressentir.</p>\n<h2>Ce qui les rapproche</h2>\n<p>Ataraxie et apathie naissent à la même époque, dans la Grèce du IIIe siècle avant notre ère, chez deux écoles rivales qui cherchent la même chose : une vie heureuse, à l’abri des tourments inutiles. Toutes deux partent d’un constat commun. Ce qui nous fait souffrir, ce n’est pas seulement ce qui arrive, mais la manière dont nous le vivons : nos peurs, nos désirs excessifs, nos jugements.</p>\n<p>Les deux idéaux visent donc un esprit qui ne se laisse plus balloter. La différence est dans le chemin, et dans le type de calme recherché.</p>\n<h2>L’ataraxie : l’absence de trouble, chez Épicure</h2>\n<p>Pour Épicure, le bonheur est un plaisir, mais pas celui qu’on imagine.</p>\n<blockquote><p>« Quand nous disons que le plaisir est le but, nous entendons l’absence de douleur pour le corps et de trouble pour l’âme. »</p><p>Épicure, <em>Lettre à Ménécée</em></p></blockquote>\n<p>L’ataraxie, c’est cet état d’un esprit qui n’est plus agité. On l’atteint en limitant ses désirs à ceux qui sont naturels et nécessaires, en ne craignant plus la mort ni les dieux, et en vivant entouré d’amis. Le sage épicurien se retire volontiers de la vie publique, dans un jardin, pour préserver ce calme.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un lac parfaitement calme au matin, dans un jardin clos. Fichier suggéré : assets/img/comparatif-ataraxie-vs-apathie-fig1.webp</p>\n<h2>L’apathie : la maîtrise des passions, chez les stoïciens</h2>\n<p>Pour les stoïciens, le mot <em>apatheia</em> désigne l’absence de passions, au sens grec du terme : les émotions excessives qui nous submergent, comme la colère, la peur panique ou l’envie. Le sage stoïcien n’est pas insensible. Il ressent de la joie, de la bienveillance, de la prudence, ce que les stoïciens appelaient des émotions saines. Mais il n’est plus emporté par des jugements faux.</p>\n<p>Surtout, l’apathie stoïcienne n’est pas un retrait. Marc Aurèle gouverne un empire, Sénèque conseille un empereur, Épictète enseigne. Le stoïcien reste dans le monde, à sa place, et y agit avec fermeté. Son calme est celui du pilote qui tient la barre dans la tempête.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un pilote tient la barre d’un navire au milieu d’une mer agitée. Fichier suggéré : assets/img/comparatif-ataraxie-vs-apathie-fig2.webp</p>\n<h2>La vraie différence : se protéger ou se tenir droit</h2>\n<p>On peut résumer ainsi. L’ataraxie cherche le calme en éloignant les causes de trouble : moins de désirs, moins d’exposition, plus d’amitié et de simplicité. L’apathie cherche le calme en changeant son rapport aux causes de trouble : on reste exposé, mais on ne se laisse plus emporter.</p>\n<p>Imagine une période très chargée au travail. L’épicurien se demandera ce qu’il peut retirer : refuser un projet, réduire ses ambitions, protéger ses soirées. Le stoïcien se demandera comment faire face : distinguer ce qui dépend de lui, agir au mieux, accepter le reste sans se mettre en colère. Les deux approches sont sages, elles répondent juste à des situations différentes.</p>\n<h2>Lequel choisir selon ta situation</h2>\n<p>Si tu t’épuises parce que tu en fais trop, parce que tu veux tout, tout de suite, l’ataraxie est sans doute la bonne piste. Elle invite à alléger, à revenir à l’essentiel, à cultiver un cercle d’amis proches.</p>\n<p>Si tu ne peux pas fuir la difficulté, parce que tu as des responsabilités ou que la situation s’impose à toi, l’apathie stoïcienne sera plus utile. Elle n’enlève pas l’orage, elle t’apprend à rester debout dedans.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Deux chemins : l’un vers un jardin abrité, l’autre vers une ville animée. Fichier suggéré : assets/img/comparatif-ataraxie-vs-apathie-fig3.webp</p>\n<p>Dans les deux cas, un contresens est à éviter : se couper de ses émotions. Ni Épicure ni les stoïciens ne recommandent l’indifférence. Ils veulent un esprit libre, pas un cœur vide.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’ataraxie est l’absence de trouble.</strong> Épicure l’atteint en limitant ses désirs et en se protégeant.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’apathie stoïcienne est la maîtrise des passions.</strong> On reste dans le monde, sans se laisser emporter.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Aucune n’est de l’indifférence.</strong> Toutes deux visent un esprit libre, pas un cœur éteint.</p>"
comparatif_ataraxie_vs_apathie_html = real_article_page(
    slug="ataraxie-vs-apathie",
    title="Ataraxie et apathie : quelle différence ?",
    chapo="Ataraxie et apathie désignent toutes deux une forme de paix intérieure héritée des philosophes grecs. Mais elles ne visent pas la même chose, et aucune ne veut dire ne plus rien ressentir. Les distinguer aide à chercher le calme sans s’éteindre.",
    ref="Comparatif",
    description="Ataraxie et apathie : la différence entre l’idéal épicurien et l’idéal stoïcien, les contresens à éviter, et laquelle choisir pour trouver la paix intérieure.",
    cover_path="assets/img/comparatif-ataraxie-vs-apathie-cover.webp",
    cover_credit="Voilier dans la tempête au pied des falaises",
    tags=[("comparatifs.html", "Comparatifs")],
    body_html=COMPARATIF_ATARAXIE_VS_APATHIE_BODY,
    word_count=666,
    date_published="9999-12-31",
    section="comparatifs",
    related=[
        ("comparatifs/stoicisme-vs-epicurisme.html", "compare plus largement les deux écoles d’où viennent ces deux idéaux."),
        ("essais/la-paix-interieure.html", "prolonge la question de la paix intérieure au quotidien."),
        ("essais/les-emotions.html", "éclaire la place des émotions, que ni l’ataraxie ni l’apathie ne suppriment."),
    ],
)
_PILIER_COMPARATIF_ATARAXIE_VS_APATHIE = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "comparatifs", "date": "9999-12-31",
    "href": "comparatifs/ataraxie-vs-apathie.html", "title": "Ataraxie ou apathie",
    "chapo": "La paix intérieure n’est pas l’indifférence",
    "img": "assets/img/comparatif-ataraxie-vs-apathie-cover.webp", "html": comparatif_ataraxie_vs_apathie_html,
}
PILIER_PAGES.append(_PILIER_COMPARATIF_ATARAXIE_VS_APATHIE)
_register_pilier_page(_PILIER_COMPARATIF_ATARAXIE_VS_APATHIE)

COMPARATIF_SARTRE_VS_CAMUS_BODY = "<p>Ils se sont rencontrés en 1943, à Paris, et sont vite devenus amis. Neuf ans plus tard, ils ne se parlaient plus. Jean-Paul Sartre et Albert Camus sont souvent cités ensemble, comme deux visages de la même pensée. Pourtant, face au même constat, un monde sans sens donné, ils ne donnent pas la même réponse. Comprendre ce qui les sépare aide à choisir sa propre manière d’habiter ce monde.</p>\n<h2>Ce qu’ils ont en commun</h2>\n<p>Sartre et Camus partent du même point. Il n’y a pas de Dieu ni de nature humaine qui fixerait d’avance le sens de nos vies. L’homme est jeté dans le monde sans mode d’emploi. Tous deux refusent les consolations faciles, et tous deux pensent que c’est à nous de donner une forme à notre existence.</p>\n<p>Tous deux écrivent aussi des romans et du théâtre autant que de la philosophie, et tous deux s’engagent dans les combats de leur époque, de la Résistance à la guerre d’Algérie.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Deux hommes à la terrasse d’un café parisien, en pleine discussion. Fichier suggéré : assets/img/comparatif-sartre-vs-camus-fig1.webp</p>\n<h2>Sartre : la liberté qui s’engage</h2>\n<p>Pour Sartre, la clé est la liberté. Puisque <a href=\"../philosophes/sartre.html\">l’existence précède l’essence</a>, nous ne sommes rien d’autre que ce que nous faisons. Nous sommes entièrement responsables de nos choix, sans excuse. Cette liberté donne le vertige, mais elle nous oblige à agir.</p>\n<p>D’où l’engagement. Pour Sartre, ne pas choisir est encore un choix. Il faut prendre position, s’engager dans l’histoire, quitte à se salir les mains. Dans les années 1950, cela le mène à se rapprocher du communisme, au nom d’un combat pour la libération des opprimés.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Une rue de Paris aux multiples carrefours, où chacun choisit sa direction. Fichier suggéré : assets/img/comparatif-sartre-vs-camus-fig2.webp</p>\n<h2>Camus : l’absurde, la révolte et la mesure</h2>\n<p>Camus, lui, ne part pas de la liberté mais de l’absurde : le divorce entre notre besoin de sens et le silence du monde.</p>\n<blockquote><p>« Il n’y a qu’un problème philosophique vraiment sérieux : c’est le suicide. »</p><p>Albert Camus, <em>Le Mythe de Sisyphe</em></p></blockquote>\n<p>Sa réponse est la révolte : vivre pleinement, en refusant à la fois le désespoir et les illusions. Mais cette révolte a des limites. Camus se méfie des idéologies qui promettent un avenir radieux en justifiant la violence présente. Il défend la mesure : aucune cause, si juste soit-elle, ne justifie de sacrifier des innocents.</p>\n<h2>La brouille de 1952</h2>\n<p>Cette différence éclate en 1951, quand Camus publie <em>L’Homme révolté</em>, qui critique les révolutions devenues meurtrières. La revue de Sartre, <em>Les Temps modernes</em>, en publie une critique sévère. Camus répond, Sartre réplique en août 1952 par une lettre publique cinglante. L’amitié ne s’en remettra pas.</p>\n<p>Au fond, le désaccord porte sur une question simple : faut-il accepter de se salir les mains pour changer l’histoire ? Sartre répond oui, Camus répond qu’il y a des moyens qui trahissent toutes les fins. À la mort de Camus, en 1960, Sartre lui rendra pourtant un hommage émouvant.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un homme face à la mer, sous le soleil méditerranéen. Fichier suggéré : assets/img/comparatif-sartre-vs-camus-fig3.webp</p>\n<h2>Lequel te parle le plus ?</h2>\n<p>Imagine que tu travailles dans une entreprise dont certaines pratiques te dérangent. La réponse sartrienne te pousserait à prendre position, à t’engager, à agir quitte à prendre des risques : rester passif, c’est déjà choisir. La réponse camusienne te demanderait aussi de dire non, mais en gardant la mesure : refuser l’injustice sans devenir injuste à ton tour, sans sacrifier les personnes à la cause.</p>\n<p>Si tu as tendance à attendre que les choses changent toutes seules, Sartre est un bon aiguillon. Si tu as tendance à foncer au nom de grands principes, Camus est un bon garde-fou. Les deux se complètent mieux qu’ils ne l’ont cru.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Même point de départ.</strong> Pour l’un comme pour l’autre, la vie n’a pas de sens donné d’avance.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Deux réponses.</strong> Sartre mise sur la liberté et l’engagement, Camus sur la révolte et la mesure.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Une question les sépare.</strong> Faut-il accepter de se salir les mains pour changer le monde ?</p>"
comparatif_sartre_vs_camus_html = real_article_page(
    slug="sartre-vs-camus",
    title="Sartre et Camus : quelle différence entre leurs philosophies ?",
    chapo="Sartre et Camus ont été amis, puis rivaux. On les range souvent ensemble parmi les existentialistes, mais leurs réponses au même constat divergent. L’un mise sur la liberté et l’engagement, l’autre sur la lucidité, la révolte et la mesure.",
    ref="Comparatif",
    description="Sartre et Camus : leurs points communs, la vraie différence entre existentialisme et absurde, l’histoire de leur brouille, et laquelle des deux pensées te parle.",
    cover_path="assets/img/comparatif-sartre-vs-camus-cover.webp",
    cover_credit="Route de vallée vers un village de montagne",
    tags=[("comparatifs.html", "Comparatifs")],
    body_html=COMPARATIF_SARTRE_VS_CAMUS_BODY,
    word_count=628,
    date_published="9999-12-31",
    section="comparatifs",
    related=[
        ("philosophes/sartre.html", "présente en détail la philosophie de Sartre et sa liberté radicale."),
        ("mouvements/existentialisme.html", "situe Sartre dans le mouvement existentialiste dont il est la figure centrale."),
        ("essais/la-liberte.html", "prolonge la question de la liberté qui sépare les deux auteurs."),
    ],
)
_PILIER_COMPARATIF_SARTRE_VS_CAMUS = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "comparatifs", "date": "9999-12-31",
    "href": "comparatifs/sartre-vs-camus.html", "title": "Sartre ou Camus",
    "chapo": "La liberté qui s’engage ou l’absurde qui se révolte",
    "img": "assets/img/comparatif-sartre-vs-camus-cover.webp", "html": comparatif_sartre_vs_camus_html,
}
PILIER_PAGES.append(_PILIER_COMPARATIF_SARTRE_VS_CAMUS)
_register_pilier_page(_PILIER_COMPARATIF_SARTRE_VS_CAMUS)

COMPARATIF_STOICISME_VS_TCC_BODY = "<p>Tu rates un examen, et une pensée s’impose : je suis nul, je n’y arriverai jamais. Avec elle arrivent la tristesse, l’envie de tout abandonner. Pourtant, ce n’est pas l’examen raté qui dit que tu es nul. C’est l’interprétation que tu en fais. Cette idée est au cœur des thérapies cognitives et comportementales, les TCC. Elle était déjà au cœur du stoïcisme, il y a deux mille ans.</p>\n<h2>Une idée commune : nos émotions viennent de nos jugements</h2>\n<p>Le philosophe stoïcien Épictète l’a formulée dans une phrase restée célèbre.</p>\n<blockquote><p>« Ce qui trouble les hommes, ce ne sont pas les choses, mais les jugements qu’ils portent sur les choses. »</p><p>Épictète, <em>Manuel</em>, 5</p></blockquote>\n<p>Les fondateurs des thérapies cognitives, le psychologue Albert Ellis puis le psychiatre Aaron Beck, dans les années 1950 et 1960, ont reconnu cette dette. Ellis citait volontiers Épictète. Leur principe : en repérant et en corrigeant nos pensées automatiques déformées, on peut modifier nos émotions et nos comportements.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un homme assis seul repense à une remarque, des pensées tourbillonnent autour de lui. Fichier suggéré : assets/img/comparatif-stoicisme-vs-tcc-fig1.webp</p>\n<h2>Ce que fait la thérapie cognitive</h2>\n<p>Une TCC est un traitement, mené avec un professionnel, sur un nombre limité de séances. Elle vise un problème précis : anxiété, dépression, phobie, troubles du sommeil. Le patient apprend à repérer ses pensées automatiques, à les examiner comme des hypothèses, et à tester d’autres façons de voir et d’agir, souvent par de petits exercices concrets.</p>\n<p>Son efficacité a été mesurée dans de nombreuses études, ce qui en fait aujourd’hui une des thérapies les plus recommandées pour plusieurs troubles.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un carnet ouvert sur une table, une main note des pensées en colonnes. Fichier suggéré : assets/img/comparatif-stoicisme-vs-tcc-fig2.webp</p>\n<h2>Ce que fait le stoïcisme</h2>\n<p>Le stoïcisme, lui, n’est pas un traitement. C’est une philosophie de vie. Il ne cherche pas seulement à soulager une souffrance, mais à orienter toute l’existence vers la vertu : le courage, la justice, la tempérance, la sagesse. Il donne une vision du monde, une manière de distinguer ce qui dépend de nous de ce qui n’en dépend pas, et des exercices quotidiens comme l’examen du soir.</p>\n<p>Là où une TCC s’arrête quand le symptôme diminue, le stoïcisme continue toute la vie. Il ne se demande pas seulement comment aller mieux, mais comment bien vivre.</p>\n<h2>Les différences essentielles</h2>\n<p>La première tient au but. La TCC soigne, le stoïcisme forme. La deuxième tient au cadre. La TCC se pratique avec un thérapeute formé, sur des troubles identifiés. Le stoïcisme se pratique seul ou entre amis, par la lecture et l’exercice. La troisième tient aux valeurs. La TCC reste neutre sur ce qu’est une bonne vie. Le stoïcisme, lui, en propose une, exigeante.</p>\n<p>Prends deux personnes. La première souffre d’attaques de panique qui l’empêchent de prendre le métro. Elle a besoin d’une TCC avec un professionnel, pas d’un livre de Sénèque. La seconde va plutôt bien, mais se laisse facilement contrarier par les embouteillages ou les remarques de ses collègues. Le stoïcisme peut l’aider à prendre du recul au quotidien.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Un philosophe antique et un cabinet moderne, reliés par un même chemin. Fichier suggéré : assets/img/comparatif-stoicisme-vs-tcc-fig3.webp</p>\n<h2>Lequel choisir selon ta situation</h2>\n<p>Si tu traverses une souffrance qui dure, qui t’empêche de vivre normalement, ou qui t’inquiète, tourne-toi vers un médecin ou un psychologue. La philosophie n’est pas un traitement, et les stoïciens eux-mêmes ne prétendaient pas guérir les maladies.</p>\n<p>Si tu cherches plutôt une manière de vivre plus sereinement, de mieux gérer les contrariétés et de clarifier ce qui compte, le stoïcisme est une ressource précieuse. Les deux ne s’opposent pas : beaucoup de personnes suivies en TCC trouvent dans les stoïciens un prolongement naturel de leur travail.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Une même idée de départ.</strong> Nos émotions dépendent en grande partie de nos jugements sur les choses.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>La TCC soigne, le stoïcisme forme.</strong> L’une traite des troubles avec un professionnel, l’autre propose une façon de vivre.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>En cas de souffrance réelle, consulte.</strong> La philosophie accompagne, elle ne remplace pas un soin.</p>"
comparatif_stoicisme_vs_tcc_html = real_article_page(
    slug="stoicisme-vs-tcc",
    title="Stoïcisme et thérapie cognitive : quelle différence ?",
    chapo="Les thérapies cognitives et comportementales reposent sur une idée que les stoïciens formulaient il y a deux mille ans : nos émotions dépendent de nos jugements. Les deux se ressemblent, mais ne répondent pas aux mêmes besoins.",
    ref="Comparatif",
    description="Stoïcisme et thérapie cognitivo-comportementale (TCC) : ce qu’ils partagent, ce qui les distingue, et quand se tourner vers l’un ou l’autre.",
    cover_path="assets/img/comparatif-stoicisme-vs-tcc-cover.webp",
    cover_credit="Rivière et village sous un ciel pâle",
    tags=[("comparatifs.html", "Comparatifs")],
    body_html=COMPARATIF_STOICISME_VS_TCC_BODY,
    word_count=618,
    date_published="9999-12-31",
    section="comparatifs",
    related=[
        ("mouvements/stoicisme.html", "présente le stoïcisme dans son ensemble, ses figures et ses idées clés."),
        ("philosophes/epictete-manuel.html", "détaille le Manuel d’Épictète, source directe des thérapies cognitives."),
        ("essais/les-emotions.html", "prolonge la question du lien entre émotions et pensées."),
    ],
)
_PILIER_COMPARATIF_STOICISME_VS_TCC = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "comparatifs", "date": "9999-12-31",
    "href": "comparatifs/stoicisme-vs-tcc.html", "title": "Stoïcisme ou TCC",
    "chapo": "Une sagesse antique, une thérapie moderne",
    "img": "assets/img/comparatif-stoicisme-vs-tcc-cover.webp", "html": comparatif_stoicisme_vs_tcc_html,
}
PILIER_PAGES.append(_PILIER_COMPARATIF_STOICISME_VS_TCC)
_register_pilier_page(_PILIER_COMPARATIF_STOICISME_VS_TCC)

MYTHOLOGIE_BOITE_DE_PANDORE_BODY = "<p>Ouvrir la boîte de Pandore, c’est déclencher une série de problèmes qu’on ne pourra plus arrêter. L’expression est si courante qu’on en a oublié le mythe. Or il cache un détail troublant. Quand tous les malheurs se sont échappés, une seule chose reste enfermée : l’espérance. On y voit d’ordinaire une consolation. Le mythe suggère pourtant une lecture plus inquiétante, et plus utile.</p>\n<h2>Le mythe de Pandore</h2>\n<p>Le récit vient du poète grec Hésiode, au VIIIe siècle avant notre ère. Le titan Prométhée a volé le feu des dieux pour le donner aux hommes. Pour se venger, Zeus fait fabriquer la première femme, Pandore, dont le nom signifie « tous les dons » : chaque dieu lui offre une qualité. Zeus l’envoie chez Épiméthée, le frère imprudent de Prométhée, qui l’accueille malgré l’avertissement de ne rien accepter des dieux.</p>\n<p>Pandore apporte avec elle une grande jarre fermée. Un jour, elle en soulève le couvercle. Tout s’en échappe : les maladies, la fatigue, les peines, qui se répandent sur la terre. Elle referme vite. Au fond, une seule chose est restée, l’espérance.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Pandore soulève le couvercle d’une grande jarre, des ombres s’en échappent. Fichier suggéré : assets/img/mythologie-boite-de-pandore-fig1.webp</p>\n<h2>Une jarre, pas une boîte</h2>\n<p>Chez Hésiode, il s’agit d’une jarre, un grand vase de terre cuite appelé <em>pithos</em>. C’est l’humaniste Érasme, au XVIe siècle, qui l’a transformée en boîte en la confondant avec un autre récit. Le détail compte : une jarre de ce genre servait à conserver les provisions. Les maux du monde sont sortis de la réserve même où l’on gardait de quoi vivre.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Les maux se répandent sur un paysage grec, comme des nuées. Fichier suggéré : assets/img/mythologie-boite-de-pandore-fig2.webp</p>\n<h2>L’espérance : remède ou piège ?</h2>\n<p>Pourquoi l’espérance est-elle dans la jarre, avec les maux ? On peut la lire comme un cadeau : les dieux ont laissé aux hommes de quoi supporter leurs malheurs. Mais Nietzsche a proposé une lecture bien plus sombre.</p>\n<blockquote><p>« Zeus voulait que l’homme, si torturé qu’il fût par les autres maux, ne rejetât point la vie, mais continuât à se laisser torturer. C’est pourquoi il lui donna l’espérance : elle est en vérité le pire des maux, parce qu’elle prolonge les tourments des hommes. »</p><p>Friedrich Nietzsche, <em>Humain, trop humain</em>, I, 71</p></blockquote>\n<p>Pour Nietzsche, l’espérance n’est pas un remède. C’est ce qui nous fait endurer ce que nous devrions changer.</p>\n<h2>Quand l’espoir nous empêche d’agir</h2>\n<p>Pense à quelqu’un qui reste depuis des années dans une relation qui le rend malheureux. Il espère que l’autre va changer, que ça ira mieux après les vacances, après le déménagement, après l’arrivée d’un enfant. Cet espoir ne l’aide pas. Il lui permet de supporter l’insupportable, et repousse sans fin le moment de décider.</p>\n<p>Même chose au travail. On reste dans un poste qui nous éteint en espérant une promotion qui ne vient pas. L’espoir, ici, ne mobilise pas : il endort. C’est le sens le plus fort du mythe. Tous les maux sont visibles, on peut les combattre. L’espérance, elle, ne se voit pas comme un mal, et c’est pourquoi elle est si puissante.</p>\n<h2>Espérer ou agir</h2>\n<p>Faut-il pour autant cesser d’espérer ? Pas forcément. Les stoïciens proposaient une distinction utile : l’espoir porte sur ce qui ne dépend pas de nous, l’action sur ce qui en dépend. Sénèque conseillait de cesser d’espérer pour cesser de craindre, et de mettre son énergie dans ce qu’on peut faire maintenant.</p>\n<p>Concrètement, chaque fois que tu te surprends à dire « j’espère que », demande-toi s’il existe un geste qui dépend de toi. J’espère que mon couple ira mieux : est-ce que j’ai parlé franchement ? J’espère être promu : est-ce que je l’ai demandé ? L’espoir qui précède l’action est sain. Celui qui la remplace est le piège de Pandore.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Au fond de la jarre refermée, une petite lumière reste. Fichier suggéré : assets/img/mythologie-boite-de-pandore-fig3.webp</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>C’était une jarre, pas une boîte.</strong> Chez Hésiode, Pandore ouvre une jarre d’où s’échappent tous les maux.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>L’espérance reste au fond.</strong> Consolation pour les uns, pire des maux pour Nietzsche, car elle prolonge les tourments.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Espère moins, agis plus.</strong> Remplace chaque « j’espère que » par un geste qui dépend de toi.</p>"
mythologie_boite_de_pandore_html = real_article_page(
    slug="boite-de-pandore",
    title="La boîte de Pandore : le mythe et ce qu’il dit de l’espoir",
    chapo="Tout le monde connaît l’expression ouvrir la boîte de Pandore. Mais le mythe a une fin que presque tout le monde lit à l’envers : quand tous les maux s’échappent, une seule chose reste enfermée, l’espérance. Est-ce une chance ou un piège ?",
    ref="Mythologie",
    description="La boîte de Pandore expliquée simplement : le mythe d’Hésiode, ce que signifie l’expression, et pourquoi l’espoir resté au fond est plus ambigu qu’on le croit.",
    cover_path="assets/img/mythologie-boite-de-pandore-cover.webp",
    cover_credit="Sources fumantes aux couleurs étranges",
    tags=[("mythologie.html", "Mythologie")],
    body_html=MYTHOLOGIE_BOITE_DE_PANDORE_BODY,
    word_count=657,
    date_published="9999-12-31",
    section="mythologie",
    related=[
        ("essais/les-mythes.html", "prolonge la réflexion sur ce que les mythes nous apprennent encore."),
        ("mythologie/orphee-eurydice.html", "raconte un autre mythe sur ce que l’on perd en voulant savoir."),
        ("essais/la-souffrance.html", "éclaire la place de la souffrance, que le mythe fait entrer dans le monde."),
    ],
)
_PILIER_MYTHOLOGIE_BOITE_DE_PANDORE = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "mythologie", "date": "9999-12-31",
    "href": "mythologie/boite-de-pandore.html", "title": "La boîte de Pandore",
    "chapo": "Pourquoi l’espérance est restée au fond de la jarre",
    "img": "assets/img/mythologie-boite-de-pandore-cover.webp", "html": mythologie_boite_de_pandore_html,
}
PILIER_PAGES.append(_PILIER_MYTHOLOGIE_BOITE_DE_PANDORE)
_register_pilier_page(_PILIER_MYTHOLOGIE_BOITE_DE_PANDORE)

MYTHOLOGIE_EPEE_DE_DAMOCLES_BODY = "<p>On parle d’épée de Damoclès pour une menace qui plane, un danger qui peut tomber à tout moment. Mais quand on relit la légende, on découvre qu’elle ne parle pas d’abord de danger. Elle parle d’envie. Damoclès rêvait de la vie d’un autre. Il l’a obtenue, pendant un seul repas, et il a compris ce qu’elle coûtait.</p>\n<h2>La légende de Damoclès</h2>\n<p>Le récit nous vient de Cicéron, au Ier siècle avant notre ère. Il raconte une anecdote sur Denys l’Ancien, tyran de Syracuse, en Sicile, quatre siècles plus tôt. Parmi ses courtisans se trouve Damoclès, qui ne cesse de le flatter : sa richesse, son palais, son pouvoir. Quel bonheur, dit-il, d’être à ta place !</p>\n<p>Denys lui propose alors d’essayer. Il fait installer Damoclès sur un lit d’or, entouré de serviteurs, de parfums, des mets les plus fins. Damoclès se croit comblé.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Damoclès installé sur un lit d’or, au milieu d’un banquet somptueux. Fichier suggéré : assets/img/mythologie-epee-de-damocles-fig1.webp</p>\n<p>Puis il lève les yeux. Au-dessus de sa tête, Denys a fait suspendre une épée, tenue par un seul crin de cheval. Damoclès ne touche plus à rien. Il supplie le tyran de le laisser partir. Il ne veut plus être heureux à ce prix.</p>\n<p>Cicéron en tire la leçon dans ses <em>Tusculanes</em> : il n’y a pas de bonheur possible pour celui qui vit sous une menace permanente.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Au-dessus de lui, une épée suspendue par un seul crin de cheval. Fichier suggéré : assets/img/mythologie-epee-de-damocles-fig2.webp</p>\n<h2>Ce que montre Denys</h2>\n<p>Denys n’est pas seulement cruel. Il fait une démonstration. Sa vie de tyran a l’air enviable, mais il vit dans la peur permanente d’être assassiné. Cicéron raconte qu’il se méfiait de tout le monde, au point de se faire raser par ses propres filles plutôt que de confier sa gorge à un barbier. Le luxe ne le protège pas de cette angoisse, il en est le décor.</p>\n<p>C’est le vrai sujet de la légende : on envie ce que l’on voit des autres, jamais ce qu’ils vivent vraiment.</p>\n<h2>La vie que tu envies a un prix que tu ne vois pas</h2>\n<p>Pense à ce collègue qui vient d’obtenir le poste dont tu rêvais. Salaire, titre, reconnaissance. Ce que tu ne vois pas, ce sont ses soirées passées à répondre aux mails, la pression des résultats, la peur de décevoir. Ou à ces vies parfaites que montrent les réseaux sociaux : voyages, maisons, réussites. L’épée au-dessus de la table n’apparaît jamais sur la photo.</p>\n<p>Cela ne veut pas dire que toute réussite est un piège. Cela veut dire qu’il faut regarder une vie en entier avant de la vouloir. Damoclès ne regardait que le banquet.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Une personne regarde par la fenêtre la villa illuminée de son voisin. Fichier suggéré : assets/img/mythologie-epee-de-damocles-fig3.webp</p>\n<h2>Choisir sa vie en connaissant son prix</h2>\n<p>La prochaine fois que tu envies quelqu’un, essaie l’exercice de Denys. Imagine-toi vraiment à sa place, pas seulement dans ses bons moments, mais dans ses contraintes, ses inquiétudes, ses sacrifices. Est-ce que tu voudrais encore échanger ? Parfois oui, et c’est un vrai objectif. Souvent, tu découvriras que ta propre vie te convient mieux que tu ne le pensais.</p>\n<p>Et quand tu choisis un chemin ambitieux, fais-le en connaissant son épée. Un poste à responsabilités, une entreprise, une notoriété ont leur prix. Le payer en connaissance de cause, c’est très différent de le découvrir assis au banquet.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Damoclès enviait le tyran.</strong> Installé à sa place, il découvre l’épée suspendue au-dessus de sa tête.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>On envie ce qu’on voit, pas ce que les autres vivent.</strong> Toute vie enviable a un prix caché.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Regarde une vie en entier avant de la vouloir.</strong> Et choisis ton chemin en connaissant son épée.</p>"
mythologie_epee_de_damocles_html = real_article_page(
    slug="epee-de-damocles",
    title="L’épée de Damoclès : la légende et la vie que l’on envie",
    chapo="Avoir une épée de Damoclès au-dessus de la tête, c’est vivre sous une menace permanente. La légende racontée par Cicéron dit pourtant autre chose : elle parle de l’envie, et du prix caché des vies qui font rêver.",
    ref="Mythologie",
    description="L’épée de Damoclès expliquée simplement : la légende rapportée par Cicéron, le sens de l’expression, et ce qu’elle dit de la vie que l’on envie aux autres.",
    cover_path="assets/img/mythologie-epee-de-damocles-cover.webp",
    cover_credit="Nuages roses au-dessus d’une prairie",
    tags=[("mythologie.html", "Mythologie")],
    body_html=MYTHOLOGIE_EPEE_DE_DAMOCLES_BODY,
    word_count=570,
    date_published="9999-12-31",
    section="mythologie",
    related=[
        ("essais/la-comparaison-sociale.html", "prolonge la réflexion sur la comparaison qui nourrit l’envie."),
        ("essais/le-succes.html", "interroge ce que l’on entend par réussite, et son prix."),
        ("mythologie/icare.html", "raconte un autre récit antique sur les dangers de vouloir monter trop haut."),
    ],
)
_PILIER_MYTHOLOGIE_EPEE_DE_DAMOCLES = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "mythologie", "date": "9999-12-31",
    "href": "mythologie/epee-de-damocles.html", "title": "L’épée de Damoclès",
    "chapo": "Ce que coûte la vie que tu envies",
    "img": "assets/img/mythologie-epee-de-damocles-cover.webp", "html": mythologie_epee_de_damocles_html,
}
PILIER_PAGES.append(_PILIER_MYTHOLOGIE_EPEE_DE_DAMOCLES)
_register_pilier_page(_PILIER_MYTHOLOGIE_EPEE_DE_DAMOCLES)

MYTHOLOGIE_SUPPLICE_DE_TANTALE_BODY = "<p>Tu as sûrement connu ce moment. Tu achètes enfin le téléphone, la veste, la voiture dont tu rêvais. Quelques jours de joie, puis l’objet devient normal, et un autre désir prend sa place. Ce que tu voulais semblait à portée de main. Une fois saisi, il s’est éloigné. Les Grecs avaient une image pour ce piège : le supplice de Tantale.</p>\n<h2>Le mythe de Tantale</h2>\n<p>Tantale est un roi de Lydie, fils de Zeus, admis à la table des dieux. Il trahit cette faveur, et les récits varient sur sa faute : avoir volé le nectar et l’ambroisie des dieux pour les donner aux hommes, avoir révélé leurs secrets, ou, dans la version la plus terrible, leur avoir servi son propre fils Pélops en repas pour éprouver leur clairvoyance.</p>\n<p>Sa punition, aux Enfers, est décrite par Homère dans l’<em>Odyssée</em>, quand Ulysse descend au pays des morts.</p>\n<blockquote><p>« Toutes les fois que le vieillard se penchait, plein du désir de boire, l’eau décroissait absorbée. »</p><p>Homère, <em>Odyssée</em>, chant XI (trad. Leconte de Lisle)</p></blockquote>\n<p>Tantale est plongé dans un lac, l’eau lui arrive au menton. Il a soif. Dès qu’il se penche, l’eau disparaît. Au-dessus de lui pendent des branches chargées de poires, de grenades et de figues. Dès qu’il tend la main, le vent les emporte vers les nuages.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Tantale plongé dans un lac aux Enfers, l’eau qui recule quand il se penche. Fichier suggéré : assets/img/mythologie-supplice-de-tantale-fig1.webp</p>\n<h2>Pourquoi ce supplice est si cruel</h2>\n<p>Les autres damnés subissent des douleurs. Tantale, lui, subit une promesse. Ce qu’il désire est toujours là, tout près, et c’est justement cela qui le torture. S’il n’y avait ni eau ni fruits, il souffrirait de la faim. Il souffre de l’espoir de les atteindre, renouvelé à chaque instant.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Des branches chargées de fruits s’écartent quand il tend la main. Fichier suggéré : assets/img/mythologie-supplice-de-tantale-fig2.webp</p>\n<h2>Le désir qui ne se rassasie jamais</h2>\n<p>Au XIXe siècle, le philosophe Arthur Schopenhauer voit dans cette image la condition humaine elle-même. Pour lui, nous désirons sans cesse. Quand le désir n’est pas satisfait, nous souffrons. Quand il l’est, la satisfaction s’évanouit vite, et l’ennui prend sa place.</p>\n<blockquote><p>« La vie donc oscille, comme un pendule, de droite à gauche, de la souffrance à l’ennui. »</p><p>Arthur Schopenhauer, <em>Le Monde comme volonté et comme représentation</em>, § 57</p></blockquote>\n<p>Pense aux réseaux sociaux. Chaque vidéo promet la suivante, chaque notification promet quelque chose de mieux. On fait défiler sans fin, sans jamais être rassasié. Même chose avec les achats en ligne : la vitrine est infinie, le prochain objet toujours plus désirable que celui qu’on vient de recevoir. Le supplice de Tantale est devenu un modèle économique.</p>\n<p class=\"image-placeholder\" style=\"border:1px dashed var(--border); padding:1.6rem; text-align:center; font-family:var(--mono); font-size:.68rem; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-muted); margin:2.2rem 0;\">Image à venir : Une main qui fait défiler un téléphone, des vitrines lumineuses qui se succèdent. Fichier suggéré : assets/img/mythologie-supplice-de-tantale-fig3.webp</p>\n<h2>Sortir du lac</h2>\n<p>Comment échapper à ce piège ? Les épicuriens proposaient de trier ses désirs. Certains sont naturels et nécessaires, comme boire quand on a soif : on peut les combler, et ils nous laissent en paix. D’autres sont sans limite, comme la richesse ou la gloire : ils reculent à mesure qu’on avance, comme l’eau de Tantale.</p>\n<p>Concrètement, avant un achat ou un nouvel objectif, demande-toi : est-ce que ce désir a une fin ? Si j’obtiens cela, est-ce que je serai rassasié, ou est-ce que je voudrai aussitôt la suite ? Et prends le temps de savourer ce que tu as déjà obtenu, au lieu de passer tout de suite au suivant. C’est la seule eau qui ne recule pas.</p>\n<h2>En bref</h2>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Tantale a tout à portée de main.</strong> L’eau et les fruits reculent dès qu’il veut les saisir.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Le désir sans fin est un supplice.</strong> Pour Schopenhauer, on oscille entre la souffrance du manque et l’ennui de la satisfaction.</p>\n<p style=\"margin-bottom:.6rem;\">📌 <strong>Trie tes désirs.</strong> Cherche ceux qu’on peut combler, et savoure ce que tu as déjà.</p>"
mythologie_supplice_de_tantale_html = real_article_page(
    slug="supplice-de-tantale",
    title="Le supplice de Tantale : le mythe et le piège du désir",
    chapo="Le supplice de Tantale désigne une frustration cruelle : avoir à portée de main ce qu’on désire, sans pouvoir l’atteindre. Le mythe grec décrit un châtiment des Enfers. Il décrit aussi, sans qu’on le remarque, une manière très moderne de désirer.",
    ref="Mythologie",
    description="Le supplice de Tantale expliqué simplement : le mythe raconté par Homère, le sens de l’expression, et ce qu’il nous apprend sur le désir qui ne se rassasie jamais.",
    cover_path="assets/img/mythologie-supplice-de-tantale-cover.webp",
    cover_credit="Île au phare et voilier au coucher du soleil",
    tags=[("mythologie.html", "Mythologie")],
    body_html=MYTHOLOGIE_SUPPLICE_DE_TANTALE_BODY,
    word_count=593,
    date_published="9999-12-31",
    section="mythologie",
    related=[
        ("essais/le-desir.html", "prolonge la réflexion sur le désir et sa logique sans fin."),
        ("comparatifs/epicurisme-vs-hedonisme.html", "montre comment les Anciens distinguaient les désirs qui comblent de ceux qui épuisent."),
        ("mythologie/ulysse-sirenes.html", "raconte un autre mythe sur la manière de résister à la tentation."),
    ],
)
_PILIER_MYTHOLOGIE_SUPPLICE_DE_TANTALE = {
    # EN STOCK (rédigé par Claude le 13/12/2026) : images et date posées à l'assemblage.
    "category": "mythologie", "date": "9999-12-31",
    "href": "mythologie/supplice-de-tantale.html", "title": "Le supplice de Tantale",
    "chapo": "Toujours à portée de main, jamais atteint",
    "img": "assets/img/mythologie-supplice-de-tantale-cover.webp", "html": mythologie_supplice_de_tantale_html,
}
PILIER_PAGES.append(_PILIER_MYTHOLOGIE_SUPPLICE_DE_TANTALE)
_register_pilier_page(_PILIER_MYTHOLOGIE_SUPPLICE_DE_TANTALE)


def _intracogito_description(e):
    k = len(e["authors"])
    return f"Intracogito #{e['num']:03d}, {e['title']} : {k} citations commentées, avec une lecture « Entre les lignes » pour chacune."

INTRACOGITO_PAGES = {}
for _e in INTRACOGITO_EDITIONS:
    INTRACOGITO_PAGES[_e["href"]] = real_article_page(
        slug=_e["slug"],
        title=_e["title"],
        chapo="",
        ref=_e["badge"],
        description=_e.get("description") or _intracogito_description(_e),
        cover_path=_e["cover"],
        cover_credit=_e.get("credit", ""),
        tags=[("intracogito.html", "Intracogito")],
        body_html=_e["body"],
        word_count=_e["words"],
        date_published=_e["date"],
        related=_e.get("related"),
    )

cogito_002_html = real_article_page(
    slug="la-matiere-premiere-du-heros",
    title="La matière première du héros",
    chapo="Choisir sa souffrance",
    ref="Cogito #002",
    description="Essai Cogito : une réflexion sur la souffrance choisie comme matière du sens, entre Viktor Frankl, Camus et le mécanisme neurobiologique de la récompense.",
    cover_path="assets/img/cogito-002-cover.webp",
    cover_credit="Voilier affrontant une mer démontée",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_002_BODY,
    word_count=1816,
    date_published="2026-04-01",
    related=[
        ('essais/la-verite-du-chemin.html', 'Même matière : ce que la souffrance et les épreuves construisent en nous.'),
        ('essais/le-poids-de-lidentite.html', "Le piège symétrique : s'identifier à sa souffrance plutôt que la choisir."),
        ('essais/les-transformations-silencieuses.html', "Comment l'épreuve nous transforme, souvent sans qu'on le voie venir."),
    ],
)

cogito_003_html = real_article_page(
    slug="la-force-de-lintuition",
    title="La force de l'intuition",
    chapo="Entre le cœur et la raison",
    ref="Cogito #003",
    description="Essai Cogito : une réflexion sur l'intuition comme vérité première, à partir de Pascal, du Petit Prince et de L'Alchimiste de Paulo Coelho.",
    cover_path="assets/img/cogito-003-cover.webp",
    cover_credit="Albert Bierstadt, Yosemite Valley (1868)",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_003_BODY,
    word_count=1093,
    date_published="2026-04-22",
    related=[
        ('essais/la-quete-de-notre-destinee.html', "L'intuition comme boussole pour trouver sa propre voie."),
        ('essais/la-voie-par-defaut.html', 'Le contraste : penser par soi-même contre suivre le troupeau.'),
        ('essais/lunite-du-corps-et-de-lesprit.html', 'Une autre forme de savoir non rationnel : celui du corps.'),
    ],
)

cogito_004_html = real_article_page(
    slug="la-verite-du-chemin",
    title="La vérité du chemin",
    chapo="Ce que le bouddhisme enseigne du chemin",
    ref="Cogito #004",
    description="Essai Cogito : une réflexion sur la quatrième noble vérité du bouddhisme, le chemin comme expérience vécue, entre Siddhartha de Hermann Hesse et Frédéric Lenoir.",
    cover_path="assets/img/cogito-004-cover.webp",
    cover_credit="Nicholas Roerich, Tibet. Himalayas (1933)",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_004_BODY,
    word_count=1487,
    date_published="2026-05-13",
    related=[
        ('essais/le-poids-de-lidentite.html', "Même terrain philosophique : l'impermanence et le détachement bouddhistes."),
        ('essais/la-matiere-premiere-du-heros.html', "Le sens que l'on donne à ce qui nous fait souffrir."),
        ('essais/la-quete-de-notre-destinee.html', 'Chemin vécu contre destinée choisie : deux lectures du sens.'),
    ],
)

cogito_005_html = real_article_page(
    slug="lunite-du-corps-et-de-lesprit",
    title="L'unité du corps et de l'esprit",
    chapo="Ce que le corps dit de la pensée",
    ref="Cogito #005",
    description="Essai Cogito : une réflexion sur le lien entre corps et esprit, à travers les biographies de Platon, Schopenhauer et Nietzsche.",
    cover_path="assets/img/cogito-005-cover.webp",
    cover_credit="Paysage de campagne, chemin et village au loin",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_005_BODY,
    word_count=1736,
    date_published="2026-06-10",
    related=[
        ('essais/les-transformations-silencieuses.html', 'Le corps comme lieu des transformations les plus silencieuses.'),
        ('essais/le-poids-de-lidentite.html', 'Le corps façonne-t-il qui nous sommes autant que nos idées ?'),
        ('essais/la-force-de-lintuition.html', "Le corps comme une autre forme d'intuition, incarnée."),
    ],
)

cogito_006_html = real_article_page(
    slug="le-poids-de-lidentite",
    title="Le poids de l'identité",
    chapo="À quoi choisit-on de s'identifier ?",
    ref="Cogito #006",
    description="Essai Cogito : une réflexion sur l'identité comme construction narrative, entre l'impermanence bouddhiste, Montaigne et le piège de s'identifier à sa souffrance ou à ses convictions.",
    cover_path="assets/img/cogito-006-cover.webp",
    cover_credit="John Ross Key, Mt. Diablo, San Joaquin Valley",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_006_BODY,
    word_count=1132,
    date_published="2026-07-15",
    related=[
        ('essais/la-quete-de-notre-destinee.html', "Même fil : l'identité comme construction plutôt que donnée fixe."),
        ('essais/la-matiere-premiere-du-heros.html', "Le piège précis qu'il nomme : s'identifier à sa propre souffrance."),
        ('essais/la-voie-par-defaut.html', 'Choisir lucidement ses convictions plutôt que les hériter par défaut.'),
    ],
)

cogito_007_html = real_article_page(
    slug="la-voie-par-defaut",
    title="La voie par défaut",
    chapo="Sur le courage de penser par soi-même",
    ref="Cogito #007",
    description="Essai Cogito : une réflexion sur le conformisme et la voie par défaut, entre l'expérience de Solomon Asch, la banalité du mal selon Hannah Arendt et le piège symétrique de l'anticonformisme.",
    cover_path="assets/img/cogito-007-cover.webp",
    cover_credit="Johann Ludwig Bleuler, Wimmis an der Kander bey Thun",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_007_BODY,
    word_count=1437,
    date_published="2026-09-09",
    related=[
        ('essais/le-poids-de-lidentite.html', "Vivre selon des choix qu'on a vraiment examinés, pas hérités."),
        ('essais/la-force-de-lintuition.html', 'Écouter sa propre voix plutôt que suivre le groupe.'),
        ('essais/les-transformations-silencieuses.html', "Comment le conformisme s'installe, lui aussi, en silence."),
    ],
)

cogito_008_html = real_article_page(
    slug="les-transformations-silencieuses",
    title="Les transformations silencieuses",
    chapo="Ce qui change sans qu'on le voie",
    ref="Cogito #008",
    description="Essai Cogito : une réflexion sur les transformations silencieuses, à partir de François Jullien, sur ce qui façonne une vie sans jamais se laisser isoler en un instant précis.",
    cover_path="assets/img/cogito-008-cover.webp",
    cover_credit="Richard Wilson, Italian Landscape (1765)",
    tags=[("cogito.html", "Cogito"), ("philosophes.html", "Philosophes")],
    body_html=COGITO_008_BODY,
    word_count=1104,
    date_published="2026-10-07",
    related=[
        ('essais/lunite-du-corps-et-de-lesprit.html', 'Même logique : ce qui nous change par répétition plutôt que par choc.'),
        ('essais/la-matiere-premiere-du-heros.html', "Ce qui nous façonne vraiment en profondeur, au-delà de l'instant."),
        ('essais/la-voie-par-defaut.html', 'Les petites répétitions qui, cumulées, mènent à une vie par défaut.'),
    ],
)

# Essais Cogito en stock (date future) exclus automatiquement : COGITO_ESSAYS
# est deja filtre plus haut, cette table ne sert qu'a retrouver le HTML deja
# genere pour chaque essai DU.
_COGITO_HTML_BY_HREF = {
    "essais/la-quete-de-notre-destinee.html": cogito_001_html,
    "essais/la-matiere-premiere-du-heros.html": cogito_002_html,
    "essais/la-force-de-lintuition.html": cogito_003_html,
    "essais/la-verite-du-chemin.html": cogito_004_html,
    "essais/lunite-du-corps-et-de-lesprit.html": cogito_005_html,
    "essais/le-poids-de-lidentite.html": cogito_006_html,
    "essais/la-voie-par-defaut.html": cogito_007_html,
    "essais/les-transformations-silencieuses.html": cogito_008_html,
}

# ---------------------------------------------------------------------------
# PAGE: 404.html (erreur, hors sitemap, noindex)
# ---------------------------------------------------------------------------
VITRUVE_IMG = f'<img class="page-404-icon" src="assets/img/vitruvian-man.webp" alt="L\'homme de Vitruve, Léonard de Vinci" loading="eager"{img_wh("assets/img/vitruvian-man.webp")} />'

page_404_html = f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(
    "Page introuvable | Intracogito",
    "Cette page n'existe pas ou plus sur Intracogito.",
    "404.html",
    robots="noindex, follow"
)}
</head>
<body>

<div class="page-404">
  <a href="index.html" class="page-404-logo">Intracogito</a>
  {VITRUVE_IMG}
  <p class="page-404-code">404</p>
  <h1>Cette page a quitté le cadre.</h1>
  <p>Elle n'existe pas, plus, ou pas encore à cette adresse. Le reste du site, lui, tient toujours debout.</p>
  <a href="index.html" class="hero-cta">Retourner à l'accueil →</a>
</div>
<div class="wrap" style="max-width:640px;">{newsletter_insert()}</div>

</body>
</html>
"""

# ---------------------------------------------------------------------------
# PAGE: livre.html, page du livre (indexée, dans le sitemap depuis la sortie
# du livre en décembre 2026 ; le bouton principal mène à Amazon)
# ---------------------------------------------------------------------------
livre_html = f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(
    f"{BOOK_TITLE} | Intracogito",
    f"{BOOK_TITLE}, le livre d'Elouan Noël : {BOOK_TAGLINE.lower()}. Disponible sur Amazon.",
    "livre.html",
    image=f"{BASE_URL}/assets/img/livre-dialogue-des-siecles-banniere-v3.webp",
)}
</head>
<body>

{topbar(active="")}
<main>

<div class="wrap book-page">
  <img class="book-page-cover" src="assets/img/livre-dialogue-des-siecles-couverture.webp" alt="Couverture du livre {BOOK_TITLE}, d'Elouan Noël" width="338" height="490" />
  <div class="book-page-text">
    <span class="hero-eyebrow book-page-eyebrow">Disponible</span>
    <h1>{BOOK_TITLE}</h1>
    <p class="book-page-tagline">{BOOK_TAGLINE}</p>
    <p class="book-page-author">Elouan Noël</p>
    <p class="book-page-release">{BOOK_RELEASE_TEXT}</p>
    <p>Pour continuer chaque semaine, la newsletter Intracogito propose une édition chaque dimanche : 4 ou 5 citations commentées autour d’un thème.</p>
    <div class="book-page-actions">
      <a {_book_href()} class="hero-cta" data-umami-event="clic-amazon-page-livre">Acheter sur Amazon →</a>
      <a href="{NEWSLETTER_URL}" target="_blank" rel="noopener" class="book-page-link" data-umami-event="clic-newsletter-page-livre">Rejoindre la newsletter</a>
    </div>
  </div>
</div>

</main>
{footer(newsletter=False)}
{TOGGLE_SCRIPT}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# PAGE: mentions-legales.html
# ---------------------------------------------------------------------------
mentions_legales_html = f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(
    "Mentions légales & confidentialité | Intracogito",
    "Mentions légales, hébergement, propriété intellectuelle et politique de confidentialité du site Intracogito.",
    "mentions-legales.html"
)}
</head>
<body>

{topbar(active="")}
<main>

<div class="wrap listing-head">
  <h1>Mentions légales &amp; confidentialité</h1>
</div>

<div class="wrap article-body">

<h2>Éditeur du site</h2>
<p>Le site Intracogito est édité par Elouan Noël, micro-entrepreneur.<br/>
Numéro SIRET : 924 088 891 00016<br/>
Contact : <a href="mailto:elouan.noel@gmail.com">elouan.noel@gmail.com</a><br/>
Directeur de la publication : Elouan Noël</p>

<h2>Hébergement</h2>
<p>Le site est hébergé par :<br/>
Vercel Inc.<br/>
440 N Barranca Avenue #4133, Covina, CA 91723, États-Unis<br/>
<a href="https://vercel.com" target="_blank" rel="noopener">vercel.com</a></p>

<h2>Propriété intellectuelle</h2>
<p>L'ensemble des contenus présents sur ce site (textes, essais, illustrations) est la propriété d'Elouan Noël, sauf mention contraire. Toute reproduction, même partielle, est interdite sans autorisation préalable.</p>

<h2>Données personnelles et cookies</h2>
<p>Ce site ne dépose aucun cookie de suivi et ne collecte aucune donnée personnelle directement via ses formulaires : le bouton d'inscription à la newsletter redirige vers Substack, qui dispose de sa propre politique de confidentialité.</p>
<p>Le site charge des polices via Google Fonts (Google LLC), ce qui peut entraîner un transfert de l'adresse IP du visiteur vers les serveurs de Google lors du chargement d'une page.</p>
<p>Le site peut utiliser un outil de mesure d'audience respectueux de la vie privée (Plausible), qui ne dépose pas de cookies et ne collecte aucune donnée permettant d'identifier individuellement un visiteur.</p>

<h2>Contact</h2>
<p>Pour toute question relative à ce site ou à ses contenus : <a href="mailto:elouan.noel@gmail.com">elouan.noel@gmail.com</a></p>

</div>

</main>
{footer(newsletter=False)}
{TOGGLE_SCRIPT}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# PAGE: a-propos.html
# ---------------------------------------------------------------------------
a_propos_html = f"""<!doctype html>
<html lang="fr">
<head>
{head_meta(
    "À propos | Intracogito",
    "Qui écrit Intracogito et Cogito : une philosophie incarnée, pratique, livrée chaque dimanche à 13h.",
    "a-propos.html"
)}
</head>
<body>

{topbar(active="")}
<main>

<div class="wrap listing-head">
  <h1>À propos</h1>
  <p>Qui écrit, et pourquoi.</p>
</div>

<div class="wrap article-body">

<p>Je m'appelle Elouan. Et si tu es arrivé jusqu'ici, c'est sans doute que la philosophie te parle, à toi aussi.</p>

<blockquote>
  <p>« N'explique pas ta philosophie, incarne-la. »</p>
  <p>Épictète</p>
</blockquote>

<p>C'est de cette phrase qu'est né Intracogito. Ma conviction est simple : la philosophie devient réellement intéressante lorsqu'elle redevient pratique, quand elle nous aide à mieux penser, et surtout à agir plus clairement.</p>

<h2>Intracogito, une édition chaque dimanche</h2>
<p>Chaque dimanche à 13h, je partage une édition composée de 4 ou 5 citations réunies autour d'un même thème, accompagnées d'une interprétation personnelle, une lecture « entre les lignes ». L'idée n'est pas d'avoir raison, mais d'ouvrir des pistes : nourrir la réflexion, offrir des perspectives, et donner des prises concrètes pour penser et agir.</p>
<p><a href="intracogito.html" class="hero-cta">Découvrir les éditions d'Intracogito →</a></p>

<h2>Cogito, pour aller plus loin</h2>
<p>À côté des éditions hebdomadaires, j'écris aussi des essais plus longs, Cogito, où je prends le temps de creuser une question jusqu'au bout : l'identité, le sens, la souffrance, le courage de penser par soi-même, et bien d'autres.</p>
<p><a href="cogito.html" class="hero-cta">Lire les essais Cogito →</a></p>

<h2>Et maintenant ?</h2>
<p>N'hésite pas à me partager les thèmes qui te sont chers, ou les questions que tu aimerais voir abordées : je lis tous les retours.</p>
<p>Encore bienvenue, et bonne lecture !</p>

<div class="article-author-row" style="margin-top:2.4rem;">
  <a class="article-author-avatar" href="{AUTHOR_LINKEDIN}" target="_blank" rel="noopener" aria-label="Profil LinkedIn d'Elouan Noël"><img src="{AUTHOR_PHOTO}" alt="Elouan Noël" loading="lazy"{img_wh(AUTHOR_PHOTO)} /></a>
  <div>
    <div class="article-author-name">Elouan Noël, auteur d'Intracogito</div>
  </div>
</div>

</div>

</main>
{footer()}
{TOGGLE_SCRIPT}
</body>
</html>
"""

# ---------------------------------------------------------------------------
# ÉCRITURE DES FICHIERS
# ---------------------------------------------------------------------------
os.makedirs(os.path.join(ROOT, "essais"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "philosophes"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "concepts"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "comparatifs"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "mouvements"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "mythologie"), exist_ok=True)

# Grilles « les plus récents d'abord » de l'accueil et de la page Essais :
# remplies ici, une fois toutes les pages piliers dues enregistrées.
LATEST_ARTICLES = sorted(ALL_ARTICLES + HOME_PILIERS, key=lambda a: a["date"], reverse=True)
_GRILLE_ACCUEIL = _home_grid_with_book(LATEST_ARTICLES)
_GRILLE_ESSAIS = "".join(article_card(x) for x in LATEST_ARTICLES)
index_html = index_html.replace("<!--GRILLE_ACCUEIL-->", _GRILLE_ACCUEIL)
index_artifact_body = index_artifact_body.replace("<!--GRILLE_ACCUEIL-->", _GRILLE_ACCUEIL)
essais_html = essais_html.replace("<!--GRILLE_ESSAIS-->", _GRILLE_ESSAIS)

files = {
    "index.html": index_html,
    "essais.html": essais_html,
    "mentions-legales.html": mentions_legales_html,
    "livre.html": livre_html,  # page du livre, dans le sitemap depuis la sortie
    "a-propos.html": a_propos_html,
}
files.update({e["href"]: _COGITO_HTML_BY_HREF[e["href"]] for e in COGITO_ESSAYS})  # essais en stock exclus
files.update(INTRACOGITO_PAGES)  # éditions en stock exclues
files.update(PILIER_FILES)  # pages piliers en stock exclues
for slug, data in RUBRIQUES.items():
    if slug == "mythologie" and not MYTHOLOGIE_OUVERTE:
        _remove_stale_file("mythologie.html")  # rubrique pas encore ouverte : ni page, ni sitemap
        continue
    files[f"{slug}.html"] = rubrique_page(slug, data)

# ---------------------------------------------------------------------------
# SITEMAP.XML + ROBOTS.TXT, générés à partir des pages réellement produites
# ---------------------------------------------------------------------------
LASTMOD = "2026-10-26"
sitemap_urls = []
for path in sorted(files.keys()):
    url_path = "" if path == "index.html" else path
    sitemap_urls.append(f"{BASE_URL}/{url_path}")
sitemap_entries = "\n".join(
    f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{LASTMOD}</lastmod>\n  </url>"
    for url in sitemap_urls
)
files["sitemap.xml"] = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{sitemap_entries}
</urlset>
"""
files["404.html"] = page_404_html  # hors sitemap (page d'erreur, noindex)

# Fichier de vérification de propriété Google Search Console pour https://intracogito.fr/
# (hors sitemap, utilitaire technique). Ne jamais le supprimer tant que la propriété
# Search Console doit rester vérifiée (Google recommande de le laisser en place).
files["google77ac33473dc02638.html"] = "google-site-verification: google77ac33473dc02638.html"

files["robots.txt"] = f"""User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: anthropic-ai
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: CCBot
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""

# ---------------------------------------------------------------------------
# INDEX DE RECHERCHE (assets/search-index.json) : un bouton "Rechercher"
# fonctionnel dans la topbar, qui cherche dans le TEXTE réel des articles
# publiés (pas seulement les titres). On réutilise le HTML déjà généré pour
# chaque article (ALL_ARTICLES, 72 pages Cogito + Intracogito) : on extrait
# le contenu de la zone .article-body et on retire les balises HTML.
# ---------------------------------------------------------------------------
_ARTICLE_BODY_RE = re.compile(r'<div class="wrap article-body">(.*?)<div class="wrap article-end-meta">', re.S)
_HTML_ENTITIES = {
    "&nbsp;": " ", "&amp;": "&", "&eacute;": "é", "&egrave;": "è", "&agrave;": "à",
    "&ecirc;": "ê", "&ocirc;": "ô", "&ccedil;": "ç", "&icirc;": "î", "&ucirc;": "û",
    "&apos;": "'", "&quot;": '"', "&#39;": "'",
}

def _plain_text_from_html(html_src):
    html_src = _NEWSLETTER_BLOCK_RE.sub(" ", html_src)  # la bannière newsletter n'est pas du contenu
    html_src = re.sub(r'<aside class="book-banner[^"]*".*?</aside>', " ", html_src, flags=re.S)  # ni la bannière livre
    t = re.sub(r"<[^>]+>", " ", html_src)
    for ent, rep in _HTML_ENTITIES.items():
        t = t.replace(ent, rep)
    t = re.sub(r"\s+", " ", t).strip()
    return t

# Pages piliers (Philosophes/Concepts/Comparatifs/Mouvements) : indexées à part,
# car elles ne font pas partie d'ALL_ARTICLES. PILIER_PAGES_FOR_SEARCH est
# désormais défini plus haut, dans la boucle PILIER_PAGES (pages en stock
# déjà exclues à ce stade).

search_index = []
for _a in ALL_ARTICLES + PILIER_PAGES_FOR_SEARCH:
    _html_src = files.get(_a["href"], "")
    _m = _ARTICLE_BODY_RE.search(_html_src)
    _text = _plain_text_from_html(_m.group(1)) if _m else ""
    search_index.append({
        "href": "/" + _a["href"],
        "meta": _a["meta"],
        "badge": _a["chapo"],
        "title": _a["title"],
        "img": "/" + _a["img"],
        "text": _text,
    })
search_index_json = json.dumps(search_index, ensure_ascii=False)

for path, content in files.items():
    full = os.path.join(ROOT, path)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote {path} ({len(content)} chars)")

with open(os.path.join(ROOT, "assets", "search-index.json"), "w", encoding="utf-8") as f:
    f.write(search_index_json)
print(f"wrote assets/search-index.json ({len(search_index_json)} chars) [index de recherche, hors sitemap]")

# Écrit à part : jamais dans `files` (donc jamais dans le sitemap/robots.txt),
# c'est un fichier d'outillage pour la publication Artifact de cette session,
# pas une page du vrai site.
# Jamais sur Vercel (variable VERCEL=1) : l'outil ne doit pas être servi en ligne.
if not os.environ.get("VERCEL"):
    with open(os.path.join(ROOT, "_artifact_index.html"), "w", encoding="utf-8") as f:
        f.write(index_artifact_body)
    print(f"wrote _artifact_index.html ({len(index_artifact_body)} chars) [outil Artifact, hors sitemap]")

print("\\nDone.")
