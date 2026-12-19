from typing import NewType

from disp.jsoflds import JsoDict


Jso = NewType("Jso", dict)


class JsoFile:
    def __init__(self,
                 fileName: str,
                 default: Jso,
                 jsoDicts: dict[str, JsoDict],
                 rootDict: JsoDict,
                 ):
        self.fileName = fileName
        self.default = default
        self.jsoDicts = jsoDicts
        self.rootDict = JsoDict
