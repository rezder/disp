from typing import NewType
import json
import copy
from pathlib import Path

from disp.jsoflds import JsoDict, JsoPtr, ErrPtr, JsoFld
from disp.fld import Fld


Jso = NewType("Jso", dict)





class JsoFile:
    """
    When server starts get copy and use that for all none
    gui and use this for gui.
    (conf is split in two and no need for load from file when server starts)
    """
    @staticmethod
    def load(fileName, defaultJso, appName) -> dict:
        if appName is None:
            absoluteName = Path(fileName).resolve()
        else:
            txt = "~/.config/"+appName+"/"+fileName
            absoluteName = Path(txt).expanduser()
        path = Path(absoluteName)
        if not path.is_file():
            if appName is not None:
                try:
                    print("Making the app directory: {}".format(path))
                    path.parent.mkdir(exist_ok=False)
                except OSError as err:
                    print("Maybe other app is using the name")
                    print("remove the dir or copy a server file here")
                    raise err

            jso = defaultJso
            with open(absoluteName, "w") as f:
                f.write(json.dumps(jso, indent=2))
        with open(absoluteName, "r") as f:
            jso = json.load(f)
        return jso

    @staticmethod
    def findForeignFlds(jsoDicts: dict[str, JsoDict],
                        ) -> dict[str, list[tuple[JsoDict, JsoFld]]]:
        res: dict[str, tuple[JsoDict, JsoFld]] = dict()
        for jId, tab in jsoDicts.items():
            if tab.isTab:
                flds = [tab.keyFld]
                flds.extend(tab.allFlds.values())
                for jf in flds:
                    if jf.foreignTab is not None:
                        ll = res.get(jf.foreignTab.jId, list())
                        ll.append([tab, jf])
                        res[jf.foreignTab.jId] = ll

        return res

    def __init__(self,
                 fileName: str,
                 default: Jso,
                 jsoDicts: dict[str, JsoDict],
                 rootDict: JsoDict,
                 appName: str | None = None
                 ):
        self.appName = appName
        self.fileName = fileName
        self.default = default
        self.jsoDicts = jsoDicts
        self.rootDict = rootDict
        self.jsoSaved = JsoFile.load(fileName, default, appName)
        self.jso = copy.deepcopy(self.jsoSaved)
        self.subDict: dict[str,] = dict()
        self.refs = JsoFile.findForeignFlds(jsoDicts)

    def setJsoPtr(self, ptr: JsoPtr, jso: Jso):
        ptr.setJso(self.jso, jso)

    def setJsoPtrFlds(self, ptr: JsoPtr, values: list):
        ptr.setValues(self.jso, values)

    def setJso(self, jsoDict: JsoDict, jso: Jso):
        if jsoDict is self.rootDict:
            ptr = JsoPtr([jsoDict])
        else:
            ptr = JsoPtr([self.rootDict, jsoDict])

        self.setJsoPtr(ptr, jso)  # copy.deepcopy(jso)

    def setJsoFlds(self, jsoDict: JsoDict, flds: list[JsoFld], values: list):
        if jsoDict is self.rootDict:
            ptr = JsoPtr([jsoDict], [], flds)
        else:
            ptr = JsoPtr([self.rootDict, jsoDict], [], flds)
        ptr.setValues(self.jso, values)

    def foreignKeyCheck(self, tab: JsoDict, keys: list[str]) -> list[JsoPtr]:
        """
        If table have references.
        Look at all rows and dicts (jsoWalk) at see if we have
        a match on our table.
        It is the only way as we currently do not have parrent
        on JsoDict and we can have foreign flds on sub table.
        return ptrs to refferences.
        """
        res: list[JsoPtr] = list()
        if tab.jId in self.refs:
            ptrs, _ = jsoWalk(self.jsoSaved, self.jsoDicts, self.rootDict)
            for ftab, jf in self.refs[tab.jId]:
                for ptr in ptrs:
                    if ptr.lastDict is ftab:
                        if jf.isKey:
                            if ptr.getLastKey() in keys:
                                res.append(ptr)
                        else:
                            foriegnPtr = ptr + [jf.fld]
                            fk = foriegnPtr.getValues(self.jsoSaved)[0]
                            if fk in keys:
                                res.append(foriegnPtr)

        return res

    def foreginKeyChg(self, fromToKeys: dict[str, str],
                      refs: list[JsoPtr]):
        """run foreign key check to get ptrs.
        if changes is also made with the set function
        to the same rows in foreign table this may not work
        and circle reference to tab will need to set correctly
        by the set table if foreignKeyChg run first.
        """
        for refPtr in refs:
            if len(refPtr.flds) == 0:
                key = refPtr.getLastKey()
                tab = refPtr.getRows(self.jso)
                row = tab.pop(key)
                tab[fromToKeys[key]] = row
            else:
                row = refPtr.getJso(self.jso)
                row[refPtr.flds[0].jId] = fromToKeys[key]

    def validate(self) -> list[ErrPtr]:
        errList: list[ErrPtr] = list()
        ptrs, errPtr = jsoWalk(self.jso, self.jsoDicts, self.rootDict)
        if errPtr is None:
            for ptr in ptrs:
                jsoDict = self.jsoDicts[ptr.lastDict.jId]
                errs = jsoDict.validate(self.jso, ptr)
                errList.extend(errs)
        else:
            errList.append(errPtr)
        return errList

    def rollback(self):
        self.jso = copy.deepcopy(self.jsoSaved)

    def save(self) -> list[ErrPtr]:
        errList = self.validate()
        errNo = len(errList)
        if errNo != 0:
            self.rollback()
        else:
            with open(self.fileName, "w") as f:
                f.write(json.dumps(self.jso, indent=2))
            self.jsoSaved = copy.deepcopy(self.jso)
            for sub, cb in self.subDict.items():
                cb()
        return errList

    def subJso(self, cb, subId: str):
        self.subDict[subId, cb]

    def unsubJso(self, subId: str):
        del self.subDict[subId]

    def getJsoPtr(self, ptr) -> Jso:
        res = copy.deepcopy(ptr.getJso(self.jsoSaved))
        return res

    def getJsoPtrFlds(self, ptr) -> list:
        return ptr.getValues(self.jsoSaved)

    def getJsoFlds(self, jsoDict: JsoDict, flds: list[Fld]) -> list:
        ptr = JsoPtr([self.rootDict])
        if self.rootDict.jId != jsoDict.jId:
            ptr = ptr + jsoDict
        ptr = ptr + flds
        return self.getJsoPtrFlds(ptr)

    def getJso(self, jsoDict: JsoDict) -> Jso:
        """Return a copy of saved jso
        No sub table posible
        """
        ptr = JsoPtr([self.rootDict])
        if self.rootDict.jId != jsoDict.jId:
            ptr = ptr + jsoDict
        return self.getJsoPtr(ptr)

    def errListTxt(self, errList: list[ErrPtr], isLong: bool) -> str:
        errTxt = ""
        errNo = len(errList)
        errTxt = "{} contain {} errors!".format(self.rootDict.header, errNo)
        for e in errList:
            errTxt = errTxt + "\n" + e.toStr(isLong=True)
        return errTxt


