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

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("All tests passed.")
