import math

from disp.fld import Fld
from disp import empty
from typing import Self


def jsoSimpleComp(json1: dict, json2: dict) -> bool:
    isEqual = True
    for k, v in json1.items():
        if k in json2:
            if json2[k] != v:
                isEqual = False
                break
        else:
            isEqual = False
            break
    if isEqual:
        for k, v in json2.items():
            if k in json1:
                if json1[k] != v:
                    isEqual = False
                    break
            else:
                isEqual = False
                break
    return isEqual


def jsoComp(jso1: dict, jso2: dict, jsoDicts: dict[str, JsoDict]) -> bool:

    def valueCheck(ptrs, jsos, jsoDicts, isReverse=False):
        ix1 = 0
        ix2 = 1
        if isReverse:
            ix1 = 1
            ix2 = 2
        for ptr1 in ptrs[ix1]:
            jdict = jsoDicts[ptr1.lastDict.jId]
            if ptr1.lastDict.isTab:
                curJso1 = ptr1.get(jsos[ix1])
                curJso2 = ptr1.get(jsos[ix2])
            else:
                curJso1 = ptr1.getJsonObj(jsos[ix1])
                curJso2 = ptr1.getJsonObj(jsos[ix2])
            for fldId in curJso1.keys():
                if fldId not in curJso2.keys():
                    isEqual = False
                    break
                for jId, jf in jdict.allFlds.items():
                    if curJso1[jId] != curJso2[jId]:
                        isEqual = False
                        break
                if not isEqual:
                    break
        return isEqual

    isEqual = True
    ptr1s = jsoWalk(jso1, jsoDicts)
    ptr2s = jsoWalk(jso2, jsoDicts)
    ptrs = [ptr1s, ptr2s]
    jsos = [jso1, jso2]

    if len(ptr1s) != len(ptr2s):
        isEqual = False
    else:
        isEqual = valueCheck(ptrs, jsos, jsoDicts)
        if isEqual:
            isEqual = valueCheck(ptrs, jsos, jsoDicts, isReverse=False)

    return isEqual


def jsoTabComp(jso1: dict, jso2: dict) -> bool:
    isEqual = True
    for k, row in jso1.items():
        if k in jso2:
            if not jsoSimpleComp(row, jso2[k]):
                print(f"key:{k}:\n{row}\n{jso2[k]}")
                isEqual = False
                break
        else:
            isEqual = False
            break
    if isEqual:
        if len(jso1) != len(jso2):
            isEqual = False
    return isEqual


def jsoInerJoin(json1: dict, json2: dict) -> dict:
    res = dict()
    for k1, item1 in json1.items():
        resItem = dict(item1.items())
        if k1 in json2.keys():
            item2 = json2[k1]
            for h, v in item2.items():
                if h not in resItem.keys():
                    resItem[h] = v
            res[k1] = resItem

    return res


def jsoOuterJoin(json1: dict, json2: dict, default: dict) -> dict:
    res = dict()
    for k1, item1 in json1.items():
        resItem = dict(item1.items())
        if k1 in json2.keys():
            item2 = json2[k1]
            for h, v in item2.items():
                if h not in resItem.keys():
                    resItem[h] = v
                else:
                    newHead = "t2|"+h
                    resItem[newHead] = v
        else:
            for h, v in default.items():
                if h not in resItem.keys():
                    resItem[h] = v
        res[k1] = resItem
    return res


