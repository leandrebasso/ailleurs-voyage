# -*- coding: utf-8 -*-
"""
AILLEURS — générateur de l'assistant voyage.
Le script écrit un site complet (HTML, CSS, JavaScript, manifeste, service worker, icônes)
puis affiche ce qu'il a produit. Aucune dépendance, aucun compte, aucune clé.

Utilisation :
    python3 generer_voyage.py             # écrit le site dans ./site
    python3 generer_voyage.py --verifier  # écrit puis contrôle les fichiers
"""

import base64
import os
import sys

RACINE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(RACINE, "site")

NOM = "AILLEURS"
ACCROCHE = "L'assistant qui cherche le vol le moins cher, la bonne saison et les bonnes adresses."

SOURCES = {
    "geo": "https://geocoding-api.open-meteo.com/v1/search",
    "climat": "https://archive-api.open-meteo.com/v1/archive",
    "meteo": "https://api.open-meteo.com/v1/forecast",
    "wiki": "https://fr.wikipedia.org/w/api.php",
    "osm": "https://overpass-api.de/api/interpreter",
}

FOURNISSEUR_REQUIS = True


def verifier_environnement():
    if sys.version_info < (3, 8):
        print("Python 3.8 ou plus récent est nécessaire.")
        return False
    if not os.access(RACINE, os.W_OK):
        print("Le dossier n'est pas accessible en écriture.")
        return False
    return True


ICONE_SVG = r"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><defs><linearGradient id="bg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="128" y2="128"><stop offset="0" stop-color="#FF6B4A"/><stop offset="1" stop-color="#FF9A7A"/></linearGradient><mask id="m"><rect x="0" y="0" width="64" height="64" fill="#fff"/><path d="M45.5 13.2 L17.4 22.4 L29.6 27.6 L26.6 40.2 Z" fill="#000"/></mask></defs><rect width="128" height="128" rx="28" fill="url(#bg)"/><g transform="translate(24,20) scale(1.25)" mask="url(#m)"><path d="M32 60 C29.5 55.5 12 40.5 12 24.5 C12 13.2 20.9 4 32 4 C43.1 4 52 13.2 52 24.5 C52 40.5 34.5 55.5 32 60 Z" fill="#FFFFFF"/></g></svg>"""

HTML = r"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>AILLEURS — Partez ailleurs, au bon prix</title>
  <meta name="description" content="AILLEURS compare les tarifs réels Ryanair, le climat mesuré sur trois ans, les lieux à voir et les hôtels de votre destination. Simple, clair, sans compte.">
  <meta name="theme-color" content="#FFFFFF">
  <link rel="manifest" href="./manifest.webmanifest">
  <link rel="icon" href="./icons/icon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="./icons/icon-192.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="./assets/app.css?v=3">
</head>
<body>
  <a class="saut" href="#recherche">Aller à la recherche</a>

  <svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true">
    <defs>
      <symbol id="i-search" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.3-3.3"/></symbol>
      <symbol id="i-plane" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 2.5 2.8 10.2l6.9 2.6 2.6 6.9 9.2-17.2Z"/><path d="M9.7 12.8 21.5 2.5"/></symbol>
      <symbol id="i-calendar" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/></symbol>
      <symbol id="i-bed" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 20V8"/><path d="M3 16h18v4"/><path d="M21 16v-3a3 3 0 0 0-3-3h-8v6"/><circle cx="7" cy="11.5" r="2"/></symbol>
      <symbol id="i-pin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="3"/></symbol>
      <symbol id="i-bell" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 8 3 8H3s3-1 3-8"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></symbol>
      <symbol id="i-compass" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m16.2 7.8-2.1 6.3-6.3 2.1 2.1-6.3z"/></symbol>
      <symbol id="i-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></symbol>
      <symbol id="i-shield" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-3.6 8-10V5l-8-3-8 3v7c0 6.4 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></symbol>
      <symbol id="i-clock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></symbol>
      <symbol id="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M2 12h2.5M19.5 12H22M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></symbol>
      <symbol id="i-cloud" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17.5 19H7a5 5 0 1 1 1.1-9.9A6 6 0 0 1 19 11.5 3.8 3.8 0 0 1 17.5 19Z"/></symbol>
      <symbol id="i-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
      <symbol id="i-info" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5h.01"/></symbol>
    </defs>
  </svg>

  <header class="top">
    <a class="marque" href="./" aria-label="AILLEURS, accueil">
      <svg class="logo-mark" viewBox="0 0 64 64" aria-hidden="true">
        <defs>
          <linearGradient id="logo-g" gradientUnits="userSpaceOnUse" x1="12" y1="4" x2="52" y2="60"><stop offset="0" stop-color="#FF6B4A"/><stop offset="1" stop-color="#FF9A7A"/></linearGradient>
          <mask id="logo-m"><rect width="64" height="64" fill="#fff"/><path d="M45.5 13.2 17.4 22.4 29.6 27.6 26.6 40.2Z" fill="#000"/></mask>
        </defs>
        <g mask="url(#logo-m)"><path d="M32 60C29.5 55.5 12 40.5 12 24.5 12 13.2 20.9 4 32 4s20 9.2 20 20.5C52 40.5 34.5 55.5 32 60Z" fill="url(#logo-g)"/></g>
      </svg>
      <span class="marque__nom">AILLEURS<span class="marque__point">.</span></span>
    </a>
    <div class="top__etat" id="etatReseau" role="status" aria-live="polite"><span class="top__point"></span><span id="etatTexte">Prêt</span></div>
  </header>

  <main>
    <section class="hero" aria-labelledby="titreHero">
      <div class="hero__texte">
        <p class="hero__kicker"><span class="hero__puce"></span>Le goût de partir, au juste prix</p>
        <h1 id="titreHero">Partez ailleurs,<br>au bon prix.</h1>
        <p class="hero__sous">Des tarifs réels relevés chaque heure, un climat mesuré sur trois ans et des adresses vérifiées. Clair, calme, sans compte.</p>
        <ul class="hero__preuves">
          <li><svg class="ic" aria-hidden="true"><use href="#i-check"/></svg>Prix réels Ryanair</li>
          <li><svg class="ic" aria-hidden="true"><use href="#i-check"/></svg>Climat mesuré</li>
          <li><svg class="ic" aria-hidden="true"><use href="#i-check"/></svg>Sans inscription</li>
        </ul>
      </div>
      <div class="hero__media">
        <img src="./assets/voyage-hero.jpg" alt="Aile d'avion au-dessus des nuages, au lever du jour" width="1080" height="724">
        <div class="hero__verre">
          <svg class="ic" aria-hidden="true"><use href="#i-plane"/></svg>
          <span>Prix relevés en direct<br><strong>Pas d'estimation</strong></span>
        </div>
      </div>
    </section>

    <section class="recherche" id="recherche" aria-label="Rechercher un voyage">
      <form id="formRecherche" novalidate>
        <div class="grille">
          <label class="champ" for="depart">
            <span class="champ__label">Départ</span>
            <input class="champ__input" id="depart" name="depart" list="listeAeroports" placeholder="Paris, Lyon, Nice…" autocomplete="off" required>
            <span class="champ__aide" id="aideDepart"></span>
          </label>
          <label class="champ" for="destination">
            <span class="champ__label">Destination</span>
            <input class="champ__input" id="destination" name="destination" list="listeAeroports" placeholder="Lisbonne, Rome…" autocomplete="off" required>
            <span class="champ__aide" id="aideDestination"></span>
          </label>
          <label class="champ" for="dateAller">
            <span class="champ__label">Aller (dès le)</span>
            <input class="champ__input" id="dateAller" name="aller" type="date" required>
          </label>
          <label class="champ" for="dateRetour">
            <span class="champ__label">Retour (dès le)</span>
            <input class="champ__input" id="dateRetour" name="retour" type="date">
          </label>
          <label class="champ champ--pax" for="voyageurs">
            <span class="champ__label">Voyageurs</span>
            <input class="champ__input" id="voyageurs" name="voyageurs" type="number" min="1" max="9" step="1" inputmode="numeric" required>
          </label>
          <button class="bouton bouton--fort bouton--chercher" type="submit" id="boutonChercher">
            <svg class="ic" aria-hidden="true"><use href="#i-search"/></svg><span id="boutonTexte">Chercher</span>
          </button>
        </div>
        <datalist id="listeAeroports"></datalist>
      </form>
      <p class="noteDonnees"><svg class="ic" aria-hidden="true"><use href="#i-info"/></svg><span>Tarifs Ryanair en euros, hors bagages, sur une fenêtre de quelques jours autour de vos dates. Les prix peuvent changer avant la réservation.</span></p>
    </section>

    <div class="message" id="message" role="status" hidden></div>

    <section id="resultats" hidden aria-live="polite">
      <header class="entete" id="enteteDestination"></header>
      <div class="colonnes">
        <div class="colonne">
          <section class="bloc" id="blocVols"></section>
          <section class="bloc" id="blocSaisons"></section>
          <section class="bloc" id="blocLieux"></section>
        </div>
        <div class="colonne">
          <section class="bloc" id="blocDepuis" hidden></section>
          <section class="bloc" id="blocHotels"></section>
          <section class="bloc" id="blocAlertes"></section>
        </div>
      </div>
    </section>

    <section class="confiance" aria-labelledby="titreConfiance">
      <div class="confiance__entete">
        <p class="surtitre">Transparence</p>
        <h2 id="titreConfiance">Des chiffres clairs,<br>des sources ouvertes.</h2>
        <p>AILLEURS ne fabrique aucun prix et n'invente aucune donnée. Voici exactement ce que vous voyez, et d'où cela vient.</p>
      </div>
      <div class="confiance__grille">
        <article class="preuve">
          <span class="preuve__icone"><svg class="ic" aria-hidden="true"><use href="#i-plane"/></svg></span>
          <h3>Vols</h3>
          <p>Tarifs réels relevés chez Ryanair, mis à jour chaque heure pour rester justes.</p>
        </article>
        <article class="preuve">
          <span class="preuve__icone"><svg class="ic" aria-hidden="true"><use href="#i-sun"/></svg></span>
          <h3>Climat</h3>
          <p>Moyennes Open-Meteo calculées sur trois ans de relevés, mois par mois.</p>
        </article>
        <article class="preuve">
          <span class="preuve__icone"><svg class="ic" aria-hidden="true"><use href="#i-pin"/></svg></span>
          <h3>Lieux à voir</h3>
          <p>Adresses réelles et géolocalisées autour du centre, avec leur fiche Wikipédia.</p>
        </article>
        <article class="preuve">
          <span class="preuve__icone"><svg class="ic" aria-hidden="true"><use href="#i-bed"/></svg></span>
          <h3>Hôtels</h3>
          <p>Établissements recensés dans OpenStreetMap. Les tarifs se consultent chez le vendeur.</p>
        </article>
      </div>
      <p class="confiance__note">La fréquentation touristique n'est pas publiée : aucune note ne prétend la mesurer. Les prix affichés restent indicatifs jusqu'à la réservation chez le vendeur.</p>
    </section>
  </main>

  <footer class="pied">
    <div class="pied__marque"><img src="./icons/icon.svg" width="28" height="28" alt="">AILLEURS<span class="marque__point">.</span></div>
    <p>Voyager simplement, au prix réel.</p>
  </footer>

  <script src="./assets/app.js?v=3" defer></script>
</body>
</html>"""

