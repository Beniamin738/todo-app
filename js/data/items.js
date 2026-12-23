// Spis przedmiotów, kategorii i farb. Modele 3D z opisami leżą w js/models/.
import kuchnia from '../models/kuchnia.js';
import antyk from '../models/antyk.js';
import cyber from '../models/cyber.js';
import dom from '../models/dom.js';
import technika from '../models/technika.js';
import skarby from '../models/skarby.js';
import stal from '../models/stal.js';
import sekret from '../models/sekret.js';
import nowe from '../models/nowe.js';

import { STORIES } from './stories.js';

export const ITEMS = [...kuchnia, ...antyk, ...cyber, ...dom, ...technika, ...skarby, ...stal, ...sekret, ...nowe];
for (const d of ITEMS) [d.stories, d.rareStory] = [STORIES[d.id].slice(0, 2), STORIES[d.id][2]];
export const itemById = Object.fromEntries(ITEMS.map(d => [d.id, d]));
// Nowe źródła towaru otwierają się po kolejnych naprawach, nie za pieniądze. at – ile rzeczy trzeba naprawić.
export const CATEGORIES = [
  { id: 'kuchnia', name: 'Kuchnia', at: 0 },
  { id: 'antyk', name: 'Starożytności', at: 1, by: 'Kolekcjoner zostawił adres swojego dostawcy.' },
  { id: 'cyber', name: 'Neonowe zaułki', at: 2, by: 'Zero wpuszcza Cię na targ pod wiaduktem.' },
  { id: 'stal', name: 'Stal', at: 3, by: 'Kolekcjoner zna kogoś, kto likwiduje zbrojownię. Po cichu.' },
  { id: 'dom', name: 'Dom', at: 4, by: 'Pani Zofia zna ludzi, którzy opróżniają mieszkania.' },
  { id: 'technika', name: 'Technika', at: 6, by: 'Iga ma dostęp do magazynu na uczelni.' },
  { id: 'sekret', name: 'Zamki i sekrety', at: 7, by: 'Kasyno pod rzeką zwinęło interes. Zostały kłódki, karty i ogień.' },
  { id: 'skarby', name: 'Skarby', at: 9, by: 'Handlarz uznał, że można Ci zaufać.' },
];
// Pierwsze pięć farb jest od początku, kolejne odblokowuje „Paleta farb”.
export const COLORS = [
  { name: 'bordowy', hex: '#701a1d' }, { name: 'butelkowy', hex: '#1f5c4b' }, { name: 'kość słoniowa', hex: '#b8a47c' }, { name: 'granatowy', hex: '#22325a' }, { name: 'mosiężny', hex: '#74572c' },
  { name: 'brudny róż', hex: '#a3666a' }, { name: 'oliwkowy', hex: '#5a6138' }, { name: 'czarny lakier', hex: '#1b1b1f' }, { name: 'stalowy', hex: '#5d7a8c' }, { name: 'śliwkowy', hex: '#4a2546' }, { name: 'rdzawy', hex: '#a2461c' },
];
