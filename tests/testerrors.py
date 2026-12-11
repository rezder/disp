import json

from disp.jsoflds import ErrPtr, jsoWalk
from disp.jdicts import jDicts as jd


def testError(jsoConf):
    confJsoDicts = jd.allJds
    errList: list[ErrPtr] = list()
    ptrs = jsoWalk(jsoConf, confJsoDicts)
    for ptr in ptrs:
        errs = confJsoDicts[ptr.lastDict.jId].validate(jsoConf, ptr)
        errList.extend(errs)
    errTxt = ""
    errNo = len(errList)
    if errNo != 0:
        errTxt = "{} contain {} errors!".format("Test", errNo)
        for e in errList:
            errTxt = errTxt + "\n" + e.toStr()
        print(errTxt)
    e = 9
    if errNo != e:
        print(f"Expected {e} got {errNo}")


def main():
    fileName = "/home/rho/Python/arduino/uv/havsmolf/disp/tests/data/testservererr1.json"

    with open(fileName, "r") as f:
        jsoConf = json.load(f)

    testError(jsoConf)


if __name__ == "__main__":
    main()
