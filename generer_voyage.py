# -*- coding: utf-8 -*-
"""
AILLEURS — generateur de l'assistant voyage.
Le script ecrit un site complet (HTML, CSS, JavaScript, manifeste, service worker, icones)
puis affiche ce qu'il a produit. Aucune dependance, aucun compte, aucune cle.

Utilisation :
    python3 generer_voyage.py            # ecrit le site dans ./site
    python3 generer_voyage.py --verifier  # ecrit puis controle les fichiers
"""

import os
import struct
import sys
import zlib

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
        print("Python 3.8 ou plus recent est necessaire.")
        return False
    if not os.access(RACINE, os.W_OK):
        print("Le dossier n'est pas accessible en ecriture.")
        return False
    return True


def _chunk(nom, donnees):
    return (struct.pack(">I", len(donnees)) + nom + donnees
            + struct.pack(">I", zlib.crc32(nom + donnees) & 0xFFFFFFFF))


def ecrire_png(chemin, taille):
    """Un carre degrade bleu nuit avec un disque ambre : l'icone de l'application."""
    pixels = bytearray()
    for y in range(taille):
        pixels.append(0)
        for x in range(taille):
            f = (x + y) / (2.0 * taille)
            r = int(7 + 12 * f)
            v = int(11 + 20 * f)
            b = int(20 + 46 * f)
            dx = x - taille * 0.5
            dy = y - taille * 0.5
            d = (dx * dx + dy * dy) ** 0.5
            if d < taille * 0.30:
                r, v, b = 255, 183, 3
            elif d < taille * 0.355:
                r, v, b = 255, 255, 255
            pixels += bytes((r, v, b, 255))
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">IIBBBBB", taille, taille, 8, 6, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(bytes(pixels), 9))
           + _chunk(b"IEND", b""))
    with open(chemin, "wb") as fichier:
        fichier.write(png)


ICONE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#070b14"/><stop offset="1" stop-color="#132043"/>
  </linearGradient></defs>
  <rect width="64" height="64" rx="14" fill="url(#g)"/>
  <circle cx="32" cy="32" r="17" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="2"/>
  <circle cx="32" cy="32" r="9" fill="#ffb703"/>
  <path d="M32 9v6M32 49v6M9 32h6M49 32h6" stroke="#4cc9f0" stroke-width="2.5" stroke-linecap="round"/>
