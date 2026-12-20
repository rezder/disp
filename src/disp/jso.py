from typing import NewType

from disp.jsoflds import JsoDict, JsoPtr, ErrPtr


Jso = NewType("Jso", dict)


class JsoFile:
    def __init__(self,
                 fileName: str,
                 default: Jso,
                 jsoDicts: dict[str, JsoDict],
                 rootDict: JsoDict,
                 ):
        self.fileName = fileName
        self.default = default
        self.jsoDicts = jsoDicts
        self.rootDict = JsoDict


def jsoWalk(obj: dict,
            jsoDicts: dict[str, JsoDict],
            root: JsoDict) -> tuple[list[JsoPtr], ErrPtr]:
    """ Collect jsoptrs for all objects in jso"""
    errPtr = None
    ptrList: list[JsoPtr] = list()
    if root.jId in obj:
        curPtr = JsoPtr([root])
        ptrList.append(curPtr)
        jsoWalk_recursiv(obj[root.jId], jsoDicts, curPtr, ptrList)
    else:
        errPtr = ErrPtr([root], "@@ does not exist")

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
    ptr1s, _ = jsoWalk(jso1, jsoDicts, root)
    ptr2s, _ = jsoWalk(jso2, jsoDicts, root)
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
