import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from solver import solve

def test_indefinite():
    r = solve("integral", "x**2")
    assert "x**3/3" in r["result"] and r["check"] == "0"

def test_definite_sin():
    r = solve("definite", "sin(x)", "0", "pi")
    assert r["result"] == "2"

def test_derivative():
    r = solve("derivative", "x**3 + 2*x")
    assert "3*x**2 + 2" in r["result"]

def test_ode_first_order():
    r = solve("ode", "y' + 2*y = exp(x)")
    assert "exp(x)/3" in r["result"]

def test_ode_second_order():
    r = solve("ode", "y'' - y = 0")
    assert "C1" in r["result"] and "C2" in r["result"]

def test_limit_sin_over_x():
    assert solve("limit", "sin(x)/x", "0")["result"] == "1"

def test_limit_at_infinity():
    assert solve("limit", "(1+1/x)**x", "oo")["result"] == "E"

def test_series_exp():
    r = solve("series", "exp(x)", "0", "5")
    assert "x**4/24" in r["result"] and "x**3/6" in r["result"]

# --- Edge cases (added 23 Dec 2026) ---

def _raises(exc, *args):
    try:
        solve(*args)
    except exc:
        return
    raise AssertionError(f"solve{args} did not raise {exc.__name__}")

def test_empty_expression_rejected():
    _raises(ValueError, "integral", "")
    _raises(ValueError, "integral", "   ")

def test_unknown_mode_rejected():
    _raises(ValueError, "unknown", "x")

def test_derivative_of_constant_is_zero():
    assert solve("derivative", "5")["result"] == "0"

def test_integral_reciprocal():
    r = solve("integral", "1/x")
    assert r["result"] == "log(x) + C" and r["check"] == "0"

def test_definite_equal_bounds_is_zero():
    assert solve("definite", "x", "1", "1")["result"] == "0"

def test_definite_reversed_bounds_negates():
    assert solve("definite", "x", "1", "0")["result"] == "-1/2"

def test_definite_improper_integral():
    assert solve("definite", "1/x**2", "1", "oo")["result"] == "1"

def test_definite_blank_bounds_default_to_0_and_1():
    # Whitespace bounds used to crash the parser instead of defaulting.
    assert solve("definite", "x", " ", " ")["result"] == "1/2"

def test_limit_at_negative_infinity():
    assert solve("limit", "exp(x)", "-oo")["result"] == "0"

def test_limit_blank_point_defaults_to_0():
    assert solve("limit", "sin(x)/x", " ")["result"] == "1"

def test_series_order_clamped_high():
    r = solve("series", "exp(x)", "0", "100")
    assert "x**11/39916800" in r["result"] and "x**12" not in r["result"]

def test_series_order_clamped_low():
    assert solve("series", "exp(x)", "0", "1")["result"] == "x + 1"

def test_series_invalid_order_defaults():
    # "inf" used to raise an uncaught OverflowError.
    for bad in ("abc", "inf", "nan", " "):
        assert "x**5/120" in solve("series", "exp(x)", "0", bad)["result"]

def test_ode_without_equals_sign():
    assert "C1*exp(x)" in solve("ode", "y' - y")["result"]

def test_ode_y_inside_function():
    # Regression: exp(y) was not rewritten to exp(y(x)), so this silently
    # returned the wrong answer Eq(y(x), C1 - x).
    r = solve("ode", "y' + exp(y) = 0")
    assert "log(1/(C1 + x))" in r["result"]

def test_ode_parenthesised_y():
    assert "C1*exp(-x)" in solve("ode", "y' + (y) = 0")["result"]

def test_uppercase_x_is_the_variable():
    # Regression: X parsed as a separate symbol, so d/dX silently gave 0
    # and integrating X**2 gave X**2*x instead of x**3/3.
    assert solve("derivative", "X**2")["result"] == "2*x"
    assert solve("integral", "X**2")["result"] == "x**3/3 + C"

def test_implicit_multiplication():
    # The way people type: 2x, 3(x+1), 2 sin(x) used to be parse errors.
    assert solve("derivative", "2x")["result"] == "2"
    assert solve("derivative", "3(x+1)")["result"] == "3"
    assert solve("integral", "2x")["result"] == "x**2 + C"
    assert "2*cos(x)" in solve("derivative", "2 sin(x)")["result"]

def test_mode_case_and_whitespace_tolerated():
    assert solve(" Derivative ", "x**2")["result"] == "2*x"
    assert solve("INTEGRAL", "x")["result"] == "x**2/2 + C"

def test_inf_spellings_mean_infinity():
    # Regression: "inf"/"infinity" parsed as i*n*f (implicit multiplication),
    # so these silently returned nonsense instead of the limit/integral.
    assert solve("limit", "1/x", "inf")["result"] == "0"
    assert solve("limit", "exp(x)", "-inf")["result"] == "0"
    assert solve("limit", "sin(x)/x", "infinity")["result"] == "0"
    assert solve("definite", "exp(-x)", "0", "inf")["result"] == "1"
    assert solve("definite", "exp(-x)", "0", "infinity")["result"] == "1"

def test_unicode_math_input():
    # Regression (26 Dec 2026): x² was a parse error; π, × and − silently
    # parsed as separate symbols, so d/dx of 2×x gave 2*× instead of 2.
    assert solve("derivative", "x²")["result"] == "2*x"
    assert solve("derivative", "x⁻¹")["result"] == "-1/x**2"
    assert solve("derivative", "2×x")["result"] == "2"
    assert solve("derivative", "−x")["result"] == "-1"
    assert solve("integral", "π*x")["result"] == "pi*x**2/2 + C"
    assert solve("derivative", "x÷2")["result"] == "1/2"
    assert "C1*exp(-x)" in solve("ode", "y' + y = 0")["result"]
    assert "C1*exp(2*x)" in solve("ode", "y' − 2×y = 0")["result"]

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("All tests passed.")
