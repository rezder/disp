import tkinter as tk
import time
import weakref

from disp.gui import BORDER_COLOR, BORDER_WIDTH
from disp import guistatus
from disp import guidisp
from disp import guimenu
from disp import guialarms
from disp import guipaths
from disp import guidispconf
from disp.guisettings import Sett
from disp.server import DispServer
from disp.fldsdicts import jDicts as jd


class GuiDispServer:
    """
    The gui of the display server.
    """
    def __init__(self, tkRoot: tk.Toplevel, appDoneCb=None):
        self.statusLoopId = None
        self.appDoneCb = appDoneCb
        self.window = tk.Toplevel(tkRoot, name="server")
        self.isDoneVar = tk.BooleanVar(master=self.window, value=False)
        #  Addes class name to help desktop top envirement
        self.window.title("Display Server")
        self.server = DispServer()

        weak_logger = weakref.WeakMethod(self.logger)

        def log_proxy(*args, **kwargs):
            fn = weak_logger()
            if fn is not None:
                fn(*args, **kwargs)

        # Main Frames
        self.leftFrame = tk.Frame(self.window,
                                  highlightthickness=BORDER_WIDTH,
                                  highlightbackground=BORDER_COLOR)
        self.leftFrame.pack(side=tk.LEFT,
                            fill=tk.Y,
                            expand=True,
                            padx=(0, 10))

        self.centreFrame = tk.Frame(self.window,
                                    highlightthickness=BORDER_WIDTH,
                                    highlightbackground=BORDER_COLOR)
        self.centreFrame.pack(side=tk.LEFT,
                              fill=tk.Y,
                              expand=True,
                              padx=(0, 10))

        self.rightFrame = tk.Frame(self.window,)
        self.rightFrame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Right Frame
        self.stButton = guistatus.Button(self.window,
                                         self.server.start,
                                         self.server.stop,
                                         self.server.stopClean)

        self.statusGui = guistatus.Status(self.window,
                                          self.rightFrame,
                                          self.stButton,
                                          self.server.getStatus)
        self.statusGui.mainFrame.pack()

        # Left Frame
        self.dispListGui = guidisp.List(self.leftFrame,
                                        self.server.chgDispView)

        self.dispListGui.show()
        self.dispListGui.mainFrame.pack()

        # Centre Frame
        self.alarmsGui = guialarms.Alarms(self.window,
                                          self.centreFrame,
                                          self.server.alarmDisable)

        self.alarmsGui.mainFrame.pack()

        # Menu bar
        self.menuBar = tk.Menu(self.window, tearoff=0)

        # Menu settings
        menuSettings = tk.Menu(self.menuBar, tearoff=0)
        # Paths
        pathsFrame, pathsWin = guimenu.addWinMenuItem(self.window,
                                                      menuSettings,
                                                      jd.paths.header
                                                      )
        self.pathsGui = guipaths.Paths(pathsWin,
                                       pathsFrame,
                                       log_proxy,
                                       self.server.pathsSave)
        self.pathsGui.mainFrame.pack()
        self.pathsGui.show(*self.server.conf.pathsGet())
        # Displays conf
        dispsFrame, dispsWin = guimenu.addWinMenuItem(self.window,
                                                      menuSettings,
                                                      jd.displays.header)
        self.dispsGui = guidispconf.Disp(dispsWin,
                                         dispsFrame,
                                         log_proxy,
                                         self.server.displaysSave,
                                         self.server.conf.getSubPort(),
                                         self.server.newDispIdValidation)
        self.dispsGui.mainFrame.pack()
        self.dispsGui.show(*self.server.conf.dispsGet())
        # Sett conf
        settFrame, settWin = guimenu.addWinMenuItem(self.window,
                                                    menuSettings,
                                                    "Misc")
        self.settGui = Sett(settWin,
                            settFrame,
                            self.server.settingsSave)
        self.settGui.mainFrame.pack()
        self.settGui.show(self.server.conf.settingsGet())

        # Add  Menu bar

        self.menuBar.add_cascade(label="Settings",
                                 menu=menuSettings)

        self.window.config(menu=self.menuBar)

        # Gui inter connectioncs
        self.stButton.subscribeOnOff(self.alarmsGui.serverOnOff)
        self.stButton.subscribeOnOff(self.dispListGui.serverOnOff)

        self.statusGui.subscribeOns(self.dispListGui.displayOns)
        self.statusGui.subscribeAlarms(self.alarmsGui.alarmMsg)

        self.pathsGui.subScribePathUpd(self.dispsGui.pathsChg)
        self.settGui.subScribeUpd(self.dispsGui.settingsUpd)

        # window callbacks
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

    def logger(self, txt):
        self.statusGui.write(txt)
        self.window.update_idletasks()

    def on_closing(self):
        self.logger("Clossing server")
        self.window.update_idletasks()
        self.statusGui.updateStatus()
        while not self.server.stop():
            print("Waiting for stop to return")
            time.sleep(1)
        self.window.after(1000, self.on_closingStopCheck)
        if not self.isDoneVar.get():
            self.window.wait_variable(self.isDoneVar)  # wait for done
        del self.isDoneVar
        time.sleep(2)  # time to read
        if self.window.winfo_exists():
            self.window.destroy()
        if self.appDoneCb is not None:  # report done
            self.appDoneCb()

    def on_closingStopCheck(self):
        self.statusGui.updateStatus()
        if self.server.stopClean():
            self.window.update_idletasks()
            if self.statusLoopId is not None:  # cancel last status loop
                self.window.after_cancel(self.statusLoopId)
                self.statusLoopId = None
            self.isDoneVar.set(True)  # report done
        else:
            self.window.after(2000, self.on_closingStopCheck)

    def start(self):
        self.window.after(1000, self.statusLoop())
        self.window.mainloop()

    def statusLoop(self):
        self.statusGui.updateStatus()
        self.statusLoopId = self.window.after(3000, self.statusLoop)


def main():
    # tk.NoDefaultRoot()
    root = tk.Tk(className="Disp")
    root.withdraw()
    dp = GuiDispServer(root, root.destroy)
    dp.start()


if __name__ == "__main__":
    main()
