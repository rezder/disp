import tkinter as tk

from disp import guijsontable as gt
from disp.flds import flds as ff
from disp.jdicts import jDicts as jd
from disp.guiflddefs import FldDef
from disp.config import Config
from disp import guiflds
from disp import empty


class gf:
    pathId = FldDef(jd.alarms.getJsoFld(ff.pathId),
                    44, 44, guiflds.FldLabel,
                    isKey=True,
                    isVis=False
                    )

    label = FldDef(ff.label,
                   4, 4, guiflds.FldLabel,
                   linkDef=guiflds.GuiFldLink(ff.label, ff.pathId, False),
                   )

    min = FldDef(jd.alarms.getJsoFld(ff.min),
                 10, 4, guiflds.FldLabel,
                 empty=empty.noNaN,
                 isMan=False
                 )
    val = FldDef(ff.val,
                 10, 4, guiflds.FldLabel,
                 empty=empty.noNaN,
                 isJson=False
                 )
    max = FldDef(jd.alarms.getJsoFld(ff.max),
                 10, 4, guiflds.FldLabel,
                 empty=empty.noNaN,
                 isMan=False)

    dis = FldDef(ff.disable,
                 1, 1, guiflds.FldBool,
                 defaultVal=False,
                 isJson=False)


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

        tabFlds = [gf.pathId, gf.label, gf.min,
                   gf.val, gf.max, gf.dis]

        self.tabTable = gt.Table(self.window,
                                 self.tabFrame,
                                 gf.pathId,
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

