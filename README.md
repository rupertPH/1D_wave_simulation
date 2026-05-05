# Wave Solver (C + Python) PL

Projekt zawiera numeryczną symulację propagacji fali 1D (równanie falowe) z możliwością:
- animacji propagacji
- analizy energii
- skanowania rezonansowego (wymuszenie harmoniczne)

Biblioteka w C jest używana w Pythonie przez ctypes.

---

## Kompilacja

Zbudowanie biblioteki:

make

Powstaje:
- solver/solver_lib.so

---

## Uruchamianie

Symulacja fali (animacja):

make simulate_wave

Skan rezonansowy:

make resonance_scan

---

## Struktura

solver/
  solver.c

run/
  simulate_wave.py
  resonance_scan.py

---

## Wymagania

- gcc (C23)
- Python 3
- numpy
- matplotlib

---

## Czyszczenie

make clean

---

## Uwagi

- Kompilacja używa flag:
  - -O2 (optymalizacja)
  - -g (debug)
  - -fPIC (biblioteka współdzielona)
- Biblioteka budowana jako .so (Linux/macOS przez ctypes)
- Struktura WaveState w Pythonie musi być identyczna jak w C
- Błędy pamięci (segfault) najczęściej wynikają z:
  - niezgodności structów
  - złego rozmiaru tablic (Nt_sampled)
  - wyjścia poza zakres (out-of-bounds)

---

## Ręczna kompilacja (Linux/macOS)

gcc -shared -fPIC -O2 solver/solver.c -o solver/solver_lib.so


------------------------------------------------------------


# Wave Solver (C + Python) ENG

The project implements a numerical solver for 1D wave propagation (wave equation) with:
- animation of wave propagation
- energy analysis
- resonance scanning (harmonic forcing)

The C library is used in Python via ctypes.

---

## Compilation

Build the library:

make

This generates:
- solver/solver_lib.so

---

## Running

Wave simulation (animation):

make simulate_wave

Resonance scan:

make resonance_scan

---

## Structure

solver/
  solver.c

run/
  simulate_wave.py
  resonance_scan.py

---

## Requirements

- gcc (C23)
- Python 3
- numpy
- matplotlib

---

## Cleaning

make clean

---

## Notes

- Compilation uses:
  - -O2 (optimization)
  - -g (debug symbols)
  - -fPIC (shared library)
- Library is built as .so (Linux/macOS via ctypes)
- WaveState struct in Python must exactly match the C struct
- Most segfaults come from:
  - struct mismatches
  - incorrect array sizes (Nt_sampled)
  - out-of-bounds memory access

---

## Manual Compilation (Linux/macOS)

gcc -shared -fPIC -O2 solver/solver.c -o solver/solver_lib.so