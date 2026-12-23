// Spis przedmiotów, kategorii i farb. Modele 3D z opisami leżą w js/models/.
import kuchnia from '../models/kuchnia.js';
import antyk from '../models/antyk.js';
import cyber from '../models/cyber.js';
import dom from '../models/dom.js';
import technika from '../models/technika.js';
import skarby from '../models/skarby.js';

import { STORIES } from './stories.js';

export const ITEMS = [...kuchnia, ...antyk, ...cyber, ...dom, ...technika, ...skarby];
for (const d of ITEMS) [d.stories, d.rareStory] = [STORIES[d.id].slice(0, 2), STORIES[d.id][2]];
export const itemById = Object.fromEntries(ITEMS.map(d => [d.id, d]));
// Nowe źródła towaru otwierają się po kolejnych naprawach, nie za pieniądze. at – ile rzeczy trzeba naprawić.
export const CATEGORIES = [
  { id: 'kuchnia', name: 'Kuchnia', at: 0 },
  { id: 'antyk', name: 'Starożytności', at: 1, by: 'Kolekcjoner zostawił adres swojego dostawcy.' },
  { id: 'cyber', name: 'Neonowe zaułki', at: 2, by: 'Zero wpuszcza Cię na targ pod wiaduktem.' },
  { id: 'dom', name: 'Dom', at: 4, by: 'Pani Zofia zna ludzi, którzy opróżniają mieszkania.' },
  { id: 'technika', name: 'Technika', at: 6, by: 'Iga ma dostęp do magazynu na uczelni.' },
  { id: 'skarby', name: 'Skarby', at: 9, by: 'Handlarz uznał, że można Ci zaufać.' },
];
// Pierwsze pięć farb jest od początku, kolejne odblokowuje „Paleta farb”.
export const COLORS = [
  { name: 'czerwony', hex: '#c8372d' }, { name: 'morski', hex: '#1f8a86' }, { name: 'kremowy', hex: '#eed9a6' }, { name: 'granatowy', hex: '#2c4a8a' }, { name: 'musztardowy', hex: '#e0a126' },
  { name: 'różowy', hex: '#ea8d9c' }, { name: 'szałwiowy', hex: '#86a878' }, { name: 'grafitowy', hex: '#41444e' }, { name: 'błękitny', hex: '#74b4db' }, { name: 'śliwkowy', hex: '#7c4377' }, { name: 'pomarańczowy', hex: '#e56a25' },
];
