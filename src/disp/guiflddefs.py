import tkinter as tk

from disp import empty
from disp import guiflds as gf
from disp.fld import Fld


class FldDef:
    def __init__(self,
                 fld: Fld,
                 width: int,  # Content width Maybe on Fld
                 shortWidth: int,  # Mayby on fld
                 fldClass,
                 isVis: bool = True,
                 options:  list | None = None,  # X maybe all the way to fld
                 linkDef: gf.GuiFldLink | None = None,
                 defaultVal=None,
                 empty: int = empty.ok,  # Y
                 isMan: bool = True,     # Y
                 isJson: bool = True,  # should be here
                 isDisable: bool = False,
                 isKey: bool = False  # Y
                 ):
        self.fld = fld
        self.width = width
        self.shortWidth = shortWidth
        self.fldClass = fldClass
        self.isVis = isVis
        self.options = options
        self.linkDef = linkDef
        self.defaultVal = defaultVal
        self.empty = empty
        self.isMan = isMan
        self.isJson = isJson
        self.isDisable = isDisable
        self.isKey = isKey
        self.delkeys: list[str] = list()  # What is this

    def __eq__(self, o):
        return o is self

    def cp(self):
        res = FldDef(self.fld,
                     self.width,
                     self.shortWidth,
                     self.fldClass,
                     isVis=self.isVis,
                     options=self.options,
                     linkDef=self.linkDef,
                     defaultVal=self.defaultVal,
                     empty=self.empty,
                     isMan=self.isMan,
                     isJson=self.isJson,
                     isDisable=self.isDisable,
                     isKey=self.isKey)
        return res

    def createFld(self, parent: tk.Frame,
                  isTab=False, noCap=False) -> gf.GuiFld:
        noCap = noCap
        width = self.width
        if isTab:
            noCap = True
            width = None
            lins = [gf.FldEntry, gf.FldOpt]
            if self.fldClass in lins:
                width = self.shortWidth

        guiFld = None
        if self.fldClass == gf.FldLabel:
            guiFld = gf.FldLabel(parent,
                                 self.fld,
                                 width,
                                 noCap=noCap,
                                 empty=self.empty,
                                 isMan=self.isMan,
                                 isJson=self.isJson,
                                 default=self.defaultVal,
                                 linkDef=self.linkDef,
                                 isKey=self.isKey)
        elif self.fldClass == gf.FldEntry:
            guiFld = gf.FldEntry(parent,
                                 self.fld,
                                 width,
                                 noCap=noCap,
                                 empty=self.empty,
                                 isMan=self.isMan,
                                 isJson=self.isJson,
                                 default=self.defaultVal,
                                 isDisable=self.isDisable,
                                 linkDef=self.linkDef,
                                 isKey=self.isKey)
        elif self.fldClass == gf.FldOpt:
            guiFld = gf.FldOpt(parent,
                               self.fld,
                               width,
                               self.options,
                               self.defaultVal,
                               noCap=noCap,
                               isJson=self.isJson,
                               linkDef=self.linkDef,
                               isKey=self.isKey
                               )
        elif self.fldClass == gf.FldBool:
            guiFld = gf.FldBool(parent,
                                self.fld,
                                default=self.defaultVal,
                                noCap=noCap,
                                isJson=self.isJson,
                                linkDef=self.linkDef,
                                isDisable=self.isDisable)
        if not self.isVis:
            guiFld.setVis(False)

        return guiFld