CSS = r"""/* AILLEURS — thème clair, corail et bleu nuit. Simple, calme, précis. */

:root {
  --corail: #FF6B4A;
  --corail-clair: #FF9A7A;
  --nuit: #0F1B2D;
  --blanc: #FFFFFF;
  --fond: #F5F5F4;
  --texte: #111111;
  --texte-2: #6B7280;
  --vert: #22C55E;
  --rouge: #FF4D4D;
  --inactif: #9CA3AF;
  --filet: #EFEEEB;
  --rayon: 16px;
  --rayon-btn: 24px;
  --rayon-barre: 28px;
  --ombre: 0 10px 34px rgba(15, 27, 45, .055), 0 2px 8px rgba(15, 27, 45, .03);
  --ombre-carte: 0 18px 48px rgba(15, 27, 45, .075), 0 3px 10px rgba(15, 27, 45, .035);
  --police: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
}

*, *::before, *::after { box-sizing: border-box; }
[hidden] { display: none !important; }
html { scroll-behavior: smooth; -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--blanc);
  color: var(--texte);
  font-family: var(--police);
  font-size: 14px;
  line-height: 1.55;
  font-weight: 400;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-feature-settings: 'cv11', 'ss01';
}
img { display: block; max-width: 100%; }
button, input { font-family: inherit; }
a { color: inherit; }
::selection { background: rgba(255, 107, 74, .18); }

.ic { width: 24px; height: 24px; flex: 0 0 auto; display: inline-block; vertical-align: middle; }

.saut {
  position: absolute; left: 16px; top: -80px; z-index: 100;
  background: var(--nuit); color: #fff; text-decoration: none;
  font-weight: 600; font-size: 14px; padding: 12px 18px; border-radius: 14px;
  transition: top .2s ease;
}
.saut:focus { top: 12px; }

/* ---------- En-tête ---------- */
.top {
  max-width: 1200px; margin: 0 auto; padding: 24px 24px 12px;
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
}
.marque { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: var(--nuit); }
.logo-mark { width: 38px; height: 38px; display: block; }
.marque__nom { font-size: 20px; font-weight: 800; letter-spacing: .09em; line-height: 1; color: var(--nuit); }
.marque__point { color: var(--corail); }
.top__etat {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 9px 14px; border-radius: 999px;
  background: rgba(255, 255, 255, .74);
  border: 1px solid var(--filet);
  -webkit-backdrop-filter: blur(16px) saturate(1.2); backdrop-filter: blur(16px) saturate(1.2);
  color: var(--texte-2); font-size: 14px; font-weight: 500; white-space: nowrap;
}
.top__point { width: 8px; height: 8px; border-radius: 50%; background: var(--vert); flex: 0 0 auto; }
.top__etat.occupe .top__point { background: var(--corail-clair); animation: pulse 1.3s ease-in-out infinite; }
.top__etat.erreur .top__point { background: var(--rouge); }
@keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: .45; transform: scale(.82); } }

main { max-width: 1200px; margin: 0 auto; padding: 0 24px 72px; }

/* ---------- Héros ---------- */
.hero {
  display: grid; grid-template-columns: 1.04fr .96fr; gap: 56px;
  align-items: center; padding: 38px 0 52px;
}
.hero__kicker {
  display: inline-flex; align-items: center; gap: 10px;
  margin: 0 0 22px; padding: 8px 14px 8px 12px;
  border-radius: 999px; background: rgba(255, 107, 74, .085);
  color: #D9482B; font-size: 14px; font-weight: 600; letter-spacing: .005em;
}
.hero__puce { width: 7px; height: 7px; border-radius: 50%; background: var(--corail); }
.hero h1 {
  margin: 0; color: var(--nuit);
  font-size: clamp(44px, 5.4vw, 68px); font-weight: 800;
  line-height: 1.01; letter-spacing: -.045em;
}
.hero__sous {
  margin: 24px 0 0; max-width: 500px;
  color: var(--texte-2); font-size: 17px; font-weight: 400; line-height: 1.62;
}
.hero__preuves {
  list-style: none; display: flex; flex-wrap: wrap; gap: 10px 24px;
  margin: 30px 0 0; padding: 0;
  color: var(--nuit); font-size: 14px; font-weight: 500;
}
.hero__preuves li { display: inline-flex; align-items: center; gap: 8px; white-space: nowrap; }
.hero__preuves .ic { width: 20px; height: 20px; color: var(--corail); }
.hero__media {
  position: relative; border-radius: 28px; overflow: hidden;
  aspect-ratio: 5 / 4; background: var(--fond);
  box-shadow: 0 32px 70px rgba(15, 27, 45, .13), 0 6px 16px rgba(15, 27, 45, .05);
}
.hero__media img { width: 100%; height: 100%; object-fit: cover; object-position: 56% 48%; }
.hero__verre {
  position: absolute; left: 20px; bottom: 20px;
  display: flex; align-items: center; gap: 12px;
  padding: 14px 18px; border-radius: 18px;
  background: rgba(255, 255, 255, .76);
  -webkit-backdrop-filter: blur(18px) saturate(1.25); backdrop-filter: blur(18px) saturate(1.25);
  box-shadow: 0 10px 28px rgba(15, 27, 45, .10);
  color: var(--nuit); font-size: 14px; line-height: 1.38; font-weight: 400;
}
.hero__verre .ic { color: var(--corail); }
.hero__verre strong { font-weight: 700; }

/* ---------- Recherche ---------- */
.recherche {
  position: relative; background: var(--blanc);
  border-radius: var(--rayon-barre); padding: 10px;
  border: 1px solid rgba(15, 27, 45, .045);
  box-shadow: 0 26px 64px rgba(15, 27, 45, .09), 0 4px 12px rgba(15, 27, 45, .035);
}
.grille { display: grid; grid-template-columns: 1.15fr 1.15fr .92fr .92fr .62fr auto; align-items: stretch; }
.champ {
  display: flex; flex-direction: column; justify-content: center; gap: 2px;
  min-width: 0; padding: 9px 20px; border-radius: 20px;
  border-left: 1px solid var(--filet); cursor: text;
  transition: background .18s ease;
}
.champ:first-child { border-left: 0; }
.champ:focus-within { background: #FFF6F2; }
.champ__label { color: var(--texte-2); font-size: 13px; font-weight: 600; line-height: 1.3; white-space: nowrap; }
.champ__input {
  width: 100%; min-width: 0; border: 0; outline: 0; padding: 0; margin: 0; background: transparent;
  color: var(--texte); font-size: 15px; font-weight: 600; line-height: 1.5;
}
.champ__input::placeholder { color: var(--inactif); font-weight: 500; opacity: 1; }
.champ__input[type='date'] { appearance: none; -webkit-appearance: none; }
.champ__input::-webkit-calendar-picker-indicator { opacity: .45; cursor: pointer; }
.champ__aide { color: var(--texte-2); font-size: 12px; font-weight: 400; line-height: 1.4; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.champ__aide:empty { display: none; }
.champ--pax .champ__input { -moz-appearance: textfield; appearance: textfield; }
.champ--pax .champ__input::-webkit-outer-spin-button,
.champ--pax .champ__input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }

.bouton {
  display: inline-flex; align-items: center; justify-content: center; gap: 10px;
  min-height: 56px; padding: 0 26px; border-radius: var(--rayon-btn); border: 0;
  background: var(--fond); color: var(--nuit);
  font-family: inherit; font-size: 15px; font-weight: 700; line-height: 1; text-decoration: none;
  cursor: pointer; white-space: nowrap;
  transition: background .18s ease, color .18s ease, box-shadow .18s ease, transform .18s ease;
}
.bouton:hover { background: #ECEBE9; }
.bouton:active { transform: translateY(1px); }
.bouton:focus-visible { outline: 3px solid rgba(255, 107, 74, .38); outline-offset: 2px; }
.bouton[disabled] { opacity: .62; cursor: progress; }
.bouton--fort { background: var(--corail); color: #fff; box-shadow: 0 12px 26px rgba(255, 107, 74, .26); }
.bouton--fort:hover { background: #F75F3E; box-shadow: 0 16px 32px rgba(255, 107, 74, .32); transform: translateY(-1px); }
.bouton--fort:active { transform: translateY(0); }
.bouton .ic { width: 22px; height: 22px; }
.bouton--chercher { margin: 5px 3px 5px 6px; padding: 0 24px; }

.noteDonnees {
  display: flex; align-items: flex-start; gap: 8px;
  margin: 10px 14px 4px; color: var(--texte-2); font-size: 14px; line-height: 1.5;
}
.noteDonnees .ic { width: 18px; height: 18px; margin-top: 1px; color: var(--inactif); }

.message {
  margin-top: 20px; padding: 16px 18px; border-radius: var(--rayon);
  background: #FFF1F1; color: #B42318; font-size: 14px; font-weight: 500; line-height: 1.55;
  border: 1px solid rgba(255, 77, 77, .18);
}
.message.ok { background: rgba(34, 197, 94, .08); color: #15803D; border-color: rgba(34, 197, 94, .2); }

/* ---------- Résultats ---------- */
#resultats { margin-top: 32px; }
.entete {
  background: var(--blanc); border-radius: 24px; overflow: hidden;
  box-shadow: var(--ombre-carte); border: 1px solid rgba(15, 27, 45, .035);
  margin-bottom: 20px;
}
.entete__photo { position: relative; margin: 0; aspect-ratio: 21 / 8; max-height: 380px; overflow: hidden; background: var(--fond); }
.entete__photo img { width: 100%; height: 100%; object-fit: cover; object-position: center 48%; }
.entete__credit {
  position: absolute; right: 16px; bottom: 14px; margin: 0;
  padding: 5px 11px; border-radius: 999px;
  background: rgba(255, 255, 255, .78);
  -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px);
  color: var(--nuit); font-size: 12px; font-weight: 500;
}
.entete__corps { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 20px; padding: 26px 30px 28px; }
.entete__eyebrow { display: flex; align-items: center; gap: 8px; margin: 0 0 8px; color: var(--corail); font-size: 14px; font-weight: 600; letter-spacing: .01em; }
.entete__eyebrow .ic { width: 20px; height: 20px; }
.entete h1 { margin: 0; color: var(--nuit); font-size: clamp(32px, 4vw, 48px); font-weight: 800; line-height: 1.05; letter-spacing: -.035em; }
.entete .sous { margin: 10px 0 0; color: var(--texte-2); font-size: 15px; font-weight: 400; line-height: 1.5; }
.meteo { display: flex; align-items: center; gap: 14px; padding: 14px 20px 14px 16px; border-radius: 20px; background: var(--fond); }
.meteo .ic { width: 30px; height: 30px; color: var(--corail); }
.meteo__valeur { color: var(--nuit); font-size: 30px; font-weight: 800; line-height: 1; letter-spacing: -.03em; }
.meteo__detail { margin-top: 3px; color: var(--texte-2); font-size: 14px; line-height: 1.3; }

.colonnes { display: grid; grid-template-columns: minmax(0, 1.42fr) minmax(0, 1fr); gap: 20px; align-items: start; }
.colonne { display: flex; flex-direction: column; gap: 20px; min-width: 0; }
.bloc { background: var(--blanc); border-radius: var(--rayon); padding: 26px 28px; box-shadow: var(--ombre); border: 1px solid rgba(15, 27, 45, .032); min-width: 0; }
.bloc__titre { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; margin: 0; color: var(--nuit); font-size: 24px; font-weight: 700; line-height: 1.2; letter-spacing: -.025em; }
.bloc__titre > .ic { color: var(--corail); }
.bloc__sous { margin: 8px 0 18px; color: var(--texte-2); font-size: 14px; font-weight: 400; line-height: 1.58; }
.texte { margin: 0; color: var(--texte-2); font-size: 14px; line-height: 1.62; }
.texte strong { color: var(--texte); font-weight: 600; }
.texte--espace { margin-top: 14px; }

.puce { display: inline-flex; align-items: center; padding: 4px 10px; border-radius: 999px; background: var(--fond); color: var(--texte-2); font-size: 13px; font-weight: 600; letter-spacing: 0; line-height: 1.35; }
.puce--reel { background: rgba(34, 197, 94, .11); color: #15803D; }
.etiquette { display: inline-flex; align-items: center; padding: 3px 10px; border-radius: 999px; background: rgba(34, 197, 94, .12); color: #15803D; font-size: 13px; font-weight: 600; line-height: 1.4; white-space: nowrap; }

/* Vols */
.vol {
  display: grid; grid-template-columns: minmax(0, 1fr) auto auto; align-items: center; gap: 8px 20px;
  padding: 16px; margin: 0 -16px 2px; border-radius: var(--rayon);
  transition: background .18s ease;
}
.vol:hover { background: #FAFAF9; }
.vol--meilleur { background: #FFF7F4; }
.vol--meilleur:hover { background: #FFF3EE; }
.vol__infos { min-width: 0; }
.vol__horaire { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.vol__heure { color: var(--nuit); font-size: 16px; font-weight: 600; line-height: 1.4; }
.vol__trajet { display: flex; align-items: center; flex-wrap: wrap; gap: 6px; margin-top: 3px; color: var(--texte); font-size: 14px; font-weight: 500; line-height: 1.45; }
.vol__trajet .ic { width: 16px; height: 16px; color: var(--inactif); }
.vol__meta { margin-top: 2px; color: var(--texte-2); font-size: 13px; line-height: 1.45; }
.vol__prix { color: var(--nuit); font-size: 28px; font-weight: 900; line-height: 1.08; letter-spacing: -.035em; white-space: nowrap; text-align: right; }
.vol--meilleur .vol__prix { color: #E85535; }
.vol__prix-note { display: block; margin-top: 3px; color: var(--texte-2); font-size: 12px; font-weight: 500; letter-spacing: 0; text-align: right; }
.vol > .bouton { padding: 0 20px; min-height: 56px; }
.vol > .bouton .ic { width: 18px; height: 18px; }
.vols__comparer { display: inline-flex; margin-top: 10px; }

/* Offres moins chères */
.offres { list-style: none; margin: 0 -10px; padding: 0; display: flex; flex-direction: column; }
.offre { display: flex; align-items: center; gap: 12px; padding: 10px; border-radius: 14px; transition: background .18s ease; }
.offre:hover { background: #FAFAF9; }
.offre__code { width: 42px; height: 42px; flex: 0 0 42px; border-radius: 50%; background: #FFF1EC; color: #D9482B; display: grid; place-items: center; font-size: 13px; font-weight: 700; letter-spacing: .02em; }
.offre__ville { color: var(--texte); font-size: 15px; font-weight: 600; line-height: 1.35; }
.offre__date { color: var(--texte-2); font-size: 13px; line-height: 1.4; }
.offre__prix { margin-left: auto; color: var(--nuit); font-size: 18px; font-weight: 800; letter-spacing: -.02em; white-space: nowrap; }

/* Listes hôtels et lieux */
.liste { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; }
.liste li { display: flex; align-items: flex-start; gap: 14px; padding: 14px 0; border-bottom: 1px solid var(--filet); }
.liste li:first-child { padding-top: 4px; }
.liste li:last-child { border-bottom: 0; padding-bottom: 4px; }
.liste__rang { width: 40px; height: 40px; flex: 0 0 40px; border-radius: 50%; background: var(--fond); color: var(--nuit); display: grid; place-items: center; font-size: 14px; font-weight: 700; }
.liste__rang .ic { width: 20px; height: 20px; color: var(--corail); }
.liste__titre { color: var(--texte); font-size: 15px; font-weight: 600; line-height: 1.42; }
.liste__texte { color: var(--texte-2); font-size: 14px; font-weight: 400; line-height: 1.55; margin-top: 1px; }
.lien { display: inline-flex; align-items: center; gap: 4px; margin-top: 5px; color: #D9482B; font-size: 14px; font-weight: 600; text-decoration: none; }
.lien .ic { width: 16px; height: 16px; }
.lien:hover { text-decoration: underline; text-underline-offset: 3px; }
.lien:focus-visible { outline: 3px solid rgba(255, 107, 74, .35); outline-offset: 3px; border-radius: 6px; }
.bloc .bouton { margin-top: 18px; }

/* Quand partir */
.mois { display: grid; grid-template-columns: 44px minmax(0, 1fr) 96px; align-items: center; gap: 12px; padding: 4px 0; }
.mois__nom { color: var(--texte-2); font-size: 14px; font-weight: 500; text-transform: capitalize; }
.mois__barre { display: block; height: 10px; border-radius: 999px; background: var(--fond); overflow: hidden; }
.mois__remplissage { display: block; height: 100%; border-radius: 999px; background: #D8DCE1; }
.mois__remplissage.bon { background: var(--corail); }
.mois__valeur { color: var(--texte-2); font-size: 14px; font-weight: 500; text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.mois--best .mois__nom { color: var(--nuit); font-weight: 700; }
.mois--best .mois__valeur { color: #D9482B; font-weight: 600; }
.conseil { display: flex; align-items: flex-start; gap: 12px; margin-top: 18px; padding: 14px 16px; border-radius: 16px; background: #FFF7F4; }
.conseil .ic { color: var(--corail); }
.conseil p { margin: 0; color: #4B5563; font-size: 14px; line-height: 1.55; }
.conseil strong { color: var(--texte); font-weight: 600; }

/* Alerte prix */
.alerte { display: flex; align-items: flex-end; gap: 12px; }
.alerte .champ { flex: 1; min-width: 0; padding: 0; border: 0; background: none; gap: 6px; }
.alerte .champ:focus-within { background: none; }
.alerte .champ__input {
  height: 56px; padding: 0 16px; border: 1px solid #E5E7EB; border-radius: 16px; background: var(--blanc);
  transition: border-color .18s ease, box-shadow .18s ease;
}
.alerte .champ__input:focus { border-color: var(--corail); box-shadow: 0 0 0 4px rgba(255, 107, 74, .12); }
.etat-alerte { margin-top: 14px; padding: 12px 14px; border-radius: 14px; background: var(--fond); color: var(--texte-2); font-size: 14px; line-height: 1.5; }

/* ---------- Transparence ---------- */
.confiance { margin-top: 64px; padding: 52px 48px 46px; border-radius: 28px; background: var(--fond); }
.confiance__entete { max-width: 620px; margin-bottom: 34px; }
.surtitre { margin: 0 0 12px; color: var(--corail); font-size: 14px; font-weight: 600; letter-spacing: .01em; }
.confiance h2 { margin: 0; color: var(--nuit); font-size: clamp(28px, 3.4vw, 38px); font-weight: 800; line-height: 1.12; letter-spacing: -.035em; }
.confiance__entete > p:last-child { margin: 16px 0 0; color: var(--texte-2); font-size: 16px; line-height: 1.62; }
.confiance__grille { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }
.preuve { background: var(--blanc); border-radius: var(--rayon); padding: 24px 22px; box-shadow: 0 6px 20px rgba(15, 27, 45, .04); }
.preuve__icone { width: 48px; height: 48px; border-radius: 14px; background: #FFF1EC; color: var(--corail); display: grid; place-items: center; margin-bottom: 18px; }
.preuve h3 { margin: 0 0 6px; color: var(--texte); font-size: 16px; font-weight: 600; line-height: 1.35; }
.preuve p { margin: 0; color: var(--texte-2); font-size: 14px; line-height: 1.58; }
.confiance__note { margin: 24px 0 0; max-width: 880px; color: var(--texte-2); font-size: 14px; line-height: 1.62; }

/* ---------- Pied de page ---------- */
.pied {
  max-width: 1200px; margin: 0 auto; padding: 30px 24px 44px;
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
  border-top: 1px solid var(--filet); color: var(--texte-2); font-size: 14px;
}
.pied p { margin: 0; }
.pied__marque { display: inline-flex; align-items: center; gap: 9px; color: var(--nuit); font-size: 15px; font-weight: 800; letter-spacing: .08em; }
.pied__marque img { border-radius: 8px; }

/* ---------- Adaptations ---------- */
@media (max-width: 1080px) {
  .hero { gap: 38px; padding: 30px 0 42px; }
  .hero__sous { font-size: 16px; }
  .grille { grid-template-columns: 1fr 1fr 1fr; gap: 8px; }
  .champ { border-left: 0; background: #FAFAF9; padding: 11px 16px; }
  .champ:focus-within { background: #FFF4EF; }
  .bouton--chercher { grid-column: 1 / -1; margin: 0; }
  .confiance__grille { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .confiance { padding: 44px 36px 40px; }
}

@media (max-width: 900px) {
  .hero { grid-template-columns: 1fr; gap: 32px; padding: 26px 0 38px; }
  .hero__sous { max-width: 560px; }
  .hero__media { aspect-ratio: 16 / 10; max-height: 460px; }
  .colonnes { grid-template-columns: 1fr; }
}

@media (max-width: 720px) {
  .top { padding: 18px 16px 8px; }
  .logo-mark { width: 34px; height: 34px; }
  .marque__nom { font-size: 18px; }
  main { padding: 0 16px 52px; }
  .hero h1 { font-size: clamp(40px, 12.5vw, 54px); }
  .hero__sous { margin-top: 20px; font-size: 15.5px; }
  .hero__preuves { margin-top: 24px; gap: 9px 18px; }
  .hero__media { border-radius: 24px; aspect-ratio: 4 / 3; }
  .hero__verre { left: 14px; bottom: 14px; padding: 12px 14px; }
  .recherche { border-radius: 24px; padding: 9px; }
  .grille { grid-template-columns: 1fr 1fr; }
  .champ:nth-child(1), .champ:nth-child(2), .champ--pax { grid-column: 1 / -1; }
  .champ { padding: 10px 14px; }
  .champ--pax { grid-column: 1 / -1; }
  .noteDonnees { margin: 10px 8px 4px; }
  .entete { border-radius: 20px; }
  .entete__photo { aspect-ratio: 16 / 9; }
  .entete__corps { padding: 22px 20px 24px; }
  .bloc { padding: 22px 20px; border-radius: var(--rayon); }
  .vol { grid-template-columns: minmax(0, 1fr) auto; gap: 10px 14px; padding: 16px 14px; margin: 0 -8px 6px; }
  .vol > .bouton { grid-column: 1 / -1; width: 100%; }
  .vol__prix { font-size: 26px; }
  .alerte { flex-direction: column; align-items: stretch; }
  .confiance { margin-top: 48px; padding: 34px 22px 30px; border-radius: 24px; }
  .confiance__grille { grid-template-columns: 1fr; }
  .confiance__entete > p:last-child { font-size: 15px; }
  .pied { padding: 26px 16px 36px; }
}

@media (max-width: 420px) {
  .top__etat { padding: 8px 11px; font-size: 13px; }
  .hero__preuves { flex-direction: column; align-items: flex-start; gap: 9px; }
  .champ__input { font-size: 15px; }
  .mois { grid-template-columns: 40px minmax(0, 1fr) 88px; gap: 10px; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .001ms !important; transition-duration: .001ms !important; scroll-behavior: auto !important; }
}
"""

