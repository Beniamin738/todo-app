import { cyl, ring, dome, sph, tor, tube, rod, box, extr, merge, around, lathe, coil, H, AX, AZ } from '../kit.js';
import { lever } from './wnetrza.js';
const grid = (n, f) => [...Array(n)].map((_, i) => f(i));
export const stadium = (l, h) => s => { const r = h / 2, a = l / 2 - r; s.moveTo(-a, -r); s.lineTo(a, -r); s.absarc(a, 0, r, -H, H, false); s.lineTo(-a, r); s.absarc(-a, 0, r, H, H * 3, false); };
// Oś albo nit: trzpień z kołnierzem i nacięciem
export const axle = (k, id, name, uvn, r, o, extra) => k.mp(id, name, 'shaft', uvn, { R: r * 2, ...o }, () => { k.m(cyl(r, .22), 'steel', [0, 0, 0], AZ); k.m(ring(r * 1.8, r, .06), 'brass', [0, 0, -.04], AZ); k.m(box(r * 1.5, r * .3, .02, .004, 1), 'black', [0, 0, .11]); extra?.(); });
const blade = pts => extr(s => pts.forEach((p, i) => i ? p.length > 2 ? s.quadraticCurveTo(...p) : s.lineTo(...p) : s.moveTo(...p)), .1, { bevel: .035 });
const SRC = {}, TXT = { bits: 'w szczelinie utknęły opiłki', dust: 'zapchane piaskiem i brudem', worn: 'wyrobione, trzeba wymienić' };

