import tkinter as tk
import copy

from disp import jsotk
from disp.jsoflds import JsoPtr
from testdicts import jDicts as td


def test_tables_setup(tk_window, fix_jso):
    mainFrame = tk.Frame(tk_window, name="main")
    mainFrame.pack()

    tabPtr = JsoPtr([td.mainJd, td.mainTab])
    jso = copy.deepcopy(fix_jso)
    mainTab = jsotk.JsoTkTable(jso,
                               tabPtr,
                               td.allJds,
                               tk_window,
                               mainFrame)
    mainTab.tkTab.mainFrame.pack()

    jso = copy.deepcopy(fix_jso)
    tabPtr = JsoPtr([td.mainJd, td.keyRefTab])
    keyTab = jsotk.JsoTkTable(jso,
                              tabPtr,
                              td.allJds,
                              tk_window,
                              mainFrame)
    keyTab.tkTab.mainFrame.pack()

    jso = copy.deepcopy(fix_jso)
    tabPtr = JsoPtr([td.mainJd, td.fldRefTab])
    fldTab = jsotk.JsoTkTable(jso,
                              tabPtr,
                              td.allJds,
                              tk_window,
                              mainFrame)
    fldTab.tkTab.mainFrame.pack()

    jso = copy.deepcopy(fix_jso)
    tabPtr = JsoPtr([td.mainJd, td.parrentTab])
    parrentTab = jsotk.JsoTkTable(jso,
                                  tabPtr,
                                  td.allJds,
                                  tk_window,
                                  mainFrame)
    parrentTab.tkTab.mainFrame.pack()
