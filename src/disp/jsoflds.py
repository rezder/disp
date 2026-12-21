import math

from disp.fld import Fld
from disp import empty
from typing import Self


class JsoFld():
    """
    This field is used to desribe a field in json dict.
    Json dict the object created by python after loading a
    json file (jso or jsoObj). It allow for standard validation of
    file before save and after load.
    """
    def __init__(self,  # could have parent fld
                 fld: Fld,
                 empty: int,
                 foreignTab: JsoDict,
                 isKey: bool = False,
                 isMan: bool = True
                 ):
        self.fld = fld
        self.empty = empty
        self.foreignTab = foreignTab
        self.isKey = isKey
        self.jId = fld.jId
        self.isMan = isMan

    def __repr__(self):
        txt = "{} empty:{},foreignTab:{}, key:{}"
        return txt.format(self.jId,
                          empty.numToTxt(self.empty),
                          self.foreignTab, self.isKey)


class JsoDict:
    """
    This definition describe a dict in a jso.
    This allow for validation of the dict in jso.
    """

    def __init__(self,
                 jId: str,
                 header: str,
                 shortHeader: str,
                 isEmptyOk: bool = True,
                 isTab: bool = False,
                 isMan: bool = True,
                 valCb=None):
        self.jId = jId
        self.header = header
        self.shortHeader = shortHeader
        self.isEmptyOk = isEmptyOk
        self.isTab = isTab
        self.isMan = isMan

        self.allFlds: dict[str, JsoFld] = dict()
        self.allDicts: dict[str, Self] = dict()
        self.allIds: list[str] = list()
        self.manFlds: list[JsoFld] = list()
        self.manDicts: list[Self] = list()
        self.keyFld: JsoFld | None = None
        self.foreignFlds: list[JsoFld] = list()
        self.cb = valCb

    def addFld(self, fld: Fld,
               empty: int = empty.ok,
               foreignTab: Self | None = None,
               isKey: bool = False,
               isMan: bool = True,
               ):
        jsoFld = JsoFld(fld, empty, foreignTab, isKey, isMan)
        if isKey:
            self.keyFld = jsoFld
        else:
            self.allFlds[jsoFld.jId] = jsoFld
            self.allIds.append(jsoFld.jId)
            if isMan:
                self.manFlds.append(jsoFld)
        if foreignTab is not None:
            self.foreignFlds.append(jsoFld)

    def addDict(self, jsoDict: Self):
        self.allDicts[jsoDict.jId] = jsoDict
        self.allIds.append(jsoDict.jId)
        if jsoDict.isMan:
            self.manDicts.append(jsoDict)

    def getJsoFld(self, f: Fld) -> JsoFld:
        if self.keyFld is not None and f is self.keyFld.fld:
            return self.keyFld
        else:
            return self.allFlds[f.jId]

    def getJsoDict(self, jd: Self) -> Self:
        return self.allDicts[jd.jId]

    def validate_Flds(self, curObj,
                      curPtr: JsoPtr,
                      errPtrs: list[ErrPtr]) -> list[ErrPtr]:
        mTxt = "@@ is missing: {}"
        uTxt = "@@ has a unkown field: {}"
        for f in self.manFlds:
            if f.jId not in curObj.keys():
                errPtr = ErrPtr([curPtr + [f.fld]],
                                mTxt.format(f.fld.jId))
                errPtrs.append(errPtr)
        for fd in self.manDicts:
            if fd.jId not in curObj.keys():  # missing table or dict
                errPtr = ErrPtr([curPtr], mTxt.format(fd.jId))
                errPtrs.append(errPtr)
        for fid in curObj.keys():
            if fid not in self.allIds:
                errPtr = ErrPtr([curPtr], uTxt.format(fid))
                errPtrs.append(errPtr)
        return errPtrs

    def validate_FldsContent(self, curObj,
                             curPtr: JsoPtr,
                             errPtrs: list[ErrPtr]) -> list[ErrPtr]:
        kTxt = "The key: @@ contain illegal value!"
        mTxt = "@@ contains illegal value: {} in {}!"
        empTxt = "@@ has a empty {}!"
        empJdTxt = "@@ is empty!"
        if self.isTab:
            key = curPtr.getLastKey()
            if not keyCheck(key):
                errPtr = ErrPtr([curPtr], kTxt)
                errPtrs.append(errPtr)

        for jId, jf in self.allFlds.items():
            if jId in curObj.keys():
                value = curObj[jId]
                txtValue = "{}".format(value)
                if not valueCheckJsoFld(value, jf):
                    errPtr = ErrPtr([curPtr + [jf.fld]],
                                    mTxt.format(txtValue, jf.fld.jId))
                    errPtrs.append(errPtr)
                else:
                    if not emptyCheckJsoFld(value, jf):
                        errPtr = ErrPtr([curPtr + [jf.fld]],
                                        empTxt.format(jf.fld.jId))
                        errPtrs.append(errPtr)

        for jId, fd in self.allDicts.items():
            if jId in curObj.keys():
                value = curObj[jId]
                txtValue = "{}".format(value)
                if not valueCheckJsoDict(value, fd):  # is dict
                    errPtr = ErrPtr([curPtr],
                                    mTxt.format(txtValue, fd.jId))
                    errPtrs.append(errPtr)
                else:
                    if not emptyCheckJsoDict(value, fd):
                        errPtr = ErrPtr([curPtr + fd], empJdTxt)
                        errPtrs.append(errPtr)
        return errPtrs

    def validate_ForeignFlds(self, curObj,
                             curPtr: JsoPtr,
                             jso: dict,
                             errPtrs: list[ErrPtr]) -> list[ErrPtr]:
        kTxt = "@@ is missing from @@"
        mTxt = "@@ has a {} with a value: {} missing from @@"
        for rf in self.foreignFlds:
            rv = None
            if rf is self.keyFld:
                rv = curPtr.getLastKey()
            else:
                rv = curObj[rf.jId]
            foreignTabPtr = JsoPtr([curPtr.root, rf.foreignTab])
            if rv not in foreignTabPtr.getRows(jso).keys():
                if rf is self.keyFld:
                    errPtr = ErrPtr([curPtr, foreignTabPtr], kTxt)
                    errPtrs.append(errPtr)
                else:
                    errPtr = ErrPtr([curPtr+[rf.fld], foreignTabPtr],
                                    mTxt.format(rf.fld.jId, rv))
                    errPtrs.append(errPtr)

        return errPtrs

    def validate(self, jsobj: dict, curPtr: JsoPtr) -> list[ErrPtr]:
        errPtrs: list[ErrPtr] = list()
        curObj = None
        curObj = curPtr.getJsonObj(jsobj)

        errPtrs = self.validate_Flds(curObj, curPtr, errPtrs)

        errPtrs = self.validate_FldsContent(curObj, curPtr, errPtrs)

        if len(errPtrs) == 0:
            self.validate_ForeignFlds(curObj, curPtr, jsobj, errPtrs)

        if len(errPtrs) == 0 and self.cb is not None:
            if self.isTab:
                errs = self.cb(curObj, curPtr, curPtr.getRows(jsobj))
                errPtrs.extend(errs)
            else:
                errs = self.cb(curObj, curPtr)
                errPtrs.extend(errs)

        return errPtrs

    def __repr__(self):
        txt = "JsoDict: Id:{}, Dicts:{}, Flds:{}"
        res = txt.format(self.jId,
                         self.allDicts.values(),
                         self.allFlds.values())
        return res


