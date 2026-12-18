import tkinter as tk
from disp import guiflds as tkflds
from disp.jsoflds import JsoPtr, jsoTabComp
from disp import guijsontable as gt
from testflds import flds as tf
from testdicts import jDicts as td
from disp.guiflddefs import FldDef
from disp import jsotk
import testdom


class maingf:

    key1f = FldDef(td.mainTab.getJsoFld(tf.key1),
                   15, 5, tkflds.FldEntry)
    boolf = FldDef(td.mainTab.getJsoFld(tf.boolf),
                   1, 1, tkflds.FldBool, defaultVal=True)
    #  TODO boolean fails visable
    txtf = FldDef(td.mainTab.getJsoFld(tf.txtf),
                  15, 10, tkflds.FldEntry)
    floatf = FldDef(td.mainTab.getJsoFld(tf.floatf),
                    15, 5, tkflds.FldEntry)
    intf = FldDef(td.mainTab.getJsoFld(tf.intf),
                  15, 3, tkflds.FldEntry)
    testtype = FldDef(td.mainTab.getJsoFld(tf.testtype),
                      15, 10, tkflds.FldOpt,
                      defaultVal=testdom.flow)
    intmanf = FldDef(td.mainTab.getJsoFld(tf.intmanf),
                     15, 10, tkflds.FldEntry)


class keyrefgf:
    key1f = FldDef(td.keyRefTab.getJsoFld(tf.key1),
                   15, 5, tkflds.FldEntry)
    txtf = FldDef(td.keyRefTab.getJsoFld(tf.txtf1),
                  15, 10, tkflds.FldEntry)
    floatf = FldDef(td.keyRefTab.getJsoFld(tf.floatf1),
                    15, 5, tkflds.FldEntry)


class fldrefgf:
    key2f = FldDef(td.fldRefTab.getJsoFld(tf.key2),
                   15, 5, tkflds.FldEntry)
    ref = FldDef(td.fldRefTab.getJsoFld(tf.ref),
                 15, 10, tkflds.FldOpt)
    float1f = FldDef(td.fldRefTab.getJsoFld(tf.boolf),
                     15, 5, tkflds.FldEntry)


class parrentgf:

    key3f = FldDef(td.parrentTab.getJsoFld(tf.key3),
                   15, 5, tkflds.FldEntry)
    boolf = FldDef(td.parrentTab.getJsoFld(tf.boolf),
                   1, 1, tkflds.FldBool, defaultVal=True)
    txtf = FldDef(td.parrentTab.getJsoFld(tf.txtf),
                  15, 10, tkflds.FldEntry)
    floatf = FldDef(td.parrentTab.getJsoFld(tf.floatf),
                    15, 5, tkflds.FldEntry)
    intf = FldDef(td.parrentTab.getJsoFld(tf.intf),
                  15, 3, tkflds.FldEntry)
    testtype = FldDef(td.parrentTab.getJsoFld(tf.testtype),
                      15, 10, tkflds.FldOpt)


class childgf:
    key4f = FldDef(td.childTab.getJsoFld(tf.key4),
                   15, 5, tkflds.FldEntry)
    txtf2 = FldDef(td.childTab.getJsoFld(tf.txtf2),
                   15, 10, tkflds.FldEntry)
    floatf1 = FldDef(td.childTab.getJsoFld(tf.floatf1),
                     15, 5, tkflds.FldEntry)


