import weakref
import gc
import tkinter as tk
from disp.servergui import GuiDispServer


def test_app_window_no_leaks(tk_root):
    app = GuiDispServer(tk_root)  # on_close=None keeps tk_root alive
    window = app.window

    # Simulate user actions or open sub-components here...
    tk_root.update_idletasks()

    # Run your full shutdown sequence
    app.on_closing()  # blocks until finished
    tk_root.update_idletasks()

    # Grab weakrefs and drop local test variables before asserting
    app_ref = weakref.ref(app)
    win_ref = weakref.ref(window)
    del app, window

    obj = app_ref
    if obj is not None:
        print("\n=== WHO IS HOLDING MainAppWindow? ===")
        for ref in gc.get_referrers(obj):
            # Skip the local 'obj' variable and the frame running this check
            if ref is locals():
                continue
            print("Type:", type(ref), "->", repr(ref)[:200])
    gc.collect()  # run before app_ref to only see real problems
    obj = win_ref()
    if obj is not None:
        print("\n=== WHO IS HOLDING tk.Toplevel? ===")
        for ref in gc.get_referrers(obj):
            # Skip the local 'obj' variable and the frame running this check
            if ref is locals():
                continue
            print("Type:", type(ref), "->", repr(ref)[:200])
            if isinstance(ref, tk.Toplevel):
                print(f"   === WHO IS HOLDING {repr(ref)}? ===")
                for sub_ref in gc.get_referrers(ref):
                    if sub_ref is locals():
                        continue
                    print("   Sub-ref Type:", type(sub_ref), "->", repr(sub_ref)[:200])

    print()
    print()
    if obj is not None:
        seen = {id(obj)}
        stack = [obj]
        print("\n=== NON-WIDGET ROOTS HOLDING THE TREE ===")
        while stack:
            curr = stack.pop()
            for ref in gc.get_referrers(curr):
                if ref is locals() or ref is stack or id(ref) in seen:
                    continue
                seen.add(id(ref))
                if isinstance(ref, tk.BaseWidget):
                    stack.append(ref)
                else:
                    print(f"Held by {type(ref)} -> {repr(ref)[:200]} (via {curr})")

    assert app_ref() is None, "MainAppWindow controller leaked!"
    assert win_ref() is None, "Toplevel wrapper leaked!"
    assert not tk_root.winfo_children(), f"Leaked widgets: {tk_root.winfo_children()}"
    assert not tk_root.tk.splitlist(tk_root.tk.eval("info globals PY_VAR*")), "Leaked Tcl vars!"