JS = r"""// AILLEURS — tarifs reels, climat reel, lieux reels. Aucun prix invente.
const $ = (sel, racine = document) => racine.querySelector(sel);
const MOIS = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
const MOIS_COURTS = ['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'];
const CLE = 'ailleurs.v2';

const AEROPORTS = [
  ['BVA','Beauvais','Paris-Beauvais'],['CDG','Paris','Roissy Charles-de-Gaulle'],['ORY','Paris','Orly'],
  ['NCE','Nice','Nice Cote d\'Azur'],['MRS','Marseille','Marseille Provence'],['LYS','Lyon','Lyon Saint-Exupery'],
  ['BOD','Bordeaux','Bordeaux Merignac'],['TLS','Toulouse','Toulouse Blagnac'],['NTE','Nantes','Nantes Atlantique'],
  ['RNS','Rennes','Rennes Saint-Jacques'],['BSL','Bale','Bale-Mulhouse'],['SXB','Strasbourg','Strasbourg'],
  ['LIL','Lille','Lille Lesquin'],['MPL','Montpellier','Montpellier Mediterranee'],['AJA','Ajaccio','Ajaccio'],
  ['BIA','Bastia','Bastia Poretta'],['FSC','Figari','Figari Sud-Corse'],['PGF','Perpignan','Perpignan Rivesaltes'],
  ['LIS','Lisbonne','Lisbonne Humberto Delgado'],['OPO','Porto','Porto Francisco Sa Carneiro'],['FAO','Faro','Faro'],
  ['MAD','Madrid','Madrid Barajas'],['BCN','Barcelone','Barcelone El Prat'],['AGP','Malaga','Malaga'],
  ['ALC','Alicante','Alicante'],['PMI','Palma','Palma de Majorque'],['SVQ','Seville','Seville'],
  ['VLC','Valence','Valence'],['IBZ','Ibiza','Ibiza'],['TFS','Tenerife','Tenerife Sud'],
  ['FCO','Rome','Rome Fiumicino'],['CIA','Rome','Rome Ciampino'],['MXP','Milan','Milan Malpensa'],
  ['BGY','Milan','Bergame'],['VCE','Venise','Venise Marco Polo'],['NAP','Naples','Naples'],
  ['BLQ','Bologne','Bologne'],['PSA','Pise','Pise'],['CTA','Catane','Catane'],['PMO','Palerme','Palerme'],
  ['ATH','Athenes','Athenes'],['SKG','Thessalonique','Thessalonique'],['HER','Heraklion','Heraklion'],
  ['RHO','Rhodes','Rhodes'],['CFU','Corfou','Corfou'],['JMK','Mykonos','Mykonos'],['JTR','Santorin','Santorin'],
  ['IST','Istanbul','Istanbul'],['AYT','Antalya','Antalya'],['ADB','Izmir','Izmir'],
  ['DUB','Dublin','Dublin'],['STN','Londres','Londres Stansted'],['LTN','Londres','Londres Luton'],
  ['LGW','Londres','Londres Gatwick'],['MAN','Manchester','Manchester'],['EDI','Edimbourg','Edimbourg'],
  ['BER','Berlin','Berlin Brandebourg'],['MUC','Munich','Munich'],['HAM','Hambourg','Hambourg'],
  ['CGN','Cologne','Cologne'],['FRA','Francfort','Francfort'],['VIE','Vienne','Vienne'],
  ['PRG','Prague','Prague'],['BUD','Budapest','Budapest'],['WAW','Varsovie','Varsovie Modlin'],
  ['KRK','Cracovie','Cracovie'],['GDN','Gdansk','Gdansk'],['CPH','Copenhague','Copenhague'],
  ['ARN','Stockholm','Stockholm Arlanda'],['OSL','Oslo','Oslo'],['HEL','Helsinki','Helsinki'],
  ['AMS','Amsterdam','Amsterdam'],['BRU','Bruxelles','Bruxelles Charleroi'],['GVA','Geneve','Geneve'],
  ['ZRH','Zurich','Zurich'],['KEF','Reykjavik','Keflavik'],['SOF','Sofia','Sofia'],
  ['OTP','Bucarest','Bucarest'],['CLJ','Cluj','Cluj'],['BEG','Belgrade','Belgrade'],
  ['ZAG','Zagreb','Zagreb'],['SPU','Split','Split'],['DBV','Dubrovnik','Dubrovnik'],
  ['MLA','Malte','Malte'],['LCA','Larnaca','Larnaca'],['TLL','Tallinn','Tallinn'],
  ['RIX','Riga','Riga'],['VNO','Vilnius','Vilnius'],['IEV','Kyiv','Kyiv'],
  ['RAK','Marrakech','Marrakech'],['AGA','Agadir','Agadir'],['FEZ','Fes','Fes'],
  ['TNG','Tanger','Tanger'],['TUN','Tunis','Tunis'],['DJE','Djerba','Djerba'],
  ['ALG','Alger','Alger'],['CMN','Casablanca','Casablanca'],['TLV','Tel-Aviv','Tel-Aviv'],
];

const etat = {
  depart: null, arrivee: null, vols: [], depuis: [], lieux: [], hotels: [],
  climat: null, ville: null, memo: charger(), maj: null, minuterie: 0,
};

function charger() {
  try { return JSON.parse(localStorage.getItem(CLE)) || {}; } catch (e) { return {}; }
}
function sauver() {
  try { localStorage.setItem(CLE, JSON.stringify(etat.memo)); } catch (e) {}
}
function esc(v) {
  return String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
const euros = (n) => Number(n).toLocaleString('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + '\u00A0€';
const ic = (nom) => '<svg class="ic" aria-hidden="true"><use href="#i-' + nom + '"></use></svg>';
const sansAccent = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();

function setEtat(texte, classe) {
  $('#etatTexte').textContent = texte;
  $('#etatReseau').className = 'top__etat' + (classe ? ' ' + classe : '');
}
function message(texte, ok) {
  const el = $('#message');
  el.hidden = !texte;
  el.className = 'message' + (ok ? ' ok' : '');
  el.textContent = texte || '';
}

function trouverAeroport(saisie) {
  const brut = String(saisie || '').replace(/\\/g, '');
  const parenthese = brut.match(/\(([A-Za-z]{3})\)/);
  if (parenthese) {
    const parCode = AEROPORTS.find((x) => x[0] === parenthese[1].toUpperCase());
    if (parCode) return { code: parCode[0], ville: parCode[1], aeroport: parCode[2] };
  }
  const t = sansAccent(brut.replace(/\([^)]*\)/g, ' ').trim());
  const code = t.toUpperCase();
  let trouve = AEROPORTS.find((a) => a[0] === code);
  if (!trouve) trouve = AEROPORTS.find((a) => sansAccent(a[1]) === t);
  if (!trouve) trouve = AEROPORTS.find((a) => sansAccent(a[1]).startsWith(t) || sansAccent(a[2]).includes(t));
  if (trouve) return { code: trouve[0], ville: trouve[1], aeroport: trouve[2] };
  if (instantane && instantane.origines) {
    const cles = Object.keys(instantane.origines);
    for (let i = 0; i < cles.length; i += 1) {
      const cle = cles[i];
      const bloc = instantane.origines[cle] || {};
      if (cle === code) return { code: cle, ville: bloc.nom || cle, aeroport: bloc.nom || cle };
      const offres = bloc.offres || [];
      for (let j = 0; j < offres.length; j += 1) {
        if (offres[j].code === code || sansAccent(offres[j].ville) === t) {
          return { code: offres[j].code, ville: offres[j].ville, aeroport: offres[j].ville };
        }
      }
    }
  }
  if (code.length === 3 && code >= 'AAA' && code <= 'ZZZ') return { code: code, ville: code, aeroport: code };
  return null;
}

// --- lectures reseau ------------------------------------------------------

let instantane = null;
async function chargerInstantane() {
  if (instantane) return instantane;
  try { instantane = await lireJson('./data/departs.json', 8000); } catch (e) { instantane = { origines: {} }; }
  return instantane;
}
function offreInstantane(depart, arrivee) {
  const bloc = instantane && instantane.origines ? instantane.origines[depart] : null;
  if (!bloc) return null;
  const offre = (bloc.offres || []).find((x) => x.code === arrivee);
  return offre ? Object.assign({}, offre, { genere: instantane.genere }) : null;
}

async function lireJson(url, delai) {
  const controleur = new AbortController();
  const minuteur = setTimeout(() => controleur.abort(), delai || 9000);
  try {
    const reponse = await fetch(url, { signal: controleur.signal, headers: { accept: 'application/json' } });
    if (!reponse.ok) throw new Error('HTTP ' + reponse.status);
    return await reponse.json();
  } finally { clearTimeout(minuteur); }
}

async function ryanair(parametres) {
  const base = 'https://www.ryanair.com/api/farfnd/v4/' + parametres.chemin + '?' + parametres.requete;
  const essais = [
    () => lireJson(base),
    () => lireJson('https://api.allorigins.win/raw?url=' + encodeURIComponent(base)),
    () => lireJson('https://api.codetabs.com/v1/proxy/?quest=' + encodeURIComponent(base)),
    () => lireJson('https://corsproxy.io/?' + encodeURIComponent(base)),
    () => lireJson('https://api.allorigins.win/get?url=' + encodeURIComponent(base)).then((x) => JSON.parse(x.contents)),
  ];
  let derniere = null;
  for (const essai of essais) {
    try {
      const donnees = await essai();
      if (donnees && Array.isArray(donnees.fares)) return donnees;
    } catch (e) { derniere = e; }
  }
  throw new Error('Tarifs injoignables' + (derniere ? ' (' + derniere.message + ')' : ''));
}

async function volsAllerRetour(depart, arrivee, aller, retour, pax) {
  if (retour) {
    const requete = 'departureAirportIataCode=' + depart + '&arrivalAirportIataCode=' + arrivee
      + '&outboundDepartureDateFrom=' + aller + '&outboundDepartureDateTo=' + ajouterJours(aller, 3)
      + '&inboundDepartureDateFrom=' + retour + '&inboundDepartureDateTo=' + ajouterJours(retour, 3)
      + '&currency=EUR&market=fr-fr&adultPaxCount=' + pax;
    const d = await ryanair({ chemin: 'roundTripFares', requete });
    return (d.fares || []).map((f) => ({
      prix: f.summary && f.summary.price ? f.summary.price.value : null,
      depart: f.outbound.departureDate, arrivee: f.outbound.arrivalDate,
      de: f.outbound.departureAirport.name, vers: f.outbound.arrivalAirport.name,
      retourDepart: f.inbound ? f.inbound.departureDate : null,
      numero: f.outbound.flightNumber,
    })).filter((v) => v.prix != null).sort((a, b) => a.prix - b.prix).slice(0, 6);
  }
  const requete = 'departureAirportIataCode=' + depart + '&arrivalAirportIataCode=' + arrivee
    + '&outboundDepartureDateFrom=' + aller + '&outboundDepartureDateTo=' + ajouterJours(aller, 6)
    + '&currency=EUR&market=fr-fr&adultPaxCount=' + pax;
  const d = await ryanair({ chemin: 'oneWayFares', requete });
  return (d.fares || []).map((f) => ({
    prix: f.outbound && f.outbound.price ? f.outbound.price.value : null,
    depart: f.outbound.departureDate, de: f.outbound.departureAirport.name,
    vers: f.outbound.arrivalAirport.name, numero: f.outbound.flightNumber, retourDepart: null,
  })).filter((v) => v.prix != null).sort((a, b) => a.prix - b.prix).slice(0, 6);
}

async function offresDepuis(depart, aller, pax) {
  const requete = 'departureAirportIataCode=' + depart
    + '&outboundDepartureDateFrom=' + aller + '&outboundDepartureDateTo=' + ajouterJours(aller, 30)
    + '&currency=EUR&market=fr-fr&adultPaxCount=' + pax;
  const d = await ryanair({ chemin: 'oneWayFares', requete });
  return (d.fares || []).map((f) => ({
    prix: f.outbound.price.value, ville: f.outbound.arrivalAirport.city ? f.outbound.arrivalAirport.city.name : f.outbound.arrivalAirport.name,
    code: f.outbound.arrivalAirport.iataCode, date: f.outbound.departureDate,
  })).sort((a, b) => a.prix - b.prix).slice(0, 8);
}

function ajouterJours(dateIso, jours) {
  const d = new Date(dateIso + 'T12:00:00');
  d.setDate(d.getDate() + jours);
  return d.toISOString().slice(0, 10);
}

async function climat(lat, lon) {
  const fin = new Date(Date.now() - 8 * 864e5);
  const debut = new Date(fin); debut.setFullYear(fin.getFullYear() - 3);
  const iso = (d) => d.toISOString().slice(0, 10);
  const url = 'https://archive-api.open-meteo.com/v1/archive?latitude=' + lat + '&longitude=' + lon
    + '&start_date=' + iso(debut) + '&end_date=' + iso(fin)
    + '&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=auto';
  const d = (await lireJson(url, 20000)).daily;
  const mois = Array.from({ length: 12 }, () => ({ tmax: 0, tmin: 0, jours: 0, n: 0 }));
  for (let i = 0; i < d.time.length; i++) {
    const tmax = d.temperature_2m_max[i];
    if (tmax == null) continue;
    const m = Number(d.time[i].slice(5, 7)) - 1;
    mois[m].tmax += tmax; mois[m].tmin += (d.temperature_2m_min[i] == null ? tmax : d.temperature_2m_min[i]);
    if ((d.precipitation_sum[i] || 0) > 1) mois[m].jours++;
    mois[m].n++;
  }
  return mois.map((m) => ({ tmax: m.tmax / m.n, tmin: m.tmin / m.n, jours: (m.jours * 30.44) / Math.max(1, m.n) }));
}

async function meteo(lat, lon) {
  const d = await lireJson('https://api.open-meteo.com/v1/forecast?latitude=' + lat + '&longitude=' + lon
    + '&current=temperature_2m,weather_code&timezone=auto', 12000);
  return { temperature: d.current.temperature_2m, code: d.current.weather_code };
}
function ciel(code) {
  if (code === 0) return 'ciel clair';
  if (code <= 3) return 'peu nuageux';
  if (code <= 48) return 'brouillard';
  if (code <= 67) return 'pluie';
  if (code <= 77) return 'neige';
  if (code <= 82) return 'averses';
  return 'orage';
}

async function geocoder(ville) {
  const url = 'https://geocoding-api.open-meteo.com/v1/search?name=' + encodeURIComponent(ville)
    + '&count=1&language=fr&format=json';
  let derniere = null;
  for (let essai = 0; essai < 3; essai += 1) {
    try {
      const r = await lireJson(url, 12000);
      const v = (r.results || [])[0];
      if (v) return { nom: v.name, pays: v.country, lat: v.latitude, lon: v.longitude, region: v.admin1 || '' };
    } catch (e) { derniere = e; }
    if (essai < 2) await new Promise((ok) => setTimeout(ok, 600));
  }
  throw new Error(derniere ? derniere.message : 'Ville introuvable : ' + ville);
}

async function photoVille(nom) {
  try {
    const r = await lireJson('https://fr.wikipedia.org/w/api.php?action=query&format=json&origin=*&prop=pageimages&piprop=thumbnail&pithumbsize=1400&titles=' + encodeURIComponent(nom), 9000);
    const pages = (r.query && r.query.pages) || {};
    const page = Object.values(pages)[0];
    return page && page.thumbnail && page.thumbnail.source ? page.thumbnail.source : null;
  } catch (e) { return null; }
}

async function lieux(lat, lon) {
  const d = await lireJson('https://fr.wikipedia.org/w/api.php?action=query&list=geosearch&gscoord=' + lat + '%7C' + lon
    + '&gsradius=10000&gslimit=18&format=json&origin=*', 10000);
  const bruts = ((d.query && d.query.geosearch) || []).slice(0, 8);
  if (!bruts.length) return [];
  const titres = bruts.map((p) => p.title).join('|');
  let textes = {};
  try {
    const e = await lireJson('https://fr.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&titles='
      + encodeURIComponent(titres) + '&format=json&origin=*', 10000);
    Object.values((e.query && e.query.pages) || {}).forEach((p) => { textes[p.title] = (p.extract || '').slice(0, 180); });
  } catch (e) { textes = {}; }
  return bruts.map((p) => ({
    titre: p.title, km: Math.round(p.dist / 100) / 10,
    texte: (textes[p.title] || '').replace(/\s+/g, ' ').trim(),
    lien: 'https://fr.wikipedia.org/wiki/' + encodeURIComponent(p.title.replace(/ /g, '_')),
  }));
}

async function hotels(lat, lon) {
  const requete = '[out:json][timeout:20];node["tourism"="hotel"](around:4000,' + lat + ',' + lon + ');out body 60;';
  try {
    const reponse = await fetch('https://overpass-api.de/api/interpreter', {
      method: 'POST', body: new URLSearchParams({ data: requete }),
    });
    const d = await reponse.json();
    return (d.elements || []).filter((e) => e.tags && e.tags.name).map((e) => ({
      nom: e.tags.name, etoiles: Number(e.tags.stars) || null,
      km: Math.round(distance(lat, lon, e.lat, e.lon) * 10) / 10,
    })).filter((h) => h.km <= 4).sort((a, b) => (b.etoiles || 0) - (a.etoiles || 0) || a.km - b.km).slice(0, 8);
  } catch (e) { return []; }
}
function distance(lat1, lon1, lat2, lon2) {
  const R = 6371, rad = Math.PI / 180;
  const dLat = (lat2 - lat1) * rad, dLon = (lon2 - lon1) * rad;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(lat1 * rad) * Math.cos(lat2 * rad) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

// --- affichage ------------------------------------------------------------

function heure(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString('fr-FR', { weekday: 'short', day: '2-digit', month: 'short' })
    + ' · ' + d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
}

function rendreVols() {
  const bloc = $('#blocVols');
  if (!etat.vols.length) {
    bloc.innerHTML = '<h2 class="bloc__titre">' + ic('plane') + ' Vols</h2>'
      + '<p class="bloc__sous">Aucun tarif en vente sur cette liaison aux dates demandées. Ryanair ne dessert peut-être pas ce couple d’aéroports.</p>'
      + '<a class="bouton" href="https://www.google.com/travel/flights?q=' + encodeURIComponent('vols ' + etat.depart.ville + ' ' + etat.arrivee.ville)
      + '" target="_blank" rel="noopener">Comparer sur Google Flights' + ic('arrow') + '</a>';
    return;
  }
  const releve = etat.vols[0].releve;
  const quand = releve ? new Date(releve).toLocaleString('fr-FR', { dateStyle: 'medium', timeStyle: 'short' }) : heure((etat.maj || new Date()).toISOString());
  const lignes = etat.vols.map((v, i) =>
    '<article class="vol' + (i === 0 ? ' vol--meilleur' : '') + '">'
    + '<div class="vol__infos">'
    + '<div class="vol__horaire"><span class="vol__heure">' + esc(heure(v.depart)) + '</span>' + (i === 0 ? '<span class="etiquette">Le moins cher</span>' : '') + '</div>'
    + '<div class="vol__trajet">' + esc(v.de) + ic('arrow') + esc(v.vers) + '</div>'
    + '<div class="vol__meta">' + (v.numero ? 'Vol ' + esc(v.numero) : 'Ryanair') + (v.retourDepart ? ' · retour ' + esc(heure(v.retourDepart)) : '') + '</div>'
    + '</div>'
    + '<div class="vol__prix">' + euros(v.prix) + '<span class="vol__prix-note">prix affiché</span></div>'
    + '<a class="bouton bouton--fort" href="' + lienReservation(v) + '" target="_blank" rel="noopener">Réserver' + ic('arrow') + '</a>'
    + '</article>').join('');
  const source = releve ? 'Dernier relevé enregistré par AILLEURS le ' + esc(quand) : 'Relevés directement chez Ryanair à ' + esc(quand);
  bloc.innerHTML = '<h2 class="bloc__titre">' + ic('plane') + ' Vols <span class="puce puce--reel">Tarifs réels</span></h2>'
    + '<p class="bloc__sous">' + source + ', pour ' + etat.memo.pax + ' voyageur' + (etat.memo.pax > 1 ? 's' : '') + '.</p>'
    + lignes;
}

function lienReservation(v) {
  return 'https://www.ryanair.com/fr/fr/trip/flights/select?adults=' + etat.memo.pax
    + '&dateOut=' + v.depart.slice(0, 10) + '&originIata=' + etat.depart.code + '&destinationIata=' + etat.arrivee.code
    + (v.retourDepart ? '&dateIn=' + v.retourDepart.slice(0, 10) + '&isReturn=true' : '&isReturn=false');
}

function rendreDepuis() {
  const bloc = $('#blocDepuis');
  if (!etat.depuis.length) { bloc.innerHTML = ''; bloc.hidden = true; return; }
  bloc.hidden = false;
  bloc.innerHTML = '<h2 class="bloc__titre">' + ic('compass') + ' Où partir pour moins cher</h2>'
    + '<p class="bloc__sous">Tarifs réels au départ de ' + esc(etat.depart.ville) + ' sur les 30 prochains jours.</p>'
    + '<ul class="offres">' + etat.depuis.map((o) =>
      '<li class="offre"><span class="offre__code">' + esc(o.code) + '</span><div><div class="offre__ville">' + esc(o.ville) + '</div>'
      + '<div class="offre__date">' + esc(heure(o.date)) + '</div></div>'
      + '<span class="offre__prix">' + euros(o.prix) + '</span></li>').join('') + '</ul>';
}

function rendreHotels() {
  const bloc = $('#blocHotels');
  if (!etat.hotels.length) {
    bloc.innerHTML = '<h2 class="bloc__titre">' + ic('bed') + ' Hôtels</h2><p class="bloc__sous">Aucun hôtel recensé dans OpenStreetMap à moins de 4 km.</p>';
    return;
  }
  const nomVille = (etat.ville && etat.ville.nom) || etat.arrivee.ville;
  const lien = 'https://www.booking.com/searchresults.fr.html?ss=' + encodeURIComponent(nomVille)
    + '&checkin=' + etat.memo.aller + (etat.memo.retour ? '&checkout=' + etat.memo.retour : '')
    + '&group_adults=' + etat.memo.pax;
  bloc.innerHTML = '<h2 class="bloc__titre">' + ic('bed') + ' Hôtels</h2>'
    + '<p class="bloc__sous">Établissements réels, triés par catégorie puis par distance au centre. Les tarifs se consultent chez le vendeur.</p>'
    + '<ul class="liste">' + etat.hotels.map((h) =>
      '<li><span class="liste__rang">' + ic('bed') + '</span><div><div class="liste__titre">' + esc(h.nom) + '</div>'
      + '<div class="liste__texte">' + (h.etoiles ? h.etoiles + ' étoiles' : 'catégorie non renseignée') + ' · '
      + String(h.km).replace('.', ',') + ' km du centre</div></div></li>').join('') + '</ul>'
    + '<a class="bouton bouton--fort" href="' + lien + '" target="_blank" rel="noopener">Voir les prix datés' + ic('arrow') + '</a>';
}

function rendreLieux() {
  const bloc = $('#blocLieux');
  if (!etat.lieux.length) {
    bloc.innerHTML = '<h2 class="bloc__titre">' + ic('pin') + ' À voir</h2><p class="bloc__sous">Aucun lieu référencé à moins de 12 km.</p>';
    return;
  }
  bloc.innerHTML = '<h2 class="bloc__titre">' + ic('pin') + ' À voir</h2>'
    + '<p class="bloc__sous">Lieux réels géolocalisés autour du centre, avec leur fiche.</p>'
    + '<ul class="liste">' + etat.lieux.map((l, i) =>
      '<li><span class="liste__rang">' + (i + 1) + '</span><div><div class="liste__titre">' + esc(l.titre)
      + ' <span class="liste__texte">· ' + String(l.km).replace('.', ',') + ' km</span></div>'
      + (l.texte ? '<div class="liste__texte">' + esc(l.texte) + '…</div>' : '')
      + '<a class="lien" href="' + l.lien + '" target="_blank" rel="noopener">Fiche Wikipédia' + ic('arrow') + '</a></div></li>').join('') + '</ul>';
}

function rendreSaisons() {
  const c = etat.climat;
  const note = c.map((m, i) => ({
    i,
    valeur: Math.round((Math.max(0, 1 - Math.abs(m.tmax - 23) / 16) * 0.55 + Math.max(0, 1 - m.jours / 18) * 0.45) * 100),
  }));
  const meilleurs = [...note].sort((a, b) => b.valeur - a.valeur).slice(0, 2).map((n) => n.i);
  const max = Math.max(...c.map((m) => m.tmax)), min = Math.min(...c.map((m) => m.tmax));
  $('#blocSaisons').innerHTML = '<h2 class="bloc__titre">' + ic('calendar') + ' Quand partir</h2>'
    + '<p class="bloc__sous">Moyennes mesurées sur trois ans (température maximale, jours de pluie).</p>'
    + c.map((m, i) => {
      const largeur = 8 + ((m.tmax - min) / Math.max(1, max - min)) * 92;
      return '<div class="mois' + (meilleurs.includes(i) ? ' mois--best' : '') + '">'
        + '<span class="mois__nom">' + MOIS_COURTS[i] + '</span>'
        + '<span class="mois__barre"><span class="mois__remplissage' + (meilleurs.includes(i) ? ' bon' : '')
        + '" style="width:' + largeur.toFixed(0) + '%"></span></span>'
        + '<span class="mois__valeur">' + Math.round(m.tmax) + '° · ' + Math.round(m.jours) + 'j</span></div>';
    }).join('')
    + '<div class="conseil">' + ic('sun') + '<p><strong>Meilleur compromis :</strong> ' + meilleurs.map((i) => MOIS[i]).join(' et ') + '.</p></div>'
    + '<p class="texte texte--espace">La fréquentation touristique n’est pas publiée : ce classement ne s’appuie que sur la météo mesurée.</p>';
}

function rendreAlertes() {
  const seuil = etat.memo.seuil || '';
  const actif = etat.memo.alerte === true;
  $('#blocAlertes').innerHTML = '<h2 class="bloc__titre">' + ic('bell') + ' Alerte de prix</h2>'
    + '<p class="bloc__sous">Prévenu dès qu’un tarif réel passe sous votre seuil, tant que la page est ouverte.</p>'
    + '<div class="alerte"><label class="champ"><span class="champ__label">Seuil (€)</span>'
    + '<input class="champ__input" id="seuil" type="number" min="10" step="5" value="' + esc(seuil) + '" placeholder="60"></label>'
    + '<button class="bouton bouton--fort" type="button" id="boutonAlerte">' + (actif ? 'Mettre à jour' : 'Activer') + '</button></div>'
    + '<div class="etat-alerte" id="etatAlerte">' + (actif
      ? 'Surveillance active : ' + esc(etat.memo.route) + ', seuil ' + euros(etat.memo.seuil)
      : 'Aucune surveillance en cours.') + '</div>';
  $('#boutonAlerte').addEventListener('click', async () => {
    const seuilSaisi = Number($('#seuil').value);
    if (!seuilSaisi || seuilSaisi < 10) { $('#etatAlerte').textContent = 'Indiquez un seuil supérieur à 10 €.'; return; }
    etat.memo.seuil = seuilSaisi;
    etat.memo.alerte = true;
    etat.memo.route = etat.depart.ville + ' – ' + etat.arrivee.ville;
    etat.memo.cle = etat.depart.code + '-' + etat.arrivee.code;
    sauver();
    if ('Notification' in window && Notification.permission !== 'granted') {
      try { await Notification.requestPermission(); } catch (e) {}
    }
    $('#etatAlerte').textContent = 'Surveillance active : ' + etat.memo.route + ', seuil ' + euros(seuilSaisi) + '.';
    verifier();
  });
}

function verifier() {
  if (etat.memo.alerte !== true || !etat.vols.length) return;
  const meilleur = etat.vols[0];
  if (meilleur.prix > etat.memo.seuil) return;
  const signature = etat.memo.cle + ':' + meilleur.prix;
  if (etat.memo.vue === signature) return;
  etat.memo.vue = signature; sauver();
  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification('AILLEURS — tarif sous votre seuil', {
      body: euros(meilleur.prix) + ' ' + etat.memo.route, icon: './icons/icon-192.png',
    });
  }
  const el = $('#etatAlerte');
  if (el) el.textContent = 'Seuil atteint : ' + euros(meilleur.prix) + ' ' + etat.memo.route;
}

function rendreIndisponible() {
  const texte = 'Les informations locales n’ont pas pu être chargées pour le moment. Relancez la recherche dans un instant.';
  $('#blocSaisons').innerHTML = '<h2 class="bloc__titre">' + ic('calendar') + ' Quand partir</h2><p class="bloc__sous">' + texte + '</p>';
  $('#blocLieux').innerHTML = '<h2 class="bloc__titre">' + ic('pin') + ' À voir</h2><p class="bloc__sous">' + texte + '</p>';
  $('#blocHotels').innerHTML = '<h2 class="bloc__titre">' + ic('bed') + ' Hôtels</h2><p class="bloc__sous">' + texte + '</p>';
}

// --- recherche ------------------------------------------------------------

async function chercher(evenement) {
  if (evenement) evenement.preventDefault();
  await chargerInstantane();
  const a = trouverAeroport($('#depart').value);
  const b = trouverAeroport($('#destination').value);
  if (!a) { message('Aéroport de départ inconnu. Écrivez une ville de la liste ou un code IATA.'); return; }
  if (!b) { message('Destination inconnue. Écrivez une ville de la liste ou un code IATA.'); return; }
  const aller = $('#dateAller').value;
  const retour = $('#dateRetour').value;
  const pax = Math.max(1, Math.min(9, Number($('#voyageurs').value) || 1));

  etat.depart = a; etat.arrivee = b; etat.ville = null;
  etat.memo.aller = aller; etat.memo.retour = retour; etat.memo.pax = pax;
  etat.memo.depart = $('#depart').value; etat.memo.destination = $('#destination').value;
  sauver();

  $('#boutonChercher').disabled = true;
  $('#boutonTexte').textContent = 'Recherche…';
  message('');
  setEtat('Lecture des tarifs', 'occupe');

  const erreurs = [];
  await chargerInstantane();
  const vols = await volsAllerRetour(a.code, b.code, aller, retour, pax).catch((e) => { erreurs.push(e.message); return null; });
  let depuis = await offresDepuis(a.code, aller, pax).catch(() => []);
  etat.vols = vols || [];
  if (!etat.vols.length) {
    const releve = offreInstantane(a.code, b.code);
    if (releve) {
      etat.vols = [{ prix: releve.prix, depart: releve.date, de: a.aeroport, vers: b.aeroport, numero: releve.numero, retourDepart: null, releve: releve.genere }];
      erreurs.length = 0;
    }
  }
  if (!depuis.length) {
    const bloc = instantane.origines ? instantane.origines[a.code] : null;
    depuis = bloc ? (bloc.offres || []).slice(0, 8).map((x) => ({ prix: x.prix, ville: x.ville, code: x.code, date: x.date })) : [];
  }
  etat.depuis = depuis;

  const ville = await geocoder(b.ville).catch(() => null);
  if (ville) {
    const [clim, temps, l, h, photo] = await Promise.all([
      climat(ville.lat, ville.lon).catch(() => null),
      meteo(ville.lat, ville.lon).catch(() => null),
      lieux(ville.lat, ville.lon).catch(() => []),
      hotels(ville.lat, ville.lon).catch(() => []),
      photoVille(ville.nom).catch(() => null),
    ]);
    etat.ville = ville; etat.climat = clim; etat.lieux = l; etat.hotels = h;
    etat.maj = new Date();
    const sourceImage = photo || './assets/voyage-plage.jpg';
    const credit = photo ? 'Photo · Wikipédia' : 'Illustration';
    const altImage = photo ? 'Vue de ' + ville.nom : 'Illustration de voyage';
    $('#enteteDestination').innerHTML = '<figure class="entete__photo"><img src="' + esc(sourceImage) + '" alt="' + esc(altImage) + '" decoding="async"><figcaption class="entete__credit">' + credit + '</figcaption></figure>'
      + '<div class="entete__corps"><div>'
      + '<p class="entete__eyebrow">' + ic('plane') + '<span>' + esc(a.code) + ' → ' + esc(b.code) + '</span></p>'
      + '<h1>' + esc(ville.nom || b.ville) + '</h1>'
      + '<p class="sous">' + esc(a.aeroport) + ' vers ' + esc(b.aeroport) + ' · ' + esc(ville.pays || '') + ' · relevé à ' + etat.maj.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) + '</p></div>'
      + (temps ? '<div class="meteo">' + ic(temps.code <= 2 ? 'sun' : 'cloud') + '<div><div class="meteo__valeur">' + Math.round(temps.temperature) + '°</div>'
        + '<div class="meteo__detail">' + ciel(temps.code) + ' maintenant</div></div></div>' : '')
      + '</div>';
    if (clim) rendreSaisons(); else $('#blocSaisons').innerHTML = '<h2 class="bloc__titre">' + ic('calendar') + ' Quand partir</h2><p class="bloc__sous">Climat indisponible pour cette ville.</p>';
    rendreLieux(); rendreHotels();
  } else {
    etat.climat = null; etat.lieux = []; etat.hotels = []; etat.ville = null;
    $('#enteteDestination').innerHTML = '<div class="entete__corps"><div>'
      + '<p class="entete__eyebrow">' + ic('plane') + '<span>' + esc(a.code) + ' → ' + esc(b.code) + '</span></p>'
      + '<h1>' + esc(b.ville) + '</h1><p class="sous">' + esc(a.aeroport) + ' vers ' + esc(b.aeroport) + '</p></div></div>';
    rendreIndisponible();
  }

  etat.maj = etat.maj || new Date();
  rendreVols(); rendreDepuis(); rendreAlertes();
  $('#resultats').hidden = false;

  if (erreurs.length && !etat.vols.length) {
    setEtat('Tarifs indisponibles', 'erreur');
    message('Les tarifs n’ont pas pu être lus (' + erreurs[0] + '). Réessayez dans un instant.');
  } else if (!etat.vols.length) {
    setEtat('Aucun tarif en vente');
  } else {
    setEtat('Tarifs réels à jour');
    verifier();
  }
  $('#boutonChercher').disabled = false;
  $('#boutonTexte').textContent = 'Chercher';
}

function initialiser() {
  const champ = $('#listeAeroports');
  champ.innerHTML = AEROPORTS.map((a) => '<option value="' + a[1] + ' (' + a[0] + ')">' + a[2] + '</option>').join('');

  const dans = (jours) => { const d = new Date(Date.now() + jours * 864e5); return d.toISOString().slice(0, 10); };
  $('#dateAller').value = dans(45);
  $('#dateAller').min = dans(1);
  $('#dateRetour').value = dans(52);
  $('#dateRetour').min = dans(2);
  $('#voyageurs').value = etat.memo.pax || 1;

  if (etat.memo.depart) $('#depart').value = etat.memo.depart;
  if (etat.memo.destination) $('#destination').value = etat.memo.destination;
  if (etat.memo.aller) $('#dateAller').value = etat.memo.aller;
  if (etat.memo.retour) $('#dateRetour').value = etat.memo.retour;

  $('#formRecherche').addEventListener('submit', chercher);

  $('#depart').addEventListener('blur', () => {
    const a = trouverAeroport($('#depart').value);
    $('#aideDepart').textContent = a ? a.aeroport + ' (' + a.code + ')' : 'Aéroport inconnu';
  });
  $('#destination').addEventListener('blur', () => {
    const a = trouverAeroport($('#destination').value);
    $('#aideDestination').textContent = a ? a.aeroport + ' (' + a.code + ')' : 'Aéroport inconnu';
  });

  setInterval(() => {
    if (!document.hidden && etat.depart && etat.arrivee) {
      volsAllerRetour(etat.depart.code, etat.arrivee.code, $('#dateAller').value, $('#dateRetour').value, etat.memo.pax)
        .then((v) => { if (v && v.length) { etat.vols = v; etat.maj = new Date(); rendreVols(); verifier(); } })
        .catch(() => {});
    }
  }, 30 * 60 * 1000);

  if (etat.memo.depart && etat.memo.destination) chercher();
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
  }
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initialiser);
else initialiser();
"""

