// Położenie ozdób na ilustracji lombardu, w procentach: lewo, góra, szerokość. Rysują je grafika/scenes.py ozdoby i grafika/swiatla.cjs.
export const DECO = {
  roslina: [0.44, 68.09, 26.49],
  gramofon: [69.96, 51.53, 30.22],
  kot: [62.93, 73.77, 23.29],
  lampki: [0.8, 5, 98.4],
  plakat: [30.49, 32.28, 12.0],
  makatka: [22.5, 11.5, 23],
};
// Kot co trzecią noc siada na stole w warsztacie
export const CAT = [1, 50, 22], catIn = day => day % 3 === 0 ? 'workshop' : 'shop';
