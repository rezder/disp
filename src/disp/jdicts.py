
from disp.jsoflds import JsoDict, ErrPtr, JsoPtr
from disp.flds import flds as ff
from disp import units
from disp import empty


def valPaths(path, ptr, paths) -> list[ErrPtr]:
    errs = list()
    if path[ff.bufFreq.jId] > path[ff.bufSize.jId]:
        v = path[ff.bufFreq.jId]
        txt = "@@: {} should not be bigger than {}"
        err = ErrPtr([ptr+[ff.bufFreq, ff.bufSize]],
                     txt.format(ff.bufFreq.shortHeader,
                                ff.bufSize.shortHeader))
        errs.append(err)
    if len(path[ff.label.jId]) > 3:
        label = path[ff.label.jId]
        txt = "@@: has a {}:{}  that is too long: max 3 char."
        err = ErrPtr([ptr+[ff.label]], txt.format(ff.label.jId, label))
        errs.append(err)
    if path[ff.skUnit.jId] == units.txt:
        if path[ff.dpUnit.jId] != units.txt:
            uVal = units.shortTxt(units.txt)
            txt = "@@ have {} sat to {} so {} should be the same"
            txt = txt.format(ff.skUnit.jId,
                             uVal,
                             ff.dpUnit.jId)
            err = ErrPtr([ptr+[ff.skUnit, ff.dpUnit]], txt)
            errs.append(err)
        if path[ff.bufSize.jId] != 0:
            v = path[ff.bufSize.jId]
            txt = "@@:{} should be zero not {} when {} is {}"
            err = ErrPtr([ptr+[ff.bufSize, ff.skUnit.jId]],
                         txt.format(ff.bufSize.jId, v, ff.skUnit.jId, uVal))
            errs.append(err)
    return errs


def valAlarms(alarm, ptr, alarms) -> list[ErrPtr]:
    """
    This should check if a row in a larms have at least
    on max or min value as both are optional
    """
    errs = list()
    if len(alarm) == 0:
        txt = "@@ has no alarms"
        err = ErrPtr([ptr], txt)
        errs.append(err)
    return errs


class jDicts:
    allJds: dict[str, JsoDict] = dict()
    conf = JsoDict("conf", "Server Configuration", "Conf",
                   isEmptyOk=False)

    paths = JsoDict("paths", "Paths", "Paths",
                    isEmptyOk=False,
                    isTab=True,
                    valCb=valPaths)
    paths.addFld(ff.pathId, empty.noEmpty, isKey=True)
    paths.addFld(ff.minPer, empty.noZero)
    paths.addFld(ff.dec, empty.ok)
    paths.addFld(ff.skUnit, empty.ok)
    paths.addFld(ff.dpUnit, empty.ok)
    paths.addFld(ff.label, empty.noEmpty)
    paths.addFld(ff.bufSize, empty.ok)
    paths.addFld(ff.bufFreq, empty.ok)
    allJds[paths.jId] = paths

    conf.addDict(paths)
    pathsPtr = JsoPtr([conf, paths])

    alarms = JsoDict("alarms", "Alarms", "Alarms",
                     isEmptyOk=True,
                     isTab=True,
                     valCb=valAlarms)
    alarms.addFld(ff.pathId, empty.noEmpty, isKey=True, foreignTabPtr=pathsPtr)
    alarms.addFld(ff.min, empty.noNaN, isMan=False)
    alarms.addFld(ff.max, empty.noNaN, isMan=False)
    allJds[alarms.jId] = alarms
    conf.addDict(alarms)

    bigs = JsoDict("bigs", "Bigs", "Bigs",
                   isEmptyOk=True,
                   isTab=True)
    bigs.addFld(ff.pathId, empty.noEmpty, isKey=True, foreignTabPtr=pathsPtr)
    bigs.addFld(ff.limit, empty.noZero)
    bigs.addFld(ff.dpUnit, empty.ok)
    bigs.addFld(ff.dec, empty.ok)
    allJds[bigs.jId] = bigs
    conf.addDict(bigs)

    poss = JsoDict("poss", "Positions", "Poss",
                   isEmptyOk=True,
                   isTab=True)
    poss.addFld(ff.pathId, empty.noEmpty, isKey=True, foreignTabPtr=pathsPtr)
    poss.addFld(ff.pos, empty.ok)
    allJds[poss.jId] = poss

    views = JsoDict("views", "Views", "Views",
                    isEmptyOk=False,
                    isTab=True)
    views.addFld(ff.viewId, empty.noEmpty, isKey=True)
    views.addDict(poss)
    allJds[views.jId] = views
    conf.addDict(views)
    viewsPtr = JsoPtr([conf, views])

    displays = JsoDict("displays", "Displays", "Displays",
                       isEmptyOk=True, isTab=True)
    displays.addFld(ff.dispId, empty.noEmpty, isKey=True)
    displays.addFld(ff.view, empty.noEmpty, foreignTabPtr=viewsPtr)
    allJds[displays.jId] = displays
    conf.addDict(displays)
    dispPtr = JsoPtr([conf, displays])

    macs = JsoDict("macs", "MAC Addresses", "MACs",
                   isEmptyOk=True, isTab=True)
    macs.addFld(ff.dispId, empty.noEmpty, isKey=True, foreignTabPtr=dispPtr)
    macs.addFld(ff.addr, empty.noEmpty)
    macs.addFld(ff.disable, empty.ok)
    allJds[macs.jId] = macs
    conf.addDict(macs)

    conf.addFld(ff.broadCP, empty.noZero)
    conf.addFld(ff.interface, empty.noEmpty)
    conf.addFld(ff.dissub, empty.ok)

    allJds[conf.jId] = conf