MANIFESTE = r"""{
  "name": "AILLEURS — assistant voyage",
  "short_name": "AILLEURS",
  "description": "Vols réels, climat mesuré, lieux à voir et hôtels : un voyage clair, sans compte.",
  "lang": "fr",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "portrait-primary",
  "background_color": "#FFFFFF",
  "theme_color": "#FFFFFF",
  "icons": [
    {
      "src": "./icons/icon-192.png",
      "sizes": "192x192",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "./icons/icon-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "any"
    },
    {
      "src": "./icons/icon-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "maskable"
    }
  ]
}
"""

SERVICE_WORKER = r"""// AILLEURS — coquille mise en cache, donnees toujours en reseau.
const VERSION = 'ailleurs-v3';
const SHELL = ['./', 'index.html', 'assets/app.css?v=3', 'assets/app.js?v=3',
  'assets/voyage-hero.jpg', 'assets/voyage-plage.jpg',
  'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png'];
const url = (chemin) => new URL(chemin, self.registration.scope).href;

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(SHELL.map(url))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((cles) => Promise.all(cles.filter((c) => c !== VERSION).map((c) => caches.delete(c))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const cible = new URL(e.request.url);
  if (e.request.method !== 'GET' || cible.origin !== self.location.origin) return;
  // Les pages passent toujours par le reseau d'abord : un nouveau deploiement est visible tout de suite.
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then((reponse) => {
      if (reponse && reponse.ok) { const copie = reponse.clone(); caches.open(VERSION).then((c) => c.put(e.request, copie)); }
      return reponse;
    }).catch(() => caches.match(e.request).then((cache) => cache || caches.match(url('index.html')))));
    return;
  }
  e.respondWith(caches.match(e.request).then((cache) => cache || fetch(e.request).then((reponse) => {
    if (reponse && reponse.ok) { const copie = reponse.clone(); caches.open(VERSION).then((c) => c.put(e.request, copie)); }
    return reponse;
  })));
});
"""

