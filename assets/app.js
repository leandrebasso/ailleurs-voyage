// AILLEURS — tarifs reels, climat reel, lieux reels. Aucun prix invente.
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