</svg>"""

# ---------------------------------------------------------------------------
# 3. La page : structure HTML
# ---------------------------------------------------------------------------

HTML = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AILLEURS — vols au juste prix, saison et adresses</title>
<meta name="description" content="Prix de vols releves en direct, hotels, lieux a voir et bonne saison.">
<meta name="theme-color" content="#070b14">
<link rel="manifest" href="./manifest.webmanifest">
<link rel="icon" href="./icons/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="./icons/icon-192.png">
<link rel="stylesheet" href="./assets/app.css">
</head>
<body>
<a class="saut" href="#recherche">Aller a la recherche</a>

<header class="top">
  <div class="marque">
    <span class="marque__pastille" aria-hidden="true"></span>
    <span class="marque__nom">AILLEURS</span>
  </div>
  <p class="marque__accroche">__ACCROCHE__</p>
  <div class="top__etat" id="etatReseau"><span class="point"></span><span id="etatTexte">Pret</span></div>
</header>

<main>
  <section class="carte recherche" id="recherche">
    <form id="formRecherche" autocomplete="on">
      <div class="grille">
        <label class="champ">
          <span class="champ__label">Depart</span>
          <input class="champ__input" id="depart" name="depart" placeholder="Beauvais" required list="listeAeroports">
          <span class="champ__aide" id="aideDepart"></span>
        </label>
        <label class="champ">
          <span class="champ__label">Destination</span>
          <input class="champ__input" id="destination" name="destination" placeholder="Lisbonne" required list="listeAeroports">
          <span class="champ__aide" id="aideDestination"></span>
        </label>
        <label class="champ">
          <span class="champ__label">Aller</span>
          <input class="champ__input" id="dateAller" name="dateAller" type="date" required>
        </label>
        <label class="champ">
          <span class="champ__label">Retour</span>
          <input class="champ__input" id="dateRetour" name="dateRetour" type="date">
        </label>
        <label class="champ">
          <span class="champ__label">Voyageurs</span>
          <input class="champ__input" id="voyageurs" name="voyageurs" type="number" min="1" max="9" value="1">
        </label>
        <button class="bouton bouton--fort" type="submit" id="boutonChercher">
          <span id="boutonTexte">Chercher</span>
        </button>
      </div>
      <datalist id="listeAeroports"></datalist>
    </form>
    <p class="note" id="noteDonnees">Vols : tarifs reels releves a l'instant. Hotels et lieux : donnees OpenStreetMap et Wikipedia. Aucun chiffre n'est invente.</p>
  </section>

  <div id="message" class="message" hidden></div>

  <section id="resultats" hidden>
    <div class="carte entete" id="enteteDestination"></div>

    <div class="colonnes">
      <div class="colonne">
        <section class="carte bloc" id="blocVols"></section>
        <section class="carte bloc" id="blocHotels"></section>
        <section class="carte bloc" id="blocLieux"></section>
      </div>
      <div class="colonne">
        <section class="carte bloc" id="blocSaisons"></section>
        <section class="carte bloc" id="blocAlertes"></section>
        <section class="carte bloc" id="blocDepuis"></section>
      </div>
    </div>
  </section>

  <section class="carte bloc" id="blocSources">
    <h2 class="bloc__titre">D'ou viennent les chiffres</h2>
    <ul class="liste">
      <li><span class="liste__rang">1</span><div><div class="liste__titre">Vols</div>
        <div class="liste__texte">Tarifs Ryanair releves en direct (API publique de la compagnie), horodates a la minute. Aucun prix estime.</div></div></li>
      <li><span class="liste__rang">2</span><div><div class="liste__titre">Climat</div>
        <div class="liste__texte">Moyennes reelles des trois dernieres annees, Open-Meteo, station la plus proche.</div></div></li>
      <li><span class="liste__rang">3</span><div><div class="liste__titre">Lieux</div>
        <div class="liste__texte">Articles geolocalises de Wikipedia dans un rayon de 12 km.</div></div></li>
      <li><span class="liste__rang">4</span><div><div class="liste__titre">Hotels</div>
        <div class="liste__texte">Etablissements reels recenses dans OpenStreetMap. Les tarifs des chambres ne sont pas publics : un lien ouvre la recherche datee.</div></div></li>
    </ul>
    <p class="texte" style="margin-top:12px">Les prix affiches correspondent a la date et au nombre de voyageurs demandes. Ils peuvent changer a tout moment : le tarif qui compte est celui de la compagnie au moment du paiement.</p>
  </section>
</main>

<footer class="pied">
  <p>AILLEURS — vols Ryanair, climat Open-Meteo, lieux Wikipedia, hotels OpenStreetMap. Aucune reservation, aucun compte.</p>
</footer>

<script type="module" src="./assets/app.js?v=4"></script>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# 4. La feuille de style
# ---------------------------------------------------------------------------

CSS = """/* AILLEURS — theme nuit, ambre et cyan. */
:root{
  --bg:#070b14; --panneau:#0e1526; --panneau2:#121b31; --ligne:#1e2742;
  --texte:#e9efff; --sourdine:#93a0bf; --ambre:#ffb703; --cyan:#4cc9f0; --violet:#7b61ff;
  --vert:#33d69f; --rouge:#ff6b6b; --rayon:18px;
  --ombre:0 18px 50px rgba(0,0,0,.45);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  background:
    radial-gradient(1100px 620px at 82% -10%, rgba(123,97,255,.20), transparent 62%),
    radial-gradient(900px 520px at 4% 0%, rgba(76,201,240,.14), transparent 60%),
    var(--bg);
  color:var(--texte); min-height:100vh; line-height:1.55;
  -webkit-font-smoothing:antialiased;
}
.saut{position:absolute;left:-9999px}
.saut:focus{left:12px;top:12px;background:var(--ambre);color:#111;padding:8px 12px;border-radius:10px;z-index:50}

.top{
  max-width:1180px;margin:0 auto;padding:28px 20px 10px;
  display:flex;flex-wrap:wrap;align-items:center;gap:14px;
}
.marque{display:flex;align-items:center;gap:10px}
.marque__pastille{
  width:16px;height:16px;border-radius:50%;background:var(--ambre);
  box-shadow:0 0 0 4px rgba(255,183,3,.16),0 0 22px rgba(255,183,3,.55);
  animation:pulse 3.2s ease-in-out infinite;
}
@keyframes pulse{0%,100%{box-shadow:0 0 0 4px rgba(255,183,3,.16),0 0 22px rgba(255,183,3,.5)}50%{box-shadow:0 0 0 9px rgba(255,183,3,.05),0 0 30px rgba(255,183,3,.75)}}
.marque__nom{font-weight:800;letter-spacing:.22em;font-size:17px}
.marque__accroche{margin:0;color:var(--sourdine);font-size:14px;flex:1 1 320px}
.top__etat{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--sourdine);
  border:1px solid var(--ligne);border-radius:999px;padding:6px 12px;background:rgba(18,27,49,.7)}