ICONE_192_PNG = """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"""
ICONE_512_PNG = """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"""


def ecrire(chemin_relatif, contenu):
    chemin = os.path.join(SITE, chemin_relatif)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write(contenu)
    return len(contenu.encode("utf-8"))


def ecrire_png(chemin_relatif, donnees_base64):
    """Écrit une icône PNG fournie en base64 (dégradé corail et pictogramme blanc)."""
    chemin = os.path.join(SITE, chemin_relatif)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "wb") as fichier:
        fichier.write(base64.b64decode(donnees_base64))
    return os.path.getsize(chemin)


def construire():
    if not verifier_environnement():
        return 1

    print(NOM + " — construction")
    print("Accroche : " + ACCROCHE)
    if FOURNISSEUR_REQUIS:
        print("Note : les prix viennent de Ryanair en direct, jamais d'une estimation.")

    os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "icons"), exist_ok=True)

    ecrire("index.html", HTML)
    ecrire("assets/app.css", CSS)
    ecrire("assets/app.js", JS)
    ecrire("manifest.webmanifest", MANIFESTE)
    ecrire("sw.js", SERVICE_WORKER)
    ecrire("icons/icon.svg", ICONE_SVG)
    ecrire_png("icons/icon-192.png", ICONE_192_PNG)
    ecrire_png("icons/icon-512.png", ICONE_512_PNG)

    print("Fichiers écrits dans " + SITE)
    for dossier, _, fichiers in os.walk(SITE):
        for nom in sorted(fichiers):
            chemin = os.path.join(dossier, nom)
            print("  " + os.path.relpath(chemin, SITE) + "  " + str(os.path.getsize(chemin)) + " octets")
    print("Les photos d'illustration restent dans site/assets : voyage-hero.jpg et voyage-plage.jpg.")
    print("Ouvrir " + os.path.join(SITE, "index.html") + " dans un navigateur, ou publier le dossier site/.")
    return 0


