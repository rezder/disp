
from disp.guiflddefs import FldDef
from testflds import flds as tf
from testdicts import jDicts as td
from disp import guiflds as gf
import testdom
from disp.jsoflds import jsoSimpleComp, jsoInerJoin, jsoOuterJoin
from disp import empty
from disp.fld import Fld


def test_FldDef():
    fromF = FldDef(tf.floatf, 10, 3, gf.FldEntry)
    jf = td.allJds[td.mainTab.jId].getJsoFld(tf.floatf)
    fromJF = FldDef(jf, 10, 3, gf.FldEntry)

    assert fromF == fromF
    assert not fromF != fromF
    assert fromJF == fromJF
    assert not fromJF != fromJF


def test_tkFld_boolean(tk_window):
    guiFld = FldDef(tf.boolf, 10, 4, gf.FldBool, defaultVal=False)
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    assert not tkFld.get(), "Check default value is false"
    tkFld.show(True)
    assert tkFld.get(), "Check new value is true"


def test_FldOpt(tk_window):
    jsofld = td.allJds[td.mainJd.jId].getJsoFld(tf.testtype)
    guiFld = FldDef(jsofld, 4, 5, gf.FldOpt,
                    defaultVal=testdom.flow
                    )

    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    assert tkFld.get() == testdom.flow, "test default value"
    v = testdom.init
    tkFld.show(v)
    assert v == tkFld.get()
    tkFld.setError(True)
    tkFld.removeOpt(testdom.connection)
    tkFld.addOpt(testdom.connection)
    tkFld.replaceOpts([0, 1, 10, 20])
    assert v == tkFld.get()


def test_Join(fix_jso):
    json2 = fix_jso[td.mainJd.jId][td.mainTab.jId]
    json1 = fix_jso[td.mainJd.jId][td.keyRefTab.jId]
    inner = jsoInerJoin(json1, json2)
    assert len(inner) == 2

    df = {tf.txtf1.jId: "Hvad 2",
          tf.floatf1.jId: 22.0}
    outer = jsoOuterJoin(json2, json1, df)
    assert len(outer) == 3
    assert outer["Arow2"][tf.floatf1.jId] == 22.0


def test_FldJsonOpt(fix_jso, tk_window):
    mainTab = fix_jso[td.mainJd.jId][td.mainTab.jId]
    jsofld = td.allJds[td.mainTab.jId].getJsoFld(tf.key1)
    guiFld = FldDef(jsofld, 10, 6, gf.FldOpt,
                    defaultVal="Arow2"
                    )
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    assert tkFld.get() == "Arow2", "test default value"
    tkFld.setJsonObj(mainTab)
    assert tkFld.get() == "Arow2", "legal value still there"
    tkFld.show("Arow1")
    assert tkFld.validate()
    assert tkFld.get() == "Arow1", "legal value still there"

    link = gf.GuiFldLink(tf.txtf, tf.testOpt)
    defkey = "Arow2"
    defVal = mainTab[defkey][tf.txtf.jId]
    guiFld = FldDef(tf.testOpt, 10, 6, gf.FldOpt,
                    linkDef=link,
                    defaultVal=defVal
                    )
    tkFld = guiFld.createFld(tk_window)
    tkFld.setJsonObj(mainTab)
    tkFld.mainFrame.pack(fill="x")
    assert tkFld.get() == defVal, "Test default value"
    v = "Main help"
    tkFld.show(v)
    assert tkFld.validate()
    assert tkFld.get() == v


def test_FldDict(tk_window):
    guiFld = FldDef(tf.slavef,
                    10,
                    4,
                    gf.FldLabel,
                    isVis=False
                    )
    tkFld = guiFld.createFld(tk_window)
    d = {"rho": 1,
         "thk": 3}
    tkFld.show(d)
    dout = tkFld.get()
    assert jsoSimpleComp(d, dout)