.top__etat .point{width:7px;height:7px;border-radius:50%;background:var(--vert);box-shadow:0 0 10px var(--vert)}
.top__etat.occupe .point{background:var(--ambre);box-shadow:0 0 10px var(--ambre)}
.top__etat.erreur .point{background:var(--rouge);box-shadow:0 0 10px var(--rouge)}

main{max-width:1180px;margin:0 auto;padding:14px 20px 60px;display:flex;flex-direction:column;gap:18px}

.carte{
  background:linear-gradient(180deg,rgba(18,27,49,.96),rgba(14,21,38,.96));
  border:1px solid var(--ligne);border-radius:var(--rayon);box-shadow:var(--ombre);
}
.recherche{padding:18px}
.grille{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;align-items:end}
.champ{display:flex;flex-direction:column;gap:6px;min-width:0}
.champ__label{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--sourdine)}
.champ__input{
  width:100%;padding:12px 13px;border-radius:12px;border:1px solid var(--ligne);
  background:#0a1122;color:var(--texte);font-size:15px;font-family:inherit;
  transition:border-color .18s,box-shadow .18s;
}
.champ__input:focus{outline:none;border-color:var(--cyan);box-shadow:0 0 0 3px rgba(76,201,240,.16)}
.bouton{
  padding:12px 18px;border-radius:12px;border:1px solid var(--ligne);background:#16203a;
  color:var(--texte);font-size:15px;font-weight:600;font-family:inherit;cursor:pointer;
  transition:transform .15s,background .18s,box-shadow .18s;
}
.bouton:hover{background:#1b284b;transform:translateY(-1px)}
.bouton--fort{
  background:linear-gradient(120deg,var(--ambre),#ff8f00);color:#20160a;border:none;
  box-shadow:0 10px 26px rgba(255,143,0,.28);
}
.bouton--fort:hover{box-shadow:0 14px 32px rgba(255,143,0,.4)}
.bouton[disabled]{opacity:.55;cursor:progress;transform:none}
.note{margin:12px 2px 0;color:var(--sourdine);font-size:12.5px}

.message{
  padding:14px 16px;border-radius:14px;border:1px solid rgba(255,107,107,.4);
  background:rgba(255,107,107,.09);color:#ffd9d9;font-size:14px;
}
.message.ok{border-color:rgba(51,214,159,.4);background:rgba(51,214,159,.09);color:#c8ffe9}

.entete{padding:20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}
.entete h1{margin:0;font-size:clamp(22px,3.4vw,32px);letter-spacing:-.02em}
.entete .sous{margin:4px 0 0;color:var(--sourdine);font-size:14px}
.meteo{display:flex;align-items:center;gap:12px;background:#0a1122;border:1px solid var(--ligne);
  border-radius:14px;padding:10px 16px}
.meteo__valeur{font-size:26px;font-weight:700}
.meteo__detail{font-size:12.5px;color:var(--sourdine)}

.colonnes{display:grid;grid-template-columns:1.55fr 1fr;gap:18px;align-items:start}
.colonne{display:flex;flex-direction:column;gap:18px;min-width:0}
.bloc{padding:18px}
.bloc__titre{margin:0 0 4px;font-size:15px;letter-spacing:.02em;display:flex;align-items:center;gap:8px}
.bloc__sous{margin:0 0 14px;color:var(--sourdine);font-size:13px}
.texte{margin:0;color:#c3cde6;font-size:14px}
.puce{font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;padding:3px 8px;border-radius:999px;
  border:1px solid var(--ligne);color:var(--sourdine);background:#0a1122}
.puce--estime{border-color:rgba(255,183,3,.45);color:#ffd479;background:rgba(255,183,3,.08)}
.puce--reel{border-color:rgba(51,214,159,.45);color:#9dffdc;background:rgba(51,214,159,.08)}

.ligne{display:grid;grid-template-columns:1.2fr .9fr .8fr .8fr;gap:10px;padding:12px 10px;border-radius:12px;
  align-items:center;border-bottom:1px solid rgba(30,39,66,.7)}
.ligne:last-child{border-bottom:none}
.ligne--entete{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--sourdine);border-bottom:1px solid var(--ligne)}
.ligne__prix{font-weight:700;font-size:17px;color:var(--ambre)}
.ligne__prix small{font-weight:400;font-size:11px;color:var(--sourdine)}
.ligne--meilleur{background:rgba(255,183,3,.07);border:1px solid rgba(255,183,3,.3)}
.ligne__compagnie{font-weight:600}
.ligne__meta{font-size:12.5px;color:var(--sourdine)}
.etiquette{display:inline-block;font-size:11px;padding:2px 8px;border-radius:999px;background:rgba(51,214,159,.12);color:#9dffdc;margin-left:8px}

.liste{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.liste li{display:flex;gap:12px;align-items:flex-start;padding-bottom:10px;border-bottom:1px solid rgba(30,39,66,.6)}
.liste li:last-child{border-bottom:none;padding-bottom:0}
.liste__rang{flex:0 0 26px;height:26px;border-radius:50%;display:grid;place-items:center;
  background:#0a1122;border:1px solid var(--ligne);font-size:12px;color:var(--sourdine)}
.liste__titre{font-weight:600;font-size:14.5px}
.liste__texte{font-size:12.5px;color:var(--sourdine)}
.lien{color:var(--cyan);text-decoration:none;font-size:12.5px}
.lien:hover{text-decoration:underline}

.mois{display:grid;grid-template-columns:52px 1fr 52px;gap:10px;align-items:center;margin-bottom:8px;font-size:12.5px}
.mois__nom{color:var(--sourdine);text-transform:capitalize}
.mois__barre{height:9px;border-radius:999px;background:#0a1122;border:1px solid var(--ligne);overflow:hidden}
.mois__remplissage{height:100%;background:linear-gradient(90deg,var(--cyan),var(--violet))}
.mois__remplissage.bon{background:linear-gradient(90deg,var(--ambre),var(--vert))}
.mois__valeur{text-align:right;color:var(--sourdine)}
.mois--best .mois__nom{color:var(--ambre);font-weight:600}

.alerte{display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap;margin-top:6px}
.alerte .champ{flex:1 1 120px}
.etat-alerte{margin-top:12px;font-size:13px;color:var(--sourdine);display:flex;flex-direction:column;gap:6px}
.details{margin-top:12px;border-top:1px solid var(--ligne);padding-top:12px}
.details summary{cursor:pointer;font-size:13.5px;color:var(--cyan)}
.details code{background:#0a1122;padding:2px 6px;border-radius:6px;font-size:12px}
.pied{max-width:1180px;margin:0 auto;padding:0 20px 40px;color:var(--sourdine);font-size:12px}

.squelette{height:14px;border-radius:6px;background:linear-gradient(90deg,#131c33,#1b2745,#131c33);
  background-size:200% 100%;animation:brille 1.2s linear infinite}
@keyframes brille{0%{background-position:200% 0}100%{background-position:-200% 0}}
.apparait{animation:apparait .35s ease-out both}
@keyframes apparait{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}

@media (max-width:980px){
  .colonnes{grid-template-columns:1fr}
  .grille{grid-template-columns:repeat(3,1fr)}
}
@media (max-width:620px){
  .grille{grid-template-columns:repeat(2,1fr)}
  .recherche,.bloc,.entete{padding:15px}
  .ligne{grid-template-columns:1.3fr .9fr;row-gap:4px}
  .ligne__duree{display:none}
  .top{padding-top:18px}
}
@media (prefers-reduced-motion:reduce){
  *{animation:none!important;transition:none!important}
}
.champ__aide{font-size:11.5px;color:var(--sourdine);min-height:14px}
.liste__prix{color:var(--ambre);font-weight:700;font-size:13px;margin-left:6px}
a.bouton{text-decoration:none;display:inline-block}

"""

# ---------------------------------------------------------------------------
# 5. Le comportement : tarifs reels, climat, lieux, hotels, alertes
# ---------------------------------------------------------------------------

JS = r"""// AILLEURS — tarifs reels, climat reel, lieux reels. Aucun prix invente.
const $ = (sel, racine = document) => racine.querySelector(sel);
const MOIS = ['janvier','fevrier','mars','avril','mai','juin','juillet','aout','septembre','octobre','novembre','decembre'];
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
  climat: null, memo: charger(), maj: null, minuterie: 0,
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
const euros = (n) => Number(n).toLocaleString('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' EUR';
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
  const brut = String(saisie || '');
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
  return mois.map((m) => ({ tmax: m.tmax / m.n, tmin: m.tmin / m.n, jours: m.jours / m.n }));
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
  const r = await lireJson('https://geocoding-api.open-meteo.com/v1/search?name=' + encodeURIComponent(ville)
    + '&count=1&language=fr&format=json', 10000);
  const v = (r.results || [])[0];
  if (!v) throw new Error('Ville introuvable : ' + ville);
  return { nom: v.name, pays: v.country, lat: v.latitude, lon: v.longitude, region: v.admin1 || '' };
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
    bloc.innerHTML = '<h2 class="bloc__titre">Vols</h2><p class="bloc__sous">Aucun tarif en vente sur cette liaison aux dates demandees. Ryanair ne dessert peut-etre pas ce couple d\'aeroports.</p>'
      + '<a class="bouton" href="https://www.google.com/travel/flights?q=' + encodeURIComponent('vols ' + etat.depart.ville + ' ' + etat.arrivee.ville)
      + '" target="_blank" rel="noopener">Comparer sur Google Flights</a>';
    return;
  }
  const lignes = etat.vols.map((v, i) =>
    '<div class="ligne' + (i === 0 ? ' ligne--meilleur' : '') + '">'
    + '<div><div class="ligne__compagnie">' + esc(heure(v.depart)) + (i === 0 ? '<span class="etiquette">le moins cher</span>' : '') + '</div>'
    + '<div class="ligne__meta">' + esc(v.de) + ' vers ' + esc(v.vers) + (v.retourDepart ? ' · retour ' + esc(heure(v.retourDepart)) : '') + '</div></div>'
    + '<div class="ligne__meta">' + esc(v.numero || '') + '</div>'
    + '<div class="ligne__prix">' + euros(v.prix) + '<br><small>prix affiche</small></div>'
    + '<div><a class="lien" href="' + lienReservation(v) + '" target="_blank" rel="noopener">Reserver</a></div></div>').join('');
  bloc.innerHTML = '<h2 class="bloc__titre">Vols <span class="puce puce--reel">tarifs reels</span></h2>'
    + '<p class="bloc__sous">Releves directement chez Ryanair a ' + heure(etat.maj.toISOString()) + ', pour '
    + etat.memo.pax + ' voyageur' + (etat.memo.pax > 1 ? 's' : '') + '.</p>'
    + '<div class="ligne ligne--entete"><div>Depart</div><div>Vol</div><div>Prix</div><div></div></div>' + lignes;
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
  bloc.innerHTML = '<h2 class="bloc__titre">Ou partir pour moins cher</h2>'
    + '<p class="bloc__sous">Tarifs reels au depart de ' + esc(etat.depart.ville) + ' sur les 30 prochains jours.</p>'
    + '<ul class="liste">' + etat.depuis.map((o) =>
      '<li><span class="liste__rang">' + esc(o.code) + '</span><div><div class="liste__titre">' + esc(o.ville)
      + ' <span class="liste__prix">' + euros(o.prix) + '</span></div>'
      + '<div class="liste__texte">' + esc(heure(o.date)) + '</div></div></li>').join('') + '</ul>';
}

function rendreHotels() {
  const bloc = $('#blocHotels');
  if (!etat.hotels.length) {
    bloc.innerHTML = '<h2 class="bloc__titre">Hotels</h2><p class="bloc__sous">Aucun hotel recense dans OpenStreetMap a moins de 4 km.</p>';
    return;
  }
  const lien = 'https://www.booking.com/searchresults.fr.html?ss=' + encodeURIComponent(etat.arrivee.nom)
    + '&checkin=' + etat.memo.aller + (etat.memo.retour ? '&checkout=' + etat.memo.retour : '')
    + '&group_adults=' + etat.memo.pax;
  bloc.innerHTML = '<h2 class="bloc__titre">Hotels</h2>'
    + '<p class="bloc__sous">Etablissements reels, tries par categorie puis par distance au centre. Les tarifs se consultent chez le vendeur.</p>'
    + '<ul class="liste">' + etat.hotels.map((h) =>
      '<li><span class="liste__rang">' + (h.etoiles || '-') + '</span><div><div class="liste__titre">' + esc(h.nom) + '</div>'
      + '<div class="liste__texte">' + (h.etoiles ? h.etoiles + ' etoiles' : 'categorie non renseignee') + ' · '
      + String(h.km).replace('.', ',') + ' km du centre</div></div></li>').join('') + '</ul>'
    + '<a class="bouton" style="margin-top:12px;display:inline-block" href="' + lien + '" target="_blank" rel="noopener">Voir les prix dates</a>';
}

function rendreLieux() {
  const bloc = $('#blocLieux');
  if (!etat.lieux.length) {
    bloc.innerHTML = '<h2 class="bloc__titre">A voir</h2><p class="bloc__sous">Aucun lieu reference a moins de 12 km.</p>';
    return;
  }
  bloc.innerHTML = '<h2 class="bloc__titre">A voir</h2>'
    + '<p class="bloc__sous">Lieux reels geolocalises autour du centre, avec leur fiche.</p>'
    + '<ul class="liste">' + etat.lieux.map((l, i) =>
      '<li><span class="liste__rang">' + (i + 1) + '</span><div><div class="liste__titre">' + esc(l.titre)
      + ' <span class="liste__texte">· ' + String(l.km).replace('.', ',') + ' km</span></div>'
      + (l.texte ? '<div class="liste__texte">' + esc(l.texte) + '…</div>' : '')
      + '<a class="lien" href="' + l.lien + '" target="_blank" rel="noopener">Fiche Wikipedia</a></div></li>').join('') + '</ul>';
}

function rendreSaisons() {
  const c = etat.climat;
  const note = c.map((m, i) => ({
    i,
    valeur: Math.round((Math.max(0, 1 - Math.abs(m.tmax - 23) / 16) * 0.55 + Math.max(0, 1 - m.jours / 18) * 0.45) * 100),
  }));
  const meilleurs = [...note].sort((a, b) => b.valeur - a.valeur).slice(0, 2).map((n) => n.i);
  const max = Math.max(...c.map((m) => m.tmax)), min = Math.min(...c.map((m) => m.tmax));
  $('#blocSaisons').innerHTML = '<h2 class="bloc__titre">Quand partir</h2>'
    + '<p class="bloc__sous">Moyennes mesurees sur trois ans (temperature maximale, jours de pluie).</p>'
    + c.map((m, i) => {
      const largeur = 8 + ((m.tmax - min) / Math.max(1, max - min)) * 92;
      return '<div class="mois' + (meilleurs.includes(i) ? ' mois--best' : '') + '">'
        + '<span class="mois__nom">' + MOIS[i].slice(0, 4) + '</span>'
        + '<span class="mois__barre"><span class="mois__remplissage' + (meilleurs.includes(i) ? ' bon' : '')
        + '" style="width:' + largeur.toFixed(0) + '%"></span></span>'
        + '<span class="mois__valeur">' + Math.round(m.tmax) + '° · ' + Math.round(m.jours) + 'j</span></div>';
    }).join('')
    + '<p class="texte" style="margin-top:12px"><strong>Meilleur compromis :</strong> ' + meilleurs.map((i) => MOIS[i]).join(' et ') + '.</p>'
    + '<p class="texte" style="margin-top:6px">La frequentation touristique n\'est pas publiee : ce classement ne s\'appuie que sur la meteo mesuree.</p>';
}

function rendreAlertes() {
  const seuil = etat.memo.seuil || '';
  const actif = etat.memo.alerte === true;
  $('#blocAlertes').innerHTML = '<h2 class="bloc__titre">Alerte de prix</h2>'
    + '<p class="bloc__sous">Prevenu des qu\'un tarif reel passe sous votre seuil, tant que la page est ouverte.</p>'
    + '<div class="alerte"><label class="champ"><span class="champ__label">Seuil (EUR)</span>'
    + '<input class="champ__input" id="seuil" type="number" min="10" step="5" value="' + esc(seuil) + '" placeholder="60"></label>'
    + '<button class="bouton" type="button" id="boutonAlerte">' + (actif ? 'Mettre a jour' : 'Activer') + '</button></div>'
    + '<div class="etat-alerte" id="etatAlerte">' + (actif
      ? 'Surveillance active : ' + esc(etat.memo.route) + ', seuil ' + euros(etat.memo.seuil)
      : 'Aucune surveillance en cours.') + '</div>';
  $('#boutonAlerte').addEventListener('click', async () => {
    const seuilSaisi = Number($('#seuil').value);
    if (!seuilSaisi || seuilSaisi < 10) { $('#etatAlerte').textContent = 'Indiquez un seuil superieur a 10 EUR.'; return; }
    etat.memo.seuil = seuilSaisi;
    etat.memo.alerte = true;
    etat.memo.route = etat.depart.ville + ' - ' + etat.arrivee.ville;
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

// --- recherche ------------------------------------------------------------

async function chercher(evenement) {
  if (evenement) evenement.preventDefault();
  await chargerInstantane();
  const a = trouverAeroport($('#depart').value);
  const b = trouverAeroport($('#destination').value);
  if (!a) { message('Aeroport de depart inconnu. Ecrivez une ville de la liste ou un code IATA.'); return; }
  if (!b) { message('Destination inconnue. Ecrivez une ville de la liste ou un code IATA.'); return; }
  const aller = $('#dateAller').value;
  const retour = $('#dateRetour').value;
  const pax = Math.max(1, Math.min(9, Number($('#voyageurs').value) || 1));

  etat.depart = a; etat.arrivee = b;
  etat.memo.aller = aller; etat.memo.retour = retour; etat.memo.pax = pax;
  etat.memo.depart = $('#depart').value; etat.memo.destination = $('#destination').value;
  sauver();

  $('#boutonChercher').disabled = true;
  $('#boutonTexte').textContent = 'Recherche...';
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
    const [clim, temps, l, h] = await Promise.all([
      climat(ville.lat, ville.lon).catch(() => null),
      meteo(ville.lat, ville.lon).catch(() => null),
      lieux(ville.lat, ville.lon).catch(() => []),
      hotels(ville.lat, ville.lon).catch(() => []),
    ]);
    etat.climat = clim; etat.lieux = l; etat.hotels = h;
    etat.maj = new Date();
    $('#enteteDestination').innerHTML = '<div><h1>' + esc(b.ville) + '</h1>'
      + '<p class="sous">' + esc(a.aeroport) + ' vers ' + esc(b.aeroport)
      + ' · ' + esc(ville.pays || '') + ' · releve a ' + etat.maj.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) + '</p></div>'
      + (temps ? '<div class="meteo"><div class="meteo__valeur">' + Math.round(temps.temperature) + '°</div>'
        + '<div class="meteo__detail">' + ciel(temps.code) + ' maintenant</div></div>' : '');
    if (clim) rendreSaisons(); else $('#blocSaisons').innerHTML = '<h2 class="bloc__titre">Quand partir</h2><p class="bloc__sous">Climat indisponible pour cette ville.</p>';
    rendreLieux(); rendreHotels();
  } else {
    $('#enteteDestination').innerHTML = '<div><h1>' + esc(b.ville) + '</h1><p class="sous">' + esc(a.aeroport) + ' vers ' + esc(b.aeroport) + '</p></div>';
  }

  etat.maj = etat.maj || new Date();
  rendreVols(); rendreDepuis(); rendreAlertes();
  $('#resultats').hidden = false;

  if (erreurs.length && !etat.vols.length) {
    setEtat('Tarifs indisponibles', 'erreur');
    message('Les tarifs n\'ont pas pu etre lus (' + erreurs[0] + '). Reessayez dans un instant avec le bouton Actualiser.');
  } else if (!etat.vols.length) {
    setEtat('Aucun tarif en vente');
  } else {
    setEtat('Tarifs reels a jour');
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
    $('#aideDepart').textContent = a ? a.aeroport + ' (' + a.code + ')' : 'Aeroport inconnu';
  });
  $('#destination').addEventListener('blur', () => {
    const a = trouverAeroport($('#destination').value);
    $('#aideDestination').textContent = a ? a.aeroport + ' (' + a.code + ')' : 'Aeroport inconnu';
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

initialiser();
"""

# ---------------------------------------------------------------------------
# 6. Manifeste, service worker, ecriture des fichiers
# ---------------------------------------------------------------------------

MANIFESTE = """{
  "name": "AILLEURS — assistant voyage",
  "short_name": "AILLEURS",
  "description": "Vols, hotels, lieux a voir et bonne saison, sans compte.",
  "lang": "fr",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "portrait-primary",
  "background_color": "#070b14",
  "theme_color": "#070b14",
  "icons": [
    { "src": "./icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },
    { "src": "./icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" },
    { "src": "./icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
"""

SERVICE_WORKER = """// AILLEURS — coquille mise en cache, donnees toujours en reseau.
const VERSION = 'ailleurs-v1';
const SHELL = ['./', 'index.html', 'assets/app.css', 'assets/app.js',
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
  e.respondWith(caches.match(e.request).then((cache) => cache || fetch(e.request).then((reponse) => {
    if (reponse && reponse.ok) { const copie = reponse.clone(); caches.open(VERSION).then((c) => c.put(e.request, copie)); }
    return reponse;
  }).catch(() => (e.request.mode === 'navigate' ? caches.match(url('index.html')) : undefined))));
});
"""


def ecrire(chemin_relatif, contenu):
    chemin = os.path.join(SITE, chemin_relatif)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write(contenu)
    return len(contenu.encode("utf-8"))


def construire():
    if not verifier_environnement():
        return 1

    print(NOM + " — construction")
    print("Accroche : " + ACCROCHE)
    if FOURNISSEUR_REQUIS:
        print("Note : aucun fournisseur de prix n'est branche, l'application affichera des estimations etiquetees.")

    os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "icons"), exist_ok=True)

    ecrire("index.html", HTML.replace("__ACCROCHE__", ACCROCHE))
    ecrire("assets/app.css", CSS)
    ecrire("assets/app.js", JS)
    ecrire("manifest.webmanifest", MANIFESTE)
    ecrire("sw.js", SERVICE_WORKER)
    ecrire("icons/icon.svg", ICONE_SVG)
    ecrire("403.html", HTML.replace("__ACCROCHE__", ACCROCHE))
    ecrire("404.html", HTML.replace("__ACCROCHE__", ACCROCHE))

    ecrire_png(os.path.join(SITE, "icons", "icon-192.png"), 192)
    ecrire_png(os.path.join(SITE, "icons", "icon-512.png"), 512)

    print("Fichiers ecrits dans " + SITE)
    for dossier, _, fichiers in os.walk(SITE):
        for nom in sorted(fichiers):
            chemin = os.path.join(dossier, nom)
            print("  " + os.path.relpath(chemin, SITE) + "  " + str(os.path.getsize(chemin)) + " octets")

    total = 0
    for dossier, _, fichiers in os.walk(SITE):
        for nom in fichiers:
            total += os.path.getsize(os.path.join(dossier, nom))
    print("Total : " + str(total) + " octets")
    print("Ouvrir " + os.path.join(SITE, "index.html") + " dans un navigateur, ou publier le dossier site/.")
    return 0


def verifier():
    """Controle que tout ce que la page reference existe reellement."""
    obligatoires = ["index.html", "assets/app.css", "assets/app.js", "manifest.webmanifest", "sw.js",
                    "icons/icon.svg", "icons/icon-192.png", "icons/icon-512.png"]
    manquants = [f for f in obligatoires if not os.path.exists(os.path.join(SITE, f))]
    if manquants:
        print("Fichiers manquants : " + ", ".join(manquants))
        return False

    page = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
    for reference in ["assets/app.css", "assets/app.js", "manifest.webmanifest", "icons/icon.svg"]:
        if reference not in page:
            print("Reference absente de index.html : " + reference)
            return False

    worker = open(os.path.join(SITE, "sw.js"), encoding="utf-8").read()
    for nom in ["index.html", "assets/app.css", "assets/app.js", "manifest.webmanifest"]:
        if nom not in worker:
            print("Le service worker ne met pas en cache : " + nom)
            return False

    script = open(os.path.join(SITE, "assets", "app.js"), encoding="utf-8").read()
    for fonction in ["geocoder", "climat", "lieuxProches", "hotelsProches", "estimationVol", "verifierAlerte"]:
        if fonction not in script:
            print("Fonction absente de app.js : " + fonction)
            return False

    print("Controle termine : " + str(len(obligatoires)) + " fichiers attendus, tous presents.")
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
