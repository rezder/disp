import asyncio

from disp.status import Status
from disp.skdata import Alarm


async def test_alarm():
    status = Status()
    path = "environment.depth.belowTransducer"
    label = "DBT"
    max = None
    min = 1.7
    minTime = 4
    alarm = Alarm(path, label, max, min, minTime, status)
    raiseAlarm = alarm.eval(1.8)
    assert not raiseAlarm, "Did not expect an alarm at 1.8"
    raiseAlarm = alarm.eval(1.6)  # Alarm is triggered
    await asyncio.sleep(1)
    assert raiseAlarm, "Expected an alarm"
    await asyncio.sleep(1)  # start loop 4 second task
    raiseAlarm = alarm.eval(1.8)
    assert raiseAlarm, "Expected an alarm as alarm is triggered"
    await asyncio.sleep(4)
    raiseAlarm = alarm.eval(1.8)
    assert not raiseAlarm, "Did not expect an alarm as time have pased"
