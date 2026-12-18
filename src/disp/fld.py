import json


def fromStrBool(txt: str) -> bool:
    res = True
    if txt == "False":
        res = False
    elif txt == "True":
        res = True
    else:
        raise ValueError("String not possible to translate")
    return res


class Fld:
    """
    This field describes a general field it is before json and gui
    and ment to be reused many places.
    """
    def __init__(self,
                 jId: str,
                 header: str,
                 shortHeader: str,
                 fType: type,
                 toStr=None,
                 fromStr=None,
                 isDom: bool = False,
                 options:  list | None = None
                 ):
        self.header = header
        self.shortHeader = shortHeader
        self.fType = fType
        self.toStr = toStr
        self.fromStr = fromStr
        if toStr is None:
            self.toStr = str
            self.fromStr = fType
            if fType is bool:
                self.fromStr = fromStrBool
        self.isDict = False
        if fType == dict:
            self.isDict = True
            if toStr is None:
                self.toStr = json.dumps
                self.fromStr = json.loads
        self.align = "w"
        if fType in [float, int] and not isDom:
            self.align = "e"
        self.jId = jId
        self.isDom = isDom
        self.options = options

    def getStr(self, size) -> str:
        match size:
            case 0: return self.jId
            case 1: return self.shortHeader
            case 2: return self.header

    def __repr__(self) -> str:
        txt = "Fld: {}".format(self.jId)
        return txt

    def __eq__(self, o):
        return o is self

    def txtList(flds: list, size: int) -> str:
        """
        Returns a nice list flds as a string.
        :param flds: The fld list
        :param size: The size of headers used
        0 1 2 2 biggest
        :return: udpDisplay/bleDisplay/None
        """
        tl = ""
        for f in flds:
            tl = tl + f.getStr(size)+","
        tl = tl[:-1]
        return tl
