import tkinter as tk
import copy

from disp import jsotk
from disp.jsoflds import JsoPtr
from testdicts import jDicts as td
from disp.jsoflds import jsoTabComp


def setGetComp(tabs: dict[str, jsotk.JsoTkTable], jso):
    for jId, jsoTab in tabs.items():
        print(f"##############{jId}##################")
        pre = jsoTab.ptr.getRows(jso)
        jsoTab.getTab().show(pre)
        assert jsoTab.getTab().validate()
        post = jsoTab.getTab().get()[0]
        print(f"{pre}\n{post}")
        assert jsoTabComp(post, pre)


def test_tables_setup(tk_window, fix_jso):
    mainFrame = tk.Frame(tk_window, name="main")
    mainFrame.pack()
    tabs: dict[str, jsotk.JsoTkTable] = dict()

    tabPtr = JsoPtr([td.mainJd, td.mainTab])
    jso = copy.deepcopy(fix_jso)
    mainTab = jsotk.JsoTkTable(jso,
                               tabPtr,
                               td.allJds,
                               tk_window,
                               mainFrame)
    mainTab.tkTab.mainFrame.pack()
    tabs[mainTab.jId] = mainTab

    jso = copy.deepcopy(fix_jso)
    tabPtr = JsoPtr([td.mainJd, td.keyRefTab])
    keyTab = jsotk.JsoTkTable(jso,
                              tabPtr,
                              td.allJds,
                              tk_window,
                              mainFrame)
    keyTab.tkTab.mainFrame.pack()
    tabs[keyTab.jId] = keyTab
    jso = copy.deepcopy(fix_jso)
    tabPtr = JsoPtr([td.mainJd, td.fldRefTab])
    fldTab = jsotk.JsoTkTable(jso,
                              tabPtr,
                              td.allJds,
                              tk_window,
                              mainFrame)
    fldTab.tkTab.mainFrame.pack()
    tabs[fldTab.jId] = fldTab

    jso = copy.deepcopy(fix_jso)
    tabPtr = JsoPtr([td.mainJd, td.parrentTab])
    parrentTab = jsotk.JsoTkTable(jso,
                                  tabPtr,
                                  td.allJds,
                                  tk_window,
                                  mainFrame)
    parrentTab.tkTab.mainFrame.pack()
    # TODO
    # tabs[parrentTab.jId] = parrentTab
    # setGetComp(tabs, fix_jso)
    # cant handle jsoDicts in flds
    tabPtr = JsoPtr([td.mainJd, td.parrentTab, td.childTab], keys=["Crow1"])
    childTab = jsotk.JsoTkTable(jso,
                                tabPtr,
                                td.allJds,
                                tk_window,
                                mainFrame)
    childTab.tkTab.mainFrame.pack()
    tabs[childTab.jId] = childTab
    setGetComp(tabs, fix_jso)