class AllTables:
    def __init__(self, window, jso):
        self.window = window
        self.window.title("Test All Tables")
        self.window.withdraw()
        self.jso = jso
        self.formflds: dict[str, tkflds.GuiFld] = dict()
        self.formKeyFld = None
        self.fldDefs: list[FldDef] = list()

        self.mainFrame = tk.Frame(self.window, name="main")
        self.mainFrame.pack()
        self.formFrame = tk.Frame(self.mainFrame, name="form")
        self.formFrame.pack()

        keyf = maingf.key1f.createFld(self.formFrame)
        keyf.mainFrame.grid(row=0, column=0, columnspan=2, sticky="w")
        self.fldDefs.append(maingf.key1f)
        self.formKeyFld = keyf

        boolf = maingf.boolf.createFld(self.formFrame)
        boolf.mainFrame.grid(row=1, column=0, sticky="ew", padx=(0, 5))
        self.fldDefs.append(maingf.boolf)
        self.formflds[boolf.id] = boolf

        floatf = maingf.floatf.createFld(self.formFrame)
        floatf.mainFrame.grid(row=1, column=1, sticky="ew")
        self.fldDefs.append(maingf.floatf)
        self.formflds[floatf.id] = floatf

        intf = maingf.intf.createFld(self.formFrame)
        intf.mainFrame.grid(row=2, column=0, sticky="ew", padx=(0, 5))
        self.fldDefs.append(maingf.intf)
        self.formflds[intf.id] = intf

        intmanf = maingf.intmanf.createFld(self.formFrame)
        intmanf.mainFrame.grid(row=2, column=1, sticky="ew")
        self.fldDefs.append(maingf.intmanf)
        self.formflds[intmanf.id] = intmanf

        testf = maingf.testtype.createFld(self.formFrame)
        testf.mainFrame.grid(row=3, column=0, sticky="ew", padx=(0, 5))
        self.fldDefs.append(maingf.testtype)
        self.formflds[testf.id] = testf

        txtf = maingf.txtf.createFld(self.formFrame)
        txtf.mainFrame.grid(row=3, column=1, sticky="ew")
        self.fldDefs.append(maingf.txtf)
        self.formflds[txtf.id] = txtf

        mainTabFrame = tk.Frame(self.mainFrame)
        mainTabFrame.pack()
        self.mainTab1 = self.createTable(tkflds.FldEntry,
                                         self.window,
                                         mainTabFrame)
        self.mainTab1.mainFrame.pack()
        self.mainTab2 = self.createTable(tkflds.FldLabel,
                                         self.window,
                                         mainTabFrame)
        self.mainTab2.mainFrame.pack()
        tabPtr = JsoPtr([td.mainJd, td.keyRefTab])

        self.keyTab = jsotk.JsoTkTable(jso,
                                       tabPtr,
                                       td.allJds,
                                       self.window,
                                       self.mainFrame)
        self.keyTab.tkTab.mainFrame.pack()

    def showForm(self, key: str, jso: dict):
        self.clearForm()
        for guiFld in self.formflds.values():
            if guiFld.isKey:
                guiFld.show(key)
            elif guiFld.id in jso.keys():
                guiFld.show(jso[guiFld.id])

    def clearForm(self):
        for guiFld in self.formflds.values():
            guiFld.clear()

    def createTable(self, classFld, parrentWin, frame):
        sortGuiFldDef = None
        tabFlds: list[tkflds.GuiFldDef] = list()
        for guiFldDef in self.fldDefs:
            tabgf = guiFldDef.cp()
            tabgf.fldClass = classFld
            if tabgf.isKey:
                sortGuiFldDef = tabgf
            tabFlds.append(tabgf)
        tab = gt.Table(parrentWin,
                       frame,
                       sortGuiFldDef,
                       tabFlds)
        tab.bindAllVisFields("<ButtonRelease-1>", self.cb)
        return tab

    def cb(self, key, fld, event):
        mainJso = self.jso[td.mainJd.jId][td.mainTab.jId]
        if fld.jId != "key1":
            print(mainJso[key][fld.jId])
        else:
            print(key)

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


def test_all_table(tk_root, request, fix_jso):
    print()
    dp = AllTables(tk_root, fix_jso)
    main = fix_jso[td.mainJd.jId][td.mainTab.jId]
    key = "Arow1"
    dp.showForm(key, main[key])
    print("Table 1")
    dp.mainTab1.show(main)
    print("Table 2")
    dp.mainTab2.show(main)
    mainData, _, _, _ = dp.mainTab2.get()
    dp.mainTab2.popUpMenuDisableItem("Copy Row")
    print("Validate")
    assert dp.mainTab1.validate()
    print("Get")
    mainData, _, _, _ = dp.mainTab2.get()
    assert jsoTabComp(mainData, main)
    # assert False





    # key = "environment.depth.belowTransducer"
    # v = dp.tabTable.getFldVal(ff.label, key)
    # assert v == "DBT"
    if request.config.getoption("--inspect"):
        dp.start()
    else:
        dp.stop()
