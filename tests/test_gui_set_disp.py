import tkinter as tk

from disp.guisettings import Sett
from disp.guidispconf import Disp
from disp.jsoflds import ErrPtr
from disp.guisettings import confgf
from disp.config import Config


class Gui:

    def __init__(self, tk_win):
        self.conff = Config()
        self.window = tk_win
        self.window.title("Test Gui")
        self.mainFrame = tk.Frame(self.window)
        self.mainFrame.pack()
        self.setFram = tk.Frame(self.mainFrame)
        self.setFram.pack()
        self.dispFrame = tk.Frame(self.mainFrame)
        self.dispFrame.pack()
        self.settGui = Sett(self.window, self.setFram, self.saveFn)
        self.settGui.mainFrame.pack()
        self.data1 = {confgf.broadCP.fld.jId: 9090,
                      confgf.interface.fld.jId: "wpsidsfhg",
                      confgf.dissub.fld.jId: True}
        self.data2 = {confgf.broadCP.fld.jId: 90,
                      confgf.interface.fld.jId: "wps",
                      confgf.dissub.fld.jId: False}
        self.settGui.show(self.data1)
        self.dispGui = Disp(self.window, self.dispFrame,
                            self.logger,
                            self.dispSaveFn,
                            9090,
                            self.dispValidateFn)
        self.dispGui.mainFrame.pack()
        disps, macs, views, paths = self.getdispdata()
        self.dispGui.show(disps, macs, views, paths)

    def getdispdata(self) -> tuple[dict, dict, dict, dict]:

        disps, macs, views, paths = self.conff.dispsGet()
        return disps, macs, views, paths

    def logger(self, txt: str):
        print(txt)

    def validateFn(self) -> tuple[str, list[ErrPtr]]:
        txt = ""
        errPtrs = list()
        return txt, errPtrs

    def saveFn(self) -> dict:
        res = self.data2
        return res

    def dispSaveFn(self) -> dict:
        res = dict()
        return res

    def dispValidateFn(self) -> tuple[str, list[ErrPtr]]:
        txt = ""
        errPtrs = list()
        return txt, errPtrs

    def stop(self):
        self.window.withdraw()
        for w in self.window.winfo_children():
            w.destroy()
        for seq in self.window.bind():
            self.window.unbind(seq)

    def start(self):
        try:
            self.window.deiconify()
            self.window.focus_force()
            self.window.mainloop()
        finally:
            self.stop()


def test_gui_sett_disp(tk_root, request):
    gui = Gui(tk_root)
    if request.config.getoption("--inspect"):
        gui.start()
    else:
        gui.stop()
