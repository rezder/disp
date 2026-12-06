
from disp.config import Config
from disp.jsonptr import JsoPtr
from disp.flds import flds as ff
from disp.flds import fldsDict as fd


def test(conf):
    flds = [fd.paths, ff.label]
    keys = ["navigation.courseRhumbline.nextPoint.distance"]
    ptr1 = JsoPtr(flds, keys)
    v = ptr1.getValue(conf)
    e = "DIS"
    if v != e:
        print("Expected {} got {}".format(e, v))
    flds = [fd.paths]
    ptr = JsoPtr(flds, keys)
    print(ptr1+ptr)

    print(ptr.getRow(conf))
    ptr = JsoPtr([fd.paths], [])
    print(len(ptr.getRows(conf)))
    flds = [fd.views, fd.poss, ff.pos]
    keys = ["Default", "navigation.speedOverGround"]
    ptr = JsoPtr(flds, keys)
    v = ptr.getValue(conf)
    e = 1
    if v != e:
        print("Expected {} got {}".format(e, v))


def main():
    conf = Config(isDefault=True)
    d = conf.conf
    test(d)


if __name__ == "__main__":
    main()
