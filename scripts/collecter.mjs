// Releve les tarifs reels Ryanair et ecrit data/departs.json.
// Execute par GitHub Actions toutes les heures ; aucune cle, aucun compte.
import fs from 'node:fs';

const ORIGINES = [
  ['BVA', 'Paris-Beauvais'], ['MRS', 'Marseille'], ['NCE', 'Nice'], ['LYS', 'Lyon'],
  ['BOD', 'Bordeaux'], ['TLS', 'Toulouse'], ['NTE', 'Nantes'], ['BSL', 'Bale-Mulhouse'],
  ['SXB', 'Strasbourg'], ['LIL', 'Lille'], ['AJA', 'Ajaccio'], ['BIA', 'Bastia'],
];

const iso = (d) => d.toISOString().slice(0, 10);
const dans = (n) => iso(new Date(Date.now() + n * 864e5));

async function fares(origine, du, au) {
  const url = 'https://www.ryanair.com/api/farfnd/v4/oneWayFares?departureAirportIataCode=' + origine
    + '&outboundDepartureDateFrom=' + du + '&outboundDepartureDateTo=' + au
    + '&currency=EUR&market=fr-fr&adultPaxCount=1';
  const r = await fetch(url, {
    headers: {
      accept: 'application/json',
      client: 'desktop',
      'user-agent': 'Mozilla/5.0 (compatible; AILLEURS/1.0; +https://leandrebasso.github.io/ailleurs-voyage/)',
    },
  });
  if (!r.ok) throw new Error('HTTP ' + r.status);
  const d = await r.json();
  return d.fares || [];
}

const sortie = { genere: new Date().toISOString(), devise: 'EUR', origines: {} };
let total = 0;

for (const [code, nom] of ORIGINES) {
  try {
    const liste = await fares(code, dans(10), dans(70));
    const offres = liste.map((f) => ({
      code: f.outbound.arrivalAirport.iataCode,
      ville: f.outbound.arrivalAirport.city ? f.outbound.arrivalAirport.city.name : f.outbound.arrivalAirport.name,
      pays: f.outbound.arrivalAirport.countryName,
      prix: f.outbound.price.value,
      date: f.outbound.departureDate,
      numero: f.outbound.flightNumber,
    })).filter((o) => o.prix > 0).sort((a, b) => a.prix - b.prix);
    sortie.origines[code] = { nom, offres };
    total += offres.length;
    console.log(code, offres.length, 'offres, des', offres.length ? offres[0].prix + ' EUR' : '-');
  } catch (e) {
    console.log(code, 'echec', e.message);
  }
}

fs.mkdirSync('data', { recursive: true });
fs.writeFileSync('data/departs.json', JSON.stringify(sortie));
console.log('total', total, 'offres, fichier', fs.statSync('data/departs.json').size, 'octets');
