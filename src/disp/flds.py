
from disp import units
from disp.fld import Fld


class flds:
    pathId = Fld("pathId",  # Maybe all should be id
                 "Path ID",
                 "Path ID",
                 str
                 )
    viewId = Fld("viewId", "View ID", "View ID",
                 str)

    view = Fld("view", "View", "View",
               str
               )

    dispId = Fld("dispId", "Display ID", "Dis. ID",
                 str
                 )

    minPer = Fld("minPeriod",
                 "Min Period",
                 "Min Per",
                 int
                 )
    dec = Fld("decimals",
              "Decimals",
              "Dec.",
              int
              )
    label = Fld("label",
                "Label",
                "Label",
                str
                )
    skUnit = Fld("units",
                 "Signal k Unit",
                 "Sk Unit",
                 int,
                 toStr=units.shortTxt,
                 fromStr=units.noShort,
                 options=units.all(),
                 isDom=True)
    dpUnit = Fld("dispUnits",
                 "Display Unit",
                 "Dp Unit",
                 int,
                 toStr=units.shortTxt,
                 fromStr=units.noShort,
                 options=units.all(),
                 isDom=True)
    bufSize = Fld("bufSize",
                  "Buffer Size",
                  "Buf Size",
                  int
                  )
    bufFreq = Fld("bufFreq",
                  "Buffer Frequence",
                  "Buf Freq",
                  int
                  )
    min = Fld("min",
              "Min Value",
              "Min",
              float
              )
    max = Fld("max",
              "Max Value",
              "Max",
              float
              )
    val = Fld("val", "Value", "Value",
              float)
    limit = Fld("limit",
                "Limit",
                "Limit",
                int
                )
    pos = Fld("pos",
              "Position",
              "Pos",
              int
              )
    disable = Fld("isDisable",
                  "Disable",
                  "Disable",
                  bool
                  )
    addr = Fld("addr",
               "Address",
               "Addr",
               str
               )
    broadCP = Fld("broadcastPort",
                  "Broadcast Port",
                  "BC Port",
                  int
                  )
    interface = Fld("interface",
                    "Wifi Interface",
                    "Wifi",
                    str)
    dissub = Fld("disableSubServer",
                 "Disable Subscriber Server",
                 "Dis Sub",
                 bool
                 )
    poss = Fld("poss",
               "Positions",
               "Poss",
               dict  # This is slave field
               )
