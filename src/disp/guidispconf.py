import tkinter as tk
from tkinter import messagebox

from disp import guiflds as tkf
from disp.fldsdicts import jDicts as jd
from disp.guijsontable import Table
from disp.jso import jsoOuterJoin, jsoOuterJsonSplit
from disp.gui import BORDER_COLOR, BORDER_WIDTH
from disp import guimenu
from disp import guiserial

from disp.guiflddefs import FldDef
from disp.flds import flds as ff
from disp.fld import Fld


class dispsgf:
    dispId = FldDef(jd.displays.getJsoFld(ff.dispId),
                    10,
                    10,
                    tkf.FldLabel
                    )
    view = FldDef(jd.displays.getJsoFld(ff.view),
                  10,
                  10,
                  tkf.FldOpt,
                  defaultVal="None")


class viewsgf:

    viewId = FldDef(jd.views.getJsoFld(ff.viewId),
                    10,
                    10,
                    tkf.FldLabel
                    )
    curViewId = FldDef(ff.viewId,
                       10,
                       10,
                       tkf.FldEntry
                       )
    subFld = Fld(jd.poss.jId,
                 jd.poss.header,
                 jd.poss.shortHeader,
                 dict
                 )

    poss = FldDef(subFld,
                  10,
                  4,
                  tkf.FldLabel,
                  isVis=False,
                  defaultVal={}
                  )


class macsgf:

    dispId = FldDef(jd.macs.getJsoFld(ff.dispId),
                    10,
                    10,
                    tkf.FldLabel,
                    foreignTab=jd.displays
                    )

    addr = FldDef(jd.macs.getJsoFld(ff.addr),
                  15,
                  15,
                  tkf.FldLabel)

    dis = FldDef(jd.macs.getJsoFld(ff.disable),
                 10,
                 4,
                 tkf.FldBool,
                 defaultVal=False)


class possgf:
    pathId = FldDef(jd.poss.getJsoFld(ff.pathId),
                    44,
                    44,
                    tkf.FldOpt,
                    defaultVal="environment.depth.belowTransducer"
                    )
    pos = FldDef(jd.poss.getJsoFld(ff.pos),
                 10,
                 4,
                 tkf.FldEntry,
                 )