def verifier():
    """Contrôle que tout ce que la page référence existe réellement."""
    obligatoires = ["index.html", "assets/app.css", "assets/app.js", "manifest.webmanifest", "sw.js",
                    "assets/voyage-hero.jpg", "assets/voyage-plage.jpg",
                    "icons/icon.svg", "icons/icon-192.png", "icons/icon-512.png"]
    manquants = [f for f in obligatoires if not os.path.exists(os.path.join(SITE, f))]
    if manquants:
        print("Fichiers manquants : " + ", ".join(manquants))
        return False

    page = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
    for reference in ["assets/app.css", "assets/app.js", "manifest.webmanifest", "icons/icon.svg", "assets/voyage-hero.jpg"]:
        if reference not in page:
            print("Référence absente de index.html : " + reference)
            return False

    worker = open(os.path.join(SITE, "sw.js"), encoding="utf-8").read()
    for nom in ["index.html", "assets/app.css", "assets/app.js", "manifest.webmanifest", "assets/voyage-hero.jpg"]:
        if nom not in worker:
            print("Le service worker ne met pas en cache : " + nom)
            return False

    script = open(os.path.join(SITE, "assets", "app.js"), encoding="utf-8").read()
    for fonction in ["geocoder", "climat", "photoVille", "lieux", "hotels", "volsAllerRetour", "rendreVols"]:
        if fonction not in script:
            print("Fonction absente de app.js : " + fonction)
            return False

    print("Contrôle terminé : " + str(len(obligatoires)) + " fichiers attendus, tous présents.")
    return True


if __name__ == "__main__":
    code = construire()
    if code == 0 and "--verifier" in sys.argv:
        if verifier():
            print("Le site est complet et installable.")
        else:
            print("Le site est incomplet.")
            code = 2
    sys.exit(code)
