"""Symbolic calculus solver powered by SymPy.

Supports indefinite/definite integrals, derivatives, and ordinary
differential equations (first/second order, homogeneous and forced).
"""
from sympy import (
    symbols, sympify, integrate, diff, dsolve, Function, Eq, latex, simplify, oo, pi, E
)

x = symbols("x")
y = Function("y")


def _parse(expr: str):
    return sympify(expr, locals={"x": x, "pi": pi, "e": E, "E": E})


def solve(mode: str, expr: str, lower: str = "", upper: str = "") -> dict:
    expr = (expr or "").strip()
    if not expr:
        raise ValueError("Enter an expression first.")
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
        text = expr.replace("y''", "Derivative(y(x), x, 2)").replace("y'", "Derivative(y(x), x)")
        text = re.sub(r"(?<![A-Za-z(])y(?!\s*\()", "y(x)", text)
        if "=" in text:
            lhs, rhs = text.split("=", 1)
        else:
            lhs, rhs = text, "0"
        eq = Eq(sympify(lhs, locals={"x": x, "y": y, "pi": pi, "e": E}),
                sympify(rhs, locals={"x": x, "y": y, "pi": pi, "e": E}))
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
    raise ValueError(f"Unknown mode: {mode}")
