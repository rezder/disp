
from disp.config import Config
from disp import guiflds as gf
from disp.flds import flds as ff
from disp.fldsdicts import jDicts as jd
from disp.guiflddefs import FldDef
from disp import units


def test_PathLinkFlds(tk_window):
    """
    Test input on two fields that is linked to one master input field
    and they works as filter.
    """
    conf = Config(isDefault=True)
    pathsJson, alarmsJson, bigsJson = conf.pathsGet()
    defaultVal = "navigation.courseRhumbline.nextPoint.distance"
    pathGf = FldDef(jd.paths.getJsoFld(ff.pathId),
                    44, 44, gf.FldOpt,
                    defaultVal=defaultVal,
                    isKey=True
                    )

    labelGf = FldDef(jd.paths.getJsoFld(ff.label),
                     4, 4, gf.FldOpt,
                     linkDef=gf.GuiFldLink(ff.label, ff.pathId),
                     defaultVal="COG")

    dpUnitGf = FldDef(jd.paths.getJsoFld(ff.dpUnit),
                      4, 4, gf.FldOpt,
                      linkDef=gf.GuiFldLink(ff.dpUnit, ff.pathId, True),
                      defaultVal=units.m)

    fldMaster: gf.FldOpt = pathGf.createFld(tk_window)
    fldMaster.setJsonObj(pathsJson)
    fldMaster.mainFrame.pack(fill="x")
    fldLabel: gf.FldOpt = labelGf.createFld(tk_window)
    fldLabel.mainFrame.pack(fill="x")
    fldUnit: gf.FldOpt = dpUnitGf.createFld(tk_window)
    fldUnit.mainFrame.pack(fill="x")
    fldMaster.jsonFilter.setSlave(fldLabel)
    fldMaster.jsonFilter.setSlave(fldUnit)
    assert fldMaster.validate()
    assert fldMaster.get() == defaultVal
