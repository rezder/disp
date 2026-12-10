import math

from disp.fld import Fld
from disp.jsoptr import JsoPtr, ErrPtr
from disp import empty


def jsoComp(json1: dict, json2: dict) -> bool:
    isEqual = True
    for k, v in json1.items():
        if json2[k] != v:
            isEqual = False
            break
    if isEqual:
        for k, v in json2.items():
            if json1[k] != v:
                isEqual = False
                break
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
                 refPtr: JsoPtr,
                 isKey: bool = False
                 #  add is man
                 ):
        self.fld = fld
        self.empty = empty
        self.refPtr = refPtr
        self.isKey = isKey
        self.jId = fld.jId

    def __repr__(self):
        txt = "{} empty:{},ref:{}, key:{}"
        return txt.format(self.jId,
                          empty.numToTxt(self.empty),
                          self.refPtr, self.isKey)


class JsoDef:
    """
    This definition describe a dict in a jso.
    This allow for validation of the dict in jso.
    TODO replace ddFlds add the flds from FLD and JsoFld
    (JsoFld.empty(boolean only),JsoFld.isMan, Fld.jId,Fld.header,
    Fld.shortHeader Fld.isTab(remove it))
    """

    def __init__(self, idFld: Fld, valCb=None):
        self.idFld = idFld  # It could be jsoFld only root does not exist
        self.isTab = idFld.isTab  # currently, and it is not checked for man.
        self.allFlds: list[JsoFld] = list()
        self.allFldIds: list[str] = list()
        self.flds: list[JsoFld] = list()
        self.keyFld = None
        self.refs: list[JsoFld] = list()
        self.cb = valCb

    def addFld(self, fld: Fld,
               empty: int = empty.ok,
               refPtr: JsoPtr | None = None,
               isKey: bool = False,
               isMan: bool = True,
               ):
        jsoFld = JsoFld(fld, empty, refPtr, isKey)
        if isKey:
            self.keyFld = jsoFld
        else:
            self.allFlds.append(jsoFld)
            self.allFldIds.append(jsoFld.jId)
            if isMan:
                self.flds.append(jsoFld)
        if refPtr is not None:
            self.refs.append(jsoFld)

    def validate(self, jsobj: dict, curPtr: JsoPtr) -> list[ErrPtr]:
        errPtrs: list[ErrPtr] = list()
        curObj = None
        if self.isTab:
            curObj = curPtr.getRow(jsobj)
        else:
            curObj = curPtr.getJsonObj(jsobj)
        mTxt = "Field {} is missing"
        uTxt = "{} has a unkown field: {}"
        for f in self.flds:
            if f.jId not in curObj.keys():
                errPtr = ErrPtr(curPtr + f.fld, None, mTxt, isVal=False)
                errPtrs.append(errPtr)
        for fid in curObj.keys():
            if fid not in self.allFldIds:
                errPtr = ErrPtr(curPtr, fid, uTxt)
                errPtrs.append(errPtr)

        kTxt = "Field: {} contain illegal value!"
        mTxt = "Field: {} contains illegal value: {}"
        if self.isTab:
            key = curPtr.getLastKey()
            if not keyCheck(key):
                errPtr = ErrPtr(curPtr, None, kTxt, isVal=False)
                errPtrs.append(errPtr)
        for f in self.allFlds:
            if f.jId in curObj.keys():
                value = curObj[f.jId]
                txtValue = "{}".format(value)
                if not valueCheck(value, f.fld):
                    errPtr = ErrPtr(curPtr + f.fld,
                                    txtValue, mTxt, isVal=True)
                    errPtrs.append(errPtr)
                else:
                    if not emptyCheck(value, f):
                        errPtr = ErrPtr(curPtr + f.fld,
                                        txtValue, mTxt, isVal=True)
                        errPtrs.append(errPtr)

        if len(errPtrs) == 0:
            kTxt = "{} is missing from {}"
            mTxt = "{Field: {}:{} is missing from{}"
            for rf in self.refs:
                rv = None
                if rf is self.keyFld:
                    rv = curPtr.getLastKey()
                else:
                    rv = curObj[rf.jId]
                if rv not in rf.refPtr.getRows(jsobj).keys():
                    if rf is self.keyFld:
                        errPtr = ErrPtr(curPtr, None, kTxt,
                                        ref=rf.refPtr, isVal=False)
                        errPtrs.append(errPtr)
                    else:
                        errPtr = ErrPtr(curPtr+rf.fld,
                                        rv, mTxt, ref=rf.refPtr)
                        errPtrs.append(errPtr)

        if len(errPtrs) == 0 and self.cb is not None:
            if self.isTab:
                errs = self.cb(curObj, curPtr, curPtr.getRows(jsobj))
                errPtrs.extend(errs)
            else:
                errs = self.cb(curObj, curPtr)
                errPtrs.extend(errs)

        return errPtrs


def jsoWalk(obj: dict, jsoDefs: dict[str, JsoDef]) -> list[JsoPtr]:
    """ Collect jsoptrs for all obejcts in jso """
    ptrList: list[JsoPtr] = list()
    curPtr = JsoPtr([])
    jsoWalk_recursiv(obj, jsoDefs, curPtr, ptrList)

    return ptrList


def jsoWalk_recursiv(obj: dict,
                     jsoDefs: dict[str, JsoDef],
                     curPtr: JsoPtr,
                     ptrList: list[JsoPtr]):

    for fid, v in obj.items():
        if type(v) is dict:
            if fid in jsoDefs.keys():
                dictFld = jsoDefs[fid].idFld
                if dictFld.isTab:
                    #  TODO what about empty tables I can catch them here
                    for key in obj[fid].keys():
                        curKeyPtr = curPtr + dictFld + key
                        ptrList.append(curKeyPtr)
                        jsoWalk_recursiv(obj[fid][key],
                                         jsoDefs, curKeyPtr, ptrList)
                else:
                    curPtr = curPtr + dictFld
                    ptrList.append(curPtr)
                    jsoWalk_recursiv(obj[fid], jsoDefs, curPtr, ptrList)
            else:
                raise Exception("Missing obj: {}".format(fid))


def emptyCheck(value, f: JsoFld):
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


def valueCheck(val, fld: Fld) -> bool:
    isOk = True
    if type(val) is not fld.fType:
        isOk = False
    elif fld.isDom:
        try:
            fld.toStr(val)
        except KeyError:
            isOk = False
    return isOk


def keyCheck(key) -> bool:
    isOk = True
    if type(key) is not str:
        isOk = False
    elif len(key) == 0:
        isOk = False
    return isOk