export default [
  {
    id: 'scyzoryk', cat: 'stal', blade: 1, name: 'Scyzoryk oficerski', rareName: 'Scyzoryk pilota z przemytu', value: 165, raw: 'steel', view: [-.28, .2], open: [0, .12], sound: 'steel',
    build(k) {
      k.part('korpus', { name: 'Korpus' }, () => {
        k.m(extr(stadium(3.5, 1), .16, { bevel: .06 }), 'paint', [0, 0, -.42]); for (const z of [-.3, -.18]) k.m(extr(stadium(3.44, .94), .05, { bevel: .012 }), 'steel', [0, 0, z]);
        const r = .47, a = 1.25, rim = [...grid(9, i => [a + r * Math.sin(i / 8 * Math.PI), -r * Math.cos(i / 8 * Math.PI), 0]), ...grid(9, i => [-a - r * Math.sin(i / 8 * Math.PI), r * Math.cos(i / 8 * Math.PI), 0])]; for (const z of [-.08, .06, .2]) k.m(tube(rim, .045, true), 'steel', [0, 0, z]);
        k.m(tor(.16, .035), 'chrome', [-1.86, -.12, 0]); k.m(tor(.2, .03), 'chrome', [-2.1, -.25, 0], [H, 0, 0]);
      });
      k.part('ostrze', { name: 'Duże ostrze', at: [1.35, .1, .06] }, () => { k.m(blade([[-.25, -.12], [.2, .3], [1.35, 1.35], [1.62, 1.72, 1.5, 1.95], [1.05, 1.62, .75, 1.3], [-.32, .22]]), 'steel'); k.m(tube([[.35, .6, .06], [.6, .85, .07], [.82, 1.05, .06]], .02), 'iron'); });
      k.part('male', { name: 'Małe ostrze', at: [-1.35, .1, -.08] }, () => k.m(blade([[.25, -.12], [-.12, .32], [-.75, 1.1], [-.98, 1.38, -.82, 1.52], [-.5, 1.28, -.32, 1.02], [.3, .2]]), 'steel'));
      k.part('otwieracz', { name: 'Otwieracz do konserw', at: [-.55, .38, 0] }, () => { k.m(extr([[-.14, 0], [.14, 0], [.14, .8], [.02, .95], [.12, 1.1], [-.02, 1.22], [-.18, 1.05], [-.16, .7]], .09, { bevel: .02 }), 'steel'); });
      k.part('korkociag', { name: 'Korkociąg', at: [.15, -.45, -.1] }, () => { k.m(cyl(.05, .3), 'steel', [0, -.14, 0]); k.m(coil(.1, .035, .8, 4.5), 'steel', [0, -.68, 0]); });
      k.part('okladzina', { name: 'Okładzina', at: [0, 0, .4], cover: [0, 0, 1] }, () => { k.m(extr(stadium(3.5, 1), .17, { bevel: .07 }), 'paint'); k.m(extr(grid(10, i => [(i % 2 ? .1 : .23) * Math.cos(i * .628 + H), (i % 2 ? .1 : .23) * Math.sin(i * .628 + H)]), .04, { bevel: .01 }), 'gold', [0, 0, .1]); k.m(tor(.3, .022), 'gold', [0, 0, .095]); for (let i = 0; i < 5; i++) for (const x of [-1, 1]) k.m(cyl(.022, .03), 'brass', [x * (.5 + i * .13), .28, .09], AZ); });
      for (const x of [-1.38, 1.38]) k.fix('screw', 'okladzina', [x, 0, .5], [0, 0, 1], .85); k.fix('screw', 'okladzina', [.72, -.2, .5], [0, 0, 1], .7);
      k.frame('front', [0, 0, -.1], { m: .04 });
      k.base('blacha', () => { k.m(extr(stadium(3.3, .82), .03, { bevel: .008 }), 'brass', [0, 0, -.03]); k.m(extr(stadium(3.22, .76), .03, { bevel: .008 }), 'iron', [0, 0, -.01]); for (let i = 0; i < 9; i++) k.m(cyl(.028, .05), 'steel', [-1.1 + i * .275, .34, .02], AZ); });
      axle(k, 'osg', 'Nit dużego ostrza', [1.35, 0, .12], .1, { txt: TXT, does: 'Na nim obraca się pięta dużego ostrza' }, () => k.m(extr([[-.16, -.12], [.12, -.16], [.16, .1], [-.05, .18], [-.18, .08]], .05, { bevel: .01 }), 'steel', [0, 0, -.06]));
      k.mp('grzbiet', 'Sprężyna grzbietowa', 'comb', [.66, -.29, .1], { from: 'osg', R: .4, txt: { bent: 'odgięta, ostrze się kiwa', ...TXT }, does: 'Stalowy pasek na całym grzbiecie. Jego koniec wskakuje pod piętę ostrza i słychać klik' }, () => { k.m(extr([[-.6, -.05], [.66, -.05], [.68, .09], [.54, .09], [.48, .02], [-.6, .03]], .1, { bevel: .015 }), 'steel'); k.m(cyl(.035, .13), 'brass', [-.52, -.01, 0], AZ); });
      axle(k, 'srodek', 'Nit środkowy', [.08, -.29, .13], .06, { from: 'grzbiet', can: ['worn', 'bits'], txt: { worn: 'poluzowany, wszystko się rozjeżdża', ...TXT }, does: 'Spina obie sprężyny i wszystkie blachy w jedną całość' });
      k.mp('grzbiet2', 'Sprężyna małych narzędzi', 'comb', [-.52, -.29, .1], { from: 'srodek', R: .4, can: ['bent', 'worn'], txt: { bent: 'za słaba, małe ostrze samo się otwiera', ...TXT }, does: 'Druga sprężyna, bo z tamtej strony siedzą dwa narzędzia naraz' }, () => { k.m(extr([[.5, -.05], [-.7, -.05], [-.74, .09], [-.6, .09], [-.54, .02], [.5, .03]], .1, { bevel: .015 }), 'steel'); });
      axle(k, 'osk', 'Nit korkociągu', [.3, .1, .12], .075, { from: 'grzbiet', can: ['dry', 'bits', 'dust'], txt: TXT, does: 'Pozwala złożyć korkociąg na płasko' });
      axle(k, 'osm', 'Nit małego ostrza', [-1.35, 0, .12], .1, { from: 'grzbiet2', txt: TXT, can: ['dry', 'worn', 'bits'], does: 'Trzyma małe ostrze i otwieracz' }, () => k.m(extr([[.16, -.12], [-.12, -.16], [-.16, .1], [.05, .18], [.18, .08]], .05, { bevel: .01 }), 'steel', [0, 0, -.06]));
      k.mp('nozyczki', 'Nożyczki', 'shaft', [-.78, .1, .12], { from: 'osm', R: .28, swing: { axis: 'z', amp: .16, f: 5 }, can: ['dry', 'bent', 'dust'], txt: TXT, does: 'Dwa ostrza na jednym sworzniu' }, () => { k.m(tube([[.26, .12, 0], [0, 0, 0], [-.3, -.13, 0]], .04), 'steel'); k.m(tube([[.26, -.12, .03], [0, 0, .03], [-.3, .13, .03]], .04), 'chrome'); k.m(cyl(.05, .14), 'brass', [0, 0, .02], AZ); });
      k.mp('sprn', 'Blaszka nożyczek', 'comb', [-.36, .12, .16], { from: 'nozyczki', R: .22, can: ['bent', 'worn'], txt: { bent: 'wyskoczyła z rowka', ...TXT }, does: 'Płaska sprężynka otwiera nożyczki po każdym cięciu. Zawsze gubi się pierwsza' }, () => { k.m(tube([[-.2, .08, 0], [.02, .06, 0], [.2, -.02, 0], [.24, -.08, 0]], .024), 'chrome'); k.m(cyl(.03, .06), 'brass', [.24, -.08, 0], AZ); });
    },
  },
  {
    id: 'bagnet', cat: 'stal', blade: 1, nopaint: 1, name: 'Bagnet z frontu', rareName: 'Bagnet, który zmienił stronę', value: 185, raw: 'steel', view: [-.25, .28], open: [0, .15], sound: 'steel',
    build(k) {
      k.part('glownia', { name: 'Głownia' }, () => { k.m(blade([[-.55, -.24], [2.2, -.2], [2.62, -.12, 2.95, .2], [2.4, .22], [-.55, .24]]), 'steel', [0, .35, 0]); for (const z of [-.055, .055]) k.m(tube([[-.2, .42, z], [.9, .43, z], [1.95, .44, z]], .028), 'iron'); k.m(box(.05, .1, .13, .01, 1), 'iron', [-.42, .35, 0]); });
      k.part('jelec', { name: 'Jelec z pierścieniem' }, () => { k.m(box(.16, 1.0, .42, .05), 'iron', [-.62, .42, 0]); k.m(tor(.24, .07), 'iron', [-.62, 1.12, 0], [0, H, 0]); k.m(sph(.12), 'iron', [-.62, -.14, 0]); });
      k.part('rekojesc', { name: 'Rękojeść' }, () => { k.m(extr(stadium(2.1, .86), .18, { bevel: .06 }), 'walnut', [-1.7, .35, -.25]); k.m(box(2, .8, .06, .02), 'steel', [-1.7, .35, -.12]); for (const y of [-.02, .72]) k.m(box(1.75, .07, .3, .02), 'iron', [-1.68, y, .02]); k.m(box(.4, .9, .6, .12), 'iron', [-2.75, .35, 0]); k.m(cyl(.09, .64), 'steel', [-2.75, .5, 0], AZ); for (let i = 0; i < 9; i++) k.m(box(.05, .62, .03, .01, 1), 'walnut', [-2.4 + i * .17, .35, -.35]); });
      k.part('pochwa', { name: 'Pochwa' }, () => { k.m(extr(stadium(3.7, .62), .3, { bevel: .1 }), 'leather', [.7, -.75, -.1]); k.m(box(.42, .72, .42, .08), 'iron', [-1.02, -.75, -.1]); k.m(sph(.2), 'iron', [2.6, -.75, -.1]); k.m(tor(.2, .04), 'steel', [-1.02, -.28, -.1], [H, 0, 0]); for (let i = 0; i < 22; i++) k.m(sph(.022), 'rope', [-.65 + i * .145, -.52, .06]); k.m(box(.34, .9, .06, .02), 'cloth', [-1.0, -.2, -.35]); });
      k.part('okladka', { name: 'Okładka rękojeści', at: [-1.7, .35, .27], cover: [0, 0, 1] }, () => { k.m(extr(stadium(2.1, .86), .2, { bevel: .08 }), 'walnut'); for (let i = 0; i < 11; i++) k.m(box(.05, .64, .04, .012, 1), 'walnut', [-.72 + i * .145, 0, .1]); k.m(box(.34, .22, .03, .01, 1), 'brass', [.72, 0, .1]); });
      for (const x of [-2.42, -1.0]) k.fix('screw', 'okladka', [x, .35, .4], [0, 0, 1], .85);
      k.frame('front', [-1.7, .35, -.06], { m: .04 });
      k.base('dno', () => { for (let i = 0; i < 7; i++) k.m(cyl(.02, .04), 'iron', [-.8 + i * .26, -.3, .0], AZ); });
      k.mp('trzpien', 'Trzpień głowni', 'shaft', [.42, .02, .08], { R: .42, txt: TXT, does: 'Ukryta część stali, która trzyma całe ostrze' }, () => { k.m(box(1.0, .2, .1, .03, .4), 'steel'); k.m(cyl(.05, .16), 'brass', [.34, 0, 0], AZ); for (let i = 0; i < 4; i++) k.m(box(.03, .1, .02, .005, 1), 'iron', [-.3 + i * .09, 0, .055]); });
      k.mp('klin', 'Nity jelca', 'comb', [.74, .02, .13], { from: 'trzpien', R: .24, can: ['bent', 'worn', 'dust'], txt: { bent: 'przekoszone, jelec lata', worn: 'urwany łeb nitu', ...TXT }, does: 'Dwa nity trzymają jelec na trzpieniu' }, () => { k.m(box(.16, .52, .08, .03, .5), 'iron'); for (const y of [-.16, .16]) { k.m(cyl(.05, .12), 'steel', [0, y, 0], AZ); k.m(sph(.05), 'steel', [0, y, .06]); } });
      axle(k, 'nit', 'Nity trzpienia', [-.02, .02, .14], .06, { from: 'trzpien', R: .3, can: ['worn', 'bits', 'dry'], txt: TXT, does: 'Przechodzą na wylot przez drewno i stal' }, () => { k.m(cyl(.06, .22), 'steel', [.44, 0, 0], AZ); k.m(ring(.108, .06, .06), 'brass', [.44, 0, -.04], AZ); });
      k.mp('przycisk', 'Przycisk zatrzasku', 'shaft', [-.66, .3, .12], { ...SRC, R: .18, slide: [0, -.05, 0], can: ['dry', 'dust', 'bits'], txt: TXT, does: 'Kciuk na nim zwalnia bagnet z karabinu' }, () => { k.m(cyl(.1, .1), 'steel'); for (let i = 0; i < 5; i++) k.m(box(.17, .02, .02, .004, 1), 'iron', [0, .05, -.06 + i * .03]); k.m(cyl(.05, .16), 'steel', [0, -.1, 0]); });
      k.spring('spr', 'Sprężyna zatrzasku', [-.66, .1, .12], .085, .2, 5, { from: 'przycisk', does: 'Siedzi na trzpieniu rygla i wypycha przycisk z powrotem' });
      k.mp('rygiel', 'Rygiel gniazda', 'shaft', [-.66, -.08, .12], { from: 'spr', R: .22, slide: [0, -.05, 0], can: ['bent', 'worn', 'dust'], txt: { worn: 'starty, bagnet spada z lufy', ...TXT }, does: 'Zaskakuje w wycięcie stopki pod lufą i trzyma' }, () => { k.m(box(.2, .1, .16, .02, .7), 'steel'); k.m(extr([[-.24, -.05], [-.1, -.05], [-.1, .05], [-.16, .05]], .14, { bevel: .01 }), 'steel'); k.m(cyl(.035, .3), 'steel', [0, -.06, 0]); });
      k.mp('nakr', 'Nakrętka rygla', 'shaft', [-.66, -.26, .12], { from: 'rygiel', R: .16, can: ['dry', 'worn'], txt: { worn: 'zerwany gwint', ...TXT }, does: 'Po drugiej stronie głowicy skręca cały zatrzask' }, () => { k.m(cyl(.09, .09), 'brass'); k.m(box(.19, .03, .03, .005, 1), 'black', [0, -.035, .05]); k.m(ring(.11, .05, .02), 'steel', [0, .055, 0]); });
      k.pipe('kanal', 'Kanał odpływu', [[.02, -.28, .08], [.3, -.3, .1], [.6, -.26, .08]], .035, { from: 'trzpien', can: ['dust'], txt: { dust: 'zatkany błotem sprzed osiemdziesięciu lat' }, does: 'Wypuszcza wodę, żeby rdza nie zjadła trzpienia' });
    },
  },
  {
    id: 'katana', cat: 'stal', blade: 1, nopaint: 1, name: 'Katana bez nazwiska', rareName: 'Katana z niedokończonym podpisem', value: 235, raw: 'steel', view: [-.22, .24], open: [0, .14], sound: 'steel',
    build(k) {
      const arc = x => .5 + .045 * x * x, up = .42;
      k.part('klinga', { name: 'Klinga' }, () => {
        const n = 26, top = grid(n + 1, i => { const x = -.62 + i / n * 3.55; return [x, arc(x) + .15 - (i === n ? .1 : 0)]; }), bot = grid(n - 1, i => { const x = -.62 + i / n * 3.55; return [x, arc(x) - .15]; }).reverse();
        k.m(extr([...top, ...bot], .1, { bevel: .04 }), 'steel'); for (const z of [-.05, .05]) k.m(tube(grid(9, i => { const x = -.45 + i * .36; return [x, arc(x) + .06, z]; }), .018), 'iron'); k.m(tube(grid(16, i => { const x = -.4 + i * .19; return [x, arc(x) - .055 + (i % 2) * .03, .05]; }), .009), 'chrome');
      });
      k.part('tsuba', { name: 'Tsuba' }, () => { k.m(cyl(.5, .09), 'iron', [-.7, arc(.7), 0], AX); k.m(tor(.48, .04), 'gold', [-.7, arc(.7), 0], [0, H, 0]); for (let i = 0; i < 8; i++) k.m(sph(.05), 'gold', [-.64, arc(.7) + .3 * Math.cos(i * .785), .3 * Math.sin(i * .785)]); });
      k.part('rdzen', { name: 'Rękojeść' }, () => { k.m(box(1.95, .5, .14, .06), 'walnut', [-1.75, up + .22, -.14], [0, 0, -.05]); k.m(box(.2, .56, .5, .08), 'iron', [-2.78, up + .3, 0], [0, 0, -.05]); k.m(tor(.07, .02), 'gold', [-2.78, up + .3, .26]); });
      k.part('stojak', { name: 'Stojak' }, () => { k.m(box(4.2, .16, 1.0, .05), 'black', [0, -1.35, 0]); for (const x of [-1.55, 1.55]) { k.m(box(.2, 1.5, .5, .06), 'black', [x, -.62, -.28]); k.m(tube([[x, -.05, -.25], [x, .0, .1], [x, .22, .3]], .08), 'black'); k.m(box(.3, .1, .6, .03), 'gold', [x, -1.24, -.1]); } k.m(box(3.1, .1, .1, .03), 'black', [0, -.75, -.3]); });
      k.part('saya', { name: 'Pochwa' }, () => { const p = grid(8, i => { const x = -2.4 + i * .68; return [x, -.62 + .03 * x * x, .12]; }); k.m(tube(p, .17), 'black'); k.m(cyl(.2, .1), 'gold', [p[0][0] + .02, p[0][1], .12], AX); k.m(tube([[-1.3, -.42, .3], [-1.15, -.75, .34], [-.95, -.5, .3], [-.8, -.95, .34], [-.72, -1.15, .32]], .035), 'w_czerwony'); });
      k.part('tsuka', { name: 'Oplot rękojeści', at: [-1.75, up + .22, .06], cover: [0, 0, 1] }, () => { k.m(box(1.92, .52, .2, .08), 'white', [0, 0, 0], [0, 0, -.05]); for (let i = 0; i < 10; i++) for (const s of [-1, 1]) k.m(box(.1, .64, .05, .02, .5), 'w_niebieski', [-.82 + i * .183, 0, .11 + (s > 0 ? .012 : 0)], [0, 0, s * .55 - .05]); k.m(sph(.1), 'gold', [.35, 0, .14]); k.m(sph(.07), 'gold', [.5, .03, .14]); });
      for (const x of [-2.35, -1.15]) k.fix('peg', 'tsuka', [x, up + (x < -2 ? .25 : .19), .2], [0, 0, 1], .85);
      k.frame('front', [-1.75, up + .22, -.05], { m: .04 });
      k.base('gniazdo', () => { for (let i = 0; i < 12; i++) k.m(sph(.018), 'cream', [-.85 + i * .155, i % 2 ? .19 : -.19, .02]); });
      k.mp('nakago', 'Trzpień z podpisem', 'shaft', [.02, 0, .05], { R: .45, txt: TXT, does: 'Goła stal pod oplotem. Tu kowal zostawiał podpis' }, () => { k.m(box(1.45, .2, .07, .02, .4), 'iron'); k.m(box(.62, .19, .06, .015, .4), 'steel', [.99, -.055, 0], [0, 0, -.13]); for (let i = 0; i < 5; i++) k.m(box(.05, .1 - (i % 2) * .04, .02, .004, 1), 'black', [-.28 + i * .1, .01, .036]); });
      k.mp('habaki', 'Kołnierz klingi', 'shaft', [1.24, -.11, .05], { from: 'nakago', R: .18, peek: 1, can: ['bent', 'dust', 'worn'], txt: { bent: 'rozgięty, klinga stuka', ...TXT }, does: 'Klinuje klingę w pochwie. Dlatego miecz wychodzi z cichym kliknięciem' }, () => { k.m(box(.2, .36, .16, .04, .5), 'gold'); for (let i = 0; i < 5; i++) k.m(box(.14, .015, .01, .003, 1), 'brass', [0, -.12 + i * .06, .08]); });
      k.mp('seppa', 'Podkładki tsuby', 'comb', [.95, .0, .06], { from: 'habaki', R: .16, can: ['bent', 'dust'], does: 'Kasują luz. Dobry miecz nie dzwoni' }, () => { for (const x of [-.045, 0, .045]) k.m(box(.022, .44, .22, .008, .6), 'copper', [x, 0, 0]); });
      k.mp('fuchi', 'Kołnierz rękojeści', 'shaft', [.76, .0, .07], { from: 'seppa', R: .2, can: ['bent', 'dust', 'dry'], txt: TXT, does: 'Spina drewno na końcu, żeby nie pękło od uderzeń' }, () => { k.m(box(.16, .42, .24, .05, .5), 'iron'); for (const y of [-.1, .02, .12]) k.m(sph(.026), 'gold', [0, y, .12]); });
      k.plug('mekugi', 'Bambusowy kołek', [.3, .01, .12], { from: 'fuchi', R: .15, does: 'Jeden kołek trzyma wszystko. Dlatego jest z bambusa' }, () => { k.m(cyl(.06, .26, .05), 'rope', [0, 0, 0], AZ); k.m(ring(.1, .055, .03), 'gold', [0, 0, -.06], AZ); });
      k.mp('same', 'Skóra płaszczki', 'comb', [-.18, -.17, .1], { from: 'mekugi', R: .2, can: ['dust', 'worn', 'bits'], txt: { bits: 'pod skórę weszły opiłki', ...TXT }, does: 'Szorstka, żeby dłoń się nie ześlizgnęła' }, () => { k.m(box(.5, .12, .05, .02, .4), 'cream'); for (let i = 0; i < 14; i++) k.m(sph(.016), 'white', [-.21 + (i % 7) * .07, i < 7 ? .028 : -.028, .03]); });
      axle(k, 'menuki', 'Ozdobny nit', [-.52, .02, .12], .065, { from: 'same', can: ['bent', 'dry'], txt: TXT, does: 'Wypełnia dłoń i blokuje oplot' }, () => k.m(sph(.07), 'gold', [0, 0, .1]));
      k.mp('kashira', 'Kapturek', 'shaft', [-.86, .04, .08], { from: 'menuki', R: .16, can: ['dry', 'dust', 'bent'], txt: TXT, does: 'Zamyka rękojeść i trzyma sznur' }, () => { k.m(box(.14, .36, .2, .05, .5), 'iron'); k.m(tor(.05, .014), 'gold', [0, 0, .11]); });
    },
  },
];