class JsoPtr:
    """
    A pointer to a dict and optional some fields
    """
    def __init__(self, jsoDicts: list[JsoDict],
                 keys: list[str] = [],
                 flds: list[Fld] = [],):
        self.root: JsoDict | None = None
        if len(jsoDicts) > 0:
            self.root = jsoDicts[0]
        self.jsoDicts: list[JsoDict] = jsoDicts
        self.keys: list[str] = keys
        no = 0
        for jd in self.jsoDicts:
            if jd.isTab:
                no = no + 1
        self.noTabs = no
        self.dim = self.noTabs - len(keys) + 1
        self.flds: list[Fld] = flds  # only flds can change
        if len(jsoDicts) != 0:
            self.lastDict = jsoDicts[-1]
        else:
            self.lastDict = None

    def __add__(self, o: Self | str | JsoDict) -> Self:
        flds = list(self.flds)
        keys = list(self.keys)
        jsoDicts = list(self.jsoDicts)
        if isinstance(o, str):
            keys.append(o)
        elif isinstance(o, JsoDict):
            jsoDicts.append(o)
        elif isinstance(o, list):
            flds.extend(o)
        else:  # Assume it is JsoPtr
            jsoDicts.extend(o.jsoDicts)
            keys.extend(o.keys)
            flds = flds.append(o.flds)
        return JsoPtr(jsoDicts, keys, flds)

    def addFlds(self, flds: list[Fld]):
        self.flds.extend(flds)

    def getLastKey(self) -> str:
        key = None
        no = len(self.keys)
        if no != 0:
            key = self.keys[-1]
        else:
            raise Exception("No keys")
        return key

    def getValues(self, jso: dict) -> list:
        keyIx = 0
        for jsoDict in self.jsoDicts:
            jso = jso[jsoDict.jId]
            if jsoDict.isTab:
                jso = jso[self.keys[keyIx]]
                keyIx = keyIx + 1
        res = list()
        for f in self.flds:
            res.append(jso[f.jId])
        return res

    def setValues(self, jso: dict, values: list):
        keyIx = 0
        for jsoDict in self.jsoDicts:
            jso = jso[jsoDict.jId]
            if jsoDict.isTab:
                jso = jso[self.keys[keyIx]]
                keyIx = keyIx + 1
        res = list()
        fix = 0
        #  TODO set up test
        for f in self.flds:
            jso[f.jId] = values[fix]
        return res

    def getRow(self, jso: dict) -> dict:
        if not self.lastDict.isTab or self.dim != 1:
            raise Exception("No row pointer")
        keyIx = 0
        for jd in self.jsoDicts:
            jso = jso[jd.jId]
            if jd.isTab:
                jso = jso[self.keys[keyIx]]
                keyIx = keyIx + 1

        return jso

    def getRows(self, jso: dict) -> dict:
        """
        return rows even if points to a row
        """
        if not self.lastDict.isTab:
            raise Exception("No table row or table pointer")
        keys = list(self.keys)

        if 1 == self.dim:  # row pointer
            keys = keys[:-1]  # change to table(rows)
        if len(keys) == self.noTabs - 1:
            keyIx = 0
            #  TODO set up test
            for jd in self.jsoDicts:
                jso = jso[jd.jId]
                if jd.isTab and keyIx < len(keys):
                    jso = jso[self.keys[keyIx]]
                    keyIx = keyIx + 1
        else:
            raise Exception(f"To many table dicts{self.__repr__()}")

        return jso

    def setRows(self, jso: dict, jsoTab: dict) -> dict:
        keys = list(self.keys)
        if not self.lastDict.isTab:
            raise Exception("No table row or table pointer")
        if self.dim != 2:
            raise Exception("No table row or table pointer")
        dept = len(self.jsoDicts)
        keyIx = 0
        for jd in self.jsoDicts:
            dept = dept - 1
            if dept != 0:
                jso = jso[jd.jId]
                if jd.isTab and keyIx < len(keys):
                    jso = jso[self.keys[keyIx]]
                    keyIx = keyIx + 1
            else:
                jso = jso[jd.jId]
                if jd.isTab and keyIx < len(keys):
                    jso = jso[jd.jId]
                    jso = jso[self.keys[keyIx]] = jsoTab
                    keyIx = keyIx + 1
                else:
                    jso[jd.jId] = jsoTab

    def getJsonObj(self, jso: dict) -> dict:
        """ Return dict of values from a dict or
        a row.
        """
        if self.dim != 1:
            raise Exception("No object pointer: {}".format(self))
        keyIx = 0
        for jd in self.jsoDicts:
            jso = jso[jd.jId]
            if jd.isTab:
                jso = jso[self.keys[keyIx]]
                keyIx = keyIx + 1
        return jso

    def path(self, isLong=True) -> str:
        lres = ""
        sres = ""
        keyIx = 0
        for jd in self.jsoDicts:
            lres = lres + jd.shortHeader  # ex paths
            sres = lres
            if jd.isTab and keyIx < len(self.keys):
                lres = lres + "->"
                keyTxt = jd.keyFld.fld.shortHeader
                keyTxt = keyTxt + ":"
                keyTxt = keyTxt + self.keys[keyIx]  # ex ..dept.below..
                lres = lres + keyTxt
                sres = keyTxt
                keyIx = keyIx+1
            if jd is not self.lastDict:
                lres = lres + "->"
        res = lres
        if not isLong:
            res = sres
        return res

    def __eq__(self, o):
        if o is self:
            return True
        if type(o) is Self:
            if len(self.jsoDicts) != len(o.jsoDicts):
                return False
            if len(self.keys) != len(o.keys):
                return False
            if len(self.jsoFlds) is not len(o.jsoFld):
                return False
            for ix in range(len(self.jsoDicts)):
                if self.jsoDicts[ix] != o.jsoDicts[ix]:
                    return False
            for ix in range(len(self.keys)):
                if self.keys[ix] != o.keys[ix]:
                    return False
            for ix in range(len(self.flds)):
                if self.flds[ix] != o.flds[ix]:
                    return False

        return True

    def __repr__(self) -> str:
        jIds = list()
        for d in self.jsoDicts:
            jIds.append(d.jId)
        return f"dicts:{jIds}, keys:{self.keys}, flds{self.flds}"


