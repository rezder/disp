import tkinter as tk
import sys

from disp import guiflds as gf
from disp import units
from disp.config import Config
from disp.guiflddefs import FldDef
from disp.fld import Fld
from disp.guiflds import GuiFldLink
from testflds import flds as tf
from testdicts import jDicts as td
from disp.flds import paths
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
             options=units.all(),
             isDom=True
             )
    flds[jf.jId] = FldDef(jf, 4, 5, gf.FldOpt,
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
                          defaultVal="Default"
                          )

    jf = Fld("jsonPaths",
             "Json Paths",
             "Paths",
             str,
             )
    flds[jf.jId] = FldDef(jf, 10, 5, gf.FldOpt,
                          linkDef=GuiFldLink(flds["label"].fld, jf),
                          defaultVal=("DBT")
                          )
    slavef = FldDef(tf.slavef,
                    10,
                    4,
                    gf.FldLabel,
                    isVis=False
                    )
    flds["slavef"] = slavef

    return flds


class TestFlds:

    def __init__(self):
        self.fldDefs = createFldDefs()
        self.flds: dict[str, Fld] = dict()
        self.window = tk.Tk()
        self.window.title("Test Fields")

        fromF = FldDef(tf.floatf, 10, 3, gf.FldEntry)
        jf = td.allJds[td.mainTab.jId].getJsoFld(tf.floatf)
        fromJF = FldDef(jf, 10, 3, gf.FldEntry)

        if fromF != fromF:
            print("ERROR on field compare not equal")
        if not fromF == fromF:
            print("ERROR on field compare equal")

        if fromJF != fromJF:
            print("ERROR on jsoFld compare not equal")
        if not fromJF == fromJF:
            print("ERROR on jsofld compare equal")

        self.testFldEntry()

        self.testFldOpt()

        self.testFldJsonOpt()
        self.testFldJsonOptPaths()
        self.testFldLabel()
        self.testPathsFlds()
        self.testFldBool()
        self.testFldDict()

    def testFldDict(self):
        jid = tf.slavef.jId
        gfld = self.fldDefs[jid].createFld(self.window)
        d = {"rho": 1,
             "thk": 3}
        gfld.show(d)
        dout = gfld.get()
        if not jsoComp(d, dout):
            print("Error object: {}\n differ from {}".format(d, dout))

    def testPathsFlds(self):

        # key = "pathsDec"
        tf.floatf
        floatf = FldDef(tf.floatf, 10, 3, gf.FldEntry)
        fld = floatf.createFld(self.window)
        #  self.flds[key] = fld
        fld.mainFrame.pack(fill="x")
        fld.show(3)

    def testFldOpt(self):
        key = "options"
        fld = self.fldDefs[key].createFld(self.window)
        self.flds[key] = fld
        fld.mainFrame.pack(fill="x")
        v = units.ms
        fld.show(v)
        fld.setError(True)
        fld.removeOpt(20)
        fld.addOpt(20)
        fld.replaceOpts([0, 1, 10, 20])
        if v != fld.get():
            print("Error expected {} got {}".format(v, fld.get()))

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
        tf.boolf
        guiFld = FldDef(tf.boolf, 10, 4, gf.FldBool, defaultVal=False)

        tkFld = guiFld.createFld(self.window)
        tkFld.mainFrame.pack(fill="x")
        if tkFld.get():
            print("Error expected false")
        tkFld.show(True)
        if not tkFld.get():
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
        df = self.fldDefs[key]  # no link
        fld: gf.FldOpt = self.fldDefs[key].createFld(self.window)
        fld.setJsonObj(tabsJson)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld
        fld.show("Default")
        fld.validate()

        key = "jsonPaths"
        df = self.fldDefs[key]  # linked to label
        fld: gf.FldOpt = self.fldDefs[key].createFld(self.window)
        fld.setJsonObj(pathsJson)
        fld.mainFrame.pack(fill="x")
        self.flds[key] = fld

        #  Linked to label on it self i do not know what
        # that is good for.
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
        """
        Test input on two fields that is linked to one master input field
        and they works as filter.
        """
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


def main():
    dp = TestFlds()
    dp.start()


if __name__ == "__main__":
    main()
