import tkinter as tk
import sys

from disp import guiflds as gf
from disp import units
from disp.config import Config
from disp.guiflddefs import FldDef
from disp.fld import Fld
from disp.guiflds import GuiFldLink
from disp.flds import paths
from disp.flds import disp
from disp.jsoflds import jsoComp


def createFldDefs() -> dict[str, FldDef]:
    flds: dict[str, gf.GuiFldDef] = dict()
    jf = Fld("entryInt",
             "Long Int",
             "Sh Int",
             int,
             )
    flds[jf.jId] = FldDef(jf, 10, 5, gf.FldEntry)

    jf = Fld("entryStr",
             "Long Str",
             "Sh Str",
             str,
             toStr=str,
             fromStr=gf.strRaise,
             )
    flds[jf.jId] = FldDef(jf, 8, 5, gf.FldEntry)
    flds["manda"] = FldDef(jf, 8, 5, gf.FldEntry, isMan=False)

    jf = Fld("options",
             "Long options",
             "Opts",
             int,
             toStr=units.shortTxt,
             fromStr=units.noShort,
             isDom=True
             )
    flds[jf.jId] = FldDef(jf, 4, 5, gf.FldOpt,
                          options=units.all(),
                          defaultVal=units.m
                          )
    jf = Fld("label",
             "test4Label",
             "label",
             str
             )
    flds[jf.jId] = FldDef(jf, 15, 5, gf.FldLabel)

    jf = Fld("jsonTabs",
             "Json Tabs",
             "Tabs",
             str
             )
    flds[jf.jId] = FldDef(jf, 10, 5, gf.FldOpt,
                          options=None,
                          defaultVal="Default"
                          )

    jf = Fld("jsonPaths",
             "Json Paths",
             "Paths",
             str,
             )
    flds[jf.jId] = FldDef(jf, 10, 5, gf.FldOpt,
                          options=None,
                          linkDef=GuiFldLink(flds["label"].fld, jf),
                          defaultVal=("DBT")
                          )
    flds[disp.poss.fld.jId] = disp.poss

    return flds


class TestFlds:

    def __init__(self):
        self.fldDefs = createFldDefs()
        self.flds: dict[str, Fld] = dict()
        self.window = tk.Tk()
        self.window.title("Test table")
        if paths.dec != paths.dec:
            print("Some thing is wrong")
        if paths.dec == paths.dpUnit:
            print("something wrong")

        self.testFldEntry()

        self.testFldOpt()

        self.testFldJsonOpt()
        self.testFldJsonOptPaths()
        self.testFldLabel()
        self.testPathsFlds()
        self.testFldBool()
        self.testFldDict()

    def testFldDict(self):
        jid = disp.poss.fld.jId
        gfld = self.fldDefs[jid].createFld(self.window)
        d = {"rho": 1,
             "thk": 3}
        gfld.show(d)
        dout = gfld.get()
        if not jsoComp(d, dout):
            print("Error object: {}\n differ from {}".format(d, dout))

    def testPathsFlds(self):
        paths.dec
        key = "pathsDec"
        fld = paths.dec.createFld(self.window)
        self.flds[key] = fld
        fld.mainFrame.pack(fill="x")
        fld.show(3)

    def testFldOpt(self):
        key = "options"
        fld = self.fldDefs[key].createFld(self.window)
        self.flds[key] = fld
        fld.mainFrame.pack(fill="x")

        fld.show(units.ms)
        fld.setError(True)
        fld.removeOpt(20)
        fld.addOpt(20)
        fld.replaceOpts([0, 1, 10, 20])

        print(fld.get())
        print(fld.get())

    def testFldEntry(self):
        key = "entryInt"
        fld = self.fldDefs[key].createFld(self.window)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld

        fld.show(4)
        fld.setError(True)
        fld.get()

        key = "entryStr"
        fld = self.fldDefs[key].createFld(self.window)
        fld.mainFrame.pack(fill="x")
        self.flds[fld.id] = fld

        fld.show("")
        fld.validate()

        key = "manda"
        fld = self.fldDefs[key].createFld(self.window)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld

        fld.show("")
        fld.validate()
        if fld.get() is not None:
            print("Failed ValueError raise on str")

    def testFldBool(self):
        fld = paths.dis.createFld(self.window)
        fld.mainFrame.pack(fill="x")
        if fld.get():
            print("Error expected false")
        fld.show(True)
        if not fld.get():
            print("Error expected True")

    def testFldLabel(self):
        key = "label"
        fld = self.fldDefs[key].createFld(self.window)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld

        fld.show("asdfh34j")
        fld.validate()

        jsonDef = self.fldDefs["label"].fld
        key = "head"
        fld = gf.FldLabelHead(self.window, jsonDef)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld

        fld.fldLabelOut.configure(bg="blue")
        fld.mainFrame.pack(fill="x")

    def testFldJsonOpt(self):
        conf = Config(isDefault=True)
        tabsJson = conf.dispsGet()[2]
        pathsJson, alarmsJson, bigsJson = conf.pathsGet()

        key = "jsonTabs"
        df = self.fldDefs[key]
        fld: gf.FldOpt = self.fldDefs[key].createFld(self.window)
        fld.setJsonObj(tabsJson)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld
        fld.show("Default")
        fld.validate()

        key = "jsonPaths"
        df = self.fldDefs[key]
        fld: gf.FldOpt = self.fldDefs[key].createFld(self.window)
        fld.setJsonObj(pathsJson)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld

        newId = "navigation.courseRhumbline.nextPoint.distance"
        defaultId = "environment.depth.belowTransducer"
        v = fld.get()
        exV = pathsJson[defaultId][df.linkDef.dpFld.jId]
        if exV != v:
            print("Error")
        fld.show(pathsJson[newId][df.linkDef.dpFld.jId])
        fld.validate()
        v = fld.get()
        exV = pathsJson[newId][df.linkDef.dpFld.jId]

        if v != exV:
            print("Error")

    def testFldJsonOptPaths(self):
        conf = Config(isDefault=True)
        #  tabsJson = conf.dispsGet()[2]
        pathsJson, alarmsJson, bigsJson = conf.pathsGet()
        fldMaster: gf.FldOpt = paths.pathJs.createFld(self.window)
        fldMaster.setJsonObj(pathsJson)
        fldMaster.mainFrame.pack(fill="x")
        fldLabel: gf.FldOpt = paths.labelJs.createFld(self.window)
        fldLabel.mainFrame.pack(fill="x")
        fldUnit: gf.FldOpt = paths.dpUnitJs.createFld(self.window)
        fldUnit.mainFrame.pack(fill="x")
        fldMaster.jsonFilter.setSlave(fldLabel)
        fldMaster.jsonFilter.setSlave(fldUnit)

    def stop(self):
        self.window.destroy()

    def start(self):
        if len(sys.argv) > 1 and sys.argv[1] == "-t":
            self.window.after(1000, self.stop)
        self.window.mainloop()


dp = TestFlds()
dp.start()
