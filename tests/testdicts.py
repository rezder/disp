
from disp.jsoflds import JsoDict
from disp import empty
from testflds import flds as ff


class jDicts:
    allJds: dict[str, JsoDict] = dict()

    mainTab = JsoDict("mainTab", "Main Table", "MTab",
                      isEmptyOk=False,
                      isTab=True)
    mainTab.addFld(ff.key1, empty=empty.noEmpty, isKey=True)
    mainTab.addFld(ff.boolf)
    mainTab.addFld(ff.txtf)
    mainTab.addFld(ff.floatf, empty.noNaN)
    mainTab.addFld(ff.intf)
    mainTab.addFld(ff.intmanf, isMan=False)
    mainTab.addFld(ff.testtype)
    allJds[mainTab.jId] = mainTab

    keyRefTab = JsoDict("keyRefTab", "Key Refference Table", "KTab",
                        isEmptyOk=True,
                        isTab=True)
    keyRefTab.addFld(ff.key1, empty=empty.noEmpty,
                     isKey=True, foreignTab=mainTab)
    keyRefTab.addFld(ff.txtf1, empty=empty.noEmpty)
    keyRefTab.addFld(ff.floatf1, empty=empty.noNaNZero)
    allJds[keyRefTab.jId] = keyRefTab

    fldRefTab = JsoDict("fldRefTab", "Field Refference Table", "FTab",
                        isEmptyOk=True,
                        isTab=True)
    fldRefTab.addFld(ff.key2, empty=empty.noEmpty, isKey=True)
    fldRefTab.addFld(ff.ref, empty=empty.noEmpty, foreignTab=mainTab)
    #  TODO empty ref field
    fldRefTab.addFld(ff.boolf)
    allJds[fldRefTab.jId] = fldRefTab

    childTab = JsoDict("childTab", "Child Table", "CTab",
                       isEmptyOk=False,
                       isTab=True)
    childTab.addFld(ff.key4, empty=empty.noEmpty, isKey=True)
    childTab.addFld(ff.txtf2)
    childTab.addFld(ff.floatf1, empty=empty.noNaN)
    childTab.addFld(ff.ref, empty=empty.noEmpty, foreignTab=mainTab)
    allJds[childTab.jId] = childTab

    parrentTab = JsoDict("parrentTab", "Parrent Table", "PTab",
                         isEmptyOk=False,
                         isTab=True)
    parrentTab.addFld(ff.key3, empty=empty.noEmpty, isKey=True)
    parrentTab.addFld(ff.boolf)
    parrentTab.addFld(ff.txtf)
    parrentTab.addFld(ff.floatf, empty.noNaNZero)
    parrentTab.addFld(ff.intf, empty=empty.noZero)
    parrentTab.addFld(ff.testtype)
    parrentTab.addDict(childTab)
    allJds[parrentTab.jId] = parrentTab

    mainJd = JsoDict("mainJd",
                     "Main Json Dict",
                     "Main JD",
                     isEmptyOk=False)
    mainJd.addFld(ff.boolf)
    mainJd.addFld(ff.txtf, empty=empty.noEmpty)
    mainJd.addFld(ff.floatf, empty.noNaNZero)
    mainJd.addFld(ff.intf, empty.noZero)
    mainJd.addFld(ff.testtype)
    mainJd.addFld(ff.mantxtf, isMan=False)
    mainJd.addFld(ff.intmanf, isMan=False)
    mainJd.addDict(mainTab)
    mainJd.addDict(keyRefTab)
    mainJd.addDict(fldRefTab)
    mainJd.addDict(parrentTab)
    allJds[mainJd.jId] = mainJd
    root = mainJd
