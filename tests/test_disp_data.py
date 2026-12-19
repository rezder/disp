
from disp.skdata import SkData
from disp.status import Status
from disp.config import Config
from disp.skdata import Buffer
from disp.dispdata import DispData
from disp.handler import parseSkUpdates
from disp import units


def getSubSk(skData):
    msg = '{"context": "*", "unsubscribe": [{"path": "*"}]}'
    assert skData.msgUnsubAll() == msg


def checkBytesLen(buff):
    bufLenght = len(buff)
    assert bufLenght == 14


def pathNoBuffer(pathId,
                 value,
                 exp,
                 expms,
                 pos,
                 skData):
    path = skData.getPath(pathId)
    dd = path.createDispData(value)
    b = dd.encode(pos)
    checkBytesLen(b)
    assert dd.value == exp
    assert b == expms


def pathBuffer(pathId, values, exp, expms, pos, skData: SkData):
    path = skData.getPath(pathId)
    size = path.buffer.size
    freq = path.buffer.freqNo

    assert size == len(values), "Error data is not usefull"
    for i in range(len(values)):
        v = values[i]
        dd = path.createDispData(v)
        if i != freq-1:
            assert dd is None
        else:
            b = dd.encode(pos)
            checkBytesLen(b)
            assert dd.value == exp
            assert b == expms


def pathCreateMsgCheck(skData: SkData, status: Status, conf: Config):
    path = "environment.depth.belowTransducer"
    value = 7.0
    exp = 7.0
    pos = 2
    expms = b'\x02\x01\x00\x00m\x00\x00\x00DBT70\x00'
    pathNoBuffer(path, value, exp, expms, pos, skData)

    path = "navigation.courseRhumbline.nextPoint.ID"
    value = "016"
    exp = "016"
    pos = 2
    expms = b'\x02\x00\x00\x00txt\x00ID\x00016'
    pathNoBuffer(path, value, exp, expms, pos, skData)

    path = "navigation.speedOverGround"
    values = [10.0, 5.0, 10.0, 3.0]
    pos = 3
    exp = 13.6
    expms = b'\x03\x01\x00\x00knotSOG136'
    pathBuffer(path, values, exp, expms, pos, skData)

    path = "navigation.speedOverGround"
    values = [None, None, None, None]
    pos = 3
    exp = None
    expms = b'\x03\x01\x00\x00knotSOGNON'
    pathBuffer(path, values, exp, expms, pos, skData)

    path = "navigation.courseOverGroundTrue"
    values = [3.12, 3.12, 3.14, 3.14]
    pos = 0
    exp = 179
    expms = b'\x00\x00\x00\x00deg\x00COG179'
    pathBuffer(path, values, exp, expms, pos, skData)

    skData.clearBuffers()
    values = [6.24, 6.24, 0, 0]
    pos = 0
    exp = 359
    expms = b'\x00\x00\x00\x00deg\x00COG359'
    pathBuffer(path, values, exp, expms, pos, skData)

    path = "navigation.courseRhumbline.crossTrackError"
    value = -122
    exp = -122
    pos = 3
    expms = b'\x03\x00\x01\x00m\x00\x00\x00XTE122'
    pathNoBuffer(path, value, exp, expms, pos, skData)

    value = 122
    exp = 122
    pos = 2
    expms = b'\x02\x00\x00\x00m\x00\x00\x00XTE122'
    pathNoBuffer(path, value, exp, expms, pos, skData)

    value = 1928
    exp = 1928
    pos = 1
    expms = b'\x01\x00\x00\x00m\x00\x00\x00XTE999'
    pathNoBuffer(path, value, exp, expms, pos, skData)

    path = "navigation.courseRhumbline.nextPoint.distance"
    value = 1600
    pos = 3
    exp = 0.9
    expms = b'\x03\x01\x00\x00nm\x00\x00DIS09\x00'
    pathNoBuffer(path, value, exp, expms, pos, skData)

    value = 1000
    pos = 1
    exp = 0.5
    expms = b'\x01\x01\x00\x00nm\x00\x00DIS05\x00'
    pathNoBuffer(path, value, exp, expms, pos, skData)

    with open("./data/testskdata.json", "r") as f:
        skMsg = f.read()
        ddDict = parseSkUpdates(skMsg, skData, status)
        msgs = list()
        msgs.append(b'\x01\x00\x01\x00m\x00\x00\x00DIS120')
        msgs.append(b'\x01\x01\x00\x00knotSTW41\x00')
        msgs.append(b'\x02\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00')
        i = 0
        for path, dd in ddDict.items():
            assert dd.encode(1) == msgs[i]
            i = i+1


def test_buffer():
    b = Buffer(4, 4, units.m)
    isUpdate, value = b.add(1.5, 1)
    assert not isUpdate
    isUpdate, value = b.add(None, 1)
    assert not isUpdate
    isUpdate, value = b.add(1.5, 1)
    assert not isUpdate
    isUpdate, value = b.add(1.5, 1)
    assert isUpdate
    assert value == 1.5
    assert b.fregIx == 0
    assert b.ix == 0
    assert b.sum == 4.5
    assert b.no == 3


def dispDataEncoding(dp: DispData, expms):
    pos = 1
    buff = dp.encode(pos)
    assert buff == expms
    dpcopy = DispData.decode(buff)
    assert dpcopy.value == dp.value, "should only be a rounding error"
    assert dpcopy.encode(pos) == expms

    if dp.encode(pos) != dpcopy.encode(pos):
        print("decoded copy deviates")


def test_disp_data():
    status = Status()
    conf = Config(isDefault=True)
    skData = SkData(conf, status)

    getSubSk(skData)

    pathCreateMsgCheck(skData, status, conf)

    b = DispData.encodeClear(2)
    expmsg = b'\x02\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    assert b == expmsg
    checkBytesLen(b)
    assert conf.getBroadcastIp().find("255") != -1

    dp = DispData(1.2, 1, "SOG", 0, False)
    expms = b'\x01\x01\x00\x00m\x00\x00\x00SOG12\x00'
    dispDataEncoding(dp, expms)
