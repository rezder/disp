import tkinter as tk
import sys

from disp.guipaths import Paths
from disp.config import Config
from disp.flds import flds as ff


class PathsGui:
    def __init__(self, win):
        self.window = win
        self.window.title("Test paths")
        conf = Config(True)
        self.tPathsJson = conf.pathsGet()
        self.paths = Paths(self.window,
                           self.window,
                           self.logger,
                           self.save)
        self.paths.mainFrame.pack()
        self.paths.show(*self.tPathsJson)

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

    def logger(self, txt):
        print(txt)

    def save(self, path, itemJson):
        isOk = False
        errFlds = [ff.minPer.jId, ff.pathId.jId]
        errTxt = "Bad blod"
        pathJson = None
        return isOk, errFlds, errTxt, pathJson

    def delete(self, path):
        isOk = False
        errTxt = "Bad blod"
        pathJson = None
        return isOk, errTxt, pathJson


def test_paths(tk_root, request):
    gui = PathsGui(tk_root)
    if request.config.getoption("--inspect"):
        gui.start()
    else:
        gui.stop()
