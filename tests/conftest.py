import tkinter as tk
import pytest
import json


def pytest_addoption(parser):
    parser.addoption(
        "--inspect",
        action="store_true",
        default=False,
        help="Show the tk GUI after each tests for manual inspection"
        )


@pytest.fixture(scope="session")
def tk_root():
    root = tk.Tk()
    root.withdraw()
    root.protocol("WM_DELETE_WINDOW", root.quit)

    yield root

    root.destroy()


@pytest.fixture(scope="session")
def fix_jso():
    name = ("/home/rho/Python/arduino/uv/havsmolf/disp/"
            "tests/data/test_jso_fix.json")

    with open(name, "r") as f:
        jso = json.load(f)
    yield jso


@pytest.fixture
def tk_window(tk_root, request):
    tk_root.title("Test")

    yield tk_root

    if request.config.getoption("--inspect"):
        tk_root.deiconify()
        tk_root.focus_force()
        tk_root.mainloop()
        tk_root.withdraw()
    for w in tk_root.winfo_children():
        w.destroy()
    for seq in tk_root.bind():
        tk_root.unbind(seq)