class Disp:
    def __init__(self,
                 parentWin: tk.Toplevel,
                 parent: tk.Frame,
                 logger,
                 saveFn,
                 subPort: int
                 ):
        self.parentWin = parentWin
        self.parent = parent
        self.logger = logger
        self.confSaveFn = saveFn
        self.oldDisps = None
        self.oldMacs = None
        self.oldViews = None
        self.paths = None
        self.subPort = subPort
        self.macsDefaults = {macsgf.addr.fld.jId: "",
                             macsgf.dis.fld.jId: False}
        self.mainFrame = tk.Frame(self.parent)
        topFrame = tk.Frame(self.mainFrame,
                            highlightthickness=BORDER_WIDTH,
                            highlightbackground=BORDER_COLOR)
        topFrame.pack(expand=True, fill="x")
        title = tk.Label(topFrame, text=jd.poss.header)
        title.pack()
        tabsFrame = tk.Frame(topFrame)
        tabsFrame.pack(expand=True, fill="x")
        viewsFlds = [viewsgf.viewId, viewsgf.poss]
        self.viewTab = Table(self.parentWin,
                             tabsFrame,
                             viewsgf.viewId,
                             viewsFlds,
                             isPopUp=False)
        self.viewTab.bindAllVisFields("<ButtonRelease-1>", self.viewClick)
        self.viewTab.mainFrame.pack(side=tk.LEFT, anchor=tk.N)
        possFrame = tk.Frame(tabsFrame,
                             highlightthickness=BORDER_WIDTH,
                             highlightbackground=BORDER_COLOR)
        possFrame.pack(side=tk.LEFT,
                       anchor=tk.N,
                       expand=True,
                       fill="x",
                       padx=(10, 10))
        self.curViewKey = None
        self.curViewIdGf = viewsgf.curViewId.createFld(possFrame, noCap=True)
        self.curViewIdGf.mainFrame.pack()
        possFlds = [possgf.pathId, possgf.pos]
        self.possTab = Table(self.parentWin, possFrame, possgf.pos, possFlds)
        self.possTab.mainFrame.pack()
        butFrame = tk.Frame(tabsFrame)
        butFrame.pack(side=tk.LEFT, anchor=tk.N)
        newButt = tk.Button(butFrame,
                            text="New",
                            command=self.posNew)
        newButt.pack()
        delButt = tk.Button(butFrame,
                            text="Delete",
                            command=self.posDel)
        delButt.pack()

        centFrame = tk.Frame(self.mainFrame)
        centFrame.pack(pady=(10, 10))
        saveButt = tk.Button(centFrame,
                             text="Save",
                             command=self.save)
        saveButt.pack(side=tk.LEFT)

        reloadButt = tk.Button(centFrame,
                               text="Reload",
                               command=self.reload)

        reloadButt.pack(side=tk.LEFT)
        bottomFrame = tk.Frame(self.mainFrame,
                               highlightthickness=BORDER_WIDTH,
                               highlightbackground=BORDER_COLOR
                               )
        bottomFrame.pack()
        title = tk.Label(bottomFrame, text=jd.displays.header)
        title.pack()
        dispFldDefs = [dispsgf.dispId, dispsgf.view,
                       macsgf.addr, macsgf.dis]

        self.dispTab = Table(self.parentWin,
                             bottomFrame,
                             dispsgf.dispId,
                             dispFldDefs)
        self.dispTab.popUpMenuDisableItem("New Row")
        self.dispTab.popUpMenuDisableItem("Copy Row")
        self.dispTab.popUpMenuDisableItem("Paste Row")

        self.dispTab.mainFrame.pack()
        menus = createMenu(self.parentWin)
        self.udpFram, self.udpWin, self.bleFrame, self.bleWin = menus
        self.bleGui = guiserial.Ble(self.bleWin,
                                    self.bleFrame,
                                    self.bleDispUpd,
                                    self.logger,
                                    self.valNewBleId)
        self.udpGui = guiserial.Udp(self.udpWin,
                                    self.udpFram,
                                    self.udpDispUpd,
                                    self.logger,
                                    self.valNewUdpId)
        self.udpGui.mainFrame.pack()
        self.udpGui.show(self.subPort)
        self.bleGui.mainFrame.pack()
        self.bleGui.show()

    def settingsUpd(self, settJso: dict):
        self.udpGui.settingsUpd(settJso)

    def valNewUdpId(self, newId) -> tuple[bool, str]:
        isOk = True
        errMsg = None
        if newId == "":
            isOk = False
            errMsg = "Display id is empty"
        else:
            for key in self.dispTab.getAllKeys():
                id = self.dispTab.getFldVal(dispsgf.dispId.fld, key)
                if id == newId:
                    addr = self.dispTab.getFldVal(macsgf.addr.fld, key)
                    if addr is not None:
                        isOk = False
                        errMsg = "Display: {} is an Ble display".format(newId)
                    break
        return isOk, errMsg

    def udpDispUpd(self, newId: str):
        isNew = True
        for key in self.dispTab.getAllKeys():
            id = self.dispTab.getFldVal(dispsgf.dispId.fld, key)
            if id == newId:
                isNew = False
                break
        if isNew:
            key = self.dispTab.addNewRowWithKey()
            self.dispTab.setFldVal(dispsgf.dispId.fld, key, newId)

    def valNewBleId(self, newId) -> tuple[bool, str]:
        isOk = True
        errMsg = None
        if newId == "":
            isOk = False
            errMsg = "Display id is empty"
        else:
            for key in self.dispTab.getAllKeys():
                id = self.dispTab.getFldVal(dispsgf.dispId.fld, key)
                if id == newId:
                    addr = self.dispTab.getFldVal(macsgf.addr.fld, key)
                    if addr is None:
                        isOk = False
                        errMsg = "Display: {} is an Udp display".format(newId)
                    break
        return isOk, errMsg

    def bleDispUpd(self, newId: str, newAddr: str):
        idKey = None
        addrKey = None
        for key in self.dispTab.getAllKeys():
            id = self.dispTab.getFldVal(dispsgf.dispId.fld, key)
            addr = self.dispTab.getFldVal(macsgf.addr.fld, key)
            if id == newId:
                idKey = key
            if addr == newAddr:
                addrKey = key
        if idKey is None and addrKey is None:
            key = self.dispTab.addNewRowWithKey()
            self.dispTab.setFldVal(dispsgf.dispId.fld, key, newId)
            self.dispTab.setFldVal(macsgf.addr.fld, key, newAddr)
        else:
            if idKey is not None and addrKey is None:
                self.dispTab.setFldVal(macsgf.addr.fld, idKey, newAddr)
            elif addrKey is not None and idKey is None:
                self.dispTab.setFldVal(dispsgf.dispId.fld, addrKey, newId)
            elif addrKey != idKey:
                errTxt = "Display id allready exist with different mac address"
                self.handleErrMsg(self.bleWin, errTxt)

    def handleErrMsg(self, win, errTxt: str):
        messagebox.showerror("Error", errTxt, parent=win)

    def show(self,
             disps: dict,
             macs: dict,
             views: dict,
             paths: dict):
        self.oldDisps = disps
        self.oldMacs = macs
        self.oldViews = views
        self.paths = paths
        self.viewTab.show(views)
        curViewKey = self.curViewKey
        self.curViewKey = None
        self.curViewIdGf.clear()
        self.possTab.removeRows()
        jId = possgf.pathId.fld.jId
        fldsJson = {jId: self.paths}
        self.possTab.setTabFldsJson(fldsJson)
        if curViewKey not in views.keys():
            if len(views) != 0:
                curViewKey = next(iter(views.keys()))
            else:
                curViewKey = None
        self.switchView(curViewKey)
        jId = dispsgf.view.fld.jId
        fldsJson = {jId: views}
        self.dispTab.setTabFldsJson(fldsJson)
        if len(disps) != 0:
            tab = jsoOuterJoin(disps, macs, self.macsDefaults)
            self.dispTab.show(tab)
        else:
            self.dispTab.removeRows()

    def switchView(self, newKey, isForce=False):
        if newKey != self.curViewKey or isForce:
            if self.curViewKey is not None:
                self.viewTab.setFldVal(viewsgf.viewId.fld,
                                       self.curViewKey,
                                       self.curViewIdGf.get())
                poss, _, _, _ = self.possTab.get()
                self.viewTab.setFldVal(viewsgf.poss.fld,
                                       self.curViewKey,
                                       poss)
            self.curViewKey = newKey
            if newKey is None:
                self.curViewIdGf.clear()
                self.possTab.removeRows()
            else:
                newViewId = self.viewTab.getFldVal(viewsgf.viewId.fld, newKey)
                newPoss = self.viewTab.getFldVal(viewsgf.poss.fld, newKey)
                self.curViewIdGf.show(newViewId)
                self.possTab.show(newPoss)

    def viewClick(self, key, fld, event):
        self.switchView(key)

    def pathsChg(self,
                 paths: dict,
                 alarms: dict,
                 bigs: dict):
        jId = possgf.pathId.fld.jId
        fldsJson = {jId: self.paths}
        self.possTab.setTabFldsJson(fldsJson)

    def save(self):
        isOk = True
        isOk = isOk and self.dispTab.validate()
        isOk = isOk and self.viewTab.validate()
        if isOk:
            curKey = self.curViewKey
            for key in self.viewTab.getAllKeys():
                self.switchView(key, True)
                isOk = isOk and self.possTab.validate()
                if not isOk:
                    break
            if isOk:
                self.switchView(curKey)
        if isOk:
            tab = self.dispTab.get()[0]
            disps, macs = jsoOuterJsonSplit(tab, self.macsDefaults)
            # TODO i believe key change is possible
            # but will never succed as disp is not changed
            # change when row is put back with new key
            views = self.viewTab.get()[0]
            errTxt, errPtrs = self.confSaveFn(disps, macs, views)
            if len(errPtrs) != 0:
                self.handleErrMsg(self.parentWin, errTxt)
            else:
                self.show(disps, macs, views, self.paths)

    def reload(self):
        self.show(self.oldDisps, self.oldMacs, self.oldViews, self.paths)

    def posDel(self):
        if self.curViewKey is not None:
            key = self.curViewKey

            self.curViewKey = None
            self.curViewIdGf.clear()
            self.possTab.removeRows()

            self.viewTab.deleteRow(key)
            keys = self.viewTab.getAllKeys()
            if len(keys) != 0:
                self.switchView(keys[0])

    def posNew(self):
        key = self.viewTab.addNewRowWithKey()
        self.switchView(key)


def createMenu(win: tk.Toplevel) -> tuple[tk.Frame,
                                          tk.Toplevel,
                                          tk.Frame,
                                          tk.Toplevel]:
    menuBar = tk.Menu(win, tearoff=0)
    menuRegistor = tk.Menu(menuBar, tearoff=0)
    udpFrame, udpWin = guimenu.addWinMenuItem(win,
                                              menuRegistor,
                                              "Udp Display Registor",
                                              titleMenu="Udp")
    bleFrame, bleWin = guimenu.addWinMenuItem(win,
                                              menuRegistor,
                                              "Ble Display Registor",
                                              "Ble")
    menuBar.add_cascade(label="Registor Display",
                        menu=menuRegistor,
                        background="grey26")
    win.config(menu=menuBar)
    return udpFrame, udpWin, bleFrame, bleWin