def jsoOuterJsonSplit(json: dict, default: dict) -> tuple[dict, dict]:
    res1 = dict()
    res2 = dict()
    for k, item in json.items():
        r1 = dict()
        r2 = dict()
        is2 = False
        for f, v in item.items():
            if f in default.keys():
                r2[f] = v
                if v != default[f]:
                    is2 = True
            else:
                r1[f] = v
        if is2:
            res2[k] = r2
        res1[k] = r1
    return res1, res2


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
                 foreignTabPtr: JsoPtr,
                 isKey: bool = False,
                 isMan: bool = True
                 ):
        self.fld = fld
        self.empty = empty
        self.foreignTabPtr = foreignTabPtr
        self.isKey = isKey
        self.jId = fld.jId
        self.isMan = isMan

    def __repr__(self):
        txt = "{} empty:{},foreignTab:{}, key:{}"
        return txt.format(self.jId,
                          empty.numToTxt(self.empty),
                          self.foreignTabPtr, self.isKey)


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
               foreignTabPtr: JsoPtr | None = None,
               isKey: bool = False,
               isMan: bool = True,
               ):
        jsoFld = JsoFld(fld, empty, foreignTabPtr, isKey, isMan)
        if isKey:
            self.keyFld = jsoFld
        else:
            self.allFlds[jsoFld.jId] = jsoFld
            self.allIds.append(jsoFld.jId)
            if isMan:
                self.manFlds.append(jsoFld)
        if foreignTabPtr is not None:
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
            if rv not in rf.foreignTabPtr.getRows(jso).keys():
                if rf is self.keyFld:
                    errPtr = ErrPtr([curPtr, rf.foreignTabPtr], kTxt)
                    errPtrs.append(errPtr)
                else:
                    errPtr = ErrPtr([curPtr+[rf.fld], rf.foreignTabPtr],
                                    mTxt.format(rf.fld.jId, rv))
                    errPtrs.append(errPtr)

        return errPtrs

    def validate(self, jsobj: dict, curPtr: JsoPtr) -> list[ErrPtr]:
        errPtrs: list[ErrPtr] = list()
        curObj = None
        if self.isTab:
            curObj = curPtr.getRow(jsobj)
        else:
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
        self.jsoDicts: list[JsoDict] = jsoDicts
        self.keys: list[str] = keys
        no = 0
        for jd in self.jsoDicts:
            if jd.isTab:
                no = no + 1
        self.noTabs = no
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

    def getRow(self, jso: dict) -> dict:
        if not self.lastDict.isTab or len(self.keys) != self.noTabs:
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

        if len(keys) == self.noTabs:  # row pointer
            keys = keys[:-1]  # change to table(rows)
        if len(keys) == self.noTabs - 1:
            keyIx = 0
            for jd in self.jsoDicts:
                jso = jso[jd.jId]
                if jd.isTab and keyIx < len(keys):
                    jso = jso[self.keys[keyIx]]
                    keyIx = keyIx + 1
        else:
            raise Exception("To many table dicts")

        return jso

    def setRows(self, jso: dict, jsoTab: dict) -> dict:
        keys = list(self.keys)
        if not self.lastDict.isTab:
            raise Exception("No table row or table pointer")
        if len(keys) != self.notabs - 1:
            raise Exception("No table row or table pointer")
        dept = len(self.jsoDicts)
        for jd in self.jsoDicts:
            dept = dept - 1
            keyIx = 0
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
        if self.lastDict.isTab:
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
                keyTxt = jd.shortHeader[:-1]  # ex path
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
        return self.path()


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


def jsoWalk(obj: dict, jsoDicts: dict[str, JsoDict]) -> list[JsoPtr]:
    """ Collect jsoptrs for all objects in jso"""
    ptrList: list[JsoPtr] = list()
    curPtr = JsoPtr([])
    jsoWalk_recursiv(obj, jsoDicts, curPtr, ptrList)

    return ptrList


def jsoWalk_recursiv(obj: dict,
                     jsoDicts: dict[str, JsoDict],
                     curPtr: JsoPtr,
                     ptrList: list[JsoPtr]):

    for fid, v in obj.items():
        if type(v) is dict:
            if fid in jsoDicts.keys():
                jsoDict = jsoDicts[fid]
                if jsoDict.isTab:
                    for key in obj[fid].keys():
                        curKeyPtr = curPtr + jsoDict + key
                        ptrList.append(curKeyPtr)
                        jsoWalk_recursiv(obj[fid][key],
                                         jsoDicts, curKeyPtr, ptrList)
                else:
                    curPtr = curPtr + jsoDict
                    ptrList.append(curPtr)
                    jsoWalk_recursiv(obj[fid], jsoDicts, curPtr, ptrList)
            else:
                raise Exception("Missing obj: {}".format(fid))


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
