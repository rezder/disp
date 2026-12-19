
from disp.skdata import Buffer
from disp import units


def bufferEvaluation(values, buffer, expectVal):
    for v in values:
        isUpd, value = buffer.add(float(v), 0)
        if isUpd:
            print("Error expected:{} got {}".format(expectVal, value))
            print("Buffer: {}".format(buffer))
            assert value == expectVal


def test_buffers():
    b = Buffer(3, 3, units.m)
    isUpdate, value = b.add(1.5, 1)
    print(1.5)
    print(b)
    assert not isUpdate
    isUpdate, value = b.add(None, 1)
    print(None)
    print(b)
    assert not isUpdate
    isUpdate, value = b.add(2.5, 1)
    print(2.5)
    print(b)
    assert isUpdate, "Error expexted update and new value: {}".format(value)
    assert value == 2
    assert b.fregIx == 0
    assert b.ix == 0
    assert b.sum == 4
    assert b.no == 2

    isUpdate, value = b.add(3.0, 1)
    print(f"add {3}")
    print(b)
    isUpdate, value = b.add(4.0, 1)
    print(f"add {4}")
    print(b)
    isUpdate, value = b.add(5.0, 1)
    print("add: {5}")
    print(b)
    assert isUpdate
    assert value == 4
    assert b.fregIx == 0
    assert b.ix == 0
    assert b.sum == 12
    assert b.no == 3

    b2 = Buffer(4, 4, units.deg)
    values = [200, 189, 175, 201]
    bufferEvaluation(values, b2, 191)
    b2.clear()
    values = [1, 355, 356, 357]
    bufferEvaluation(values, b2, 357)
    b2.clear()
    values = [355, 356, 357, 1]
    bufferEvaluation(values, b2, 357)
