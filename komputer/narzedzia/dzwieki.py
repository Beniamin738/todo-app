#!/usr/bin/env python3
"""Dźwięki gry na komputer: wszystko z syntezy, bez nagrań. Wystarczy numpy.

  dzwieki.py efekty            narzędzia w pętli, interfejs, naprawa, przedmioty w działaniu
  dzwieki.py tla               deszcz, ulica, neon, pomieszczenie
  dzwieki.py muzyka            trzy utwory
  dzwieki.py wszystko          efekty, tła, muzyka i spis
  dzwieki.py dodatek           trzeci utwór, poza paczką (dodatkowe 12 MB)
  dzwieki.py efekty -t hammer  tylko nazwy zaczynające się od podanego tekstu

Wynik: ../Unreal/Import/Dzwieki/S_<nazwa>.wav i spis.json. Ziarno losowe wynika z nazwy, więc wynik jest powtarzalny.
Pętle liczone są w dziedzinie częstotliwości na okręgu (splot kołowy), dlatego koniec przechodzi w początek bez szwu.
"""
import json, os, sys, time, wave, zlib
import numpy as np

SR = 48000
WYJ = os.environ.get('DZ_WYJ') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Unreal', 'Import', 'Dzwieki')
PI2 = 2 * np.pi
SPIS = {}          # nazwa -> opis pliku
PRZEPISY = []      # (dział, nazwa, funkcja, ustawienia)


def los(nazwa): return np.random.default_rng(zlib.crc32(nazwa.encode()))
def N(s): return int(round(s * SR))
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def db(x): return 10 ** (x / 20)


# ---------- podstawy ----------
def dodaj(b, x, t, g=1., kol=False):
    """Dokłada x do bufora b od chwili t (s). kol: ogon zawija się na początek."""
    i = int(round(t * SR)); n = b.shape[-1]
    if kol:
        i %= n; k = 0
        while k < x.shape[-1]:
            m = min(n - i, x.shape[-1] - k); b[..., i:i + m] += g * x[..., k:k + m]; k += m; i = 0
        return b
    if i < 0: x = x[..., -i:]; i = 0
    m = min(n - i, x.shape[-1])
    if m > 0: b[..., i:i + m] += g * x[..., :m]
    return b


def szybkie(n):
    """Najbliższa większa długość wygodna dla FFT."""
    best = 1 << int(np.ceil(np.log2(n)))
    for a in (3, 5, 9, 15):
        k = a << max(0, int(np.ceil(np.log2(n / a))))
        if n <= k < best: best = k
    return best


def splot(x, h, kol=False):
    n = x.shape[-1]
    if kol:
        if h.shape[-1] > n:  # zawija odpowiedź dłuższą niż pętla
            z = np.zeros(h.shape[:-1] + (int(np.ceil(h.shape[-1] / n)) * n,)); z[..., :h.shape[-1]] = h
            h = z.reshape(h.shape[:-1] + (-1, n)).sum(-2)
        return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)
    m = szybkie(n + h.shape[-1])
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[..., :n]


# Filtry: przebieg analogowy liczony wprost z transmitancji, przyczynowy
def LP(fc, q=.7071): return lambda s: 1 / ((s / fc) ** 2 + s / fc / q + 1)
def HP(fc, q=.7071): return lambda s: (s / fc) ** 2 / ((s / fc) ** 2 + s / fc / q + 1)
def LP1(fc): return lambda s: 1 / (s / fc + 1)
def HP1(fc): return lambda s: (s / fc) / (s / fc + 1)
def BP(fc, q=1.): return lambda s: (s / fc / q) / ((s / fc) ** 2 + s / fc / q + 1)
def EQ(fc, dB, q=1.):
    a = db(dB / 2); return lambda s: ((s / fc) ** 2 + s / fc * a / q + 1) / ((s / fc) ** 2 + s / fc / (a * q) + 1)


def filtr(x, *h, kol=False):
    n = x.shape[-1]; m = n if kol else szybkie(n + 9600); s = 1j * np.fft.rfftfreq(m, 1 / SR); H = 1
    for k in h: H = H * k(s)
    return np.fft.irfft(np.fft.rfft(x, m) * H, m)[..., :n]


def szum(n, r, widmo=None, kanaly=None):
    """Szum o zadanym widmie amplitudowym widmo(f); z natury okresowy, więc nadaje się do pętli. RMS = 1."""
    ks = (kanaly,) if kanaly else (); m = n // 2 + 1; f = np.fft.rfftfreq(n, 1 / SR)
    X = r.standard_normal(ks + (m,)) + 1j * r.standard_normal(ks + (m,)); X[..., 0] = 0
    if widmo is not None: X = X * widmo(np.maximum(f, 1))
    x = np.fft.irfft(X, n); return x / (np.sqrt((x ** 2).mean()) + 1e-12)


def gorka(f0, okt=1.): return lambda f: np.exp(-.5 * (np.log2(f / f0) / okt) ** 2)
def szumpas(n, r, f0, okt=.6): return szum(n, r, gorka(f0, okt))


def krzywa(n, r, tempo):
    """Gładki losowy przebieg o średniej 0 i odchyleniu 1, okresowy; tempo w Hz."""
    k = max(3, int(tempo * n / SR) + 1); X = np.zeros(n // 2 + 1, complex); X[1:k + 1] = r.standard_normal(k) + 1j * r.standard_normal(k)
    x = np.fft.irfft(X, n); return x / x.std()


def obw(n, *p):
    """Obwiednia z punktów (czas, wartość), łagodnie między punktami."""
    t = np.arange(n) / SR; return np.interp(t, [q[0] for q in p], [q[1] for q in p])


def zanik(n, t60, atak=.0005): t = np.arange(n) / SR; return np.exp(-6.91 * t / t60) * np.minimum(1, t / atak)
def faza(f, n=None): return PI2 * np.cumsum(np.broadcast_to(f, (n,)) if n else f) / SR


def zmienny(x, G, okno=1024, kol=False):
    """Filtr zmienny w czasie: G(t, f) zwraca wzmocnienia [ramki, prążki]."""
    n = len(x); h = okno // 4; w = np.sin(np.pi * (np.arange(okno) + .5) / okno)
    p = np.concatenate([x[-okno:], x, x[:okno]]) if kol else np.concatenate([np.zeros(okno), x, np.zeros(okno)])
    k = (len(p) - okno) // h + 1; idx = np.arange(okno)[None] + h * np.arange(k)[:, None]; F = np.fft.rfft(p[idx] * w, axis=1)
    t = (h * np.arange(k) + okno / 2 - okno) / SR
    if kol: t = t % (n / SR)
    F *= G(t[:, None], np.maximum(np.fft.rfftfreq(okno, 1 / SR), 1)[None]); y = np.fft.irfft(F, okno, axis=1) * w; o = np.zeros(len(p) + okno)
    for j in range(4):  # składanie ramek co cztery, bez pętli po ramkach
        q = y[j::4].reshape(-1); o[j * h:j * h + len(q)] += q
    return o[okno:okno + n] / 2


def impulsy(n, t, a):
    x = np.zeros(n + 2); p = np.asarray(t) * SR; i = np.floor(p).astype(int); u = p - i; ok = (i >= 0) & (i < n); a = np.broadcast_to(a, p.shape)
    np.add.at(x, i[ok], (a * (1 - u))[ok]); np.add.at(x, i[ok] + 1, (a * u)[ok]); x[0] += x[n]; return x[:n]


def ziarna(n, r, gestosc, rozrzut=1.):
    """Losowe uderzenia Poissona (piasek, trzask, skwierczenie); gęstość na sekundę, stała albo przebieg."""
    g = np.broadcast_to(np.maximum(gestosc, 0), (n,)) / SR; m = r.random(n) < g; x = np.zeros(n); k = int(m.sum()); x[m] = np.exp(rozrzut * np.clip(r.standard_normal(k), -3, 1.7)) * r.choice([-1, 1], k); return x


def co(n, r, tempo, rozchwianie=.1):
    """Chwile kolejnych zdarzeń przy tempie (Hz) stałym albo zadanym przebiegiem."""
    f = faza(np.broadcast_to(np.asarray(tempo, float), (n,))) / PI2; k = np.arange(1, int(f[-1]) + 1); t = np.interp(k, f, np.arange(n) / SR)
    return t + r.standard_normal(len(t)) * rozchwianie / max(1e-6, np.mean(tempo))


# ---------- ciała: drgania własne ----------
class Cialo:
    """Zbiór drgań własnych. eta: stratność materiału (stal .002, mosiądz .004, drewno .03, plastik .06), tmax: zanik najniższych drgań."""
    def __init__(s, f, eta, a=None, tmax=2., para=0.):
        s.f = np.asarray(f, float); s.a = np.ones(len(s.f)) if a is None else np.asarray(a, float); k = s.f < 21000; s.f, s.a = s.f[k], s.a[k]
        s.t = 1 / (s.f * eta / 2.2 + 1 / tmax); s.para = para

    def ir(s, r, tau=.0002, rozrzut=.35, dl=None):
        """Odpowiedź na uderzenie; tau: czas styku (młotek stalowy .0001, palec .003)."""
        g = s.f * tau; w = np.abs(np.cos(np.pi * g) / np.where(np.abs(1 - 4 * g * g) < 1e-3, 1e-3, 1 - 4 * g * g)); w = np.minimum(w, 1)
        a = s.a * w * np.exp(rozrzut * r.standard_normal(len(s.f))); T = s.t * 1.15; n = N(min(dl or 9, T[a > a.max() * 1e-3].max())); x = np.zeros(n)
        for f, t, A in zip(s.f, s.t, a):
            if A < a.max() * 1e-3: continue
            m = min(n, N(t * 1.15)); k = np.arange(m) / SR; e = np.exp(-6.91 / t * k) * A
            if s.para: d = 1 + s.para * r.uniform(.3, 1); e = e * .5; x[:m] += e * np.sin(PI2 * f * d * k + r.uniform(0, 6))
            x[:m] += e * np.sin(PI2 * f * k + (0 if f < 400 else r.uniform(-.8, .8)))
        m = N(max(tau, .00004)); x[:m] *= np.linspace(0, 1, m) if m > 1 else 1; k = min(n, 480); x[-k:] *= np.linspace(1, 0, k); return x / np.abs(a).sum() ** .5

    def graj(s, x, r, kol=False, rozrzut=.35, dl=None): return splot(x, s.ir(r, .00002, rozrzut, dl), kol)


def plyta(r, f0, n, gest=.55, eta=.004, spad=.4, tmax=1.5, para=0.):
    """Płytka albo blacha: drgania coraz gęstsze, nieharmoniczne."""
    f = f0 * (1 + gest * np.arange(n) * (1 + .25 * r.uniform(-1, 1, n)) + .02 * np.arange(n) ** 1.5); return Cialo(f, eta, r.uniform(.35, 1, n) * (f / f0) ** -spad, tmax, para)
def pret(f0, eta=.0015, tmax=2., spad=.5, para=.001):
    q = np.array([1, 2.756, 5.404, 8.933, 13.34, 18.64, 24.8]); return Cialo(f0 * q, eta, q ** -spad, tmax, para)
def jezyczek(f0, eta=.002, tmax=1.5, spad=.9): q = np.array([1, 6.267, 17.55, 34.39]); return Cialo(f0 * q, eta, q ** -spad, tmax)
def dzwon(f0, t=2.6, eta=.00028, jasny=.5):
    """Mały dzwonek z mosiądzu; f0 to ton uderzeniowy. Każde drganie jest podwójne, stąd dudnienie."""
    q = np.array([.5, 1, 1.19, 1.5, 2, 2.52, 2.67, 3.01, 3.76, 4.17, 5.43, 6.8, 8.2]); a = np.array([.25, .8, .45, .3, 1, .35, .3, .5, .35, .4, .3, .2, .15]) * q ** (jasny - .5); return Cialo(f0 * q, eta, a, t, .0022)
def blat(r): f = np.array([92, 141, 187, 236, 318, 402, 487, 610, 770, 960, 1230, 1580, 2100, 2750]) * (1 + .03 * r.standard_normal(14)); return Cialo(f, .03, np.minimum(1, (f / 170) ** .8) * (f / 90) ** -.2, .11)
def skrzynka(r, f0=260): f = f0 * np.array([1, 1.42, 1.9, 2.55, 3.1, 3.9, 4.8, 6.1, 7.7, 10]) * (1 + .03 * r.standard_normal(10)); return Cialo(f, .025, (f / f0) ** -.5, .14)
def moneta(r, f0): q = np.array([1, 1.73, 2.33, 3.91, 4.11, 6.0, 6.3, 7.1]); return Cialo(f0 * q, .0011, np.array([1, .7, .9, .5, .6, .3, .35, .2]) * r.uniform(.6, 1, 8), .55, .003)


def styk(r, tau=.0004, f=2500, dl=.012):
    """Sam trzask styku: krótki szum o widmie zależnym od twardości."""
    n = N(dl); return szum(n, r, gorka(f, 1.1)) * zanik(n, dl * .7, tau) * .35


def babelki(n, r, gestosc, rmin=1.2, rmax=5., kol=False, wznos=.08):
    """Pęcherzyki wody: częstotliwość Minnaerta 3,26/r, tłumienie rośnie z częstotliwością, ton idzie w górę."""
    b = np.zeros(n); d = np.broadcast_to(gestosc, (n,)); k = r.poisson(d.mean() * n / SR); p = np.cumsum(d) / d.sum(); t = np.interp(r.random(k), p, np.arange(n) / SR)
    for q in t:
        R = rmin * (rmax / rmin) ** (r.random() ** 1.6); f = 3260 / R; dl = .13 / (R / 1000) + .0072 * (R / 1000) ** -1.5; m = N(min(.35, 7 / dl)); u = np.arange(m) / SR
        ff = f * (1 + wznos * dl * u * r.random() ** 2); a = (R / rmax) ** 1.2 * np.exp(.5 * r.standard_normal())
        dodaj(b, a * np.sin(faza(ff)) * np.exp(-dl * u) * np.minimum(1, u / .0008), q, 1, kol)
    return b


def skrzyp(n, r, tempo, cialo, glosnosc=1., kol=False, chrop=.25):
    """Tarcie z zacinaniem: ciąg zerwań o zmiennym tempie pobudza drgania ciała."""
    t = co(n, r, tempo, chrop * .3); t = t[(t >= 0) & (t < n / SR - .001)]; x = impulsy(n, t, 1 + chrop * r.standard_normal(len(t))); return cialo.graj(x * glosnosc, r, kol)


# ---------- pomieszczenie ----------
_IR = {}
def pokoj(rt=.32, wym=(4.2, 5.6, 2.8), stereo=False, chlon=.42, klucz='lombard', dl=None):
    """Odpowiedź małego lombardu: odbicia od ścian metodą źródeł pozornych, potem gęsty ogon."""
    k = (rt, wym, stereo, klucz)
    if k in _IR: return _IR[k]
    r = los('pokoj' + klucz); n = N(dl or rt * 1.25); L = np.array(wym); z = L * [.42, .3, .34]; u = [L * [.5, .55, .55] + [d, 0, 0] for d in ((-.09, .09) if stereo else (0,))]; out = []
    f = np.fft.rfftfreq(n, 1 / SR); t = np.arange(n) / SR
    for m in u:
        x = np.zeros(n); d0 = np.linalg.norm(z - m)
        for i in np.ndindex(7, 7, 7):
            q = np.array(i) - 3; p = q * L + np.where(q % 2, L - z, z); d = np.linalg.norm(p - m); c = np.abs(q).sum(); j = int((d - d0) / 343 * SR)
            if 0 < c < 6 and j < n: x[j:j + 1] += (1 - chlon) ** (c * .5) * d0 / d * (1 if r.random() < .75 else -1)
        o = np.zeros(n)
        for fc, k_rt in ((160, 1.15), (500, 1.), (1600, .85), (5000, .6), (11000, .35)): o += szum(n, r, gorka(fc, .75)) * np.exp(-6.91 * t / (rt * k_rt)) * (.9 if fc < 6000 else .4)
        o *= np.clip((t - .006) / .02, 0, 1) * .045; x = filtr(x, LP1(5200), HP(110)) + filtr(o, HP(110)); out.append(x)
    h = np.array(out) if stereo else out[0]; h = h / np.sqrt((h ** 2).sum(-1).mean()); _IR[k] = h; return h


def poglos(x, ile=.22, kol=False, **k):
    """Dokłada pomieszczenie; dla dźwięków jednorazowych bufor musi mieć zapas na ogon."""
    h = pokoj(**k); return x * 1. + ile * splot(x, h, kol)


# ---------- głośność i zapis ----------
def _waga(f):
    z = np.exp(-1j * PI2 * f / SR); a = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z * z) / (1 - 1.69065929318241 * z + .73248077421585 * z * z)
    return a * (1 - 2 * z + z * z) / (1 - 1.99004745483398 * z + .99007225036621 * z * z)


def glosnosc(x, chwilowa=False):
    """Przybliżone LUFS (BS.1770). chwilowa: najgłośniejsze 400 ms; krótsze dźwięki liczone w oknie 400 ms."""
    x = np.atleast_2d(x); n = max(x.shape[-1], N(.4)); y = np.fft.irfft(np.fft.rfft(x, n) * _waga(np.fft.rfftfreq(n, 1 / SR)), n); e = np.concatenate([[0], np.cumsum((y ** 2).sum(0))])
    w = N(.4); h = N(.1); p = np.arange(0, n - w + 1, h); q = (e[p + w] - e[p]) / w; l = -.691 + 10 * np.log10(q + 1e-12)
    if chwilowa: return l.max()
    k = l > -70
    if not k.any(): return -99.
    g = -.691 + 10 * np.log10(q[k].mean()) - 10; k &= l > g; return -.691 + 10 * np.log10(q[k].mean())


