import tkinter as tk

from disp.guijsontable import Table
from disp.config import Config
from disp.gui import BORDER_COLOR, BORDER_WIDTH
from disp.fld import Fld
from disp.status import AlarmMsg
from disp.fldsdicts import jDicts as jd

from disp.guiflddefs import FldDef
from disp.flds import flds as ff
from disp import guiflds as tkf


class alarmssgf:

    pathId = FldDef(ff.pathId, 44, 44, tkf.FldLabel,
                    isKey=True,
                    isVis=False,
                    foreignTab=jd.paths
                    )

    label = FldDef(ff.label, 4, 4, tkf.FldLabel,
                   linkDef=tkf.GuiFldLink(ff.label, ff.pathId, False),
                   )

    dpUnit = FldDef(ff.dpUnit, 4, 4, tkf.FldLabel,
                    linkDef=tkf.GuiFldLink(ff.dpUnit, ff.pathId, False),
                    )

    min = FldDef(ff.min,
                 10,
                 4,
                 tkf.FldLabel
                 )
    val = FldDef(ff.val,
                 10,
                 4,
                 tkf.FldLabel
                 )
    max = FldDef(ff.max,
                 10,
                 4,
                 tkf.FldLabel
                 )

    dis = FldDef(ff.disable,
                 1,
                 1,
                 tkf.FldBool,
                 defaultVal=False,
                 isJson=False)


class Alarms:
    def __init__(self, parentWin: tk.Toplevel, parent: tk.Frame, disActFn):
        self.disActFn = disActFn
        self.parentWin = parentWin
        self.parent = parent
        self.mainFrame = tk.Frame(self.parent)
        title = tk.Label(self.mainFrame, text=jd.alarms.header)
        title.pack()
        self.bgColor = self.parent.cget("bg")
        tabFlds = [alarmssgf.pathId, alarmssgf.label, alarmssgf.min,
                   alarmssgf.val, alarmssgf.dpUnit, alarmssgf.max,
                   alarmssgf.dis]
        self.tab = Table(self.parentWin,
                         self.mainFrame,
                         alarmssgf.pathId,
                         tabFlds,
                         postChgCb=self.checkMarkCb)
        self.tab.mainFrame.config(highlightbackground=BORDER_COLOR)
        self.tab.mainFrame.config(highlightthickness=BORDER_WIDTH)
        self.tab.mainFrame.pack()

    def checkMarkCb(self, pathId: str, fld: Fld):
        if fld is alarmssgf.dis.fld:
            isDis = self.tab.getFldVal(fld, pathId)
            label = self.tab.getFldVal(alarmssgf.label.fld, pathId)
            self.disActFn(pathId, label, isDis)

    def serverOnOff(self, isOn: bool, rconf: Config):
        if isOn:
            pathsJson, alarmsJson, _ = rconf.pathsGet()

            fldsJson = {alarmssgf.pathId.fld.jId: pathsJson}
            self.tab.setTabFldsJson(fldsJson)
            self.tab.show(alarmsJson)
        else:
            self.tab.removeRows()

    def alarmMsg(self, msgs: list[AlarmMsg]):
        for msg in msgs:
            if msg.isOn:
                self.tab.setFldVal(alarmssgf.val.fld, msg.path, msg.value)
                self.tab.getFld(alarmssgf.val.fld, msg.path).setError(True)
            else:
                self.tab.getFld(alarmssgf.val.fld, msg.path).setError(False)
                self.tab.getFld(alarmssgf.val.fld, msg.path).clear()