class ErrPtr:
    """
    A jsoPtr that points to and discribe a error in jso
    """
    def __init__(self, ptrs: list[JsoPtr], txt: str):
        """
        The pointers point to a location and maybe some fields
        at that location.
        The err message is created by replacing the @@ with
        the pointer location. That can be complete or only the
        last jsodict.
        """
        self.ptrs: list[JsoPtr] = ptrs
        self.txt = txt

    def toStr(self, isLong=True) -> str:
        errTxt = self.txt.replace("@@", "{}")
        lpTxt = list()
        for p in self.ptrs:
            lpTxt.append(p.path(isLong))
        errTxt = errTxt.format(*lpTxt)

        return errTxt

    def __repr__(self) -> str:
        return self.toStr()


def emptyCheckJsoDict(value: dict, fd: JsoDict):
    isOk = True
    if not fd.isEmptyOk and fd.isTab:
        if len(value) == 0:
            isOk = False
    return isOk


def emptyCheckJsoFld(value, f: JsoFld):
    """ Only run if no value error
    type is ok no None
    """
    isOk = True
    if type(value) is str:
        if value == "" and f.empty == empty.noEmpty:
            isOk = False
    if type(value) is float:
        if math.isnan(value):
            if f.empty in [empty.noNaN, empty.noNaNZero]:
                isOk = False
        elif value == 0.0 and f.empty == empty.noZero:
            isOk = False
    if type(value) is int and f.empty == empty.noZero and value == 0:
        isOk = False
    return isOk


def valueCheckJsoDict(val, jsoFld: JsoFld) -> bool:
    isOk = True
    if type(val) is not dict:
        isOk = False
    return isOk


def valueCheckJsoFld(val, jsoFld: JsoFld) -> bool:
    isOk = True
    if type(val) is not jsoFld.fld.fType:
        isOk = False
    elif jsoFld.fld.isDom:
        try:
            jsoFld.fld.toStr(val)
        except KeyError:
            isOk = False
    return isOk


def keyCheck(key) -> bool:
    """
    Only str and no empty str
    """
    isOk = True
    if type(key) is not str:
        isOk = False
    elif len(key) == 0:
        isOk = False
    return isOk
