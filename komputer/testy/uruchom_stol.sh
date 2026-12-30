#!/bin/sh
# Kompiluje rdzeń stołu bez ostrzeżeń i puszcza gracza bez ekranu przez wszystkie przedmioty (2 procesy), potem kilka z sanitizerami. DZ_TMP: katalog na pliki pośrednie
set -e
cd "$(dirname "$0")/.."; T="${DZ_TMP:-${TMPDIR:-/tmp}/dz-stol}"; mkdir -p "$T"; R=Unreal/Source/DzCore
F="DzMask DzGesture DzBench DzMechanizm DzStation DzData DzGame"; W="-std=c++20 -Wall -Wextra -Wshadow -Werror -fno-exceptions -fno-rtti -I$R/Public"
S="-fsanitize=address,undefined,float-cast-overflow -fno-sanitize-recover=all"
CXX=clang++; echo 'int main(){}' > "$T/proba.cpp"; if ! clang++ $S "$T/proba.cpp" -o "$T/proba" 2>/dev/null; then CXX=g++; fi # nie każdy clang ma biblioteki sanitizerów
# buduj <katalog> <kompilator> <flagi>: tylko zmienione pliki, dwa procesy naraz
buduj() {
	d="$T/$1"; mkdir -p "$d"; k="$2"; shift 2; o=""; n=0; P=""
	for f in $F stol; do
		c="$R/Private/$f.cpp"; [ "$f" = stol ] && c="testy/stol.cpp"; o="$o $d/$f.o"
		if [ -f "$d/$f.o" ] && [ -z "$(find "$c" "$R/Public" "$R/Private" -name '*.h' -newer "$d/$f.o" -print -quit)" ] && [ ! "$c" -nt "$d/$f.o" ]; then continue; fi
		$k $W "$@" -c "$c" -o "$d/$f.o" & P="$P $!"; n=$((n + 1)); if [ $((n % 2)) = 0 ]; then for p in $P; do wait "$p"; done; P=""; fi
	done
	for p in $P; do wait "$p"; done; $k "$@" $o -o "$d/stol"
}
buduj zwykly clang++ -O2
"$T/zwykly/stol" dane 0 2 "$@" & A=$!; if [ $# = 0 ]; then "$T/zwykly/stol" dane 1 2 & B=$!; fi
wait $A; [ -z "$B" ] || wait $B
[ $# = 0 ] || exit 0
buduj sanit $CXX -O1 -g1 $S
"$T/sanit/stol" dane 0 1 zegarek katana & A=$!; "$T/sanit/stol" dane 0 1 radio klodka & B=$!; wait $A; wait $B