def test_FldEntry(tk_window):
    intf = Fld("entryInt",
               "Long Int",
               "Sh Int",
               int,
               )
    guiFld = FldDef(intf, 10, 5, gf.FldEntry)
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    assert not tkFld.validate()
    v = 4
    tkFld.show(v)
    assert tkFld.validate()
    assert tkFld.get() == v
    tkFld.setError(True)

    intf = Fld("errorInt",
               "Error Int",
               "Err Int",
               int,
               )
    guiFld = FldDef(intf, 10, 5, gf.FldEntry,
                    empty=empty.noZero, defaultVal=0)
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    assert not tkFld.validate()
    assert tkFld.get() == 0
    v = 4
    tkFld.show(v)
    assert tkFld.validate()
    assert tkFld.get() == v

    textf = Fld("entrystr",
                "Entry String",
                "Ent Str",
                str
                )
    guiFld = FldDef(textf, 8, 5, gf.FldEntry)
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    tkFld.show("")
    assert tkFld.validate()


def test_Fld_Non_Mandatory(tk_window):

    textf = Fld("nonmanstr",
                "Non Mandatory String",
                "Non Man",
                str,
                toStr=str,
                fromStr=gf.strRaise,
                )
    guiFld = FldDef(textf, 8, 5, gf.FldEntry, isMan=False)
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    tkFld.show("")  # gf.strRaise return None
    assert tkFld.get() is None
    assert tkFld.validate()
    floatf = Fld("min",
                 "Min Value",
                 "Min",
                 float
                 )
    guiFld = FldDef(floatf,
                    10,
                    4,
                    gf.FldEntry,
                    empty=empty.noNaN,
                    isMan=False
                    )
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    tkFld.show("")  # should raise a value error
    assert tkFld.get() is None
    assert tkFld.validate()


def test_FldLabel(tk_window):
    labelf = Fld("label",
                 "test4Label",
                 "label",
                 str
                 )
    guiFld = FldDef(labelf, 15, 5, gf.FldLabel)
    tkFld = guiFld.createFld(tk_window)
    tkFld.mainFrame.pack(fill="x")
    tkFld.show("asdfh34j")
    assert tkFld.validate()

    tkFld = gf.FldLabelHead(tk_window, labelf)
    tkFld.mainFrame.pack(fill="x")
    tkFld.fldLabelOut.configure(bg="blue")


def test_FldLinked(tk_window, fix_jso):

    mainTabJso = fix_jso[td.mainJd.jId][td.mainTab.jId]
    mainTabJd = td.allJds[td.mainTab.jId]
    masterJsoFld = mainTabJd.getJsoFld(tf.key1)
    slave1JsoFld = mainTabJd.getJsoFld(tf.txtf)
    slave2JsoFld = mainTabJd.getJsoFld(tf.testtype)
    # slave2Fld = tf.testOpt

    masterGuiFld = FldDef(masterJsoFld, 6, 6, gf.FldOpt,
                          defaultVal="Arow2")
    masterTkFld: gf.FldOpt = masterGuiFld.createFld(tk_window)
    masterTkFld.mainFrame.pack(fill="x")
    masterTkFld.setJsonObj(mainTabJso)

    slaveLink1 = gf.GuiFldLink(slave1JsoFld.fld,
                               masterJsoFld.fld,
                               True)
    slaveLink2 = gf.GuiFldLink(slave2JsoFld.fld,
                               masterJsoFld.fld,
                               True)
    slave1GuiFld = FldDef(slave1JsoFld, 10, 10, gf.FldOpt,
                          linkDef=slaveLink1,
                          defaultVal="Help")
    slave1TkFld = slave1GuiFld.createFld(tk_window)
    slave1TkFld.mainFrame.pack(fill="x")

    slave2GuiFld = FldDef(slave2JsoFld.fld, 10, 10, gf.FldOpt,
                          linkDef=slaveLink2,
                          defaultVal=testdom.unit)
    slave2TkFld = slave2GuiFld.createFld(tk_window)
    slave2TkFld.mainFrame.pack(fill="x")
    masterTkFld.jsonFilter.setSlave(slave1TkFld)
    masterTkFld.jsonFilter.setSlave(slave2TkFld)
    assert masterTkFld.validate()
    assert masterTkFld.get() == "Arow2"
