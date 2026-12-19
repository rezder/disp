
from disp.config import Config
from disp.jsoflds import JsoPtr, ErrPtr
from disp.flds import flds as ff
from disp.jdicts import jDicts as jd


def test(conf):
    flds = [jd.conf, jd.paths]
    keys = ["navigation.courseRhumbline.nextPoint.distance"]
    ptr1 = JsoPtr(flds, keys, [ff.label])
    v = ptr1.path()
    e = "Conf->Paths->Path ID:navigation.courseRhumbline.nextPoint.distance"
    if v != e:
        print("Expected {} got {}".format(e, v))

    v = ptr1.path(isLong=False)
    e = "Path ID:navigation.courseRhumbline.nextPoint.distance"
    if v != e:
        print("Expected {} got {}".format(e, v))
    v = ptr1.getValues(conf)
    e = ["DIS"]
    if v != e:
        print("Expected {} got {}".format(e, v))
    ptr1 = JsoPtr([jd.conf, jd.views], keys=["Default"])
    ptr2 = JsoPtr([jd.poss], keys=["navigation.speedOverGround"])
    ptr = ptr1+ptr2

    v = ptr.getRow(conf)
    d = dict()
    d["pos"] = 1
    if v != d:
        print("Expected {} got {}".format(e, v))

    ptr = JsoPtr([jd.conf, jd.views, jd.poss], keys=["Default"])
    assert len(ptr.getRows(conf)) == 4

    ptr = JsoPtr([jd.conf, jd.paths], [])
    v = len(ptr.getRows(conf))
    if v != 8:
        print("Expected {} got {}".format(e, v))
    ptr = JsoPtr([jd.conf, jd.paths], [])
    dicts = [jd.conf, jd.views, jd.poss,]
    keys = ["Default", "navigation.speedOverGround"]
    ptr = JsoPtr(dicts, keys, [ff.pos])
    v = ptr.getValues(conf)
    e = [1]
    if v != e:
        print("Expected {} got {}".format(e, v))

    dicts = [jd.conf, jd.paths]
    keys = ["navigation.courseRhumbline.nextPoint.bearingTrue"]
    flds = [ff.skUnit]
    ptr = JsoPtr(dicts, keys, flds)
    ptrs = [ptr]
    errTxt = "@@ has wrong {}:{}".format(ff.skUnit.shortHeader, 20)
    errPtr = ErrPtr(ptrs, errTxt)
    print(errPtr.toStr(isLong=True))
    print(errPtr.toStr(isLong=False))


def main():

    conf = Config(isDefault=True)
    test(conf.conff)


if __name__ == "__main__":
    main()
