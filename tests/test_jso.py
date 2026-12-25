import json
from pathlib import Path
from disp.jso import Jso, JsoFile, jsoComp, JsoPtr
from testdicts import jDicts as td
from testflds import flds as tf


def saveExpFile(path: Path, jsoFile: JsoFile):
    with open(path, "w") as f:
        f.write(json.dumps(jsoFile.jsoSaved, indent=2))


def test_jso():
    serverFileName = "./data/test_jso_file_temp.json"
    Path(serverFileName).unlink()
    serverExpPath = Path("./data/test_jso_file_exp.json").resolve()
    defaultPath = Path("./data/test_jso.json").resolve()
    with open(defaultPath, "r") as f:
        defaultJso: Jso = json.load(f)

    jsoFile = JsoFile(serverFileName, defaultJso, td.allJds, td.root)
    errList = jsoFile.validate()
    if len(errList) != 0:
        errTxt = jsoFile.errListTxt(errList, isLong=True)
        raise Exception("Json load error: {}".format(errTxt))
    keys = ["Arow1", "Arow2"]
    refs = jsoFile.foreignKeyCheck(td.mainTab, keys)
    assert len(refs) == 9
    fromToKeys = {"Arow1": "Arow101",
                  "Arow2": "Arow202"}
    jsoFile.foreginKeyChg(fromToKeys, refs)
    mainTabJso = jsoFile.getJso(td.mainTab)
    mainTabJsoMod = dict()
    for key, row in mainTabJso.items():
        if key in fromToKeys:
            mainTabJsoMod[fromToKeys[key]] = row
        else:
            mainTabJsoMod[key] = row
    jsoFile.setJso(td.mainTab, mainTabJsoMod)
    errList = jsoFile.validate()
    assert len(errList) == 0
    jsoFile.save()
    keys = ["Arow101", "Arow202"]
    refs = jsoFile.foreignKeyCheck(td.mainTab, keys)
    assert len(refs) == 9
    flds = [tf.intf, tf.testtype]
    values = [99, 10]
    oldvalues = jsoFile.getJsoFlds(td.mainJd, flds)
    jsoFile.setJsoFlds(td.mainJd, flds, values)
    errPtrs = jsoFile.validate()
    assert len(errPtrs) == 0
    ptr = JsoPtr([td.mainJd], [], flds)
    newvalues = ptr.getValues(jsoFile.jso)
    assert values == newvalues
    jsoFile.rollback()
    newvalues = jsoFile.getJsoFlds(td.mainJd, flds)
    assert oldvalues == newvalues
    # saveExpFile(serverExpPath, jsoFile)
    with open(serverExpPath, "r") as f:
        expJso: Jso = json.load(f)
    assert jsoComp(jsoFile.jsoSaved, expJso, td.allJds, td.root)
