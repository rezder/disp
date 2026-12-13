"""
Tests domain unit(0),flow(1),init(10),connection(11),speed(20)
"""

unit = 0
flow = 1
init = 10
connection = 11
speed = 20


shorts = {0: "unit",
          1: "flow",
          10: "init",
          11: "connection",
          20: "speed",
          }

invShorts = {"unit": 0,
             "flow": 1,
             "init": 10,
             "connection": 11,
             "speed": 20,
             }


def all() -> set[int]:
    return set(shorts.keys())


def shortTxt(no) -> str:
    return shorts[no]


def noShort(txt) -> int:
    return invShorts[txt]
