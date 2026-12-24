import json

from disp.jsoflds import ErrPtr
from disp.fldsdicts import jDicts as jd
from disp.jso import jsoWalk


def test_Error():
    fileName = ("/home/rho/Python/arduino/uv/havsmolf/disp/tests/data/"
                "test_disp_server_err.json")
    with open(fileName, "r") as f:
        jsoConf = json.load(f)

    confJsoDicts = jd.allJds
    errList: list[ErrPtr] = list()
    ptrs, errPtr = jsoWalk(jsoConf, confJsoDicts, jd.root)
    if errPtr is None:
        for ptr in ptrs:
            errs = confJsoDicts[ptr.lastDict.jId].validate(jsoConf, ptr)
            errList.extend(errs)
    else:
        errList.append(errPtr)
    errTxt = ""
    errNo = len(errList)
    if errNo != 0:
        errTxt = "{} contain {} errors!".format("Test", errNo)
        for e in errList:
            errTxt = errTxt + "\n" + e.toStr()
        print(errTxt)
    assert errNo == 9
