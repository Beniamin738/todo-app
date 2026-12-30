// Maski powierzchni: ścieranie, nakładanie, plamy i zapis. Wczytywanie punktów próbnych.
#include "DzSurf.h"
#include <cstring>

namespace dz {
namespace maski {
inline double hash3(double a, double b, double c) { const double s = std::sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return s - std::floor(s); }
inline double mix(double a, double b, double t) { return a + (b - a) * t; }
inline double ease3(double f) { return f * f * (3 - 2 * f); }
// Ten sam szum co vnoise, ale z zapamiętaną siatką losów: dużo szybszy, gdy liczymy cały prostopadłościan
struct Lattice {
	int i0 = 0, j0 = 0, k0 = 0, nx = 0, ny = 0, nz = 0; std::vector<double> h;
	void init(Vec3 a, Vec3 b) {
		i0 = static_cast<int>(std::floor(a.x)); j0 = static_cast<int>(std::floor(a.y)); k0 = static_cast<int>(std::floor(a.z));
		nx = static_cast<int>(std::floor(b.x)) - i0 + 2; ny = static_cast<int>(std::floor(b.y)) - j0 + 2; nz = static_cast<int>(std::floor(b.z)) - k0 + 2;
		h.resize(static_cast<size_t>(nx) * static_cast<size_t>(ny) * static_cast<size_t>(nz)); size_t n = 0;
		for (int k = 0; k < nz; ++k) for (int j = 0; j < ny; ++j) for (int i = 0; i < nx; ++i) h[n++] = hash3(i0 + i, j0 + j, k0 + k);
	}
	double at(double x, double y, double z) const {
		const double fi = std::floor(x), fj = std::floor(y), fk = std::floor(z), u = ease3(x - fi), v = ease3(y - fj), w = ease3(z - fk);
		const int i = static_cast<int>(clamp(fi - i0, 0, nx - 2)), j = static_cast<int>(clamp(fj - j0, 0, ny - 2)), k = static_cast<int>(clamp(fk - k0, 0, nz - 2));
		const size_t sx = static_cast<size_t>(nx), sz = sx * static_cast<size_t>(ny), o = static_cast<size_t>(k) * sz + static_cast<size_t>(j) * sx + static_cast<size_t>(i); const double* p = h.data() + o;
		return mix(mix(mix(p[0], p[1], u), mix(p[sx], p[sx + 1], u), v), mix(mix(p[sz], p[sz + 1], u), mix(p[sz + sx], p[sz + sx + 1], u), v), w);
	}
};
const char B64[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
std::string enc(const std::vector<uint8_t>& b) {
	std::string o; o.reserve(b.size() * 4 / 3 + 4);
	for (size_t i = 0; i < b.size(); i += 3) {
		const unsigned v = static_cast<unsigned>(b[i]) << 16 | (i + 1 < b.size() ? static_cast<unsigned>(b[i + 1]) << 8 : 0u) | (i + 2 < b.size() ? static_cast<unsigned>(b[i + 2]) : 0u);
		o += B64[v >> 18 & 63]; o += B64[v >> 12 & 63]; o += i + 1 < b.size() ? B64[v >> 6 & 63] : '='; o += i + 2 < b.size() ? B64[v & 63] : '=';
	}
	return o;
}
bool dec(const std::string& s, std::vector<uint8_t>& o) {
	int8_t t[256]; std::memset(t, -1, sizeof t); for (int i = 0; i < 64; ++i) t[static_cast<uint8_t>(B64[i])] = static_cast<int8_t>(i);
	if (s.size() % 4) return false;
	o.clear(); o.reserve(s.size() / 4 * 3); unsigned v = 0; int bits = 0;
	for (const char c : s) { if (c == '=') break; const int d = t[static_cast<uint8_t>(c)]; if (d < 0) return false; v = v << 6 | static_cast<unsigned>(d); bits += 6; if (bits >= 8) { bits -= 8; o.push_back(static_cast<uint8_t>(v >> bits & 255)); } }
	return true;
}
void rle(const Mask& m, int ch, std::vector<uint8_t>& o) { // wartości co 17: szesnaście stopni wystarcza, a 0 i 255 zostają dokładne
	const size_t n = m.rgba.size() / 4;
	for (size_t i = 0; i < n;) {
		const auto q = [&](size_t k) { return static_cast<uint8_t>((m.rgba[k * 4 + static_cast<size_t>(ch)] + 8) / 17); }; const uint8_t v = q(i); size_t e = i + 1; while (e < n && q(e) == v) ++e;
		size_t run = e - i - 1; o.push_back(static_cast<uint8_t>(v << 4 | (run & 7) | (run > 7 ? 8 : 0))); run >>= 3; // 3 bity długości w pierwszym bajcie, dalej po 7
		while (run) { o.push_back(static_cast<uint8_t>((run & 127) | (run > 127 ? 128 : 0))); run >>= 7; } i = e;
	}
}
bool unrle(Mask& m, int ch, const std::vector<uint8_t>& b, size_t& p) {
	const size_t n = m.rgba.size() / 4; size_t i = 0;
	while (i < n) {
		if (p >= b.size()) return false;
		const uint8_t c = b[p++], v = static_cast<uint8_t>((c >> 4) * 17); size_t run = c & 7; int sh = 3; bool more = (c & 8) != 0;
		while (more) { if (p >= b.size() || sh > 31) return false; const uint8_t d = b[p++]; run |= static_cast<size_t>(d & 127) << sh; sh += 7; more = (d & 128) != 0; }
		if (i + run + 1 > n) return false;
		for (size_t e = i + run + 1; i < e; ++i) m.rgba[i * 4 + static_cast<size_t>(ch)] = v;
	}
	return true;
}
void head(const Mask& m, std::vector<uint8_t>& b) { b.push_back(static_cast<uint8_t>(m.nx)); b.push_back(static_cast<uint8_t>(m.ny)); b.push_back(static_cast<uint8_t>(m.nz)); }
bool headOk(const Mask& m, const std::vector<uint8_t>& b) { return b.size() > 3 && b[0] == m.nx && b[1] == m.ny && b[2] == m.nz && !m.rgba.empty(); }
} // namespace maski

double vnoise(double x, double y, double z) {
	const double i = std::floor(x), j = std::floor(y), k = std::floor(z), u = maski::ease3(x - i), v = maski::ease3(y - j), w = maski::ease3(z - k); using maski::hash3; using maski::mix;
	return mix(mix(mix(hash3(i, j, k), hash3(i + 1, j, k), u), mix(hash3(i, j + 1, k), hash3(i + 1, j + 1, k), u), v), mix(mix(hash3(i, j, k + 1), hash3(i + 1, j, k + 1), u), mix(hash3(i, j + 1, k + 1), hash3(i + 1, j + 1, k + 1), u), v), w);
}
bool rusts(const std::string& mat) {
	static const char* const L[] = {"stmos", "perlaz", "olow", "stbraz", "blued", "nickel", "blacha", "bronze", "mosiadz", "patina", "alu", "steel", "chrome", "iron", "brass", "copper", "gold", "fix"};
	for (const char* m : L) if (mat == m) return true;
	return false;
}

/* ---------- maska ---------- */
void Mask::init(Vec3 min, Vec3 max, int maxAxis) {
	maxAxis = std::max(4, std::min(200, maxAxis)); const Vec3 s = max - min; const double L = std::max(s.x, std::max(s.y, s.z)); cell = std::max(1e-4, L / (maxAxis - 2));
	const auto n = [&](double v) { return std::max(3, std::min(maxAxis, static_cast<int>(std::ceil(v / cell - 1e-6)) + 2)); }; nx = n(s.x); ny = n(s.y); nz = n(s.z);
	const Vec3 c = (min + max) * .5; lo = {c.x - nx * cell / 2, c.y - ny * cell / 2, c.z - nz * cell / 2}; rgba.assign(static_cast<size_t>(nx) * static_cast<size_t>(ny) * static_cast<size_t>(nz) * 4, 0); dirty = true;
}
double Mask::sample(int ch, Vec3 p) const {
	if (rgba.empty()) return 0;
	const float ic = static_cast<float>(1 / cell), x = std::max(0.f, std::min(static_cast<float>(nx - 1), static_cast<float>(p.x - lo.x) * ic - .5f)), y = std::max(0.f, std::min(static_cast<float>(ny - 1), static_cast<float>(p.y - lo.y) * ic - .5f)), z = std::max(0.f, std::min(static_cast<float>(nz - 1), static_cast<float>(p.z - lo.z) * ic - .5f));
	const int i = std::min(nx - 2, static_cast<int>(x)), j = std::min(ny - 2, static_cast<int>(y)), k = std::min(nz - 2, static_cast<int>(z)); const float u = x - static_cast<float>(i), v = y - static_cast<float>(j), w = z - static_cast<float>(k);
	const size_t sx = 4, sy = static_cast<size_t>(nx) * 4, sz = sy * static_cast<size_t>(ny); const uint8_t* a = rgba.data() + static_cast<size_t>(k) * sz + static_cast<size_t>(j) * sy + static_cast<size_t>(i) * sx + static_cast<size_t>(ch);
	const auto row = [&](const uint8_t* q) { return static_cast<float>(q[0]) * (1 - u) + static_cast<float>(q[sx]) * u; };
	return static_cast<double>(((row(a) * (1 - v) + row(a + sy) * v) * (1 - w) + (row(a + sz) * (1 - v) + row(a + sz + sy) * v) * w) * (1.f / 255));
}
bool Mask::dab(int ch, Vec3 p, double r, double add, double edge) {
	if (rgba.empty() || r <= 0 || add == 0) return false;
	const bool inv = add > 0; const float pw = static_cast<float>(std::min(1., std::fabs(add))), ed = static_cast<float>(edge), R = static_cast<float>(r), R2 = R * R, c = static_cast<float>(cell);
	const auto a0 = [&](double q, double l) { return std::max(0, static_cast<int>(std::ceil((q - r - l) / cell - .5))); }; const auto a1 = [&](double q, double l, int n) { return std::min(n - 1, static_cast<int>(std::floor((q + r - l) / cell - .5))); };
	const int j0 = a0(p.y, lo.y), j1 = a1(p.y, lo.y, ny), k0 = a0(p.z, lo.z), k1 = a1(p.z, lo.z, nz); bool hit = false; const float bx = static_cast<float>(lo.x - p.x) + .5f * c;
	for (int k = k0; k <= k1; ++k) for (int j = j0; j <= j1; ++j) {
		const float dy = static_cast<float>(lo.y - p.y) + (static_cast<float>(j) + .5f) * c, dz = static_cast<float>(lo.z - p.z) + (static_cast<float>(k) + .5f) * c, q = R2 - dy * dy - dz * dz; if (q <= 0) continue;
		const float h = std::sqrt(q); const int i0 = std::max(0, static_cast<int>(std::ceil((-h - bx) / c))), i1 = std::min(nx - 1, static_cast<int>(std::floor((h - bx) / c)));
		uint8_t* b = rgba.data() + (static_cast<size_t>(k) * static_cast<size_t>(ny) + static_cast<size_t>(j)) * static_cast<size_t>(nx) * 4 + static_cast<size_t>(ch);
		for (int i = i0; i <= i1; ++i) {
			uint8_t& cur = b[static_cast<size_t>(i) * 4]; const int o = inv ? 255 - cur : cur; if (!o) continue;
			const float dx = bx + static_cast<float>(i) * c, f = 1 - std::sqrt(dx * dx + dy * dy + dz * dz) / R; const float v = static_cast<float>(o) * (1 - pw * std::max(0.f, std::min(1.f, f * ed)));
			const int n = v < 76.5f ? 0 : static_cast<int>(v + .5f); if (n != o) { cur = static_cast<uint8_t>(inv ? 255 - n : n); hit = true; }
		}
	}
	if (hit) dirty = true;
	return hit;
}
void Mask::fill(int ch, uint8_t v) { for (size_t i = static_cast<size_t>(ch); i < rgba.size(); i += 4) rgba[i] = v; dirty = true; }
std::string Mask::pack() const { std::vector<uint8_t> b; maski::head(*this, b); for (int c = 0; c < 4; ++c) maski::rle(*this, c, b); return maski::enc(b); }
bool Mask::unpack(const std::string& s) {
	std::vector<uint8_t> b; if (!maski::dec(s, b) || !maski::headOk(*this, b)) return false;
	Mask t = *this; size_t p = 3; for (int c = 0; c < 4; ++c) if (!maski::unrle(t, c, b, p)) return false;
	rgba.swap(t.rgba); dirty = true; return true;
}
std::string Mask::packChannel(int ch) const { std::vector<uint8_t> b; maski::head(*this, b); maski::rle(*this, ch, b); return maski::enc(b); }
bool Mask::unpackChannel(int ch, const std::string& s) {
	std::vector<uint8_t> b; if (!maski::dec(s, b) || !maski::headOk(*this, b)) return false;
	Mask t = *this; size_t p = 3; if (!maski::unrle(t, ch, b, p)) return false;
	rgba.swap(t.rgba); dirty = true; return true;
}

/* ---------- wzory ---------- */
void classify(const Mask& m, const std::vector<SurfPoint>& pts, const std::vector<std::string>& mats, std::vector<uint8_t>& out) {
	const int nx = m.nx, ny = m.ny, nz = m.nz; const size_t N = static_cast<size_t>(nx) * static_cast<size_t>(ny) * static_cast<size_t>(nz); std::vector<uint8_t> kind(mats.size(), 0); for (size_t i = 0; i < mats.size(); ++i) kind[i] = static_cast<uint8_t>((rusts(mats[i]) ? VOX_METAL : 0) | (mats[i] == "paint" ? VOX_PAINT : 0));
	out.assign(N, 255); std::vector<uint32_t> q; q.reserve(N);
	for (const SurfPoint& p : pts) {
		const auto ix = [&](double v, double l, int n) { return static_cast<size_t>(std::max(0, std::min(n - 1, static_cast<int>(std::floor((v - l) / m.cell))))); };
		const size_t o = (ix(p.z, m.lo.z, nz) * static_cast<size_t>(ny) + ix(p.y, m.lo.y, ny)) * static_cast<size_t>(nx) + ix(p.x, m.lo.x, nx); const uint8_t c = p.mat < kind.size() ? kind[p.mat] : uint8_t(0);
		if (out[o] == 255) { out[o] = c; q.push_back(static_cast<uint32_t>(o)); } else out[o] |= c;
	}
	if (q.empty()) { out.assign(N, 0); return; }
	const size_t sx = static_cast<size_t>(nx), sz = sx * static_cast<size_t>(ny); std::vector<uint32_t> seeds = q; // fala od punktów: każdy woksel dostaje klasę najbliższego
	const auto around6 = [&](size_t o, auto&& f) { const size_t i = o % sx, j = o / sx % static_cast<size_t>(ny), k = o / sz; if (i) f(o - 1); if (i + 1 < sx) f(o + 1); if (j) f(o - sx); if (j + 1 < static_cast<size_t>(ny)) f(o + sx); if (k) f(o - sz); if (k + 1 < static_cast<size_t>(nz)) f(o + sz); };
	for (size_t h = 0; h < q.size(); ++h) { const uint8_t c = out[q[h]]; around6(q[h], [&](size_t n) { if (out[n] == 255) { out[n] = c; q.push_back(static_cast<uint32_t>(n)); } }); }
	for (int step = 0; step < 2; ++step) { const std::vector<uint8_t> a = out; for (size_t o = 0; o < N; ++o) if (a[o]) around6(o, [&](size_t n) { out[n] |= static_cast<uint8_t>(a[o] & (step ? VOX_PAINT : VOX_PAINT | VOX_METAL)); }); } // zakładka, żeby na styku materiałów nie było obwódki
}
void fillClass(Mask& m, const std::vector<uint8_t>& cls, int ch, uint8_t bit, uint8_t v) { for (size_t i = 0; i < cls.size() && i * 4 < m.rgba.size(); ++i) m.rgba[i * 4 + static_cast<size_t>(ch)] = cls[i] & bit ? v : uint8_t(0); m.dirty = true; }
void rustPattern(Mask& m, const std::vector<uint8_t>& cls, Vec3 at, double sd, double thr) {
	bool any = false; for (const uint8_t c : cls) if (c & VOX_METAL) { any = true; break; }
	if (!any || thr <= 0) { m.fill(1, 0); return; }
	// Duże zacieki z postrzępionym brzegiem, jak blotch() w js/kit.js
	const auto big = [](Vec3 p) { return Vec3{p.x * 1.5 + p.y * .5, p.y * 1.5 - p.x * .4, p.z * 1.6 + p.y * .3}; }; const auto fine = [](Vec3 p) { return Vec3{p.x * 4.1, p.y * 4.1 + p.z, p.z * 4.1}; };
	const Vec3 o = m.lo + at + Vec3{sd, 0, 0}, s{m.nx * m.cell, m.ny * m.cell, m.nz * m.cell}; maski::Lattice A, B; Vec3 a0{1e9, 1e9, 1e9}, a1{-1e9, -1e9, -1e9}, b0 = a0, b1 = a1; const auto grow = [](Vec3& l, Vec3& h, Vec3 p) { l = {std::min(l.x, p.x), std::min(l.y, p.y), std::min(l.z, p.z)}; h = {std::max(h.x, p.x), std::max(h.y, p.y), std::max(h.z, p.z)}; };
	for (int i = 0; i < 8; ++i) { const Vec3 p = o + Vec3{i & 1 ? s.x : 0, i & 2 ? s.y : 0, i & 4 ? s.z : 0}; grow(a0, a1, big(p)); grow(b0, b1, fine(p)); }
	A.init(a0, a1); B.init(b0, b1); size_t n = 0;
	for (int k = 0; k < m.nz; ++k) for (int j = 0; j < m.ny; ++j) for (int i = 0; i < m.nx; ++i, ++n) {
		uint8_t v = 0; if (cls[n] & VOX_METAL) { const Vec3 p = o + Vec3{(i + .5) * m.cell, (j + .5) * m.cell, (k + .5) * m.cell}, x = big(p), y = fine(p); const double t = .5 + ((A.at(x.x, x.y, x.z) - .5) * .7 + (B.at(y.x, y.y, y.z) - .5) * .42) * 1.25; v = static_cast<uint8_t>(clamp((t - thr) * 4000 * m.cell + 128, 0, 255)); } // brzeg na szerokość woksela, bez schodków
		m.rgba[n * 4 + 1] = v;
	}
	m.dirty = true;
}

/* ---------- punkty próbne ---------- */
bool loadSurface(const uint8_t* bytes, size_t n, SurfaceData& out, std::string& err) {
	static_assert(sizeof(float) == 4, "float 32 bity"); out = {}; size_t p = 0; const auto fail = [&](const char* m) { err = m; out = {}; return false; };
	const auto u32 = [&](uint32_t& v) { if (n - p < 4) return false; v = static_cast<uint32_t>(bytes[p]) | static_cast<uint32_t>(bytes[p + 1]) << 8 | static_cast<uint32_t>(bytes[p + 2]) << 16 | static_cast<uint32_t>(bytes[p + 3]) << 24; p += 4; return true; };
	const auto str = [&](std::string& s) { if (p >= n) return false; const size_t l = bytes[p]; if (n - p - 1 < l) return false; s.assign(reinterpret_cast<const char*>(bytes) + p + 1, l); p += l + 1; return true; };
	if (n < 8 || std::memcmp(bytes, "DZS1", 4) != 0) return fail("to nie jest plik DZS1");
	p = 4; uint32_t nm = 0, np = 0; if (!u32(nm) || nm > 255) return fail("zła liczba materiałów");
	for (uint32_t i = 0; i < nm; ++i) { std::string s; if (!str(s)) return fail("ucięta lista materiałów"); out.mats.push_back(std::move(s)); }
	if (!u32(np) || np > 100000) return fail("zła liczba części");
	for (uint32_t i = 0; i < np; ++i) {
		std::string id; uint32_t c = 0; if (!str(id) || !u32(c) || (n - p) / 30 < c) return fail("ucięta część");
		std::vector<SurfPoint>& L = out.parts[id]; L.resize(c);
		for (SurfPoint& q : L) { float f[7]; for (float& x : f) { uint32_t v = 0; u32(v); std::memcpy(&x, &v, 4); if (!std::isfinite(x)) x = 0; } q = {f[0], f[1], f[2], f[3], f[4], f[5], f[6], bytes[p], bytes[p + 1]}; p += 2; }
	}
	return true;
}
} // namespace dz
