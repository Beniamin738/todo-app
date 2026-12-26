// Przewodnik na start: zdjęcie ekranu (art/p-*.webp), a pod nim opisy do numerków. Położenie numerków liczy grafika/przewodnik.cjs.
import { PINS } from './numerki.js';
export const PLACES = [['market', 'Targ', 'tu kupujesz zepsute rzeczy'], ['workshop', 'Warsztat', 'tu je naprawiasz'], ['shop', 'Lombard', 'tu je sprzedajesz'], ['upgrades', 'Zaplecze', 'tu ulepszasz narzędzia i wystrój'], ['album', 'Kartoteka', 'tu zostaje ślad po wszystkim']];
export const GUIDE = [
  { places: 1, title: 'Drugie Życie', text: 'Prowadzisz nocny lombard. Kupujesz zepsute, naprawiasz, sprzedajesz drożej. Na dole ekranu masz pięć miejsc:' },
  { id: 'targ', title: 'Targ', list: ['Towar na dziś. Pod nazwą widać, co mu dolega z wierzchu', 'Cena. Gdy brakuje, bierzesz na kreskę', 'Zaułek: coś mało wartego, ale za darmo', 'Następna noc: nowy towar, po choć jednej naprawie'] },
  { id: 'warsztat', title: 'Warsztat', list: ['Rzecz na stole', 'Siadasz do pracy albo do niej wracasz', 'Zlecenie nocy: jedno trudne na dobę. Możesz je pominąć'] },
  { id: 'stol', title: 'Przy stole', list: ['Etap pracy i ile jeszcze przed Tobą', '„Pokaż”: jedyna podpowiedź, gdy utkniesz', 'Rzecz. Śruby odkręcasz narzędziem, luźne części schodzą po dotknięciu. Ciągnąc palcem, obracasz całość', 'Narzędzia. Dotknij, żeby wziąć do ręki'] },
  { id: 'czesci', title: 'Części', list: ['Części na blacie. Dotknij, żeby wziąć jedną do ręki', 'Część w ręku. Czyścisz i malujesz tylko ją, a obracasz, ciągnąc palcem obok', 'Śruby czekają w miseczce', 'Narzędzia: brud, stara farba, rdza, nowy lakier'] },
  { id: 'mechanizm', title: 'Mechanizm', list: ['Próba puszcza ruch i pokazuje, gdzie staje', 'Znak zapytania: tu szukaj usterki', 'Lupa mówi, co się zepsuło', 'Schemat: części po kolei i do czego służą'] },
  { title: 'Narzędzia do części', tools: { wash: 'ściera brud', strip: 'zdmuchuje starą farbę piaskiem', rust: 'zjada rdzę', paint: 'kładzie nowy kolor', screw: 'śruby', wrench: 'nakrętki i cieknące rury', pliers: 'wyciąga części, wpina przewody', hammer: 'wbija kołki, prostuje' }, text: 'Do mocnej rdzy trafi się wanna z prądem, a do ostrzy kamień. Same pojawią się na stole.' },
  { title: 'Narzędzia do środka', tools: { lens: 'mówi, co się zepsuło', oil: 'na zatarte części', lut: 'skleja pęknięcia', air: 'wydmuchuje kurz', magnet: 'łapie zgubione śrubki', crank: 'nakręca sprężynę', meter: 'stroi i ustawia', link: 'łączy przerwany obwód', file: 'dorabia klucz' } },
  { id: 'lombard', title: 'Lombard', list: ['Klient, a na ladzie rzecz, o którą chodzi', 'Oferta. Sprzedajesz albo czekasz na kogoś hojniejszego', 'Skrytki pod ladą: tu czeka naprawiony towar', 'Ozdoby z Zaplecza. Odzywają się, gdy je dotkniesz'] },
  { id: 'zaplecze', title: 'Zaplecze', list: ['Lepsze narzędzie: szybsze albo więcej wybacza', 'Cena ulepszenia', 'Niżej są skrytki, farby i wystrój'] },
  { id: 'kartoteka', title: 'Kartoteka', list: ['Naprawione rzeczy. Dotknij, żeby zobaczyć „przed i po”', 'Cienie: tego jeszcze nie było na stole', 'Niżej są kolekcje i historie ludzi'] },
].map(s => s.id ? { ...s, pins: PINS[s.id] } : s);
