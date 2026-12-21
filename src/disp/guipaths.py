import tkinter as tk
from tkinter import messagebox

from disp import guiflds as gf
from disp.guijsontable import Table
from disp.guiflddefs import FldDef
from disp.guimenu import addWinMenuItem
from disp.fld import Fld
from disp.flds import flds as ff
from disp.fldsdicts import jDicts as jd
from disp import units


class pathsgf:

    pathId = FldDef(jd.paths.getJsoFld(ff.pathId),
                    45,
                    45,
                    gf.FldEntry
                  )
    minPer = FldDef(jd.paths.getJsoFld(ff.minPer),
                    10,
                    5,
                    gf.FldEntry,
                    defaultVal=1000)
    dec = FldDef(jd.paths.getJsoFld(ff.dec),
                 10,
                 3,
                 gf.FldEntry
                 )
    label = FldDef(jd.paths.getJsoFld(ff.label),
                   10,
                   4,
                   gf.FldEntry
                   )
    skUnit = FldDef(jd.paths.getJsoFld(ff.skUnit),
                    4,
                    4,
                    gf.FldOpt,
                    defaultVal=units.m
                    )
    dpUnit = FldDef(jd.paths.getJsoFld(ff.dpUnit),
                    4,
                    4,
                    gf.FldOpt,
                    defaultVal=units.m
                    )
    bufSize = FldDef(jd.paths.getJsoFld(ff.bufSize),
                     10,
                     3,
                     gf.FldEntry,
                     defaultVal=0
                     )
    bufFreq = FldDef(jd.paths.getJsoFld(ff.bufFreq),
                     10,
                     3,
                     gf.FldEntry,
                     defaultVal=0
                     )


class bigsgf:

    pathId = FldDef(jd.bigs.getJsoFld(ff.pathId),
                    45,
                    45,
                    gf.FldEntry,
                    defaultVal="navigation.courseRhumbline.nextPoint.distance"
                    )

    limit = FldDef(jd.bigs.getJsoFld(ff.limit),
                   10,
                   4,
                   gf.FldEntry
                   )
    dpUnit = FldDef(jd.bigs.getJsoFld(ff.dpUnit),
                    4,
                    4,
                    gf.FldOpt,
                    defaultVal=units.m
                    )
    dec = FldDef(jd.bigs.getJsoFld(ff.dec),
                 10,
                 3,
                 gf.FldEntry
                 )


class alarmsgf:

    pathId = FldDef(jd.alarms.getJsoFld(ff.pathId),
                    45,
                    45,
                    gf.FldEntry,
                    defaultVal="navigation.courseRhumbline.nextPoint.distance"
                    )

    min = FldDef(jd.alarms.getJsoFld(ff.min),
                 10,
                 4,
                 gf.FldEntry
                 )
    max = FldDef(jd.alarms.getJsoFld(ff.max),
                 10,
                 4,
                 gf.FldEntry
                 )


class Path:
    def __init__(self,
                 parent: tk.Frame,
                 ):

        self.parent = parent
        self.mainFrame = tk.Frame(self.parent)
        self.mainFrame.columnconfigure(1, weight=1)
        self.mainFrame.columnconfigure(0, weight=1)
        self.flds: dict[str, gf.GuiFld] = dict()
        self.fldDefs: list[FldDef] = list()

        pathTkFld = pathsgf.pathId.createFld(self.mainFrame)
        pathTkFld.mainFrame.grid(row=0, column=0, columnspan=2, sticky="w")
        self.flds[pathTkFld.id] = pathTkFld
        self.fldDefs.append(pathsgf.pathId)

        minPerTkFld = pathsgf.minPer.createFld(self.mainFrame)
        minPerTkFld.mainFrame.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        self.flds[minPerTkFld.id] = minPerTkFld
        self.fldDefs.append(pathsgf.minPer)

        decTkFld = pathsgf.dec.createFld(self.mainFrame)
        decTkFld.mainFrame.grid(row=2, column=0, sticky="ew", padx=(0, 5))
        self.flds[decTkFld.id] = decTkFld
        self.fldDefs.append(pathsgf.dec)

        labelTkFld = pathsgf.label.createFld(self.mainFrame)
        labelTkFld.mainFrame.grid(row=2, column=1, sticky="ew")
        self.flds[labelTkFld.id] = labelTkFld
        #  label adde later to ksep order

        unitTkFld = pathsgf.skUnit.createFld(self.mainFrame)
        unitTkFld.mainFrame.grid(row=3, column=0, sticky="ew", padx=(0, 5))
        self.flds[unitTkFld.id] = unitTkFld
        self.fldDefs.append(pathsgf.skUnit)

        dpUnitTkFld = pathsgf.dpUnit.createFld(self.mainFrame)
        dpUnitTkFld.mainFrame.grid(row=3, column=1, sticky="ew")
        self.flds[dpUnitTkFld.id] = dpUnitTkFld
        self.fldDefs.append(pathsgf.dpUnit)

        # Adding label
        self.fldDefs.append(pathsgf.label)

        buffSizeTkFld = pathsgf.bufSize.createFld(self.mainFrame)
        buffSizeTkFld.mainFrame.grid(row=4, column=0, sticky="ew", padx=(0, 5))
        self.flds[buffSizeTkFld.id] = buffSizeTkFld
        self.fldDefs.append(pathsgf.bufSize)

        buffFreqTkFld = pathsgf.bufFreq.createFld(self.mainFrame)
        buffFreqTkFld.mainFrame.grid(row=4, column=1, sticky="ew")
        self.flds[buffFreqTkFld.id] = buffFreqTkFld
        self.fldDefs.append(pathsgf.bufFreq)

    def show(self, path: str, pathJson: dict):
        self.clear()
        for guiFld in self.flds.values():
            if guiFld.isKey:
                guiFld.show(path)
            else:
                if guiFld.id in pathJson.keys():
                    guiFld.show(pathJson[guiFld.id])

    def get(self) -> tuple[str, dict]:
        path = None
        pathJson = dict()
        for guiFld in self.flds.values():
            if guiFld.isKey:
                path = guiFld.get()
            else:
                try:
                    pathJson[guiFld.id] = guiFld.get()
                except ValueError:
                    pass
                    # removes optional flds with no content
        return (path, pathJson)

    def clear(self):
        for guiFld in self.flds.values():
            guiFld.clear()

    def validateFlds(self) -> bool:
        isOk = True
        for guiFld in self.flds.values():
            fldOk = guiFld.validate()
            if not fldOk:
                print(guiFld.fld.header)
            isOk = isOk and fldOk
        return isOk

    def setErrorFld(self, jId: str):
        self.flds[jId].setError(True)

    def getGuiFldDefs(self) -> list[FldDef]:
        return self.fldDefs

    def getFlds(self) -> dict[str, gf.GuiFld]:
        return self.flds