def jsoWalk(obj: dict,
            jsoDicts: dict[str, JsoDict],
            root: JsoDict) -> tuple[list[JsoPtr], ErrPtr]:
    """ Collect jsoptrs for all objects in jso dict with values"""
    errPtr = None
    ptrList: list[JsoPtr] = list()
    if root.jId in obj:
        curPtr = JsoPtr([root])
        ptrList.append(curPtr)
        jsoWalk_recursiv(obj[root.jId], jsoDicts, curPtr, ptrList)
    else:
        errPtr = ErrPtr([JsoPtr([root])], "@@ does not exist")
    return ptrList, errPtr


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


def jsoComp(jso1: dict, jso2: dict,
            jsoDicts: dict[str, JsoDict], root: JsoDict) -> bool:

    def valueCheck(ptrs: tuple[JsoPtr, JsoPtr],
                   jsos: tuple[dict, dict],
                   jsoDicts: dict[str, JsoDict],
                   isReverse=False):
        isEqual = True
        ix1 = 0
        ix2 = 1
        if isReverse:
            ix1 = 1
            ix2 = 2
        for ptr1 in ptrs[ix1]:
            if ptr1.dim == 1:  # No tables
                jdict = jsoDicts[ptr1.lastDict.jId]
                curJso1 = ptr1.getJso(jsos[ix1])
                curJso2 = ptr1.getJso(jsos[ix2])
                for fldId in curJso1.keys():
                    if fldId not in curJso2.keys():
                        print(f"1:{fldId} not 2:{curJso2} ")
                        isEqual = False
                        break
                    for jId, jf in jdict.allFlds.items():
                        if ((jId in curJso1) != (jId in curJso2)):
                            txt = "{} in flds1:{} and in flds2:{}"
                            print(txt.format(jId, curJso1.keys(), curJso2.keys()))
                            isEqual = False
                            break
                        if jId in curJso1 and curJso1[jId] != curJso2[jId]:
                            print("{jId}:1:{curJso1[jId],2:{curJso2[jId]}}")
                            isEqual = False
                            break
                    if not isEqual:
                        break
        return isEqual

    isEqual = True
    ptr1s, _ = jsoWalk(jso1, jsoDicts, root)
    ptr2s, _ = jsoWalk(jso2, jsoDicts, root)
    ptrs = (ptr1s, ptr2s)
    jsos = (jso1, jso2)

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
