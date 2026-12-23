import json
from pathlib import Path
from disp.jso import Jso, JsoFile, jsoComp
from testdicts import jDicts as td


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
        errTxt = ""
        errNo = len(errList)
        if errNo != 0:
            errTxt = "{} contain {} errors!".format(td.root.header, errNo)
            for e in errList:
                errTxt = errTxt + "\n" + e.toStr(isLong=True)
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
    #  TODO get and set values and rollback
    # saveExpFile(serverExpPath, jsoFile)  # TODO remove
    with open(serverExpPath, "r") as f:
        expJso: Jso = json.load(f)
    assert jsoComp(jsoFile.jsoSaved, expJso, td.allJds, td.root)
