// Mały JSON na potrzeby rdzenia. Obiekt pamięta kolejność kluczy. Bez wyjątków i bez zależności od silnika.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <utility>
#include <vector>

namespace dz {
class Json {
public:
	enum class Type { Null, Bool, Number, String, Array, Object };
	using Member = std::pair<std::string, Json>;
	Json() = default;
	Json(bool b) : type_(Type::Bool), num_(b ? 1 : 0) {}
	Json(int v) : type_(Type::Number), num_(v) {}
	Json(int64_t v) : type_(Type::Number), num_(static_cast<double>(v)) {}
	Json(double v) : type_(Type::Number), num_(v) {}
	Json(const char* s) : type_(Type::String), str_(s) {}
	Json(std::string s) : type_(Type::String), str_(std::move(s)) {}
	static Json array() { Json j; j.type_ = Type::Array; return j; }
	static Json object() { Json j; j.type_ = Type::Object; return j; }

	Type type() const { return type_; }
	bool isNull() const { return type_ == Type::Null; }
	bool isNumber() const { return type_ == Type::Number; }
	bool isString() const { return type_ == Type::String; }
	bool isArray() const { return type_ == Type::Array; }
	bool isObject() const { return type_ == Type::Object; }
	// Prawda w sensie JavaScriptu
	bool truthy() const { switch (type_) { case Type::Null: return false; case Type::Bool: case Type::Number: return num_ != 0 && num_ == num_; case Type::String: return !str_.empty(); default: return true; } }
	explicit operator bool() const { return truthy(); }
	double num(double def = 0) const { return type_ == Type::Number || type_ == Type::Bool ? num_ : def; }
	int integer(int def = 0) const { const double v = num(def); return v >= -2147483648.0 && v <= 2147483647.0 ? static_cast<int>(v) : def; } // NaN i liczby spoza zakresu dają def
	const std::string& str() const { return str_; }

	size_t size() const { return type_ == Type::Array ? arr_.size() : type_ == Type::Object ? obj_.size() : 0; }
	std::vector<Json>& items() { return arr_; }
	const std::vector<Json>& items() const { return arr_; }
	std::vector<Member>& members() { return obj_; }
	const std::vector<Member>& members() const { return obj_; }
	void push(Json v) { if (type_ != Type::Array) *this = array(); arr_.push_back(std::move(v)); }

	const Json* find(const std::string& k) const { if (type_ == Type::Object) for (const Member& m : obj_) if (m.first == k) return &m.second; return nullptr; }
	bool has(const std::string& k) const { return find(k) != nullptr; }
	void erase(const std::string& k) { for (size_t i = 0; i < obj_.size(); ++i) if (obj_[i].first == k) { obj_.erase(obj_.begin() + static_cast<std::ptrdiff_t>(i)); return; } }
	// Odczyt brakującego pola daje Null, zapis tworzy pole
	const Json& operator[](const std::string& k) const { const Json* p = find(k); return p ? *p : null(); }
	const Json& operator[](const char* k) const { return (*this)[std::string(k)]; }
	const Json& operator[](size_t i) const { return i < arr_.size() ? arr_[i] : null(); }
	const Json& operator[](int i) const { return i >= 0 ? (*this)[static_cast<size_t>(i)] : null(); }
	Json& set(const std::string& k) { if (type_ != Type::Object) *this = object(); for (Member& m : obj_) if (m.first == k) return m.second; obj_.emplace_back(k, Json()); return obj_.back().second; }
	Json& set(const std::string& k, Json v) { Json& r = set(k); r = std::move(v); return r; }
	Json& at(size_t i) { return arr_[i]; }

	bool operator==(const Json& o) const { if (type_ != o.type_) return false; switch (type_) { case Type::Null: return true; case Type::Bool: case Type::Number: return num_ == o.num_; case Type::String: return str_ == o.str_; case Type::Array: return arr_ == o.arr_; default: return obj_ == o.obj_; } }
	bool operator!=(const Json& o) const { return !(*this == o); }

