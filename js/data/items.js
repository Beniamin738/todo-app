// Spis przedmiotów, kategorii i farb. Modele 3D z opisami leżą w js/models/.
import kuchnia from '../models/kuchnia.js';
import antyk from '../models/antyk.js';
import cyber from '../models/cyber.js';
import dom from '../models/dom.js';
import technika from '../models/technika.js';
import skarby from '../models/skarby.js';

export const ITEMS = [...kuchnia, ...antyk, ...cyber, ...dom, ...technika, ...skarby];
export const itemById = Object.fromEntries(ITEMS.map(d => [d.id, d]));
export const CATEGORIES = [
  { id: 'kuchnia', name: 'Kuchnia', cost: 0 },
  { id: 'antyk', name: 'Starożytności', cost: 120 },
  { id: 'cyber', name: 'Neonowe zaułki', cost: 260 },
  { id: 'dom', name: 'Dom', cost: 450 },
  { id: 'technika', name: 'Technika', cost: 900 },
  { id: 'skarby', name: 'Skarby', cost: 1900 },
];
// Pierwsze pięć farb jest od początku, kolejne odblokowuje „Paleta farb”.
export const COLORS = [
  { name: 'czerwony', hex: '#c8372d' }, { name: 'morski', hex: '#1f8a86' }, { name: 'kremowy', hex: '#eed9a6' }, { name: 'granatowy', hex: '#2c4a8a' }, { name: 'musztardowy', hex: '#e0a126' },
  { name: 'różowy', hex: '#ea8d9c' }, { name: 'szałwiowy', hex: '#86a878' }, { name: 'grafitowy', hex: '#41444e' }, { name: 'błękitny', hex: '#74b4db' }, { name: 'śliwkowy', hex: '#7c4377' }, { name: 'pomarańczowy', hex: '#e56a25' },
];
