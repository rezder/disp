import tkinter as tk
from tkinter import messagebox

from disp import guiflds as gf
from disp.flds import flds as ff
from disp.fldsdicts import jDicts as jd
from disp.guiflddefs import FldDef


class confgf:
    interface = FldDef(jd.conf.getJsoFld(ff.interface),
                       10,
                       4,
                       gf.FldEntry,
                       )
    broadCP = FldDef(jd.conf.getJsoFld(ff.broadCP),
                     10,
                     4,
                     gf.FldEntry,
                     )
    dissub = FldDef(jd.conf.getJsoFld(ff.dissub),
                    10,
                    4,
                    gf.FldEntry,
                    )


class Sett:
    def __init__(self,
                 parentWin: tk.Toplevel,
                 parent: tk.Frame,
                 saveFn
                 ):
        self.subUpdList = list()
        self.parentWin = parentWin
        self.parent = parent
        self.confSaveFn = saveFn
        self.oldJsoObj = None
        self.mainFrame = tk.Frame(self.parent)
        self.fldsFrame = tk.Frame(self.mainFrame)
        self.fldsFrame.pack()
        self.buttFrame = tk.Frame(self.mainFrame)
        self.buttFrame.pack()
        self.saveButt = tk.Button(self.buttFrame,
                                  text="Save",
                                  command=self.save)
        self.saveButt.pack(side=tk.LEFT)

        self.reloadButt = tk.Button(self.buttFrame,
                                    text="Reload",
                                    command=self.reload)

        self.reloadButt.pack(side=tk.LEFT)

        self.guiflds: dict[str, gf.GuiFld] = dict()
        jId = confgf.interface.fld.jId
        self.guiflds[jId] = confgf.interface.createFld(self.fldsFrame)
        jId = confgf.broadCP.fld.jId
        self.guiflds[jId] = confgf.broadCP.createFld(self.fldsFrame)
        jId = confgf.dissub.fld.jId
        self.guiflds[jId] = confgf.dissub.createFld(self.fldsFrame)
        for fld in self.guiflds.values():
            fld.mainFrame.pack(anchor=tk.W, fill="x")

    def show(self, jsonObj: dict):
        self.oldJsoObj = jsonObj
        for guifld in self.guiflds.values():
            guifld.show(jsonObj[guifld.id])

    def save(self):
        isOk = True
        for guifld in self.guiflds.values():
            isOk = isOk and guifld.validate()
        if isOk:
            jsoObj = dict()
            for guifld in self.guiflds.values():
                jsoObj[guifld.fld.jId] = guifld.get()
            errTxt, errPtrs = self.confSaveFn(jsoObj)
            if len(errPtrs) != 0:
                messagebox.showerror("Error", errTxt, parent=self.parentWin)
            else:
                self.show(jsoObj)
                self.execUdp(dict(jsoObj))

    def reload(self):
        self.show(self.oldJsoObj)

    def subScribeUpd(self, fn):
        self.subUpdList.append(fn)

    def execUdp(self, settObj: dict):
        for f in self.subUpdList:
            f(settObj)