def ogranicz(x, prog=.84, kol=False):
    """Łagodny ogranicznik szczytów: zbija pojedyncze wierzchołki, żeby cały dźwięk mógł być głośniejszy."""
    a = np.abs(np.atleast_2d(x)).max(0)
    if a.max() <= prog: return x
    w = 145; p = np.pad(a, w // 2, mode='wrap' if kol else 'edge'); m = np.lib.stride_tricks.sliding_window_view(p, w).max(1); g = np.minimum(1, prog / np.maximum(m, 1e-9))
    j = np.hanning(w + 2)[1:-1]; j /= j.sum(); g = np.convolve(np.pad(g, w // 2, mode='wrap' if kol else 'edge'), j, 'valid'); return x * g


def przeprobkuj(x, sr, kol):
    """Zmiana próbkowania w dziedzinie widma; pętla musi mieć długość podzielną przez SR / sr."""
    n = x.shape[-1]; q = 3 if sr == 32000 else 2; m = n if kol else -(-n // (3 * q)) * 3 * q + 3 * q * 80; k = m * sr // SR; assert m * sr % SR == 0 or not kol
    X = np.fft.rfft(x, m)[..., :k // 2 + 1]; f = np.linspace(0, 1, X.shape[-1]); return np.fft.irfft(X * np.clip((1 - f) / .06, 0, 1), k) * (k / m)


def zapisz(nazwa, x, petla=False, lufs=-18., vol=1., opis='', szczyt=-1.5, przytnij=True, zbij=6., sr=SR, mono=False, **wiecej):
    """Wyrównuje, wygładza końce i zapisuje. zbij: ile dB szczytów wolno ograniczyć."""
    x = np.asarray(x, float); kol = petla
    if mono and x.ndim > 1: x = x.sum(0) * .7071
    if petla: x = filtr(x - x.mean(-1, keepdims=True), HP(24), kol=True)
    else:
        x = filtr(x, HP(26))
        if przytnij:
            a = np.abs(np.atleast_2d(x)).max(0); g = a.max() * db(-62); k = np.nonzero(a > g)[0]; x = x[..., max(0, k[0] - 24):min(x.shape[-1], k[-1] + 480)]
        m = min(48, x.shape[-1] // 8); x[..., :m] *= np.linspace(0, 1, m) ** 2; m = min(N(.03), x.shape[-1] // 4); x[..., -m:] *= (np.cos(np.linspace(0, np.pi, m)) + 1) / 2
    g = db(lufs - glosnosc(x, chwilowa=not petla or lufs > -21 and x.ndim < 2)); p = db(szczyt); m = np.abs(x).max(); g = min(g, p * db(zbij) / m); x = ogranicz(x * g, p * .98, kol)
    if sr != SR: x = przeprobkuj(x, sr, petla)
    if not petla: x = x - np.atleast_2d(x).mean() * np.clip(np.minimum(np.arange(x.shape[-1]), x.shape[-1] - 1 - np.arange(x.shape[-1])) / 48, 0, 1)
    r = los('dither' + nazwa); y = x * 32767 + (r.random(x.shape) - r.random(x.shape)) * (1 if petla else (np.abs(x) > 0)); y = np.clip(np.round(y), -32767, 32767).astype('<i2')
    if not petla: y[..., 0] = 0; y[..., -1] = 0
    os.makedirs(WYJ, exist_ok=True)
    with wave.open(os.path.join(WYJ, f'S_{nazwa}.wav'), 'wb') as w: w.setnchannels(1 if x.ndim < 2 else x.shape[0]); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.T.tobytes())
    SPIS[nazwa] = {'petla': bool(petla), 'glosnosc': vol, 'opis': opis, 'czas': round(x.shape[-1] / sr, 3), 'probkowanie': sr, 'kanaly': 1 if x.ndim < 2 else x.shape[0], **wiecej}


def dzwiek(nazwa, opis, dzial='efekty', warianty=0, **k):
    """Rejestruje przepis. Przy wariantach powstają pliki _1.._n i plik bez numeru (kopia pierwszego)."""
    def d(f): PRZEPISY.append((dzial, nazwa, f, warianty, dict(opis=opis, **k))); return f
    return d


# ---------- klocki ----------
def klik(r, f0=3200, eta=.012, tau=.00012, dl=.12, baza=None, n=11):
    """Mały stalowy klik: zapadka, ząb, zatrzask. baza: ile drewna albo obudowy pod spodem."""
    b = np.zeros(N(dl + .06)); c = plyta(r, f0 * r.uniform(.94, 1.06), n, .42, eta, .3, .25); dodaj(b, c.ir(r, tau), 0); dodaj(b, styk(r, .0001, f0 * 1.4, .006), 0, 1.2)
    if baza is not None: dodaj(b, baza.ir(r, .0009), 0, .5)
    return b


def stuk_drewno(r, sila=1., tau=.0022):
    b = np.zeros(N(.3)); dodaj(b, blat(r).ir(r, tau), 0, sila); dodaj(b, styk(r, .0006, 1300, .012), 0, 1.5 * sila); return b


def papier(n, r, ruch, jasny=3800):
    """Szelest: gęste drobne trzaski włókien na tle szumu, w rytmie ruchu."""
    x = ziarna(n, r, 2600 * ruch ** 1.5 + 2, 1.1); x = filtr(x, BP(jasny, .7), EQ(1400, 5, 1.2)); y = szum(n, r, gorka(jasny * 1.2, .9)) * ruch * (.7 + .3 * krzywa(n, r, 45)); return x * 2.2 + y * .35


def wibr(m, dl=1.6, sila=.7, r=None):
    """Sztabka wibrafonu pod miękką pałką: ton, dwie oktawy wyżej i dziesiąta składowa."""
    f = hz(m); c = Cialo([f, f * 3.98, f * 9.9], .00001, [1, .32 * sila, .07 * sila], 1); c.t = np.array([dl * 2.2, dl * .55, dl * .13]) * (440 / f) ** .25; r = r or los('wibr%d' % m)
    x = c.ir(r, .0006, .05, dl * 1.6); dodaj(x, styk(r, .001, 700, .02), 0, .18); return x


def moneta_pada(r, f0, t0, b, podl, h=.22, sila=1., n=9):
    """Moneta odbija się coraz szybciej, na końcu drży na krawędzi."""
    m = moneta(r, f0); t = t0; d = h; g = sila; wz = [m.ir(r, .00006, .5) for _ in range(3)]; p = podl.ir(r, .0011)
    for i in range(n):
        dodaj(b, wz[i % 3], t, g * r.uniform(.7, 1.1)); dodaj(b, p, t, g * .3); dodaj(b, styk(r, .0001, 6000, .004), t, g * .4); t += d * r.uniform(.9, 1.1); d *= .66; g *= .7
    return t


# ---------- interfejs i zdarzenia ----------
@dzwiek('tap', 'Stuknięcie palcem w blat: wybór w interfejsie', warianty=4, vol=.45, lufs=-24)
def _(r, i): b = np.zeros(N(.4)); dodaj(b, stuk_drewno(r, 1, .003 + .0004 * i), 0); dodaj(b, plyta(r, 1500, 6, .5, .04, .5, .05).ir(r, .0008), 0, .3); return poglos(b, .15)

@dzwiek('pick', 'Podniesienie drobnej rzeczy ze stołu', warianty=4, vol=.55, lufs=-24)
def _(r, i):
    b = np.zeros(N(.5)); n = N(.09); dodaj(b, filtr(szum(n, r, gorka(2600, .8)) * obw(n, (0, 0), (.03, 1), (.09, 0)), BP(1900, .6)), 0, .12); m = plyta(r, 2300 * r.uniform(.85, 1.2), 10, .5, .007, .35, .3)
    for t, g in ((.012, .5), (.05, .28), (.082, .9)): dodaj(b, m.ir(r, .0003), t + r.uniform(-.004, .004), g)
    dodaj(b, stuk_drewno(r, .5), .012); return poglos(b, .18)

@dzwiek('no', 'Nie tędy: dwa głuche stuknięcia w tłumiony metal', warianty=2, vol=.6, lufs=-22)
def _(r, i):
    b = np.zeros(N(.6)); c = plyta(r, 210, 9, .5, .05, .7, .12)
    for t, g in ((0, 1), (.105, .75)): dodaj(b, c.ir(r, .0024), t, g); dodaj(b, stuk_drewno(r, .8, .004), t, g)
    return poglos(b, .15)

GAMA = [76, 78, 80, 83, 85, 88, 90, 92]
@dzwiek('part', 'Część gotowa: jeden cichy ton wibrafonu, kolejne warianty idą w górę skali', warianty=8, vol=.5, lufs=-23, wybor='kolejno')
def _(r, i): b = np.zeros(N(2.1)); dodaj(b, wibr(GAMA[i - 1] - 12, 1.1, .8), 0); dodaj(b, wibr(GAMA[i - 1], .8, .4), 0, .3); return poglos(b, .3, rt=.6, klucz='wibr')

@dzwiek('stage', 'Etap skończony: trzy tony wibrafonu z dołu', vol=.6, lufs=-21)
def _(r, i):
    b = np.zeros(N(3.2))
    for k, m in enumerate((57, 64, 71)): dodaj(b, wibr(m, 1.5, .7), k * .13, .9)
    return poglos(b, .35, rt=.7, klucz='wibr')

@dzwiek('done', 'Praca skończona: kontrabas i rozłożony akord wibrafonu', vol=.7, lufs=-20)
def _(r, i):
    b = np.zeros(N(5.)); dodaj(b, kontrabas(33, 2.6, .8, r), 0, .9)
    for k, m in enumerate((57, 60, 64, 67, 71)): dodaj(b, wibr(m, 2., .65), .05 + k * .155, .75)
    return poglos(b, .4, rt=.8, klucz='wibr')

@dzwiek('star', 'Kolejna gwiazdka oceny', warianty=5, vol=.55, lufs=-22, wybor='kolejno')
def _(r, i): m = [69, 71, 76, 78, 81][i - 1]; b = np.zeros(N(2.4)); dodaj(b, wibr(m, 1.3, 1.), 0); dodaj(b, wibr(m + 7, 1., .5), .012, .35); return poglos(b, .3, rt=.6, klucz='wibr')

@dzwiek('sad', 'Nie wyszło: dwa niskie, tłumione tony', vol=.55, lufs=-22)
def _(r, i):
    b = np.zeros(N(2.2))
    for t, m in ((0, 58), (.24, 53)): c = wibr(m, .55, .3); dodaj(b, c, t, .9); dodaj(b, stuk_drewno(r, .3, .005), t)
    return poglos(b, .3, rt=.6, klucz='wibr')

@dzwiek('pop', 'Część schodzi z miejsca: opór, puszczenie, lekkie stuknięcie', warianty=4, vol=.65, lufs=-22)
def _(r, i):
    b = np.zeros(N(.6)); n = N(.075); c = plyta(r, 1100, 12, .5, .02, .5, .1); dodaj(b, skrzyp(n, r, obw(n, (0, 130), (.075, 320)), c, .28) * obw(n, (0, .2), (.06, 1), (.075, .4)), 0)
    m = N(.09); u = np.arange(m) / SR; dodaj(b, np.sin(faza(190 + 260 * (1 - np.exp(-u * 45)))) * np.exp(-u * 55) * np.minimum(1, u * 900), .072, .8)  # powietrze w pustym gnieździe
    dodaj(b, klik(r, 1900, .015, .0003), .074, .7); dodaj(b, klik(r, 2700, .012, .0002), .118 + r.uniform(0, .02), .3); return poglos(b, .2)

@dzwiek('snap', 'Zatrzask: część siada na miejscu', warianty=4, vol=.75, lufs=-20)
def _(r, i):
    b = np.zeros(N(.6)); d = r.uniform(.016, .028); dodaj(b, klik(r, 2600, .016, .0002), 0, .5); dodaj(b, klik(r, 1500, .012, .0003, .2, blat(r), 14), d, 1.1); dodaj(b, plyta(r, 760, 8, .6, .02, .5, .14).ir(r, .0007), d, .5); return poglos(b, .2)

def mlot(r, sila=1., dzwieczny=.6):
    """Stalowy młotek w stalową część na kowadełku, pod spodem ciężki stół."""
    b = np.zeros(N(1.1)); g = Cialo(np.array([2650, 4300, 7100, 9900, 13800]) * r.uniform(.97, 1.03), .004, [.7, 1, .6, .5, .3], .35, .002); c = plyta(r, 880 * r.uniform(.92, 1.08), 16, .5, .0032, .15, .6, .0015)
    dodaj(b, g.ir(r, .00006), 0, .9 * dzwieczny); dodaj(b, c.ir(r, .0001), 0, 1.9); dodaj(b, blat(r).ir(r, .0018), 0, .75 * sila); dodaj(b, styk(r, .0001, 3400, .009), 0, 1.6)
    for k in range(2): dodaj(b, c.ir(r, .0002), .038 + .03 * k + r.uniform(0, .012), .12 / (k + 1))
    return b

@dzwiek('hammer', 'Uderzenie młotkiem w metal', warianty=4, vol=.9, lufs=-18)
def _(r, i): b = np.zeros(N(1.2)); dodaj(b, mlot(r), 0); return poglos(b, .28)

@dzwiek('hammer_ok', 'Trafione uderzenie: metal odpowiada czystym tonem', warianty=3, vol=.9, lufs=-18, wybor='kolejno')
def _(r, i): b = np.zeros(N(1.6)); dodaj(b, mlot(r, 1, 1.), 0); dodaj(b, pret(640 * [1, 1.122, 1.26][i - 1], .0016, .9).ir(r, .0003), 0, .9); return poglos(b, .28)

@dzwiek('tight', 'Ostatni opór: gwint zaciska się i staje', warianty=3, vol=.7, lufs=-21)
def _(r, i):
    b = np.zeros(N(.8)); n = N(.13); c = plyta(r, 940, 14, .45, .014, .4, .12); dodaj(b, skrzyp(n, r, obw(n, (0, 260), (.13, 90)), c, .5) * obw(n, (0, 0), (.02, .6), (.125, 1), (.13, 0)), 0); dodaj(b, klik(r, 1700, .009, .0003, .25, blat(r), 14), .13, .9); return poglos(b, .2)

@dzwiek('oil', 'Oliwiarka: blaszane dno i kilka kropli oleju', warianty=3, vol=.6, lufs=-23)
def _(r, i):
    b = np.zeros(N(.9)); d = plyta(r, 720, 9, .6, .02, .5, .12)
    for t, g in ((0, 1), (.15 + .02 * i, .6)): dodaj(b, d.ir(r, .0012), t, g * .8); u = np.arange(N(.05)) / SR; dodaj(b, np.sin(faza(340 + 500 * u / .05)) * np.exp(-u * 70), t, .4 * g)
    n = N(.22); dodaj(b, babelki(n, r, 60, 2.2, 5.5, wznos=.12) * obw(n, (0, 1), (.22, .3)), .04, .55); dodaj(b, filtr(szumpas(n, r, 2400, .7) * obw(n, (0, 0), (.02, 1), (.1, 0)), LP(5000)), .02, .05); return poglos(b, .15)

@dzwiek('oil_drop', 'Kropla oleju podczas trzymania oliwiarki', warianty=4, vol=.4, lufs=-27)
def _(r, i): b = np.zeros(N(.3)); [dodaj(b, babelki(N(.12), r, 25, 3, 5.5, wznos=.15), .01 * k) for k in range(2)]; b[:N(.12)] += babelki(N(.12), r, 90, 3, 5) * .5; return poglos(b, .12)

@dzwiek('coin', 'Monety na ladę', warianty=3, vol=.75, lufs=-20)
def _(r, i):
    b = np.zeros(N(1.9)); p = blat(r)
    for k in range(3 + i): moneta_pada(r, r.uniform(3300, 5600), .02 + k * r.uniform(.06, .12), b, p, r.uniform(.07, .15), r.uniform(.6, 1), 8)
    return poglos(b, .22)

@dzwiek('coin_one', 'Jedna moneta kręci się na blacie i kładzie', vol=.7, lufs=-21)
def _(r, i):
    b = np.zeros(N(3.2)); p = blat(r); t = moneta_pada(r, 4100, 0, b, p, .26, 1, 6); m = moneta(r, 4100); n = N(1.5); q = co(n, r, 14 * (1 - np.minimum(np.arange(n) / n, .985)) ** -.62, .03); q = q[q < 1.46]; a = .16 * (1 - q / 1.55) ** .6
    dodaj(b, filtr(m.graj(impulsy(n, q, a), r) + p.graj(impulsy(n, q, a * .6), r), HP(200)), t); return poglos(b, .22)

def dzwonek(r, f0, t, b, wolno=1.):
    """Dzwonek na sprężynie: serce bije coraz słabiej, sprężyna kołysze."""
    c = dzwon(f0); wz = [c.ir(r, .00012, .25) for _ in range(4)]; q = t; d = .085 * wolno; g = 1.
    for k in range(13): dodaj(b, wz[k % 4], q, g * r.uniform(.6, 1.05)); dodaj(b, styk(r, .0001, 5200, .004), q, g * .3); q += d * r.uniform(.75, 1.3); d *= 1.07; g *= .78

@dzwiek('door', 'Drzwi lombardu: klamka, dzwonek nad framugą, zamknięcie', vol=.8, lufs=-20)
def _(r, i):
    b = np.zeros(N(4.)); dodaj(b, klik(r, 1500, .02, .0004, .2, blat(r)), 0, .5); n = N(.75); c = skrzynka(r, 210); dodaj(b, skrzyp(n, r, 60 + 45 * np.sin(np.linspace(0, 2.6, n)) + 8 * krzywa(n, r, 9), c, .16) * obw(n, (0, 0), (.2, 1), (.6, .5), (.75, 0)), .1, .8)
    dzwonek(r, 1660, .2, b, 1); dzwonek(r, 2090, .29, b, 1.2); dodaj(b, stuk_drewno(r, 2.2, .006), 1.35); dodaj(b, klik(r, 1300, .02, .0005, .2, skrzynka(r, 130)), 1.37, .9); return poglos(b, .35, rt=.45, klucz='drzwi')

@dzwiek('buy', 'Zapłata: banknoty z ręki do ręki i kładzione na ladę', vol=.7, lufs=-22)
def _(r, i):
    b = np.zeros(N(1.5))
    for k in range(4): n = N(.13); dodaj(b, papier(n, r, obw(n, (0, 0), (.02, 1), (.05, .5), (.13, 0)), 3300 + 300 * k), k * .14 + r.uniform(0, .02), .9)
    n = N(.3); dodaj(b, papier(n, r, obw(n, (0, 0), (.05, .5), (.1, 1), (.3, 0)), 2500), .6, .9); dodaj(b, stuk_drewno(r, 1.6, .006), .7); return poglos(b, .2)

def szuflada_ruch(r, dl=.45, zamyka=False):
    b = np.zeros(N(dl + .5)); n = N(dl); v = np.sin(np.linspace(.15, np.pi * (.75 if zamyka else 1), n)) ** 1.2; s = skrzynka(r, 170); dodaj(b, s.graj(ziarna(n, r, 900 * v, .8) * v, r), 0, .16); dodaj(b, filtr(szum(n, r, gorka(700, 1.1)) * v, LP(2500)), 0, .16)
    dodaj(b, s.ir(r, .003), dl * .97, 2.2 if zamyka else 1.2); dodaj(b, stuk_drewno(r, 1.5 if zamyka else .7, .004), dl * .97); return b

@dzwiek('kasa', 'Kasa sklepowa: klawisze, dzwonek, wysuwana szuflada z bilonem', vol=.8, lufs=-19)
def _(r, i):
    b = np.zeros(N(3.4)); o = skrzynka(r, 190)
    for k, t in enumerate((0, .13, .27)): dodaj(b, klik(r, 1500 + 200 * k, .016, .0004, .2, o, 13), t, .8); dodaj(b, klik(r, 900, .02, .0008, .2, o), t + .06, .5)
    dodaj(b, klik(r, 700, .02, .001, .25, o, 14), .46, 1.3); dodaj(b, dzwon(1870).ir(r, .00015), .52, 1.1); dodaj(b, szuflada_ruch(r, .34), .53, 1.2); n = N(.35); m = moneta(r, 4600)
    dodaj(b, m.graj(ziarna(n, r, 60 * obw(n, (0, .2), (.28, 1), (.35, 0)), .7), r), .56, .16)
    for k in range(5): dodaj(b, moneta(r, r.uniform(3600, 6000)).ir(r, .0001), .87 + r.uniform(0, .09), .2)
    return poglos(b, .25)

@dzwiek('drawer_open', 'Szuflada otwierana', vol=.6, lufs=-23)
def _(r, i): return poglos(szuflada_ruch(r, .5), .22)
@dzwiek('drawer_close', 'Szuflada zamykana', vol=.65, lufs=-22)
def _(r, i): return poglos(szuflada_ruch(r, .38, True), .22)

@dzwiek('roll', 'Coś toczy się po blacie', warianty=2, vol=.5, lufs=-24)
def _(r, i):
    b = np.zeros(N(1.)); n = N(.55); v = obw(n, (0, .3), (.08, 1), (.55, .1)); c = blat(r); dodaj(b, c.graj(ziarna(n, r, 500 * v, .7) * v, r), 0, .3); q = co(n, r, 26 * v + 4, .04); dodaj(b, c.graj(impulsy(n, q[q < .54], .8), r) * v, 0); dodaj(b, filtr(szumpas(n, r, 1400, .8) * v, LP(4000)), 0, .05); return poglos(b, .2)

@dzwiek('put', 'Kawałek odłożony na drewniany blat', warianty=4, vol=.6, lufs=-23)
def _(r, i):
    b = np.zeros(N(.6)); m = plyta(r, r.uniform(900, 1500), 12, .5, .012, .5, .2); d = r.uniform(.03, .05); dodaj(b, stuk_drewno(r, 1.4, .0025), 0); dodaj(b, m.ir(r, .0007), 0, .5); dodaj(b, stuk_drewno(r, .5, .002), d); dodaj(b, m.ir(r, .0004), d, .22); return poglos(b, .2)

@dzwiek('tray', 'Śrubka wpada do blaszanej tacki', warianty=4, vol=.6, lufs=-23)
def _(r, i):
    b = np.zeros(N(1.2)); m = plyta(r, 5200, 7, .3, .005, .2, .2); t = plyta(r, 620, 22, .38, .008, .3, .35, .002); q = 0; d = r.uniform(.07, .1); g = 1
    for k in range(6): dodaj(b, m.ir(r, .00006), q, g * .5); dodaj(b, t.ir(r, .0002), q, g * .7); q += d * r.uniform(.8, 1.2); d *= .62; g *= .6
    n = N(.3); v = obw(n, (0, 1), (.3, 0)) ** 2; w = co(n, r, 34, .12); w = w[w < .29]; dodaj(b, t.graj(impulsy(n, w, 1.) * v, r) + .6 * m.graj(impulsy(n, w, 1.) * v, r), q, .09); return poglos(b, .2)

@dzwiek('magnet', 'Śrubka przeskakuje do magnesu', warianty=4, vol=.55, lufs=-24)
def _(r, i): b = np.zeros(N(.35)); dodaj(b, klik(r, 4300, .007, .00008, .15), 0, 1); dodaj(b, klik(r, 5100, .008, .00008), r.uniform(.012, .02), .4); return poglos(b, .15)

@dzwiek('paper', 'Kartka: list, kartoteka, schemat', warianty=3, vol=.55, lufs=-24)
def _(r, i): n = N(.75); b = np.zeros(N(1.)); dodaj(b, papier(n, r, obw(n, (0, 0), (.08, .6), (.18, .25), (.34, 1), (.5, .3), (.75, 0)) * (.75 + .25 * np.clip(krzywa(n, r, 14), -1, 1)), 3000 + 350 * i), 0); u = N(.04); return poglos(b, .15)

@dzwiek('stamp', 'Pieczątka na papierze', vol=.7, lufs=-20)
def _(r, i): b = np.zeros(N(.7)); dodaj(b, klik(r, 900, .03, .001, .2, blat(r)), 0, .5); dodaj(b, stuk_drewno(r, 2.6, .005), .06); dodaj(b, skrzynka(r, 150).ir(r, .004), .06, 1); n = N(.08); dodaj(b, papier(n, r, obw(n, (0, 1), (.08, 0)), 2200), .055, .5); return poglos(b, .2)

@dzwiek('switch', 'Włącznik lampy nad stołem', warianty=2, vol=.6, lufs=-23)
def _(r, i): b = np.zeros(N(.4)); o = skrzynka(r, 420); dodaj(b, klik(r, 2200, .03, .0002, .1, o), 0, .6); dodaj(b, klik(r, 1500, .03, .0003, .12, o), .019, 1); return poglos(b, .2)

@dzwiek('match', 'Zapałka: potarcie, zapłon, płomyk', vol=.6, lufs=-22)
def _(r, i):
    n = N(1.3); v = obw(n, (0, 0), (.03, 1), (.16, .8), (.2, 0), (2, 0)); z = obw(n, (0, 0), (.15, 0), (.2, 1), (.32, .45), (.6, .16), (1.3, 0)); b = filtr(ziarna(n, r, 7000 * v, .8) * v, BP(3600, .8)) * 1.6 + filtr(szum(n, r, gorka(2600, 1.3)) * z, EQ(700, 6, .8)) * .6 + filtr(szum(n, r, gorka(260, 1)) * z, LP(700)) * (.6 + .3 * krzywa(n, r, 12)) * .7 + filtr(ziarna(n, r, 260 * z, .9), BP(4200, .9)) * .7; return poglos(b, .15)


# ---------- naprawa: zapadki, klucze, przewody ----------
@dzwiek('ratchet', 'Jeden ząb grzechotki klucza', warianty=4, vol=.6, lufs=-24)
def _(r, i): b = np.zeros(N(.3)); dodaj(b, klik(r, 3400, .011, .0001, .12, plyta(r, 900, 7, .6, .02, .4, .08)), 0, 1); dodaj(b, klik(r, 4200, .013, .0001), .006 + r.uniform(0, .003), .35); return poglos(b, .13)

@dzwiek('wind', 'Nakręcanie sprężyny: ząb zapadki, pod nim napięta stal', warianty=4, vol=.6, lufs=-24)
def _(r, i):
    b = np.zeros(N(.4)); dodaj(b, klik(r, 2500, .01, .00015, .15, skrzynka(r, 520)), 0, 1); dodaj(b, plyta(r, 480, 14, .4, .01, .3, .2).ir(r, .0006), .002, .35); dodaj(b, klik(r, 3600, .012, .0001), .011, .3); return poglos(b, .13)

@dzwiek('wind_over', 'Przekręcona sprężyna puszcza: wizg i brzęk', vol=.8, lufs=-19)
def _(r, i):
    b = np.zeros(N(1.8)); dodaj(b, klik(r, 1300, .012, .0002, .3, skrzynka(r, 340), 14), 0, 1.4); n = N(.6); q = co(n, r, obw(n, (0, 210), (.6, 26)), .05); q = q[q < .58]; dodaj(b, plyta(r, 2300, 9, .4, .014, .3, .1).graj(impulsy(n, q, np.exp(-q * 3.2)), r), .012, .55)
    dodaj(b, sprezyna(r, 240, 1.1), .02, .9); return poglos(b, .25)

def sprezyna(r, f0=180, dl=1., rozmycie=5e-5):
    """Sprężyna śrubowa: fala wraca z każdego końca, wysokie tony biegną szybciej, stąd świst w dół."""
    n = N(dl); f = np.fft.rfftfreq(n, 1 / SR); X = np.zeros(len(f), complex); t0 = 1 / f0
    for k in range(1, int(dl * f0 * .8)): X += np.exp(-1j * (PI2 * f * t0 * k * .25 + rozmycie * k * 60 * np.sqrt(f * 400))) * np.exp(-k * t0 * (3.5 + f / 700)) * (-1) ** k
    x = np.fft.irfft(X * np.exp(-.5 * (f / 5200) ** 2) * np.minimum(1, f / 160), n); y = Cialo(f0 * np.array([1, 2.07, 3.2, 4.4, 5.75, 7.2, 8.8]), .003, [1, .8, .7, .5, .4, .3, .2], .7, .004).ir(r, .0004, .3, dl); x = x / np.abs(x).max(); x[:len(y)] += y[:n] * .35 / np.abs(y).max(); return x * np.linspace(1, 0, n) ** .5

@dzwiek('spring', 'Sprężyna: krótkie brzęknięcie', warianty=2, vol=.6, lufs=-23)
def _(r, i): b = np.zeros(N(1.3)); dodaj(b, sprezyna(r, 200 + 60 * i, .8), 0); return poglos(b, .2)

@dzwiek('align', 'Ząb koła przeskakuje przy ustawianiu', warianty=4, vol=.45, lufs=-26)
def _(r, i): b = np.zeros(N(.25)); dodaj(b, klik(r, 3900, .015, .00012, .1, None, 9), 0, 1); return poglos(b, .12)

@dzwiek('crank', 'Ząb korby podczas próby', warianty=4, vol=.5, lufs=-25)
def _(r, i): b = np.zeros(N(.3)); dodaj(b, klik(r, 1900, .018, .0003, .12, skrzynka(r, 300)), 0, 1); return poglos(b, .15)

@dzwiek('wrench', 'Ruch kluczem na złączu', warianty=4, vol=.65, lufs=-22)
def _(r, i):
    b = np.zeros(N(.6)); n = N(.12); c = plyta(r, 1050, 14, .45, .01, .4, .15); dodaj(b, skrzyp(n, r, obw(n, (0, 150 + 20 * i), (.12, 80)), c, .5) * obw(n, (0, .3), (.1, 1), (.12, .2)), 0); dodaj(b, klik(r, 1400, .01, .0003, .2, None, 13), .118, .7); return poglos(b, .18)

@dzwiek('say', 'Pudło: ciche stuknięcie obok', warianty=3, vol=.5, lufs=-25)
def _(r, i): b = np.zeros(N(.35)); dodaj(b, stuk_drewno(r, 1, .004), 0); dodaj(b, plyta(r, 420, 7, .5, .05, .6, .07).ir(r, .002), 0, .4); return poglos(b, .15)

@dzwiek('wire', 'Wtyczka wchodzi w gniazdo', warianty=3, vol=.6, lufs=-23)
def _(r, i): b = np.zeros(N(.35)); n = N(.035); dodaj(b, filtr(szumpas(n, r, 3000, .7) * obw(n, (0, 0), (.02, 1), (.035, .3)), BP(2600, 1)), 0, .16); dodaj(b, klik(r, 2100, .04, .0003, .1, skrzynka(r, 700)), .034, 1); return poglos(b, .13)

@dzwiek('spark', 'Zwarcie: trzask i krótki przydźwięk', warianty=3, vol=.65, lufs=-21)
def _(r, i):
    n = N(.4); z = obw(n, (0, 1), (.09, .7), (.13, 0), (1, 0)); u = np.arange(n) / SR; b = filtr(ziarna(n, r, 2600 * z, 1.2), BP(4200, .5), HP(700)) * (.4 + .6 * np.abs(np.sin(PI2 * 50 * u))) + np.tanh(6 * np.sin(PI2 * 100 * u + 2 * np.sin(PI2 * 50 * u))) * z * .1; dodaj(b, styk(r, .00005, 5000, .01), 0, 3); return poglos(b, .2)

@dzwiek('tuned', 'Trafiony rytm: czysty, cichy ton', vol=.4, lufs=-26)
def _(r, i): b = np.zeros(N(.9)); dodaj(b, wibr(81, .5, .4), 0); return poglos(b, .25, rt=.6, klucz='wibr')

@dzwiek('key_ok', 'Zapadka w zamku podnosi się', warianty=4, vol=.55, lufs=-24)
def _(r, i): b = np.zeros(N(.3)); dodaj(b, klik(r, 2900, .02, .00015, .12, plyta(r, 700, 9, .5, .02, .4, .1)), 0, 1); return poglos(b, .13)

@dzwiek('key_file', 'Pilnik po ząbku klucza', warianty=4, vol=.6, lufs=-23)
def _(r, i):
    b = np.zeros(N(.55)); n = N(.15); c = plyta(r, 2100, 12, .4, .02, .3, .1)
    for t, g in ((0, 1), (.19, .8)): v = np.sin(np.linspace(0, np.pi, n)) ** .7; dodaj(b, c.graj(ziarna(n, r, 5200 * v, .5) * v, r) * (1 + .5 * np.sin(faza(520 + 400 * v))), t, .2 * g); dodaj(b, filtr(szumpas(n, r, 4600, .7) * v, HP(1500)), t, .12 * g)
    return poglos(b, .15)


# ---------- próba: pojedyncze ruchy ----------
def klawisz(r, wz=None):
    b = np.zeros(N(.28)); o = skrzynka(r, 230); dodaj(b, klik(r, 1700, .02, .0004, .15, o), 0, .35); t = .022; dodaj(b, klik(r, 2400, .012, .0002, .2, o, 14), t, 1.1); dodaj(b, stuk_drewno(r, .9, .0016), t); dodaj(b, plyta(r, 640, 10, .5, .02, .4, .13).ir(r, .0005), t, .6); dodaj(b, klik(r, 1900, .02, .0004, .15, o), t + .062, .3); return b

@dzwiek('type_key', 'Klawisz maszyny do pisania', warianty=4, vol=.75, lufs=-20)
def _(r, i): b = np.zeros(N(.5)); dodaj(b, klawisz(r), 0); return poglos(b, .2)

def migawka(r, b, t, czas=.05):
    o = skrzynka(r, 640); dodaj(b, klik(r, 2700, .02, .00012, .1, o), t, .9); dodaj(b, klik(r, 3700, .018, .0001, .1, o), t + .008, .7); dodaj(b, klik(r, 2200, .02, .00016, .12, o), t + czas, .8); dodaj(b, sprezyna(r, 420, .25), t + .004, .12)

@dzwiek('shutter_one', 'Jedno zdjęcie', warianty=2, vol=.7, lufs=-21)
def _(r, i): b = np.zeros(N(.6)); migawka(r, b, 0, .035 + .02 * i); return poglos(b, .18)

@dzwiek('swish', 'Szybkie pociągnięcie: ostrze, koło, kółko', warianty=3, vol=.55, lufs=-23)
def _(r, i):
    n = N(.32); x = szum(n, r); f0 = 1500 + 500 * i; b = zmienny(x, lambda t, f: np.exp(-.5 * (np.log2(f / (f0 * (1 + 1.6 * np.exp(-((t - .13) / .05) ** 2)))) / .55) ** 2)) * np.exp(-((np.arange(n) / SR - .13) / .055) ** 2); return poglos(np.pad(b, (0, N(.3))), .15)

@dzwiek('static', 'Strojenie radia: strzęp zakłóceń', warianty=4, vol=.45, lufs=-25)
def _(r, i): n = N(.22); v = obw(n, (0, 0), (.02, 1), (.15, .7), (.22, 0)); b = filtr(szum(n, r, gorka(1500, 1.2)) + 1.2 * ziarna(n, r, 700, 1.2), HP(300), LP(4200)) * v; u = np.arange(n) / SR; b += .5 * np.sin(faza(600 * i + 5200 * (u - .1) ** 2 * 8)) * v * db(-8); return b


# ---------- narzędzia: pętle ----------
def okr(f, T): return max(1, round(f * T)) / T              # częstotliwość domykająca się w pętli T
def ton(f, T, mod=0., n=None):                              # faza tonu w pętli; mod: okresowe odchylenie fazy (rad)
    n = n or N(T); return PI2 * okr(f, T) * np.arange(n) / SR + mod
def harm(ph, a): return sum(A * np.sin((k + 1) * ph + k * k * 1.3) for k, A in enumerate(a) if A)
def suwy(n, r, ile, ostro=1.4, nier=.12):
    """Ruch tam i z powrotem: prędkość dłoni jako okresowy przebieg 0..1."""
    u = np.arange(n) / n; p = np.pi * ile * u + nier * krzywa(n, r, .8); return np.abs(np.sin(p)) ** ostro

def petla(nazwa, opis, T, **k):
    """Pętla o długości T sekund; funkcja dostaje (r, n, T)."""
    def d(f): dzwiek(nazwa, opis, petla=True, **k)(lambda r, i: f(r, N(T), T)); return f
    return d

@petla('wash', 'Szorowanie gąbką: woda, piana, mokry szelest', 5, vol=.7, lufs=-22)
def _(r, n, T):
    v = .35 + .65 * suwy(n, r, 18); s = szum(n, r, lambda f: gorka(1500, .9)(f) + .35 * gorka(5200, .8)(f)); b = s * v * (.8 + .2 * krzywa(n, r, 30)); b += filtr(ziarna(n, r, 1800 * v, .9), BP(2600, .6), kol=True) * 1.1
    b = b * .5 + babelki(n, r, 150 * v, .7, 3.4, True) * .55 + babelki(n, r, 14, 2.5, 6, True) * .6; b += filtr(szum(n, r, gorka(260, .8)) * v, LP(600), kol=True) * .12; return poglos(b, .14, True)

@petla('rust', 'Odrdzewianie: twarda szczotka po chropawej stali, kwas syczy', 5, vol=.7, lufs=-22)
def _(r, n, T):
    v = .3 + .7 * suwy(n, r, 22, 1.2); c = plyta(r, 1450, 20, .4, .02, .3, .12); x = ziarna(n, r, 5200 * v, .9) * v; b = c.graj(x, r, True) * .14 + filtr(szum(n, r, gorka(4300, .8)) * v * (.7 + .3 * krzywa(n, r, 60)), HP(900), kol=True) * .32
    return poglos(b + filtr(ziarna(n, r, 1500, .8), BP(7800, .7), kol=True) * .3 + babelki(n, r, 60, .5, 1.6, True) * .25, .14, True)

@petla('strip', 'Piaskarka: strumień powietrza i ziarna bijące w metal', 4, vol=.8, lufs=-20)
def _(r, n, T):
    m = 1 + .12 * krzywa(n, r, 7) + .06 * krzywa(n, r, 28); s = szum(n, r, lambda f: gorka(3400, 1.1)(f) + .5 * gorka(900, .8)(f) + .25 * gorka(9000, .5)(f)) * m; c = plyta(r, 1900, 16, .4, .02, .1, .08); return poglos(s * .6 + c.graj(ziarna(n, r, 9000, .9) * m, r, True) * .12 + szum(n, r, gorka(140, .6)) * .16 * m, .16, True)

@petla('air', 'Sprężone powietrze: dmuchawa', 4, vol=.65, lufs=-22)
def _(r, n, T): m = 1 + .14 * krzywa(n, r, 6) + .07 * krzywa(n, r, 22); return poglos(szum(n, r, lambda f: gorka(2300, .9)(f) + .4 * gorka(6500, .7)(f) + .3 * gorka(520, .6)(f)) * m + filtr(szum(n, r) * m, BP(1240, 14), kol=True) * .5, .15, True)

def natrysk(r, n, T):
    m = 1 + .1 * krzywa(n, r, 9) + .05 * krzywa(n, r, 40); b = szum(n, r, lambda f: gorka(5600, .8)(f) + .35 * gorka(1700, .8)(f)) * m * .7 + filtr(ziarna(n, r, 2600 * np.maximum(.2, 1 + .5 * krzywa(n, r, 5)), 1), BP(3300, .6), kol=True) * .5
    return poglos(b + harm(ton(48, T), [.04, .035, .025, .015, .01]) * (1 + .2 * krzywa(n, r, 2)), .14, True)
petla('paint', 'Natrysk farby: mgła z dyszy, w tle sprężarka', 4, vol=.65, lufs=-22)(natrysk)
petla('spray', 'To samo co paint, pod drugą nazwą', 4, vol=.65, lufs=-22)(natrysk)

@petla('polish', 'Polerowanie: filcowa tarcza na metalu', 4, vol=.65, lufs=-22)
def _(r, n, T):
    d = .06 * np.cumsum(krzywa(n, r, 2)) / SR * PI2 * 8; d -= np.linspace(0, d[-1], n); p = ton(47, T, d); m = 1 + .1 * krzywa(n, r, 3); b = harm(p, [.5, .34, .2, .12, .1, .05, .05, .03]) * .28 + harm(ton(47 * 13, T, d * 13), [.05, .03, .015])
    t = szum(n, r, lambda f: gorka(1900, 1.)(f) + .4 * gorka(5200, .6)(f)) * (1 + .4 * np.sin(p) + .2 * np.sin(2 * p + 1)) * m; c = plyta(r, 1250, 10, .5, .003, .4, .5); return poglos(b + t * .3 + c.graj(szum(n, r) * m, r, True) * .012, .16, True)

@petla('screw', 'Wkręt ręcznie: skręt nadgarstka, tarcie gwintu, powrót grzechotki', 5, vol=.65, lufs=-23)
def _(r, n, T):
    b = np.zeros(n); k = 8; c = plyta(r, 760, 14, .5, .02, .4, .12); zab = [klik(r, 3300, .012, .0001, .1) for _ in range(4)]
    for j in range(k):
        t = j * T / k + r.uniform(-.015, .015); m = N(.3); w = skrzyp(m, r, obw(m, (0, 60), (.15, 125 + 25 * r.random()), (.3, 50)), c, .5) * np.sin(np.linspace(0, np.pi, m)) ** .7; dodaj(b, w, t, .5 * r.uniform(.6, 1), True)
        dodaj(b, filtr(szumpas(m, r, 2300, .8) * np.sin(np.linspace(0, np.pi, m)), HP(500)), t, .05, True)
        for q in range(7): dodaj(b, zab[r.integers(4)], t + .35 + q * .032 + r.uniform(-.003, .003), .5 * r.uniform(.6, 1), True)
    return poglos(b, .15, True)

def silnik(r, n, T, f0, przekl, a=(1, .7, .5, .35, .3, .2, .16, .1), drg=.25):
    d = drg * np.cumsum(krzywa(n, r, 3)) / SR * PI2 * 6; d -= np.linspace(0, d[-1], n); m = 1 + .08 * krzywa(n, r, 5); p = ton(f0, T, d); g = ton(f0 * przekl, T, d * przekl)
    return (harm(p, a) * .3 + harm(g, [.3, .16, .1, .05]) * (1 + .35 * np.sin(p)) + szum(n, r, gorka(f0 * przekl * 1.6, .9)) * .22 * (1 + .3 * np.sin(2 * p))) * m

@petla('power', 'Wkrętarka: silnik, przekładnia, wkręt w oporze', 4, vol=.7, lufs=-21)
def _(r, n, T): c = plyta(r, 900, 12, .5, .03, .3, .06); return poglos(silnik(r, n, T, 118, 11.3) + c.graj(impulsy(n, co(n, r, okr(29, T), .02) % T, .5), r, True) * .3, .15, True)

@petla('drill', 'Wiercenie w metalu: silnik, wióry, pisk wiertła', 4, vol=.75, lufs=-20)
def _(r, n, T):
    s = silnik(r, n, T, 62, 17, (1, .8, .6, .5, .3, .25, .2, .15)); c = plyta(r, 1700, 14, .4, .008, .3, .2); m = np.clip(.6 + .4 * krzywa(n, r, 1.6), .1, 1.6); w = c.graj(ziarna(n, r, 3000 * m, .9) * m, r, True); pisk = harm(ton(2870, T, .8 * krzywa(n, r, 5)), [.5, .25, .1]) * np.clip(krzywa(n, r, 1.1), 0, 2) * .12
    return poglos(s * .7 + w * .22 + pisk, .16, True)

@petla('lut', 'Lutownica: topiąca się cyna i kalafonia', 4, vol=.45, lufs=-28)
def _(r, n, T): m = np.clip(1 + .6 * krzywa(n, r, 1.5), .1, 3); return poglos(filtr(ziarna(n, r, 420 * m, 1.1), BP(4800, .6), HP(900), kol=True) + szum(n, r, gorka(7200, .7)) * .035 * m + filtr(ziarna(n, r, 9, .6), BP(1700, 1), kol=True) * .9, .12, True)

@petla('para', 'Myjka parowa: ostry syk i bulgot w dyszy', 4, vol=.65, lufs=-22)
def _(r, n, T): m = 1 + .16 * krzywa(n, r, 5) + .1 * krzywa(n, r, 24); return poglos(szum(n, r, lambda f: gorka(6400, .8)(f) + .4 * gorka(2400, .8)(f)) * m * .7 + babelki(n, r, 34, 1.5, 5, True) * .35 + filtr(ziarna(n, r, 350, 1), BP(1500, .7), kol=True) * .4, .15, True)

@petla('bath', 'Kąpiel elektrolityczna: drobne pęcherzyki i transformator', 6, vol=.65, lufs=-24)
def _(r, n, T):
    m = np.clip(1 + .35 * krzywa(n, r, 1.2), .2, 2.5); w = babelki(n, r, 260 * m, .45, 1.8, True) * .9 + babelki(n, r, 16 * m, 2, 6.5, True, .12) * 1.1; w = filtr(w, EQ(420, 5, .9), kol=True); h = np.tanh(2.2 * (np.sin(ton(50, T)) + .5 * np.sin(ton(100, T, .4)))) * .05 + harm(ton(100, T), [.05, .035, .022, .012, .009, .005])
    return poglos(w * .6 + h * .4 + szum(n, r, gorka(7000, .7)) * .03 * m, .16, True)

@petla('sharp', 'Ostrzenie na mokrym kamieniu: długie pociągnięcia', 6, vol=.65, lufs=-23)
def _(r, n, T):
    v = suwy(n, r, 10, .8, .08); k = np.sign(np.sin(np.pi * 10 * np.arange(n) / n)); c = Cialo(np.array([610, 1690, 3310, 5470, 8170]) * 1.02, .009, [.6, 1, .9, .6, .4], .15); x = szum(n, r) * v * (1 + .1 * krzywa(n, r, 80)) + .02 * ziarna(n, r, 4000 * v, .8)
    s = zmienny(szum(n, r) * v, lambda t, f: np.exp(-.5 * (np.log2(f / (3300 + 1500 * np.sin(np.pi * 10 * t / T))) / .75) ** 2), kol=True); return poglos(s * .9 + c.graj(x, r, True) * .03 + babelki(n, r, 10 * v + .1, 1.5, 4, True) * .2 + filtr(szum(n, r, gorka(330, .6)) * v, LP(900), kol=True) * .08 * (1 + .2 * k), .2, True)

@petla('sharp_wheel', 'Tarcza szlifierska z iskrami', 4, vol=.7, lufs=-20)
def _(r, n, T): c = Cialo(np.array([880, 2420, 4740, 7830]), .003, [.5, 1, .8, .5], .4); m = np.clip(1 + .25 * krzywa(n, r, 2), .3, 2); p = ton(48, T); return poglos(harm(p, [.4, .3, .14, .1]) * .3 + szum(n, r, gorka(5200, .8)) * m * (1 + .25 * np.sin(p)) * .4 + c.graj(szum(n, r) * m, r, True) * .03 + filtr(ziarna(n, r, 900 * m, 1), HP(5000), kol=True) * .3, .18, True)

@petla('leak', 'Nieszczelne złącze: para syczy i pluje', 4, vol=.5, lufs=-25)
def _(r, n, T): m = np.clip(1 + .5 * krzywa(n, r, 6), .15, 3); return poglos(szum(n, r, gorka(5400, .7)) * m * .6 + filtr(ziarna(n, r, 240 * m, 1), BP(2400, .8), kol=True) * .5 + babelki(n, r, 18, 1.5, 4, True) * .3, .15, True)

@petla('tune', 'Miernik: spokojny ton do zgrania z rytmem (wysokość zmienia gra)', 2, vol=.25, lufs=-28)
def _(r, n, T): return harm(ton(440, T), [1, .16, .05]) * (1 + .02 * np.sin(ton(5, T)))


# ---------- przedmioty w działaniu ----------
def tykniecie(r, tak, koperta, f0=4200):
    """Tykanie to trzy styki w kilkanaście milisekund: zwolnienie, impuls, opadnięcie na kamień."""
    b = np.zeros(N(.16))
    for t, g, k in ((0, .35, 1.25), (.0042, .55, 1.05), (.0112 if tak else .0127, 1, 1 if tak else .9)): dodaj(b, klik(r, f0 * k, .011, .00006, .05, None, 9), t, g); dodaj(b, koperta.ir(r, .00012, .1), t, .45 * g)
    return b

@dzwiek('tick', 'Zegarek kieszonkowy: pięć uderzeń na sekundę, dźwięczy koperta', vol=.7, lufs=-23)
def _(r, i):
    b = np.zeros(N(4.6)); k = Cialo([2050, 3380, 4870, 6900, 9300], .008, [.6, 1, .7, .5, .3], .12); w = [tykniecie(r, j % 2 == 0, k) for j in range(6)]
    for j in range(20): dodaj(b, w[2 * r.integers(3) + j % 2], .02 + j * .2, r.uniform(.9, 1.05) * min(1, .5 + j * .12))
    return poglos(b, .1)

@petla('tick_loop', 'Tykanie zegarka w pętli, do gotowych rzeczy na półce', 4, vol=.4, lufs=-26)
def _(r, n, T):
    b = np.zeros(n); k = Cialo([2050, 3380, 4870, 6900, 9300], .008, [.6, 1, .7, .5, .3], .12); w = [tykniecie(r, j % 2 == 0, k) for j in range(6)]
    for j in range(20): dodaj(b, w[2 * r.integers(3) + j % 2], j * .2, r.uniform(.9, 1.05), True)
    return poglos(b, .1, True)

@dzwiek('water', 'Klepsydra: strużka, krople, na końcu dzwonek', sr=32000, vol=.75, lufs=-22)
def _(r, i):
    n = N(6.6); v = obw(n, (0, 0), (.3, 1), (3.2, .8), (3.9, 0), (9, 0)); b = babelki(n, r, 120 * v + .01, 1.3, 4.5, wznos=.1) * .5 + filtr(szum(n, r, gorka(1900, 1)) * v, HP(400)) * .03
    for j in range(9): dodaj(b, babelki(N(.1), r, 28, 4, 7.5, wznos=.2) * 1.1, .4 + j * .42 + r.uniform(0, .1))
    b = splot(b, skrzynka(r, 330).ir(r, .0004), False) * .12 + b * .8; dodaj(b, dzwon(1318).ir(r, .0002), 3.7, 1); return poglos(b, .3, rt=.45, klucz='drzwi')

@dzwiek('gears', 'Kalkulator nieba: korba, brązowe zęby, na końcu wskazówka trafia', vol=.75, lufs=-21)
def _(r, i):
    n = N(4.4); b = np.zeros(N(6.4)); o = skrzynka(r, 240); br = [klik(r, f, .014, .0003, .12, o) for f in (1500, 1850, 2300, 1650)]; v = obw(n, (0, 3), (.6, 9), (3.4, 9), (4.2, 3)); t = co(n, r, v, .06)
    for j, q in enumerate(t): dodaj(b, br[j % 4], q, r.uniform(.6, 1) * (1.4 if j % 4 == 0 else .8)); dodaj(b, br[(j + 1) % 4], q + .045, .25)
    c = plyta(r, 620, 10, .5, .02, .5, .12); dodaj(b, skrzyp(n, r, 26 * v, c, .1, chrop=.6) * v / 9, 0); dodaj(b, c.graj(ziarna(n, r, 300 * v / 9, .7), r), 0, .05); dodaj(b, dzwon(988).ir(r, .0003), 4.15, .9); return poglos(b, .25)

@dzwiek('tower', 'Zegar z wieży: ciężki wychwyt kolebnika i dwa uderzenia dzwonu', sr=32000, vol=.85, lufs=-20)
def _(r, i):
    b = np.zeros(N(8.)); o = Cialo(np.array([78, 121, 176, 240, 330, 455, 640, 900]), .025, [1, .9, .8, .6, .5, .4, .3, .2], .3)
    for j in range(9):
        t = j * .45; dodaj(b, klik(r, 950 if j % 2 else 780, .012, .0006, .35, None, 14), t, 1); dodaj(b, o.ir(r, .003), t, 1.3); dodaj(b, klik(r, 1200, .015, .0005, .2), t + .028, .35); m = N(.3); dodaj(b, skrzyp(m, r, obw(m, (0, 40), (.3, 24)), skrzynka(r, 180), .1) * np.sin(np.linspace(0, np.pi, m)), t + .08, .5)
    c = dzwon(392, 5.5, .0004, .2)
    for t in (1.2, 2.6): dodaj(b, c.ir(r, .0009, .15), t, 1.6)
    return poglos(b, .5, rt=1.1, wym=(6, 6, 9), klucz='wieza', chlon=.25)

@dzwiek('servo', 'Cybernetyczna dłoń: cztery serwa, palce zamykają się z kliknięciem', vol=.7, lufs=-21)
def _(r, i):
    n = N(4.2); f = np.zeros(n); g = np.zeros(n); u = np.arange(n) / SR
    for a, z, t, d in ((240, 470, 0, .5), (450, 310, .7, .5), (320, 640, 1.4, .55), (610, 270, 2.2, .6)):
        k = np.clip((u - t) / d, 0, 1); w = (u >= t) & (u < t + d); f[w] = (a + (z - a) * (3 * k ** 2 - 2 * k ** 3))[w]; g += np.clip((u - t) / .025, 0, 1) * np.clip((t + d - u) / .03, 0, 1)
    f = np.where(f > 0, f, 200); g = np.clip(g, 0, 1); p = faza(f * (1 + .008 * krzywa(n, r, 30))); s = harm(p, [.5, .3, .28, .1, .14, .05, .08, .03]) * .4 + harm(p * 7.13, [.25, .1, .05]) * .5 + filtr(szum(n, r, gorka(4200, .8)), HP(1500)) * .1 * (1 + .5 * np.sin(p)); b = np.zeros(N(5.)); dodaj(b, plyta(r, 900, 9, .5, .05, .2, .03).graj(s * g, r) * .05 + s * g * .5, 0)
    for t in (.0, .5, .7, 1.2, 1.4, 1.95, 2.2, 2.8): dodaj(b, klik(r, 2300, .03, .0002, .1), t, .3)
    for j in range(5): dodaj(b, klik(r, 1800 + 160 * j, .025, .0003, .12, skrzynka(r, 500)), 3.05 + j * .12, .9 - .08 * j)
    return poglos(b, .2)

@dzwiek('drone', 'Dron kurierski: dwa sygnały, rozruch czterech wirników, zawis', sr=32000, vol=.75, lufs=-20)
def _(r, i):
    n = N(5.2); u = np.arange(n) / SR; b = np.zeros(n); e = obw(n, (0, 0), (.5, 0), (.7, .25), (1.7, 1), (4.2, 1), (5.1, 0)); sz = np.zeros(n)
    for k in range(4):
        f = (40 + (168 + 5 * k) * np.clip((u - .5) / 1.3, 0, 1) ** .8) * (1 + .012 * krzywa(n, r, 5)) * np.interp(u, [4.1, 5.1], [1, .45]); p = faza(f, n) + k; b += harm(p, [.6, .5, .42, .3, .24, .2, .15, .12, .1, .08, .06, .05]) * .16 + np.sin(7 * p) * .05 + np.sin(14.02 * p) * .035; sz += .3 * (.5 + .5 * np.sin(p)) ** 2
    b = filtr(b, EQ(900, 4, .8), LP(8000)) * e ** 1.3 + szum(n, r, lambda f: gorka(1700, 1.1)(f) + .4 * gorka(5000, .8)(f)) * sz * e ** 2 * .6
    for t, f in ((.08, 1568), (.22, 2093)): m = N(.09); q = np.arange(m) / SR; dodaj(b, (np.sin(PI2 * f * q) + .2 * np.sin(PI2 * 3 * f * q)) * np.clip(q / .003, 0, 1) * np.clip((.09 - q) / .01, 0, 1), t, .28)
    return poglos(np.pad(b, (0, N(.4))), .22)

@dzwiek('holo', 'Holoprojektor: przetwornica wstaje, obraz drży szklanymi tonami', sr=32000, vol=.65, lufs=-22)
def _(r, i):
    n = N(5.); u = np.arange(n) / SR; e = obw(n, (0, 0), (.05, .6), (.9, 1), (3.6, 1), (4.5, 0)); d = .3 * krzywa(n, r, 4); h = harm(PI2 * 100 * u + d, [.5, .4, .3, .25, .2, .12, .1, .06]) * .07 * e; w = np.sin(faza(300 + 7600 * np.clip(u / .8, 0, 1) ** .5)) * obw(n, (0, 0), (.05, .1), (.6, .05), (.85, 0), (9, 0))
    b = h + w; l = np.zeros(n)
    for k, m in enumerate((72, 79, 74, 83, 81, 86, 79)): c = Cialo(hz(m) * np.array([1, 2.32, 4.25, 6.63]), .0004, [1, .4, .25, .12], 1.4, .004); dodaj(l, c.ir(r, .0008), .5 + k * .37 + r.uniform(0, .05), .35)
    b += l * (1 + .3 * np.sin(PI2 * 11 * u)); b += filtr(ziarna(n, r, 60 * e, 1.1), BP(6000, .9)) * .5 + szum(n, r, gorka(8000, .5)) * .02 * e * (1 + .5 * np.sin(PI2 * 100 * u)); return poglos(np.pad(b, (0, N(.6))), .35, rt=.7, klucz='wibr')

@dzwiek('grind', 'Młynek do kawy: ziarna pękają w żarnach, korba skrzypi', vol=.75, lufs=-21)
def _(r, i):
    n = N(4.2); u = np.arange(n) / SR; v = obw(n, (0, 0), (.3, 1), (3.6, 1), (4.1, 0)); o = np.maximum(.15, 1 + .55 * np.sin(PI2 * 1.7 * u) + .2 * krzywa(n, r, 6)) * v; s = skrzynka(r, 270); pek = ziarna(n, r, 55 * o * obw(n, (0, 1), (4.2, .45)), .9); drob = ziarna(n, r, 2300 * o, .8) * o
    b = s.graj(pek + drob * .05, r) * .6 + filtr(pek * .8 + drob * .12, BP(2100, .5), HP(300)) * 1.2 + plyta(r, 1500, 9, .5, .02, .4, .07).graj(drob, r) * .035 + filtr(szum(n, r, gorka(900, 1)) * o, HP(200)) * .06; q = co(n, r, 21 * v + .01, .05); b += plyta(r, 1900, 8, .5, .02, .3, .06).graj(impulsy(n, q, .3), r) * .4
    b += skrzyp(n, r, 70 + 30 * np.sin(PI2 * 1.7 * u), skrzynka(r, 420), .1) * np.maximum(0, np.sin(PI2 * 1.7 * u - 1)) ** 3; return poglos(np.pad(b, (0, N(.4))), .2)

@dzwiek('ding', 'Waga kuchenna: szalka opada, wskazówka drży, dzwonek', vol=.7, lufs=-21)
def _(r, i):
    b = np.zeros(N(4.2)); s = plyta(r, 540, 18, .4, .004, .4, .5, .002); dodaj(b, s.ir(r, .0012), 0, .8); dodaj(b, stuk_drewno(r, .8, .004), .01); dodaj(b, sprezyna(r, 150, .9), .03, .25)
    for k in range(5): dodaj(b, klik(r, 2600, .015, .0002), .16 + k * .07 * (1 + k * .15), .3 * .75 ** k)
    dodaj(b, dzwon(1760, 3).ir(r, .00012), .62, 1.3); return poglos(b, .25)

@dzwiek('toast', 'Toster: czasomierz, sprężyna, brzęk grzanek, dzwonek', vol=.8, lufs=-20)
def _(r, i):
    b = np.zeros(N(4.2)); o = plyta(r, 480, 16, .45, .012, .4, .2); k = Cialo([1700, 2900, 4300], .012, None, .06)
    for j in range(9): dodaj(b, tykniecie(r, j % 2 == 0, k, 3100), j * .14, .45)
    t = 1.3; dodaj(b, klik(r, 1200, .014, .0003, .2, None, 13), t, 1); dodaj(b, sprezyna(r, 130, 1.1), t + .004, .9); dodaj(b, o.ir(r, .0009), t + .03, 1.2); dodaj(b, stuk_drewno(r, 1.4, .003), t + .03); dodaj(b, o.ir(r, .0006), t + .1, .4); dodaj(b, dzwon(2093, 2).ir(r, .0001), t + .05, 1); n = N(.16); dodaj(b, filtr(ziarna(n, r, 700 * obw(n, (0, 1), (.16, 0)), .8), BP(3400, .7)), t + .05, .4); return poglos(b, .22)

@dzwiek('flame', 'Lampa naftowa: zapałka, knot się zajmuje, płomień uspokaja się pod szkłem', sr=32000, vol=.65, lufs=-23)
def _(r, i):
    n = N(4.8); z = obw(n, (0, 0), (.03, 1), (.2, .6), (.5, .25), (1, .1), (4.8, 0)); g = obw(n, (0, 0), (.6, 0), (.8, 1), (1.3, .5), (3.8, .4), (4.7, 0)); m = np.clip(1 + .5 * krzywa(n, r, 9), .1, 3)
    b = filtr(ziarna(n, r, 5000 * obw(n, (0, 0), (.02, 1), (.14, .8), (.18, 0), (9, 0)), .8), BP(3600, .8)) * .9 + szum(n, r, gorka(2600, 1.2)) * z * .3 + szum(n, r, gorka(210, .9)) * g * m * .5 + szum(n, r, gorka(900, .8)) * g * m * .12 + filtr(ziarna(n, r, 22 * g, .9), BP(2600, .8)) * .8
    dodaj(b, Cialo([1900, 4100, 6900, 9800], .0025, [1, .7, .5, .3], .35, .002).ir(r, .0002), 1.35, .35); return poglos(np.pad(b, (0, N(.3))), .2)

@dzwiek('fan', 'Wentylator stołowy: pstryk, rozruch, śmigło i brzęczenie osłony', sr=32000, vol=.7, lufs=-21)
def _(r, i):
    n = N(5.2); u = np.arange(n) / SR; o = 1 - np.exp(-np.maximum(0, u - .1) / .9); o *= np.interp(u, [4, 5.2], [1, .45]); p = faza(o * 23.5); e = o ** 2 * np.interp(u, [3.9, 5.1], [1, 0]); lop = .55 + .45 * np.sin(4 * p) ** 1 + .12 * np.sin(p)
    b = szum(n, r, lambda f: gorka(420, 1.1)(f) + .3 * gorka(1900, 1)(f)) * lop * e * .5 + harm(4 * p, [.5, .3, .15, .08]) * e * .3 + harm(PI2 * 100 * u, [.3, .22, .14, .1, .07, .05]) * .16 * np.clip((u - .1) / .1, 0, 1) * np.interp(u, [4.2, 4.6], [1, 0])
    q = co(n, r, o * 23.5 + .01, .03); b += plyta(r, 780, 14, .45, .012, .4, .1).graj(impulsy(n, q, .35), r) * e * .35; dodaj(b, klik(r, 1500, .03, .0004, .12, skrzynka(r, 400)), .02, 1); return poglos(np.pad(b, (0, N(.3))), .2)

@dzwiek('alarm', 'Budzik: młoteczek bije na zmianę w dwa dzwonki, werk tyka', vol=.8, lufs=-18)
def _(r, i):
    b = np.zeros(N(4.6)); d = [dzwon(2010, .8), dzwon(2290, .8)]; w = [[c.ir(r, .0001, .2) for _ in range(3)] for c in d]; k = Cialo([1500, 2600, 4100], .012, None, .08); o = plyta(r, 620, 10, .5, .02, .4, .08); g = 1.; t = .3; j = 0
    while t < 2.9: dodaj(b, w[j % 2][r.integers(3)], t, .5 * g * r.uniform(.75, 1.1)); dodaj(b, o.ir(r, .0004), t, .3 * g); t += .0545 * (1 + .25 * max(0, t - 2.2)) * r.uniform(.94, 1.06); j += 1; g = 1 - .45 * max(0, t - 2.2) / .7
    for q in range(22): dodaj(b, tykniecie(r, q % 2 == 0, k, 3000), .02 + q * .2, .22)
    return poglos(b, .28)

@dzwiek('radio', 'Radio lampowe: pstryk, lampy, gwizd stacji i kawałek nocnej orkiestry', sr=32000, vol=.75, lufs=-21)
def _(r, i):
    n = N(6.4); u = np.arange(n) / SR; m = np.zeros(n)
    for t, q, d in ((1.5, 38, .9), (2.4, 43, .9), (3.3, 36, .9), (4.2, 41, 1.6)): dodaj(m, kontrabas(q, d, .8, r), t, .3)
    for t, a in ((1.5, (60, 65, 69)), (2.1, (60, 65, 69)), (2.4, (59, 65, 69)), (3.3, (59, 62, 67)), (3.9, (59, 62, 67)), (4.2, (57, 60, 64))): [dodaj(m, fortepian(q, 1., .55, r), t, .35) for q in a]
    m[:] += trabka(n, [(1.8, .5, 72), (2.3, .25, 74), (2.55, .8, 77), (3.45, .4, 76), (3.85, .3, 74), (4.2, 1.3, 71)], r, .9) * 1.3; gl = np.interp(u, [1.1, 1.7], [0, 1]) * np.interp(u, [5.4, 6.2], [1, 0]); x = np.tanh(1.6 * m / np.abs(m).max()) * gl
    s = (szum(n, r, gorka(1700, 1.3)) * .16 + filtr(ziarna(n, r, 90, 1.2), BP(1800, .5)) * .35) * np.interp(u, [.25, .5, 1.3, 1.8, 5.6, 6.3], [0, 1, 1.1, .16, .16, 0]); g = np.sin(faza(np.interp(u, [.5, 1.05, 1.45], [2600, 900, 60]))) * obw(n, (0, 0), (.5, 0), (.6, .12), (1.3, .1), (1.5, 0), (9, 0)); h = harm(PI2 * 100 * u, [.03, .02, .015, .01]) * np.interp(u, [.3, .8, 5.8, 6.3], [0, 1, 1, 0])
    b = filtr(x + s + g, HP(190), LP(3400), EQ(900, 4, .8), EQ(2400, 3, 2)); b = b + h; b = np.tanh(b * 1.1); b += splot(b, skrzynka(r, 180).ir(r, .0003)) * .05; dodaj(b, klik(r, 1300, .03, .0005, .15, skrzynka(r, 260)), .02, .7); return poglos(b, .2)

@dzwiek('shutter', 'Aparat: trzy zdjęcia i przesuw filmu', vol=.75, lufs=-20)
def _(r, i):
    b = np.zeros(N(4.6)); o = skrzynka(r, 700)
    for t in (.05, 1.45, 2.85):
        migawka(r, b, t)
        for j in range(8): dodaj(b, klik(r, 3000, .02, .00015, .08, o), t + .48 + j * .062 + r.uniform(-.006, .006), .3 + .03 * j)
        n = N(.5); dodaj(b, filtr(szumpas(n, r, 1900, .9) * np.sin(np.linspace(0, np.pi, n)), HP(400)), t + .47, .05); dodaj(b, klik(r, 1900, .02, .0003, .1, o), t + 1.0, .6)
    return poglos(b, .18)

@dzwiek('type', 'Maszyna do pisania: zdanie, dzwonek marginesu, powrót wózka', vol=.8, lufs=-19)
def _(r, i):
    b = np.zeros(N(5.8)); w = [klawisz(r) for _ in range(6)]; t = .02
    for j in range(24):
        if j % 7 == 5: dodaj(b, stuk_drewno(r, 1.3, .003), t, 1); dodaj(b, klik(r, 1100, .03, .0006, .15), t, .5)
        else: dodaj(b, w[r.integers(6)], t, r.uniform(.7, 1.1))
        t += r.uniform(.095, .16)
    dodaj(b, dzwon(2637, 1.8).ir(r, .0001), t - .1, .8); n = N(.62); v = np.sin(np.linspace(.1, np.pi, n)) ** .7; c = plyta(r, 1500, 12, .4, .02, .3, .07); dodaj(b, c.graj(impulsy(n, co(n, r, 95 * v + 5, .03) % .61, .5) * v, r), t + .22, .55); dodaj(b, filtr(szumpas(n, r, 2300, 1) * v, HP(500)), t + .22, .08); dodaj(b, stuk_drewno(r, 2.2, .003), t + .84); dodaj(b, klik(r, 900, .02, .0006, .3, skrzynka(r, 200), 14), t + .84, 1.2); return poglos(b, .24)

MELODIA = [(72, 0), (76, .3), (79, .6), (84, .9), (83, 1.2), (79, 1.5), (76, 1.8), (77, 2.1), (81, 2.4), (84, 2.7), (79, 3), (76, 3.3), (74, 3.6), (77, 3.9), (72, 4.2)]
def zab_grzebienia(m, r, dl=1.8):
    f = hz(m); c = jezyczek(f, .00001, 1, 1.); c.t = np.array([dl * (700 / f) ** .3, .11, .035, .015])[:len(c.f)]; c.a = np.array([1, .34, .16, .08])[:len(c.f)]; x = c.ir(r, .00012, .15); dodaj(x, styk(r, .0001, 5500, .005), 0, .3); return x

@dzwiek('musicbox', 'Pozytywka: stalowy grzebień w drewnianym pudełku, melodia zwalnia na końcu', sr=32000, vol=.7, lufs=-21)
def _(r, i):
    b = np.zeros(N(7.2)); s = skrzynka(r, 480); zw = lambda t: t + .055 * max(0, t - 2.4) ** 2
    for m, t in MELODIA: dodaj(b, zab_grzebienia(m + 7, r), .12 + zw(t), r.uniform(.8, 1.05))
    for t, m in ((0, 55), (.9, 60), (1.8, 60), (2.7, 57), (3.6, 53), (4.2, 48)): dodaj(b, zab_grzebienia(m + 19, r, 1.4), .12 + zw(t), .6)
    b = b * .8 + splot(b, s.ir(r, .0002)) * .09; n = N(4.9); v = np.interp(np.arange(n) / SR, [0, .1, 3.5, 4.9], [0, 1, .8, .5]); b[:n] += filtr(szumpas(n, r, 2600, .9) * v, HP(700)) * .012; dodaj(b, plyta(r, 2400, 8, .5, .02, .3, .05).graj(impulsy(n, co(n, r, 24 * v, .04) % 4.89, .1), r), 0, .3); return poglos(b, .22)

@dzwiek('car', 'Blaszany samochodzik: sprężyna rozkręca kółka, terkot po podłodze, trąbka', vol=.75, lufs=-21)
def _(r, i):
    n = N(3.9); u = np.arange(n) / SR; v = np.interp(u, [0, .25, 2.4, 3.8], [.15, 1, .75, .06]); g = np.interp(u, [0, .1, 3.2, 3.85], [0, 1, .5, 0]); bl = plyta(r, 760, 20, .4, .012, .4, .12, .002); q = co(n, r, 74 * v + 3, .04); b = bl.graj(impulsy(n, q, .6 + .3 * r.standard_normal(len(q))), r) * g
    p = faza(410 * v + 20); b += harm(p, [.3, .2, .16, .08, .05]) * g * .3 * (1 + .3 * krzywa(n, r, 20)) + blat(r).graj(ziarna(n, r, 260 * v, .7), r) * g * .3 + filtr(szumpas(n, r, 1500, .9) * g * v, HP(300)) * .05; b = np.pad(b, (0, N(.6)))
    for t, d in ((.45, .14), (.68, .26)): m = N(d); z = np.arange(m) / SR; f = 480 * (1 + .05 * np.exp(-z * 40)); x = np.tanh(3 * harm(faza(f, m), [1, .6, .4, .3])) * np.clip(z / .012, 0, 1) * np.clip((d - z) / .03, 0, 1); dodaj(b, filtr(x, BP(1150, 1.2), EQ(2300, 6, 2)), t, .9)
    return poglos(b, .22)

def klinga(r, f0): return Cialo(f0 * np.array([1, 1.58, 2.756, 3.62, 5.404, 6.9, 8.933, 11.1]), .0005, [.35, .4, .9, .6, 1, .6, .7, .4], 2.2, .0012)

@dzwiek('steel', 'Ostrze: wysunięcie i dwa cięcia powietrza, stal śpiewa', vol=.75, lufs=-21)
def _(r, i):
    b = np.zeros(N(4.)); u = N(.42)
    for t, f0, d in ((0, 830, .4), (.72, 910, .22), (1.35, 780, .26)):
        n = N(d); v = np.sin(np.linspace(0, np.pi, n)) ** .8; c = klinga(r, f0); s = zmienny(szum(n, r) * v, lambda q, f: np.exp(-.5 * (np.log2(f / (2600 + 5200 * q / d)) / .6) ** 2)); dodaj(b, s, t, .5 if t == 0 else .32); x = np.zeros(n + N(1.8)); x[:n] = szum(n, r) * v * .02; x[n - 40] += .55; dodaj(b, c.graj(x, r), t, .5)
    return poglos(b, .3, rt=.5, klucz='drzwi')

@dzwiek('unlock', 'Kłódka: klucz w zamku, zapadki, rygiel, odskakuje pałąk', vol=.8, lufs=-20)
def _(r, i):
    b = np.zeros(N(2.6)); o = plyta(r, 540, 14, .5, .014, .4, .16); n = N(.2); dodaj(b, o.graj(ziarna(n, r, 500 * np.sin(np.linspace(0, 3.1, n)), .8), r), 0, .16)
    for j in range(4): dodaj(b, klik(r, 2500 + 250 * j, .016, .0002, .1, o), .05 + j * .045, .5)
    m = N(.28); dodaj(b, skrzyp(m, r, obw(m, (0, 60), (.28, 130)), o, .25) * np.sin(np.linspace(0, np.pi, m)), .4); dodaj(b, klik(r, 1200, .01, .0004, .3, o, 15), .72, 1.4); dodaj(b, stuk_drewno(r, 1.2, .003), .72); dodaj(b, klinga(r, 640).ir(r, .0004), .75, .5); dodaj(b, klik(r, 1700, .012, .0003, .2, o), .86, .5); dodaj(b, klik(r, 1500, .012, .0003, .2, o), .97, .3); return poglos(b, .28)

@dzwiek('lighter', 'Grająca zapalniczka: klapka, krzesiwo, płomyk i cztery takty z małego grzebienia', vol=.7, lufs=-21)
def _(r, i):
    b = np.zeros(N(6.2)); k = klinga(r, 1500); dodaj(b, klik(r, 2600, .006, .0002, .25, None, 13), 0, .8); dodaj(b, k.ir(r, .0002), .004, .35); n = N(.09); dodaj(b, filtr(ziarna(n, r, 9000, .7) * np.sin(np.linspace(0, np.pi, n)), BP(5200, .7)), .24, 1.1)
    n = N(4.8); g = obw(n, (0, 0), (.05, 1), (.3, .35), (4, .25), (4.6, 0)); dodaj(b, szum(n, r, gorka(480, 1.1)) * g * np.clip(1 + .4 * krzywa(n, r, 8), 0, 3), .31, .06)
    for m, t in ((76, 0), (79, .5), (83, 1), (81, 1.5), (79, 1.75), (76, 2), (74, 2.5), (76, 3)): dodaj(b, zab_grzebienia(m + 5, r, 1.5), .65 + t, .8); dodaj(b, zab_grzebienia(m - 7, r, 1.2), .65 + t, .25)
    dodaj(b, klik(r, 1900, .009, .0003, .25, None, 13), 5., .9); dodaj(b, k.ir(r, .0003), 5., .2); return poglos(b, .2)

@dzwiek('cards', 'Tasownica: trzy razy przelatują karty, na końcu talia stuka o stół', vol=.75, lufs=-21)
def _(r, i):
    b = np.zeros(N(4.4)); kart = [filtr(szum(N(.02), r, gorka(r.uniform(2200, 3600), .9)) * zanik(N(.02), .014, .0002), HP(500)) + .8 * styk(r, .0002, 1500, .02) for _ in range(8)]
    for k in range(3):
        t = .02 + k * 1.05
        for j in range(44): q = j / 43; dodaj(b, kart[r.integers(8)], t + .62 * q ** .85 + r.uniform(0, .004), (.45 + .55 * np.sin(np.pi * q)) * r.uniform(.6, 1.1))
        n = N(.7); dodaj(b, papier(n, r, np.sin(np.linspace(0, np.pi, n)) * .8, 2600), t, .35); dodaj(b, klik(r, 1500, .02, .0005, .12, skrzynka(r, 260)), t + .72, .7)
    for t, g in ((3.25, 1), (3.42, .7)): dodaj(b, stuk_drewno(r, 1.6 * g, .004), t); dodaj(b, kart[0], t, 1.1 * g)
    return poglos(b, .2)

@dzwiek('peel', 'Obieraczka: korba, nóż ściąga mokrą skórkę, jabłko spada', vol=.7, lufs=-22)
def _(r, i):
    n = N(3.2); u = np.arange(n) / SR; v = np.interp(u, [0, .2, 2.8, 3.1], [0, 1, 1, 0]); o = v * np.maximum(.1, 1 + .45 * np.sin(PI2 * 2.1 * u) + .2 * krzywa(n, r, 9)); b = filtr(ziarna(n, r, 1600 * o, 1.) * o, BP(2300, .6), EQ(5200, 5, 1)) * .8 + filtr(szum(n, r, gorka(3000, .8)) * o, HP(500)) * .13 + babelki(n, r, 50 * o + .01, 1.2, 3.4) * .3
    b += plyta(r, 1300, 11, .5, .016, .4, .08).graj(impulsy(n, co(n, r, 17 * v + .01, .05), .4), r) * .45; b = np.pad(b, (0, N(.7))); dodaj(b, stuk_drewno(r, 1.6, .006), 3.2); dodaj(b, stuk_drewno(r, .7, .006), 3.36); return poglos(b, .18)

@dzwiek('ice', 'Maszynka do lodów: lód i sól chrzęszczą wokół puszki, mieszadło zwalnia', vol=.7, lufs=-21)
def _(r, i):
    n = N(3.6); u = np.arange(n) / SR; v = np.interp(u, [0, .25, 2.6, 3.5], [0, 1, .85, 0]); o = v * np.maximum(.1, 1 + .5 * np.sin(PI2 * 1.6 * u) + .3 * krzywa(n, r, 7)); lod = Cialo(np.array([2900, 3850, 5100, 6600, 8400, 10900]), .006, [1, .8, .8, .5, .4, .2], .08); wia = skrzynka(r, 190); zi = ziarna(n, r, 85 * o, 1.); b = lod.graj(zi, r, rozrzut=.6) * .8 + wia.graj(zi, r) * .5 + filtr(ziarna(n, r, 1500 * o, .8), BP(3800, .5)) * .3 + filtr(szum(n, r, gorka(700, 1)) * o, HP(150)) * .07
    b += plyta(r, 900, 10, .5, .02, .5, .08).graj(impulsy(n, co(n, r, 11 * v + .01, .05), .5), r) * .5 + skrzyp(n, r, 45 + 12 * np.sin(PI2 * 1.6 * u), wia, .08) * o; b = np.pad(b, (0, N(1.6))); dodaj(b, dzwon(1568, 2).ir(r, .0002), 3.35, .6); return poglos(b, .2)

@dzwiek('skate', 'Wrotka: odepchnięcia, kółka na bruku, łożyska', sr=32000, vol=.75, lufs=-21)
def _(r, i):
    n = N(4.2); u = np.arange(n) / SR; v = .35 + .65 * np.exp(-((u - .3) % 1.15) * 1.1); v *= np.interp(u, [0, .15, 3.4, 4.1], [0, 1, 1, 0]); w = blat(r); b = filtr(w.graj(ziarna(n, r, 1500 * v, .7) * v, r), EQ(300, 4, .8)) * .22 + szum(n, r, lambda f: gorka(520, .9)(f) + .35 * gorka(2100, .8)(f)) * v ** 1.5 * .28 * (1 + .2 * krzywa(n, r, 25)) + harm(faza(1150 * v), [.06, .03, .015]) * v ** 2 * (1 + .4 * krzywa(n, r, 12))
    c = plyta(r, 1050, 12, .5, .014, .5, .12)
    for t in np.cumsum(r.uniform(.36, .46, 9)) - .1:
        for d, g in ((0, 1), (.075, .8)):
            if t + d < 3.8: dodaj(b, c.ir(r, .0006), t + d, .45 * g); dodaj(b, w.ir(r, .002), t + d, .9 * g)
    return poglos(np.pad(b, (0, N(.4))), .3, rt=.6, klucz='ulica')

@dzwiek('dump', 'Wywrotka: zapadka unosi skrzynię, sypie się żwir, klapa trzaska', vol=.8, lufs=-20)
def _(r, i):
    b = np.zeros(N(4.2)); bl = plyta(r, 520, 20, .4, .014, .4, .16)
    for j in range(13): dodaj(b, klik(r, 1700 + 30 * j, .015, .0003, .12, bl), .03 + j * .085, .75)
    n = N(1.9); v = obw(n, (0, 0), (.25, 1), (1.1, .8), (1.9, 0)); z = ziarna(n, r, 420 * v ** 1.5, .9); kam = plyta(r, 2100, 9, .5, .03, .4, .03); dodaj(b, bl.graj(z * np.interp(np.arange(n) / SR, [0, .9, 1.4], [1, .6, .1]), r) * .4 + kam.graj(z, r) * .8 + blat(r).graj(z, r) * .4 + filtr(szum(n, r, gorka(1800, 1.1)) * v, HP(300)) * .14 + filtr(ziarna(n, r, 5000 * v, .7), BP(3600, .6)) * .25, 1.15)
    for t, g in ((3.0, 1), (3.12, .35)): dodaj(b, bl.ir(r, .0008), t, 1.6 * g); dodaj(b, stuk_drewno(r, 1.8 * g, .004), t)
    return poglos(b, .22)

@dzwiek('micro', 'Mikrometr: sprzęgiełko terkocze przy zetknięciu, blokada', vol=.65, lufs=-23)
def _(r, i):
    b = np.zeros(N(1.9)); n = N(.5); dodaj(b, filtr(szumpas(n, r, 3300, .8) * np.sin(np.linspace(0, np.pi, n)), HP(900)), 0, .03)
    for j in range(11): dodaj(b, klik(r, 4100, .009, .0001, .12, plyta(r, 1700, 6, .6, .01, .4, .1)), .42 + j * .068 + r.uniform(-.004, .004), .8)
    dodaj(b, klik(r, 2300, .008, .0002, .25, None, 13), 1.33, 1); dodaj(b, pret(2100, .0025, .5).ir(r, .0002), 1.33, .5); return poglos(b, .16)

@dzwiek('vise', 'Imadło: śruba trapezowa skrzypi coraz niżej, szczęki siadają', sr=32000, vol=.85, lufs=-20)
def _(r, i):
    b = np.zeros(N(2.9)); c = Cialo(np.array([310, 470, 690, 980, 1370, 1900, 2600, 3500]), .012, [1, .9, .8, .7, .6, .4, .3, .2], .15)
    for j in range(7): n = N(.17); dodaj(b, skrzyp(n, r, obw(n, (0, 95 + 9 * j), (.17, 60 + 9 * j)), c, .5) * np.sin(np.linspace(0, np.pi, n)) ** .6, .02 + j * .23, .45 + .07 * j); dodaj(b, klik(r, 1100, .015, .0005, .15), .19 + j * .23, .2)
    t = 1.72; dodaj(b, c.ir(r, .0012), t, 1.6); dodaj(b, Cialo([118, 171, 260, 390], .02, None, .25).ir(r, .003), t, 2); dodaj(b, stuk_drewno(r, 2, .004), t); dodaj(b, pret(1240, .004, .5).ir(r, .0004), t + .13, .4); dodaj(b, klik(r, 1300, .01, .0004), t + .14, .5); return poglos(b, .26)

@dzwiek('kot', 'Kot mruczy: wdech i wydech, na końcu pytające mrrau', sr=32000, vol=.6, lufs=-24)
def _(r, i):
    n = N(5.2); u = np.arange(n) / SR; fz = np.sin(PI2 * u / 1.5); f = 25.5 + 1.6 * np.tanh(3 * fz) + .4 * krzywa(n, r, 6); a = (.75 + .25 * np.tanh(4 * fz)) * (1 - .85 * np.exp(-((fz) / .16) ** 2)) * np.interp(u, [0, .25, 3.7, 4.3], [0, 1, 1, 0]); t = np.interp(np.arange(1, int(f.sum() / SR)), np.cumsum(f) / SR, u); x = impulsy(n, t, 1 + .15 * r.standard_normal(len(t)))
    gard = Cialo([72, 148, 236, 410, 690, 1150, 1900], .35, [1, .9, .7, .5, .35, .2, .1], .05); b = gard.graj(x, r) * a + szum(n, r, gorka(520, 1.2)) * a * (.3 + .7 * splot(x, zanik(N(.03), .025))) * .16
    m = N(.62); q = np.arange(m) / SR; f0 = np.interp(q, [0, .14, .36, .62], [390, 470, 640, 520]) * (1 + .008 * np.sin(PI2 * 7 * q)); g = np.interp(q, [0, .04, .2, .42, .62], [0, .5, .8, 1, 0]) * (1 - .75 * np.interp(q, [0, .14, .24], [1, 1, 0]) * (.5 + .5 * np.sin(PI2 * 27 * q))); s = harm(faza(f0), [1 / k ** .8 for k in range(1, 15)]) * g
    s = zmienny(s, lambda t, F: np.exp(-.5 * ((F - np.interp(t, [0, .36, .62], [650, 1250, 800])) / 260) ** 2) + .6 * np.exp(-.5 * ((F - np.interp(t, [0, .36, .62], [1900, 2300, 1500])) / 300) ** 2) + .15 * np.exp(-F / 900)); s += szum(m, r, gorka(2600, .8)) * g * .02; b[N(4.35):N(4.35) + m] += (s / np.abs(s).max() * np.abs(b).max() * .55)[:max(0, n - N(4.35))]; return poglos(np.pad(b, (0, N(.3))), .15)

@dzwiek('roslina', 'Paproć: poruszone liście', vol=.5, lufs=-26)
def _(r, i): n = N(1.5); v = np.maximum(0, obw(n, (0, 0), (.15, 1), (.4, .3), (.65, .8), (1.5, 0)) * (1 + .4 * krzywa(n, r, 8))); return poglos(np.pad(filtr(ziarna(n, r, 900 * v, 1) * v, BP(3300, .5)) + szum(n, r, gorka(4800, .8)) * v ** 1.5 * .15, (0, N(.2))), .15)

@dzwiek('plakat', 'Plakat z walki: dwa uderzenia gongu bokserskiego', vol=.7, lufs=-20)
def _(r, i):
    b = np.zeros(N(4.2)); c = dzwon(880, 3.2, .0003, .6)
    for t in (0, .34): dodaj(b, c.ir(r, .00018, .15), t, 1); dodaj(b, klik(r, 1700, .012, .0002), t, .3)
    return poglos(b, .4, rt=.9, klucz='hala')

@dzwiek('makatka', 'Neon w witrynie: transformator, trzaski zapłonu, świeci', vol=.6, lufs=-23)
def _(r, i):
    n = N(2.8); u = np.arange(n) / SR; z = np.interp(u, [0, .02, .09, .1, .3, .31, .38, .39, .62, .64, 2.2, 2.75], [0, 1, 1, .05, .05, .9, .9, .05, .05, 1, .7, 0]); b = neon_brzek(r, n, PI2 * 100 * u) * z + filtr(ziarna(n, r, 300 * z * np.exp(-u * 1.5), 1.1), BP(4500, .6)) * .5
    for t in (0, .3, .62): dodaj(b, klik(r, 3300, .02, .0001, .1), t, .5); dodaj(b, Cialo([2300, 3700, 5900], .004, None, .2).ir(r, .0002), t, .2)
    return poglos(np.pad(b, (0, N(.2))), .2)

@dzwiek('lampki', 'Sznur żarówek: cztery pstryknięcia, szkło lekko dzwoni', vol=.55, lufs=-24)
def _(r, i):
    b = np.zeros(N(2.)); o = skrzynka(r, 520)
    for j in range(4): dodaj(b, klik(r, 2700 + 200 * j, .025, .0002, .1, o), j * .28, .8); dodaj(b, Cialo(np.array([1, 2.3, 4.1, 6.2]) * (2100 + 190 * j), .0016, [1, .5, .3, .2], .5, .003).ir(r, .0004), j * .28 + .03, .3)
    return poglos(b, .22)

@dzwiek('gramofon', 'Gramofon: igła w rowku, trzaski, stara trąbka przez tubę', sr=32000, vol=.7, lufs=-22)
def _(r, i):
    n = N(6.6); u = np.arange(n) / SR; m = trabka(n, [(1., .42, 69), (1.42, .4, 72), (1.85, .85, 76), (2.75, .3, 75), (3.05, .4, 72), (3.5, .42, 69), (3.95, .3, 68), (4.3, 1.4, 69)], r, 1.)
    for t, a in ((1., (57, 60, 64)), (1.85, (56, 62, 64)), (2.75, (55, 60, 64)), (3.5, (53, 57, 62)), (3.95, (52, 56, 62)), (4.3, (45, 57, 60))): [dodaj(m, fortepian(q, 1.1, .5, r), t, .3) for q in a]
    m *= 1 + .0; k = u + .0011 * np.sin(PI2 * 1.3 * u); m = np.interp(k, u, m); x = np.tanh(1.4 * m / np.abs(m).max()); e = np.interp(u, [.25, .35, 5.7, 6.4], [0, 1, 1, 0]); obr = 1 + .3 * np.sin(PI2 * 1.3 * u); b = filtr(x + (szum(n, r, gorka(2300, 1.2)) * .05 * obr + filtr(ziarna(n, r, 26, 1.1), BP(2500, .5)) * .5) * e, HP(330), LP(3200), EQ(1100, 6, 1.3), EQ(2100, 4, 2)); q = klik(r, 1200, .03, .0006, .15, skrzynka(r, 300)); dodaj(b, q, .22, .8); dodaj(b, q, 6.1, .4); return poglos(b, .25)


# ---------- tła ----------
def neon_brzek(r, n, p100):
    """Transformator i rura: przydźwięk 100 Hz z ostrym zniekształceniem i szumem w rytmie sieci."""
    d = np.sign(np.sin(p100)) * np.abs(np.sin(p100)) ** .3; return harm(p100, [.5, .32, .26, .2, .2, .13, .14, .08, .1, .05, .06, .04, .04, .03, .03, .02]) * .3 + filtr(d, HP(1800), LP(7000), kol=True) * .12 + szum(n, r, gorka(4300, .8)) * .05 * np.abs(np.sin(p100 / 1)) ** 3

def stereo(x, p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4; return np.array([np.cos(a) * x, np.sin(a) * x]) * 1.2

@dzwiek('deszcz', 'Tło: deszcz za szybą, krople na parapecie, rynna', 'tla', petla=True, sr=32000, mono=True, vol=.55, lufs=-27, szczyt=-6)
def _(r, i):
    T = 34; n = N(T); b = szum(n, r, lambda f: gorka(420, 1.2)(f) + .22 * gorka(2400, 1.2)(f), 2) * .34 * np.clip(1 + .1 * krzywa(n, r, .25), .6, 1.5); b = filtr(b, LP(4200), kol=True)
    szyba = [Cialo(np.array([410, 690, 1040, 1520, 2150, 3000, 4100]) * r.uniform(.92, 1.08), .02, [1, .9, .8, .6, .5, .35, .2], .06) for _ in range(4)]; par = plyta(r, 760, 14, .4, .02, .5, .07)
    for k, c in enumerate(szyba): b += stereo(c.graj(ziarna(n, r, 26, .75), r, True), (-.8, -.3, .3, .8)[k]) * .3
    b += stereo(par.graj(ziarna(n, r, 7, .8), r, True), .35) * .3; b += np.array([filtr(ziarna(n, r, 420, .6), BP(2900, .6), LP(5000), kol=True) for _ in (0, 1)]) * .1
    t = np.cumsum(r.uniform(.33, .62, 100)); t = t[t < T - .1]
    for q in t: dodaj(b, stereo(babelki(N(.14), r, 30, 3, 6.5, wznos=.2) + .3 * babelki(N(.14), r, 60, 1.5, 3), -.55), q, .3, True)  # krople z rynny do kałuży
    b += stereo(babelki(n, r, 45 * np.clip(1 + .4 * krzywa(n, r, .6), .2, 3), 1.6, 5, True), -.6) * .05; h = pokoj(stereo=True); return b * .8 + .3 * splot(b, h, True)

@dzwiek('ulica', 'Tło: miasto nocą z daleka, auta po mokrym asfalcie, wiadukt', 'tla', petla=True, sr=32000, mono=True, vol=.45, lufs=-30, szczyt=-6)
def _(r, i):
    T = 40; n = N(T); u = np.arange(n) / SR; b = szum(n, r, lambda f: gorka(85, .9)(f) + .25 * gorka(320, .9)(f), 2) * .3 * np.clip(1 + .18 * krzywa(n, r, .15), .5, 2)
    for t0, w, s, g in ((5, 2.4, 1, .5), (13.5, 3.2, -1, .34), (22, 2., 1, .6), (31, 2.8, -1, .42), (35.5, 3.6, 1, .24)):  # przejazdy: szum opon jaśnieje w najbliższym punkcie
        d = (u - t0 + T / 2) % T - T / 2; a = 1 / (1 + (d / w * 1.6) ** 2) ** 1.3; a *= np.clip((T / 2 - np.abs(d)) / 3, 0, 1); x = szum(n, r, lambda f: gorka(780, .9)(f) + .3 * gorka(2100, .7)(f)); lo = filtr(szum(n, r, gorka(190, .8)), LP(400), kol=True); f = 74 * (1 - .035 * s * np.tanh(d / w)); ph = np.cumsum(f - 74) / SR * PI2; ph -= np.linspace(0, ph[-1], n); sil = harm(ton(74, T, ph), [.3, .3, .2, .16, .1, .06]); b += stereo(x * a ** 1.5 * .5 + (lo * .6 + sil * .3) * a, s * np.tanh(d / w) * .8) * g
    x = np.zeros(n); q = np.array([0, .16, 1.05, 1.21, 2.1, 2.26, 3.15, 3.31]); c = Cialo([64, 97, 143, 210, 330, 480], .04, [1, .9, .7, .5, .3, .2], .35)
    for k, z in enumerate(q): dodaj(x, c.ir(r, .006), 16.5 + z, .5 * np.exp(-((z - 1.7) / 1.4) ** 2), True)  # kolej na wiadukcie
    d = u - 18.2; x += szum(n, r, gorka(120, .8)) * np.exp(-(d / 2.2) ** 2) * .3; b += stereo(x, -.3) * .5; b += np.array([babelki(n, r, 5, 1.5, 4, True) for _ in (0, 1)]) * .02; b = filtr(b, LP(2300), kol=True); return b * .75 + .45 * splot(b, pokoj(1.4, (14, 30, 12), True, .3, 'ulica2'), True)

@dzwiek('neon', 'Tło: brzęczenie neonu, czasem mrugnie', 'tla', petla=True, sr=32000, mono=True, vol=.25, lufs=-30, szczyt=-6)
def _(r, i):
    T = 30; n = N(T); z = np.ones(n); u = np.arange(n) / SR
    for t in (7.2, 7.42, 19.6, 24.1, 24.19, 24.4): z *= 1 - .75 * np.exp(-((u - t) / .028) ** 2)
    m = 1 + .06 * krzywa(n, r, .6); b = neon_brzek(r, n, ton(100, T, .15 * krzywa(n, r, .5))) * z * m; q = np.array([7.2, 7.42, 19.6, 24.1, 24.19, 24.4]); b += filtr(impulsy(n, q + .02, .8) + ziarna(n, r, 40 * (1 - z), .8), BP(4200, .7), kol=True) * .7; b += harm(ton(50, T), [.1, .02]); return poglos(b, .2, True)

@dzwiek('pomieszczenie', 'Tło: cisza lombardu, lodówka zza ściany, drewno pracuje', 'tla', petla=True, sr=32000, mono=True, vol=.4, lufs=-34, szczyt=-9)
def _(r, i):
    T = 32; n = N(T); b = szum(n, r, lambda f: gorka(95, 1.1)(f) + .2 * gorka(480, 1.3)(f) + .025 * gorka(3500, 1)(f), 2) * .3 * (1 + .06 * krzywa(n, r, .2)); a = .6 + .4 * np.tanh(3 * np.sin(PI2 * np.arange(n) / n + .5)); h = harm(ton(50, T), [.2, .3, .06, .1, .02, .04]) * (1 + .1 * np.sin(ton(1.5, T))); b += stereo(h * a, .6) * .22; s = skrzynka(r, 150); m = N(.4)
    for t, p, g in ((3.1, -.6, .5), (11.7, .4, .3), (12., .4, .2), (20.4, -.2, .45), (27.3, .7, .3)): dodaj(b, stereo(s.ir(r, .003) * .5, p), t, g * .5, True); dodaj(b, stereo(skrzyp(m, r, obw(m, (0, 28), (.4, 14)), s, .2), p), t, g * .3, True)
    return b * .8 + .4 * splot(b, pokoj(stereo=True), True)


# ---------- instrumenty ----------
def kontrabas(m, dl, sila, r):
    """Szarpnięta struna kontrabasu: składowe lekko rozstrojone sztywnością, pudło, palec na strunie."""
    f = hz(m); n = N(dl + .18); t = np.arange(n) / SR; x = np.zeros(n); bt = r.uniform(.21, .26); p = faza(f * (1 + .005 * np.exp(-t / .035) - .0008 * np.exp(-t / .5)))
    for k in range(1, min(26, int(3600 / f))):
        a = np.sin(np.pi * k * bt) / k ** 1.05 * (1 if k < 3 else (.35 + .65 * sila)); q = 2.6 / (1 + (k * f / 330) ** 1.1); w = 1 - .45 * np.exp(-t / .06) if 2 < k < 9 else 1
        x += a * np.sin(k * np.sqrt(1 + 1.6e-4 * k * k) * p + k) * np.exp(-6.91 * t / q / 1.35) * w
    x = filtr(x, EQ(98, 4, 1.4), EQ(182, 3, 1.6), EQ(520, -4, .9), EQ(1100, 3, 1.2), LP(3200)); s = filtr(szumpas(N(.05), r, 900, .9) * zanik(N(.05), .04, .003), LP(2200)); x = x * np.minimum(1, t / .006) * np.clip((dl + .15 - t) / .14, 0, 1) ** 1.5; dodaj(x, s, 0, .1); return x * sila * .8

def fortepian(m, dl, sila, r):
    """Elektryczne pianino: widełki stroikowe, krótki dzwoniący język, przetwornik z niesymetrią."""
    f = hz(m); d = 3.4 * (220 / f) ** .5; n = N(min(dl, 5) + .3); t = np.arange(n) / SR; x = np.sin(PI2 * f * t) * (.75 * np.exp(-6.91 * t / d / 2) + .25 * np.exp(-6.91 * t / d * 2)) * sila
    j = .16 * sila ** 1.5 * np.sin(PI2 * f * 7.02 * t) * np.exp(-t / .11) + .06 * sila * np.sin(PI2 * f * 17.4 * t) * np.exp(-t / .03) * (f * 17.4 < 15000); y = x + j * .5; o = .34; z = y / (1 + 1.9 * (y + o) ** 2) + .42 * sila * x * x
    z = z - z[-1] * 0; stk = styk(r, .001, 420, .03) * .1 * sila; z *= np.minimum(1, t / .0018) * np.clip((n / SR - t) / .28, 0, 1) ** 2; dodaj(z, stk, 0); return filtr(z, HP(70), LP(4600), EQ(1900, 2.5, .8))

def trabka(n, nuty, r, sila=.8, tlumik=True):
    """Trąbka z tłumikiem harmon: legato, opóźnione wibrato, jaśnieje z głośnością. nuty: (chwila, długość, wysokość) w sekundach."""
    b = np.zeros(n); fr = []
    for q in nuty:
        if fr and q[0] - (fr[-1][-1][0] + fr[-1][-1][1]) < .3: fr[-1].append(q)
        else: fr.append([q])
    for l in fr:
        t0 = l[0][0]; m = N(l[-1][0] + l[-1][1] - t0 + .3); t = np.arange(m) / SR; p = np.full(m, float(l[0][2])); e = np.zeros(m); w = np.zeros(m)
        for j, (a, d, k) in enumerate(l):
            i = N(a - t0); p[i:] = k; lg = j + 1 < len(l) and l[j + 1][0] - a - d < .05; z = t - (a - t0); g = np.clip(z / .045, 0, 1) ** .7 * (1 - .22 * np.clip(z / max(.3, d), 0, 1)) * r.uniform(.88, 1.05); g *= np.where(z > d - .012, np.exp(-(z - d + .012) / (.02 if lg else .075)), 1); e = np.maximum(e, np.where(z >= 0, g, 0)); w += np.clip((z - .28) / .35, 0, 1) * ((z >= 0) & (z < d))
        h = np.hanning(N(.034)); h /= h.sum(); p = np.convolve(np.pad(p, (len(h) // 2, len(h)), 'edge'), h, 'valid')[:m]; e = np.convolve(np.pad(e, (0, 481)), np.hanning(481) / np.hanning(481).sum(), 'valid')[:m]; e = np.concatenate([np.zeros(240), e])[:m]
        c = p - .55 * np.exp(-t / .04) + .16 * w * np.sin(PI2 * 5.1 * t + r.uniform(0, 6)) + .03 * krzywa(m, r, 7); ph = faza(440 * 2 ** ((c - 69) / 12)); f0 = hz(p.mean()); x = np.zeros(m)
        for k in range(1, int(9000 / f0)): x += np.sin(k * ph + .4 * k) * np.maximum(e, 0) ** (1 + .16 * k) * k ** -.55
        x += filtr(szum(m, r, gorka(2300, .9)), HP(700)) * e * (.1 + .05 * np.sin(ph)); dodaj(b, x, t0, sila * .35)
    return filtr(b, HP(420), EQ(1450, 7, 1.6), EQ(2350, 5, 2.2), EQ(800, -3, 1), LP(4300), LP1(5200)) if tlumik else b

def talerz(r, ciemny=1., dl=2.4):
    """Talerz trącony miotełką: kilkaset gęstych drgań, wysokie gasną szybciej."""
    k = 170; f = 330 * (13500 / 330) ** (np.sort(r.random(k)) ** .75); c = Cialo(f, .0001, r.uniform(.3, 1, k) * np.exp(-f / (5200 * ciemny)) * np.minimum(1, f / 900), 9); c.t = 2.6 / (1 + f / 2600) + .12; x = c.ir(r, .0004, .3, dl); return x * np.linspace(1, 0, len(x)) ** .3

def miotla(r, sila=1.):
    """Miotełka w werbel: wiele drucików uderza w ciągu kilku milisekund."""
    n = N(.22); t = np.sort(np.abs(r.normal(.004, .004, 40))); x = splot(impulsy(n, t, r.uniform(.3, 1, 40)), szum(N(.02), r, lambda f: gorka(3600, 1.1)(f)) * zanik(N(.02), .02)); x += szum(n, r, gorka(4200, 1)) * zanik(n, .13, .004) * .5; w = Cialo([188, 312, 421], .05, [1, .5, .3], .13); dodaj(x, w.ir(r, .002), .003, .9 * sila); return x * sila

def hihat(r): n = N(.12); f = np.sort(r.uniform(3200, 13000, 40)); c = Cialo(f, .0001, r.uniform(.3, 1, 40), 9); c.t = np.full(40, .06); x = np.zeros(n); dodaj(x, c.ir(r, .0001), 0, .5); return x + szum(n, r, gorka(7000, .6)) * zanik(n, .06, .002) * .3

def poduszka(nuty, dl, r, n):
    """Miękkie smyczkowe tło: kilka lekko rozstrojonych głosów o powolnym wejściu."""
    m = N(dl); t = np.arange(m) / SR; b = np.zeros((2, m)); e = np.sin(np.linspace(0, np.pi, m)) ** .8
    for q in nuty:
        for s in (-1, 0, 1):
            f = hz(q) * 2 ** ((s * 4 + r.uniform(-1, 1)) / 1200); p = PI2 * f * t + .25 * np.sin(PI2 * r.uniform(.1, .3) * t) + r.uniform(0, 6); x = np.zeros(m)
            for k in range(1, 7): x += np.sin(k * p + k) * k ** -1.7 * e ** (1 + .3 * k)
            b += stereo(x, s * .7) * .3
    return b


# ---------- muzyka ----------
class Utwor:
    def __init__(s, tempo, takty, r, swing=.62): n = takty * 240 / tempo * SR; s.n = int(round(n / 24576)) * 24576; s.T = s.n / SR; s.b = s.T / takty / 4; s.r = r; s.sw = swing; s.takty = takty; s.sucho = np.zeros((2, s.n)); s.hala = np.zeros((2, s.n))
    def t(s, u): c = np.floor(u); f = u - c; return (c + (f / .5 * s.sw if f <= .5 else s.sw + (f - .5) / .5 * (1 - s.sw))) * s.b
    def graj(s, x, u, g, pan=0., mokro=.2, luz=.006, prosto=False):
        t = (u * s.b if prosto else s.t(u)) + s.r.normal(0, luz); y = x if x.ndim > 1 else stereo(x, pan); dodaj(s.sucho, y, t, g, True); dodaj(s.hala, y, t, g * mokro, True)
    def solo(s, nuty, glos, g, pan, mokro):
        """Linia melodyczna rozpisana w uderzeniach: (chwila, długość, wysokość)."""
        if glos == 'trabka':
            x = trabka(s.n + N(1), [(s.t(u), s.t(u + d) - s.t(u) - .008, m) for u, d, m in nuty], s.r); s.graj(x, 0, g, pan, mokro, 0)
        else:
            for u, d, m in nuty: v = s.r.uniform(.6, .85); s.graj(fortepian(m, d * s.b * 1.1 + .15, v, s.r) if glos == 'piano' else wibr(m, max(.7, d * s.b), v, s.r) * .8, u, g, pan, mokro)
    def akord(s, u, d, nuty, sila, g=.3, prosto=False):
        for j, q in enumerate(nuty): s.graj(fortepian(q, d * s.b, sila * s.r.uniform(.85, 1.05), s.r), u + j * .012, g, -.25 + .16 * j, .28, .004, prosto)
    def koniec(s, rt=1.5, wym=(9, 13, 4.5), ile=1., drzenie=0.):
        h = pokoj(rt, wym, True, .3, 'klub%g' % rt); b = s.sucho + ile * splot(filtr(s.hala, HP(180), kol=True), h, True); b = filtr(b, HP(32), LP1(15000), EQ(300, -1.5, .8), kol=True); return np.tanh(b / np.abs(b).max() * 1.5)

def chodzony(u, akordy, r):
    """Kroczący bas: na raz podstawa, potem dźwięki akordu, na cztery dojście półtonem albo całym tonem do następnej podstawy."""
    out = []; ost = akordy[0][0]
    for j, (pod, kw, sk) in enumerate(akordy):
        nast = akordy[(j + 1) % len(akordy)][0]; d = [x + pod + o for x in sk for o in (-12, 0, 12) if 27 <= x + pod + o <= 50]; a = pod
        for q in range(4):
            if q == 0: m = pod
            elif q == 3: m = nast + r.choice([-1, 1, 2, -2], p=[.35, .3, .2, .15]) if abs(nast - a) < 9 else nast + (1 if a > nast else -1)
            else: cel = a + (nast - a) * .3 + r.normal(0, 3); k = [x for x in d if x != a and abs(x - a) <= 7] or d; m = min(k, key=lambda x: abs(x - cel))
            out.append((u + j * 4 + q, m)); a = m
    return out

MOLL, DUR, SEPT, POL = (0, 3, 7, 10), (0, 4, 7, 9), (0, 4, 7, 10), (0, 3, 6, 10)

@dzwiek('muzyka_nocna_zmiana', 'Muzyka: wolna ballada d-moll, trąbka z tłumikiem, elektryczne pianino, kontrabas, miotełki', 'muzyka', petla=True, sr=32000, vol=.5, lufs=-21, szczyt=-2)
def _(r, i):
    U = Utwor(62, 24, r, .64); A = [(38, (53, 57, 60, 64), MOLL), (34, (50, 57, 60, 64), DUR), (40, (55, 58, 62, 69), POL), (33, (55, 61, 65, 70), SEPT), (38, (53, 57, 60, 64), MOLL), (31, (53, 57, 59, 64), SEPT), (34, (50, 57, 60, 65), DUR), (33, (55, 61, 65, 72), SEPT)]
    B = [(31, (53, 58, 62, 69), MOLL), (36, (52, 58, 62, 69), SEPT), (41, (52, 57, 60, 67), DUR), (34, (50, 57, 60, 64), DUR), (40, (50, 55, 58, 64), POL), (33, (49, 55, 58, 64), SEPT), (38, (53, 57, 60, 64), MOLL), (33, (49, 55, 60, 65), SEPT)]
    C = A[:4] + [(34, (50, 57, 60, 65), DUR), (40, (50, 55, 58, 64), POL), (38, (53, 57, 59, 64), MOLL), (33, (55, 61, 65, 70), SEPT)]; W = A + B + C
    for j, (p, k, sk) in enumerate(W):
        u = j * 4; w = j % 4
        if w == 0: U.akord(u, 3.6, k, .55)
        elif w == 1: U.akord(u, 1.4, k, .5); U.akord(u + 2.5, 1.6, k, .42)
        elif w == 2: U.akord(u + .5, 3.2, k, .5)
        else: U.akord(u, 1.8, k, .52); U.akord(u + 2, 1.7, [q + (1 if n == 3 and j % 8 == 7 else 0) for n, q in enumerate(k)], .42)
        if 8 <= j < 16: continue
        q5 = p + 7 if p + 7 <= 45 else p - 5; nast = W[(j + 1) % 24][0]; U.graj(kontrabas(p, U.b * 1.9, .8, r), u, .62, 0, .07); U.graj(kontrabas(q5 if sk is not POL else p + 6, U.b * (.95 if j % 2 else 1.6), .66, r), u + 2, .58, 0, .07)
        if j % 2: U.graj(kontrabas(nast + (1 if j % 4 == 1 else -1), U.b * .85, .62, r), u + 3, .55, 0, .07)
    for u, m in chodzony(32, B, r): U.graj(kontrabas(m, U.b * .95, r.uniform(.66, .8), r), u, .55, 0, .07)
    U.solo([(1, 1, 69), (2, .5, 72), (2.5, 2.6, 76), (5.5, .5, 74), (6, 1.6, 72), (8.5, .5, 70), (9, 1, 74), (10, .5, 72), (10.5, 1.3, 70), (12.5, .5, 69), (13, 2.2, 65), (17, 1, 69), (18, .5, 72), (18.5, 1.6, 77), (20.5, .5, 76), (21, 1.6, 74), (23, .5, 71), (23.5, .5, 72), (24, 2.6, 74), (28.5, .5, 72), (29, .5, 73), (29.5, 1.8, 70)], 'trabka', .27, .18, .55)
    U.solo([(32.5, .5, 74), (33, .5, 77), (33.5, .5, 81), (34, 1.2, 79), (35.5, .5, 77), (36, .5, 76), (36.5, .5, 74), (37, 1.5, 69), (40.5, .5, 72), (41, .5, 76), (41.5, .5, 79), (42, .5, 81), (42.5, 1.6, 84), (45, .5, 81), (45.5, .5, 79), (46, 1.6, 76), (48.5, .5, 74), (49, .5, 70), (49.5, .5, 67), (50, 1, 69), (51, .5, 70), (52, .5, 73), (52.5, .5, 76), (53, .5, 79), (53.5, 1.6, 77), (56, 2.5, 76), (60.5, .5, 70), (61, .5, 74), (61.5, .5, 72), (62, .5, 70), (62.5, 1.2, 67)], 'piano', .5, -.2, .35)
    U.solo([(65, 1, 69), (66, .5, 72), (66.5, 1.8, 76), (69.5, .5, 77), (70, .5, 76), (70.5, 1.5, 72), (72.5, .5, 74), (73, .5, 70), (73.5, 1.9, 67), (76.5, .5, 69), (77, .5, 73), (77.5, 1.6, 76), (80, 3, 74), (84.5, .5, 72), (85, .5, 70), (85.5, .5, 69), (86, 1.7, 65), (88, 3.6, 64)], 'trabka', .25, .18, .6)
    werbel(U, r, .8); return U.koniec(1.5, ile=.9)

def werbel(U, r, sila, talerze=False):
    """Miotełki: kołowy szelest po naciągu, lekkie trącenia na dwa i cztery, stopa hi-hatu."""
    n = U.n; u = np.arange(n) / SR / U.b; s = szum(n, r, lambda f: gorka(3300, 1.)(f) + .3 * gorka(900, .8)(f)); ob = .28 + .72 * np.exp(-((((u + .06) % 1) - .3) / .2) ** 2) * (1 + .25 * np.cos(np.pi * u)); s = s * ob * (1 + .1 * krzywa(n, r, 6)); a = (np.sin(np.pi * u) * .45 - .1 + 1) * np.pi / 4; U.sucho += np.array([np.cos(a), np.sin(a)]) * s * .038 * sila; U.hala += np.array([s, s]) * .006 * sila
    m = [miotla(r) for _ in range(5)]; h = [hihat(r) for _ in range(4)]; t = [talerz(r, 1.) for _ in range(4)] if talerze else []
    for b in range(U.takty * 4):
        if b % 2: U.graj(m[r.integers(5)], b, .1 * sila * r.uniform(.7, 1.1), -.12, .3); U.graj(h[r.integers(4)], b, .055 * sila * r.uniform(.8, 1.1), -.4, .2)
        if r.random() < .22: U.graj(m[r.integers(5)], b + .5, .045 * sila, -.1, .3)
        if talerze:
            U.graj(t[r.integers(4)], b, (.06 if b % 2 else .045) * r.uniform(.8, 1.1), .42, .2)
            if b % 2: U.graj(t[r.integers(4)], b + .5, .032 * r.uniform(.7, 1.1), .42, .2)

@dzwiek('muzyka_neony', 'Muzyka: ambient w Es, powolne akordy, echo pianina, daleka trąbka, bez perkusji', 'muzyka', petla=True, sr=32000, vol=.5, lufs=-22, szczyt=-2)
def _(r, i):
    U = Utwor(60, 24, r, .5); K = [(39, (55, 58, 62, 65)), (36, (51, 55, 58, 65)), (32, (48, 55, 58, 62)), (41, (51, 56, 60, 67)), (37, (53, 56, 60, 63)), (34, (49, 56, 60, 65)), (30, (49, 53, 58, 60)), (32, (54, 58, 61, 65)), (31, (50, 55, 58, 65)), (36, (51, 55, 58, 65)), (32, (51, 55, 58, 60)), (34, (56, 60, 63, 67))]
    wzor = [[0, 1, 2, 3, 2, 4, 3, 1], [0, 2, 1, 3, 4, 3, 2, 5], [1, 2, 3, 5, 4, 3, 2, 0]]
    for j, (p, k) in enumerate(K):
        u = j * 8; U.graj(poduszka([q for q in k] + [k[1] - 12], 12.5, r, U.n), u - 2, .026, 0, .7, 0); U.akord(u, 6, k, .42, .2); U.graj(kontrabas(p, 4.2, .62, r), u, .5, 0, .12)
        if j % 3 != 1: U.graj(kontrabas(p + 7 if p < 36 else p - 5, 2.4, .45, r), u + 5, .42, 0, .12)
        g = list(k) + [k[0] + 12, k[2] + 12]
        for q in range(16):
            if r.random() < (.72 if q else 0) * (1 if j % 4 != 3 else .6): x = fortepian(g[wzor[(j + q // 8) % 3][q % 8]] + 12, 1.6, r.uniform(.28, .5), r); s = .22 * r.uniform(.6, 1); U.graj(x, u + q * .5, s, .5 * np.sin(q * 1.7), .5, .004); [U.graj(x, u + q * .5 + .75 * (e + 1), s * .42 ** (e + 1), (-1) ** e * .7, .8, 0) for e in range(3)]
        if j in (1, 4, 6, 9, 11):
            for q, m in ((3, k[3] + 12), (3.5, k[2] + 12), (6, k[3] + 14 if j in (1, 9) else k[1] + 24)): U.graj(wibr(m, 1.8, .4, r), u + q, .14, .3, .9)
    U.solo([(17, 1.5, 67), (18.5, .5, 70), (19, 3, 74), (24, 1, 72), (25, .5, 70), (25.5, 3, 68), (49, 1, 65), (50, 1, 70), (51, 3, 72), (57, 1, 70), (58, .5, 68), (58.5, 3.5, 65), (81, 1, 72), (82, .5, 74), (82.5, 3.4, 70)], 'trabka', .085, -.1, 1.5)
    n = U.n; u = np.arange(n) / SR; s = szum(n, r, gorka(2600, .9)) * np.maximum(0, np.sin(PI2 * u / 8 - .6)) ** 3; U.sucho += stereo(s, .2) * .01; U.hala += np.array([s, s]) * .02; return U.koniec(3., (14, 22, 8), ile=1.25)

@dzwiek('muzyka_ostatni_tramwaj', 'Muzyka: kroczący bas w g-moll, talerz i miotełki, temat trąbki, środek na wibrafonie', 'dodatek', petla=True, sr=32000, vol=.5, lufs=-21, szczyt=-2)
def _(r, i):
    U = Utwor(84, 32, r, .635); A = [(43, (53, 58, 62, 69), MOLL), (36, (52, 58, 62, 69), SEPT), (41, (51, 56, 60, 67), MOLL), (34, (50, 56, 60, 67), SEPT), (39, (50, 55, 58, 65), DUR), (33, (55, 60, 63, 67), POL), (38, (54, 60, 63, 69), SEPT), (31, (52, 58, 62, 69), MOLL)]
    B = [(36, (51, 58, 62, 67), MOLL), (41, (51, 57, 62, 67), SEPT), (34, (50, 57, 60, 65), DUR), (39, (50, 55, 58, 65), DUR), (39, (49, 54, 58, 65), MOLL), (32, (48, 54, 58, 65), SEPT), (33, (55, 60, 63, 67), POL), (38, (54, 60, 65, 70), SEPT)]; W = A + A + B + A
    for u, m in chodzony(0, W, r): U.graj(kontrabas(m, U.b * .92, r.uniform(.66, .84), r), u, .56, 0, .07)
    ryt = [((0, 1.4), (1.5, .6)), ((.5, 1.3), (2.5, 1.2)), ((1.5, 2.2),), ((0, .7), (2.5, 1.3)), ((.5, 3),)]
    for j, (p, k, sk) in enumerate(W):
        for v, d in ryt[r.integers(5)]:
            if j % 8 == 7 and v >= 2: k = (54, 60, 65, 70)
            U.akord(j * 4 + v, d, k, r.uniform(.4, .56), .25)
    T = [(.5, .5, 70), (1, .5, 74), (1.5, 1.4, 69), (3.5, .5, 67), (4, 1.6, 64), (6.5, .5, 67), (7, .5, 69), (8, .5, 68), (8.5, .5, 72), (9, 1.5, 67), (11.5, .5, 65), (12, 1.6, 62), (14.5, .5, 65), (15, .5, 68), (16, 2, 67), (18.5, .5, 70), (19, 1.2, 74), (20.5, 1.5, 72), (22.5, .5, 69), (23, .5, 70), (24, .5, 72), (24.5, .5, 69), (25, 1.6, 66), (27, .5, 63), (28, 2.8, 62)]
    U.solo(T, 'trabka', .26, .2, .45); U.solo([(u + 32, d, m + 12 if u < 24 else m) for u, d, m in T if u != 15 and u != 23], 'piano', .42, -.2, .3)
    U.solo([(64.5, .5, 75), (65, .5, 79), (65.5, 1.3, 82), (68, .5, 81), (68.5, .5, 79), (69, .5, 77), (69.5, 1.6, 74), (72.5, .5, 74), (73, .5, 77), (73.5, .5, 81), (74, 1.6, 84), (76.5, .5, 82), (77, .5, 79), (77.5, 1.7, 77), (80.5, .5, 78), (81, .5, 82), (81.5, 1.3, 85), (84, .5, 84), (84.5, .5, 82), (85, 1.7, 77), (88.5, .5, 75), (89, .5, 72), (89.5, .5, 79), (90, 1.1, 75), (92, .5, 74), (92.5, .5, 70), (93, .5, 66), (93.5, 1.6, 65)], 'wibrafon', .3, -.1, .5)
    U.solo([(u + 96, d, m) for u, d, m in T if u not in (3.5, 11.5, 14.5, 15, 22.5, 23, 27)], 'trabka', .24, .2, .6); werbel(U, r, .75, True); return U.koniec(1.3, ile=.85)


# ---------- uruchomienie ----------
def main():
    a = sys.argv[1:]; dzial = a[0] if a else 'wszystko'; tylko = a[a.index('-t') + 1].split(',') if '-t' in a else None
    if dzial not in ('efekty', 'tla', 'muzyka', 'dodatek', 'wszystko'): print(__doc__); return 2
    p = os.path.join(WYJ, 'spis.json')
    if os.path.exists(p): SPIS.update(json.load(open(p, encoding='utf-8')))
    zn = {q[1] for q in PRZEPISY}
    for k in list(SPIS):  # wpisy po usuniętych przepisach
        if SPIS[k].get('z', k) not in zn: del SPIS[k]
    t0 = time.time()
    for dz_, nazwa, f, war, k in PRZEPISY:
        if (dz_ == 'dodatek' if dzial == 'wszystko' else dz_ != dzial) or tylko and not any(nazwa.startswith(q) for q in tylko): continue
        t = time.time(); k = dict(k); wyb = k.pop('wybor', 'losowo')
        if war:
            for i in range(1, war + 1): x = f(los(f'{nazwa}_{i}'), i); zapisz(f'{nazwa}_{i}', x, z=nazwa, **k); zapisz(nazwa, x, z=nazwa, warianty=war, wybor=wyb, **k) if i == 1 else 0
        else: zapisz(nazwa, f(los('natrysk' if nazwa in ('paint', 'spray') else nazwa), 1), z=nazwa, **k)
        if time.time() - t > 2 or '-v' in a: print(f'{nazwa:26s} {time.time() - t:5.1f} s', flush=True)
    kol = {q[1]: j for j, q in enumerate(PRZEPISY)}; s = dict(sorted(SPIS.items(), key=lambda q: (kol[q[1]['z']], q[0])))
    json.dump({k: {a: b for a, b in v.items()} for k, v in s.items()}, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(s)} plików, {sum(os.path.getsize(os.path.join(WYJ, f"S_{q}.wav")) for q in s if os.path.exists(os.path.join(WYJ, f"S_{q}.wav"))) / 1e6:.1f} MB, {time.time() - t0:.0f} s')

if __name__ == '__main__': sys.exit(main())
