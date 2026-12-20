from disp.jsoflds import JsoPtr, ErrPtr
from testdicts import jDicts as td
from testflds import flds as tf
import testdom


def test_ptrs(fix_jso):
    jso = fix_jso

    jsoDicts = [td.root, td.mainTab]
    keys = ["Arow1"]
    ptr = JsoPtr(jsoDicts, keys, [tf.txtf])
    assert ptr.path() == "Main JD->MTab->Key 1:Arow1"
    assert ptr.path(isLong=False) == "Key 1:Arow1"
    assert ptr.getValues(jso) == ["Main help"]

    ptr1 = JsoPtr([td.root, td.parrentTab], keys=["Crow2"])
    ptr2 = JsoPtr([td.childTab], keys=["Drow1"])
    ptr = ptr1+ptr2
    row = ptr.getRow(jso)
    assert row[tf.txtf2.jId] == "Drum"

    ptr = JsoPtr([td.root, td.parrentTab, td.childTab],
                 keys=["Crow1"])
    assert len(ptr.getRows(jso)) == 2

    ptr = JsoPtr([td.root, td.mainTab])
    assert len(ptr.getRows(jso)) == 3

    jsoDicts = [td.root, td.parrentTab, td.childTab]
    keys = ["Crow3", "Drow7"]
    ptr = JsoPtr(jsoDicts, keys, [tf.txtf2])
    assert ptr.getValues(jso) == ["Fleut"]

    jsoDicts = [td.root, td.mainTab]
    keys = ["Arow1"]
    flds = [tf.testtype]
    ptr = JsoPtr(jsoDicts, keys, flds)
    ptrs = [ptr]
    errTxt = "@@ has wrong {}:{}!".format(tf.testtype.jId,
                                          testdom.shortTxt(0))
    errPtr = ErrPtr(ptrs, errTxt)
    expt = "Main JD->MTab->Key 1:Arow1 has wrong testtype:unit!"

    assert errPtr.toStr() == expt
    expt = "Key 1:Arow1 has wrong testtype:unit!"
    assert errPtr.toStr(isLong=False) == expt


