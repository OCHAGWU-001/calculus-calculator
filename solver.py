"""Symbolic calculus solver powered by SymPy.

Supports indefinite/definite integrals, derivatives, limits, Taylor
series, and ordinary
differential equations (first/second order, homogeneous and forced).
"""
from sympy import (
    symbols, sympify, integrate, diff, dsolve, Function, Eq, latex, simplify, oo, pi, E, limit, series
)
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations, implicit_multiplication_application, convert_xor,
)

x = symbols("x")
y = Function("y")
_TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application, convert_xor)


_SUPERSCRIPTS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")


def _normalize(expr: str) -> str:
    # Unicode typed/pasted from notes and web pages: x² used to be a parse
    # error, while π, × and − silently parsed as separate symbols, giving
    # wrong answers (d/dx of 2×x returned 2*× instead of 2).
    import re
    expr = (expr.replace("−", "-").replace("×", "*")
            .replace("÷", "/").replace("π", "pi"))
    return re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+",
                  lambda m: f"**({m.group().translate(_SUPERSCRIPTS)})", expr)


def _parse(expr: str):
    # Accept the way people actually type: uppercase X for the variable
    # (it used to parse as a separate symbol, so d/dX silently gave 0),
    # implicit multiplication (2x, 3(x+1), 2 sin(x)) and ^ for powers.
    # "inf"/"infinity" must map to oo too: unmapped, implicit multiplication
    # split them into i*n*f, so limit 1/x at "inf" silently gave 1/(f*i*n).
    return parse_expr(_normalize(expr),
                      local_dict={"x": x, "X": x, "pi": pi, "e": E, "E": E,
                                  "oo": oo, "inf": oo, "infinity": oo},
                      transformations=_TRANSFORMATIONS)


def solve(mode: str, expr: str, lower: str = "", upper: str = "") -> dict:
    mode = (mode or "").strip().lower()
    expr = (expr or "").strip()
    if not expr:
        raise ValueError("Enter an expression first.")
    # Blank/whitespace bounds fall back to each mode's default below.
    lower = (lower or "").strip()
    upper = (upper or "").strip()
    if mode == "integral":
        f = _parse(expr)
        result = integrate(f, x)
        return {
            "title": "Indefinite integral",
            "input_latex": rf"\int {latex(f)}\,dx",
            "result": f"{result} + C",
            "result_latex": rf"{latex(result)} + C",
            "steps": [
                "Identify the integrand and the variable of integration (x).",
                "Apply standard integration rules (power, trig, exponential, substitution / parts as needed).",
                "Add the constant of integration, C.",
                "Check: differentiating the answer returns the original integrand.",
            ],
            "check": str(simplify(diff(result, x) - f)),
        }
    if mode == "definite":
        f = _parse(expr)
        a, b = _parse(lower or "0"), _parse(upper or "1")
        result = integrate(f, (x, a, b))
        anti = integrate(f, x)
        return {
            "title": "Definite integral",
            "input_latex": rf"\int_{{{latex(a)}}}^{{{latex(b)}}} {latex(f)}\,dx",
            "result": str(simplify(result)),
            "result_latex": latex(simplify(result)),
            "steps": [
                f"Find an antiderivative: F(x) = {anti}.",
                "Apply the Fundamental Theorem of Calculus: F(b) − F(a).",
                f"Evaluate between {a} and {b} and simplify.",
            ],
            "check": f"F(b)-F(a) = {simplify(result)}",
        }
    if mode == "derivative":
        f = _parse(expr)
        result = diff(f, x)
        return {
            "title": "Derivative",
            "input_latex": rf"\frac{{d}}{{dx}}\left({latex(f)}\right)",
            "result": str(simplify(result)),
            "result_latex": latex(simplify(result)),
            "steps": [
                "Differentiate term by term (power, product, quotient and chain rules as needed).",
                "Simplify the result.",
            ],
            "check": "—",
        }
    if mode == "ode":
        # User writes e.g.  y' + 2*y = exp(x)   or   y'' - y = 0
        import re
        text = _normalize(expr).replace("y''", "Derivative(y(x), x, 2)").replace("y'", "Derivative(y(x), x)")
        # Standalone y -> y(x), including inside exp(y)/(y); the lookbehind
        # only excludes y that is part of a longer identifier (e.g. xy).
        text = re.sub(r"(?<![A-Za-z0-9_])y(?!\s*\()", "y(x)", text)
        if "=" in text:
            lhs, rhs = text.split("=", 1)
        else:
            lhs, rhs = text, "0"
        eq = Eq(sympify(lhs, locals={"x": x, "y": y, "pi": pi, "e": E, "oo": oo, "inf": oo}),
                sympify(rhs, locals={"x": x, "y": y, "pi": pi, "e": E, "oo": oo, "inf": oo}))
        sol = dsolve(eq, y(x))
        return {
            "title": "Differential equation",
            "input_latex": latex(eq),
            "result": str(sol),
            "result_latex": latex(sol),
            "steps": [
                "Classify the equation (order, linear/nonlinear, homogeneous/forced).",
                "Solve the homogeneous part, then find a particular solution if forced.",
                "Combine with arbitrary constants C1, C2 (set by initial conditions).",
            ],
            "check": "Substitute back into the original equation to verify.",
        }
    if mode == "limit":
        # lower field carries the point x -> a ("oo" / "-oo" allowed)
        f = _parse(expr)
        a = _parse(lower or "0")
        result = limit(f, x, a)
        return {
            "title": f"Limit as x → {a}",
            "input_latex": rf"\lim_{{x \to {latex(a)}}} {latex(f)}",
            "result": str(simplify(result)),
            "result_latex": latex(simplify(result)),
            "steps": [
                "Try direct substitution first.",
                "If that gives 0/0 or ∞/∞, simplify / factor, or apply L'Hôpital's rule.",
                "For x → ∞, compare the fastest-growing terms.",
            ],
            "check": "—",
        }
    if mode == "series":
        # lower = centre a, upper = number of terms (order)
        f = _parse(expr)
        a = _parse(lower or "0")
        try:
            order = max(2, min(int(float(upper or 6)), 12))
        except (ValueError, OverflowError):  # e.g. "abc", "inf"
            order = 6
        result = series(f, x, a, order).removeO()
        return {
            "title": f"Taylor series about x = {a} (to x^{order - 1})",
            "input_latex": latex(f),
            "result": str(result),
            "result_latex": latex(result),
            "steps": [
                f"Differentiate f repeatedly and evaluate each derivative at x = {a}.",
                "Term k is f⁽ᵏ⁾(a) / k! · (x − a)ᵏ.",
                f"Terms up to order {order - 1} are shown; higher terms are O(x^{order}).",
            ],
            "check": "—",
        }
    raise ValueError(f"Unknown mode: {mode}")
