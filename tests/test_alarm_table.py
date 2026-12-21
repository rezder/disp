import tkinter as tk

from disp import guijsontable as gt
from disp.flds import flds as ff
from disp.config import Config
from disp.guialarms import alarmssgf


class AlarmTable:

    def __init__(self, window):
        self.window = window
        self.window.title("Test server alarm table")
        self.window.withdraw()
        self.conf = Config(isDefault=True)
        pathsJson, alarmsJson, bigsJson, = self.conf.pathsGet()
        self.pathsJson = pathsJson
        self.alarmsJson = alarmsJson
        self.bigsJson = bigsJson
        self.jsonObj = pathsJson
        self.tabFrame = tk.Frame(self.window)
        self.tabFrame.pack()
        self.cbLast = False

        tabFlds = [alarmssgf.pathId, alarmssgf.label, alarmssgf.min,
                   alarmssgf.val, alarmssgf.dpUnit, alarmssgf.max,
                   alarmssgf.dis]

        self.tabTable = gt.Table(self.window,
                                 self.tabFrame,
                                 alarmssgf.pathId,
                                 tabFlds,
                                 postChgCb=self.cb)
        self.tabTable.mainFrame.pack()

        fldsJson = {ff.pathId.jId: self.pathsJson}
        self.tabTable.setTabFldsJson(fldsJson)
        self.tabTable.show(self.alarmsJson)

    def cb(self, pathId, fld):
        if fld is ff.disable:
            b = self.tabTable.getFldVal(fld, pathId)
            assert self.cbLast != b
            self.cbLast = b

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


def test_alarm_table(tk_root, request):
    dp = AlarmTable(tk_root)
    key = "environment.depth.belowTransducer"
    v = dp.tabTable.getFldVal(ff.label, key)
    assert v == "DBT"
    if request.config.getoption("--inspect"):
        dp.start()
    else:
        dp.stop()