	std::string dump() const { std::string o; write(o); return o; }
	// Przy błędzie zwraca false i opis w err
	static bool parse(const std::string& s, Json& out, std::string* err = nullptr) {
		const char* p = s.c_str(); const char* e = p + s.size(); if (s.size() >= 3 && static_cast<unsigned char>(p[0]) == 0xEF) p += 3;
		bool ok = value(p, e, out, 0); if (ok) { ws(p, e); ok = p == e; }
		if (!ok && err) *err = "błąd JSON przy znaku " + std::to_string(p - s.c_str());
		return ok;
	}

private:
	static const Json& null() { static const Json n; return n; }
	static void ws(const char*& p, const char* e) { while (p < e && (*p == ' ' || *p == '\n' || *p == '\r' || *p == '\t')) ++p; }
	static bool lit(const char*& p, const char* e, const char* w) { const char* q = p; while (*w) { if (q >= e || *q != *w) return false; ++q; ++w; } p = q; return true; }
	static void utf8(std::string& o, unsigned c) {
		if (c < 0x80) o += static_cast<char>(c); else if (c < 0x800) { o += static_cast<char>(0xC0 | (c >> 6)); o += static_cast<char>(0x80 | (c & 63)); }
		else if (c < 0x10000) { o += static_cast<char>(0xE0 | (c >> 12)); o += static_cast<char>(0x80 | ((c >> 6) & 63)); o += static_cast<char>(0x80 | (c & 63)); }
		else { o += static_cast<char>(0xF0 | (c >> 18)); o += static_cast<char>(0x80 | ((c >> 12) & 63)); o += static_cast<char>(0x80 | ((c >> 6) & 63)); o += static_cast<char>(0x80 | (c & 63)); }
	}
	static bool hex(const char*& p, const char* e, unsigned& c) { c = 0; for (int i = 0; i < 4; ++i, ++p) { if (p >= e) return false; const char h = *p; c = c * 16 + (h >= '0' && h <= '9' ? h - '0' : h >= 'a' && h <= 'f' ? h - 'a' + 10 : h >= 'A' && h <= 'F' ? h - 'A' + 10 : 999); if (c > 0xFFFF) return false; } return true; }
	static bool string(const char*& p, const char* e, std::string& o) {
		if (p >= e || *p != '"') return false;
		for (++p; p < e && *p != '"';) {
			if (*p != '\\') { o += *p++; continue; }
			if (++p >= e) return false;
			switch (*p++) {
			case 'n': o += '\n'; break; case 't': o += '\t'; break; case 'r': o += '\r'; break; case 'b': o += '\b'; break; case 'f': o += '\f'; break; case '/': o += '/'; break; case '\\': o += '\\'; break; case '"': o += '"'; break;
			case 'u': { unsigned c; if (!hex(p, e, c)) return false; if (c >= 0xD800 && c < 0xDC00) { unsigned d; if (e - p < 6 || p[0] != '\\' || p[1] != 'u') return false; p += 2; if (!hex(p, e, d)) return false; c = 0x10000 + ((c - 0xD800) << 10) + (d - 0xDC00); } utf8(o, c); break; }
			default: return false;
			}
		}
		if (p >= e) return false;
		++p; return true;
	}
	static bool value(const char*& p, const char* e, Json& o, int depth) {
		if (depth > 200) return false;
		ws(p, e); if (p >= e) return false;
		if (*p == '{') { o = object(); ++p; ws(p, e); if (p < e && *p == '}') { ++p; return true; } for (;;) { ws(p, e); std::string k; if (!string(p, e, k)) return false; ws(p, e); if (p >= e || *p++ != ':') return false; Json v; if (!value(p, e, v, depth + 1)) return false; o.obj_.emplace_back(std::move(k), std::move(v)); ws(p, e); if (p >= e) return false; if (*p == ',') { ++p; continue; } if (*p == '}') { ++p; return true; } return false; } }
		if (*p == '[') { o = array(); ++p; ws(p, e); if (p < e && *p == ']') { ++p; return true; } for (;;) { Json v; if (!value(p, e, v, depth + 1)) return false; o.arr_.push_back(std::move(v)); ws(p, e); if (p >= e) return false; if (*p == ',') { ++p; continue; } if (*p == ']') { ++p; return true; } return false; } }
		if (*p == '"') { o = Json(std::string()); return string(p, e, o.str_); }
		if (lit(p, e, "true")) { o = Json(true); return true; } if (lit(p, e, "false")) { o = Json(false); return true; } if (lit(p, e, "null")) { o = Json(); return true; }
		if (*p != '-' && (*p < '0' || *p > '9')) return false;
		char* end = nullptr; const double v = std::strtod(p, &end); if (end == p || end > e) return false; p = end; o = std::isfinite(v) ? Json(v) : Json(); return true;
	}
	static void quote(std::string& o, const std::string& s) { o += '"'; for (const char c : s) { if (c == '"' || c == '\\') { o += '\\'; o += c; } else if (c == '\n') o += "\\n"; else if (c == '\r') o += "\\r"; else if (c == '\t') o += "\\t"; else if (static_cast<unsigned char>(c) < 0x20) { char b[8]; std::snprintf(b, sizeof b, "\\u%04x", c); o += b; } else o += c; } o += '"'; }
	void write(std::string& o) const {
		switch (type_) {
		case Type::Null: o += "null"; break; case Type::Bool: o += num_ != 0 ? "true" : "false"; break; case Type::String: quote(o, str_); break;
		case Type::Number: { if (!std::isfinite(num_)) { o += "null"; break; } char b[40]; if (num_ == std::floor(num_) && std::fabs(num_) < 9e15) std::snprintf(b, sizeof b, "%.0f", num_); else std::snprintf(b, sizeof b, "%.17g", num_); o += b; break; }
		case Type::Array: { o += '['; for (size_t i = 0; i < arr_.size(); ++i) { if (i) o += ','; arr_[i].write(o); } o += ']'; break; }
		case Type::Object: { o += '{'; for (size_t i = 0; i < obj_.size(); ++i) { if (i) o += ','; quote(o, obj_[i].first); o += ':'; obj_[i].second.write(o); } o += '}'; break; }
		}
	}
	Type type_ = Type::Null; double num_ = 0; std::string str_; std::vector<Json> arr_; std::vector<Member> obj_;
};
} // namespace dz
