# ∫ Calculus Calculator
Advanced calculator that solves **indefinite & definite integrals, derivatives, limits, Taylor series, and differential equations** with step-by-step guidance.

![UI](screenshot.png)

## Run
```bash
pip install sympy
python3 app.py
# open http://localhost:8765
```
## Examples
- Integral: `x**2 * sin(x)` → `-x**2*cos(x) + 2*x*sin(x) + 2*cos(x) + C`
- Definite: ∫₀^π sin(x) dx = `2`
- ODE: `y' + 2*y = exp(x)` → `y(x) = C1*exp(-2*x) + exp(x)/3`
- ODE: `y'' - y = 0` → `y(x) = C1*exp(-x) + C2*exp(x)`
- Limit: lim(x→0) sin(x)/x = `1`; lim(x→∞) (1+1/x)^x = `E`
- Taylor: exp(x) about 0 → `1 + x + x**2/2 + x**3/6 + x**4/24 + …`

## Tests
```bash
python3 tests/test_solver.py   # 27 solver tests (incl. edge cases: blank
                               # bounds, series-order clamping, y in exp(y))
node tests/test_seasonal.js    # 18 seasonal-theme tests
```
Built by **Isaac Ochagwu Ijachi** — part of the daily GitHub app builds. Roadmap: initial conditions solver, graph plotting, Android (Flutter) port toward Play Store.

## Portfolio
Part of Isaac Ochagwu Ijachi's daily app builds (Dec 2026): Python/SymPy solver, polished web UI, offline Android APK with embedded JS solver, automated tests.

## Version 1.1 — Christmas seasonal theme

A festive Christmas theme (seasonal banner with countdown, holiday colours
and gentle falling snow) appears automatically from **1 to 27 December** and
switches itself off on **28 December** — same shared `seasonal.js` on
Android and Windows, respecting reduced-motion settings. Core behaviour is
unchanged. Version notes: "New in version 1.1: a festive Christmas theme with a seasonal banner, holiday colours and gentle falling snow from 1 to 27 December. It switches off automatically on 28 December. Everything else works exactly as before."
