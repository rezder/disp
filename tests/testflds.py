from disp.fld import Fld
import testdom


class flds:
    key1 = Fld("key1",
               "Table 1 key",
               "Key 1",
               str
               )
    key2 = Fld("key2",
               "Table 2 key",
               "Key 2",
               str
               )
    key3 = Fld("key3",
               "Table 3 key",
               "Key 3",
               str
               )
    key4 = Fld("key4",
               "Table 4 key",
               "Key 4",
               str
               )

    txtf = Fld("txtf", "Text Field", "Txt Fld",
               str)

    txtf1 = Fld("txtf1", "Text1 Field", "Txt1 Fld",
                str)
    txtf2 = Fld("txtf2", "Text2 Field", "Txt2 Fld",
                str)

    mantxtf = Fld("mantxtf", "Mandatory Text Field", "Man txt Fld",
                  str)

    ref = Fld("ref", "Refference Field", "Ref Fld",
              str)

    testtype = Fld("testtype",
                   "Test Type",
                   "Test",
                   int,
                   toStr=testdom.shortTxt,
                   fromStr=testdom.noShort,
                   options=testdom.all(),
                   isDom=True
                   )

    testOpt = Fld("opt",
                  "Option",
                  "Option",
                  str)

    intf = Fld("intf",
               "Integer Fld",
               "Int",
               int,
               )
    intmanf = Fld("intmanf",
                  "Integer Mandatory Fld",
                  "Int Man",
                  int,
                  )
    floatf = Fld("floatf",
                 "Float Field",
                 "Float",
                 float
                 )
    floatf1 = Fld("floatf1",
                  "Float1 Field",
                  "Float1",
                  float
                  )
    slavef = Fld("slavef",
                 "Slave Field",
                 "Slave",
                 dict  # This is slave field
                 )
    boolf = Fld("boolf",
                "Boolean Field",
                "Bool",
                bool
                )