class Paths:
    def __init__(self,
                 parentWin: tk.Toplevel,
                 parent: tk.Frame,
                 logger,
                 savePathsFn
                 ):
        self.parentWin = parentWin
        self.subPathUpdList = list()
        self.parent = parent
        self.logger = logger
        self.savePathsFn = savePathsFn
        self.mainFrame = tk.Frame(self.parent)
        self.topFrame = tk.Frame(self.mainFrame)
        self.topFrame.pack()
        self.itemFrame = tk.Frame(self.topFrame)
        self.tableFrame = tk.Frame(self.mainFrame)
        self.buttFrame = tk.Frame(self.topFrame)

        self.itemFrame.pack(side=tk.LEFT)
        self.buttFrame.pack(side=tk.LEFT, padx=(10, 0))
        self.tableFrame.pack(side=tk.BOTTOM)

        self.pathGui = Path(self.itemFrame)
        self.pathGui.mainFrame.pack()

        sortGuiFldDef = None

        tabFlds: list[FldDef] = list()
        for guiFldDef in self.pathGui.getGuiFldDefs():
            tabFld = guiFldDef.cp()
            tabFld.fldClass = gf.FldLabel
            if tabFld.isKey:
                sortGuiFldDef = tabFld
            tabFlds.append(tabFld)

        self.pathsTab = Table(self.parentWin,
                              self.tableFrame,
                              sortGuiFldDef,
                              tabFlds,
                              isPopUp=False)
        self.pathsTab.bindAllVisFields("<ButtonRelease-1>", self.rowClick)
        self.pathsTab.mainFrame.pack()
        alarmsTab, bigsTab = self.creatMenu(self.parentWin)
        self.alarmsTab = alarmsTab
        self.bigsTab: Table = bigsTab

        self.saveButt = tk.Button(self.buttFrame,
                                  text="Save",
                                  command=self.save)
        self.saveButt.pack(anchor=tk.W)

        self.clearButt = tk.Button(self.buttFrame,
                                   text="Clear",
                                   command=self.clear)
        self.clearButt.pack(anchor=tk.W)

        self.delButt = tk.Button(self.buttFrame,
                                 text="Delete",
                                 command=self.delete)
        self.delButt.pack(anchor=tk.W)

    def creatMenu(self, win: tk.Toplevel) -> tuple[Table, Table]:
        """
        Creates the menu with alarms and bigs
        :returns:
        - Alarms table gui
        - Bigs table gui
        """
        menuBar = tk.Menu(win, tearoff=0)
        alarmsFrame, alarmsWin = addWinMenuItem(win,
                                                menuBar,
                                                "Alarms")
        alarmsFlds = [alarmsgf.pathId, alarmsgf.min, alarmsgf.max]
        alarmsTableGui = Table(
            alarmsWin,
            alarmsFrame,
            alarmsgf.pathId,
            alarmsFlds,
            saveFn=self.saveAlarms,
            reloadFn=self.reloadAlarms
        )
        alarmsTableGui.mainFrame.pack()
        bigsFrame, bigsWin = addWinMenuItem(win,
                                            menuBar,
                                            "Bigs")
        bigsFlds = [bigsgf.pathId, bigsgf.limit,
                    bigsgf.dpUnit, bigsgf.dec]

        bigsTableGui = Table(
            bigsWin,
            bigsFrame,
            bigsgf.pathId,
            bigsFlds,
            saveFn=self.saveBigs,
            reloadFn=self.reloadBigs)

        bigsTableGui.mainFrame.pack()
        win.config(menu=menuBar)

        return alarmsTableGui, bigsTableGui

    def handleErrMsg(self, win, errTxt: str):
        messagebox.showerror("Error", errTxt, parent=win)

    def show(self, pathsJso, alarmsJso, bigsJso):
        self.pathsJsoOld = pathsJso
        self.alarmsJsonOld = alarmsJso
        self.bigsJsonOld = bigsJso
        self.pathsTab.show(pathsJso)
        jId = alarmsgf.pathId.fld.jId
        fldsJson = {jId: pathsJso}
        self.alarmsTab.setTabFldsJson(fldsJson)
        self.alarmsTab.show(alarmsJso)
        jId = bigsgf.pathId.fld.jId
        fldsJson = {jId: pathsJso}
        self.bigsTab.setTabFldsJson(fldsJson)
        self.bigsTab.show(bigsJso)

    def rowClick(self, path: str, fld: Fld, event):
        self.pathGui.show(path, self.pathsJsoOld[path])

    def saveAlarms(self):
        """ Only make changes to alarms
        """
        isOk = True
        isOk = isOk and self.alarmsTab.validate()
        if isOk:
            alarmsJso = self.alarmsTab.get()[0]
            bigsJso = self.bigsJsonOld
            pathsJso = self.pathsJsoOld
            errTxt, errPtrs = self.savePathsFn(pathsJso,
                                               alarmsJso,
                                               bigsJso)
            if len(errPtrs) != 0:
                self.handleErrMsg(self.alarmsTab.parentWin, errTxt)
            else:
                self.alarmsTab.show(alarmsJso)
                self.alarmsJsonOld = alarmsJso
                self.execPathUdp(pathsJso, alarmsJso, bigsJso)

    def reloadAlarms(self):
        self.alarmsTab.show(self.alarmsJsonOld)

    def saveBigs(self):
        """Only make changes to bigs"""
        isOk = True
        isOk = isOk and self.bigsTab.validate()
        if isOk:
            alarmsJso = self.alarmsJsonOld
            bigsJso = self.bigsTab.get()[0]
            pathsJso = self.pathsJsoOld
            errTxt, errPtrs = self.savePathsFn(pathsJso,
                                               alarmsJso,
                                               bigsJso)
            if len(errPtrs) != 0:
                self.handleErrMsg(self.bigsTab.parentWin, errTxt)
            else:
                self.bigsTab.show(bigsJso)
                self.bigsJsonOld = bigsJso
                self.execPathUdp(pathsJso, alarmsJso, bigsJso)

    def reloadBigs(self):
        self.bigsTab.show(self.bigsJsonOld)

    def updatePath(self, isDel=False):
        if self.pathGui.validateFlds():
            pathId, pathJso = self.pathGui.get()
            newPaths = self.pathsTab.get()[0]  # believe rename is not possible
            isClear = False  # only delete new and modify
            if pathId in self.pathsJsoOld.keys():
                txt = "Modifying path: {}"
                if isDel:
                    txt = "Deleting path: {}"
                    newPaths.pop(pathId)
                else:
                    newPaths[pathId] = pathJso
                self.logger(txt.format(pathId))
            else:
                txt = "Creating new path: {}"
                if isDel:
                    txt = "Path: {} does not exist"
                    isClear = True
                else:
                    newPaths[pathId] = pathJso
                self.logger(txt.format(pathId))
            if isClear:
                self.pathGui.clear()
            else:
                alarmsJso = self.alarmsJsonOld
                bigsJso = self.bigsJsonOld
                # Only change paths
                errTxt, errPtrs = self.savePathsFn(newPaths,
                                                   alarmsJso,
                                                   bigsJso)
                if len(errPtrs) != 0:
                    self.handleErrMsg(self.parentWin, errTxt)
                else:
                    self.show(newPaths, alarmsJso, bigsJso)
                    self.execPathUdp(newPaths, alarmsJso, bigsJso)

    def save(self):
        self.updatePath()

    def delete(self):
        self.updatePath(True)

    def clear(self):
        self.pathGui.clear()

    def subScribePathUpd(self, fn):
        self.subPathUpdList.append(fn)

    def execPathUdp(self, pathsJso, alarmsJso, bigsJso):
        for f in self.subPathUpdList:
            f(pathsJso, alarmsJso, bigsJso)
