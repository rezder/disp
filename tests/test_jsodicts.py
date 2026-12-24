import json

from disp.jsoflds import ErrPtr
from disp.jso import jsoWalk
from testdicts import jDicts as td


def test_JsoValidationNoErr(fix_jso):
    errList: list[ErrPtr] = list()
    ptrs, errPtr = jsoWalk(fix_jso, td.allJds, td.root)
    if errPtr is None:
        for ptr in ptrs:
            errs = td.allJds[ptr.lastDict.jId].validate(fix_jso, ptr)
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
    expNo = 0
    assert errNo == expNo


def test_JsoValidationErr():
    name = ("/home/rho/Python/arduino/uv/havsmolf/disp/tests/data"
            "/test_jso_dicts_err.json")

    with open(name, "r") as f:
        jso = json.load(f)

    errList: list[ErrPtr] = list()
    td.allJds
    ptrs, errPtr = jsoWalk(jso, td.allJds, td.root)
    if errPtr is None:
        for ptr in ptrs:
            errs = td.allJds[ptr.lastDict.jId].validate(jso, ptr)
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
    """
    Main JD->MTab->Key 1:Arow1 contains illegal value: 4.2 in intf!
    Main JD->MTab->Key 1:Arow3 has a unkown field: wrong
    Main JD->KTab->Key 1:Arow1 has a empty txtf1!
    Main JD->KTab->Key 1:Arow17 is missing from Main JD->MTab
    Main JD->FTab->Key 2:Brow3 has a ref with a value: Arow12 missing from Main JD->MTab
    Main JD->PTab->Key 3:Crow1->CTab->Key 4:Drow1 has a ref with a value: Arow12 missing from Main JD->MTab
    Main JD->PTab->Key 3:Crow4->CTab is empty!
    """
    expNo = 7
    assert errNo == expNo, "Expected numbers of errors"


def main():

    test_JsoValidationNoErr()
    test_JsoValidationErr()


if __name__ == "__main__":
    main()
