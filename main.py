from process import Process
from UI_proceessing import UI_processing
from ui_main import UI_main
from UI_error import UI_error
from exception import *
import time

import threading

class Main:
    uiMain = None
    process = None
    mainProcessThread = None
    uiProcessing = None

    def __init__(self):
        self.uiMain = UI_main()
        self.uiMain.mainloop()
        
        if not self.uiMain.result:
            return
        
        self.uiProcessing = UI_processing()
        self.process = Process(self.uiMain.s_o, self.uiMain.e_o, self.uiMain.s_s, self.uiMain.e_s, self.uiMain.ver, self.uiMain.number)
        

        self.mainProcessThread = threading.Thread(target=self.mainProcess, daemon=True)
        self.mainProcessThread.start()

        self.uiProcessing.mainloop()

    def mainProcess(self):
        step = 0
        while True:
            try:
                self.uiProcessing.setSerialNumber(self.process.serial_number)
                self.uiProcessing.mark_in_progress()
                self.uiProcessing.minimize_window()
                
                before_serial_number = self.process.serial_number
                if not self.process.detect_start:
                    self.process.startDetect()
                step = 1
                start = time.time()
                self.process.checkOCVAndSOC()
                end = time.time()
                print(f"스탭 1 걸린 시간: {end - start:.3f}초\n")

                start = time.time()
                step = 2
                self.process.checkFirmWareVersion()
                end = time.time()
                print(f"스탭 2 걸린 시간: {end - start:.3f}초\n")

                start = time.time()
                step = 3
                self.process.inputSerialNumber()
                end = time.time()
                print(f"스탭 3 걸린 시간: {end - start:.3f}초\n")

                start = time.time()
                step = 4
                self.uiProcessing.mark_complete()
                self.uiProcessing.mark_battery_notice("배터리를 뽑고 잠시 기다려 주세요.\n (지금 배터리를 꽂으면 안됩니다.)")
                self.uiProcessing.restore_window()
                self.process.waitBatteryConnect(self.uiProcessing)
                self.uiProcessing.mark_battery_notice("", False)
                end = time.time()
                print(f"스탭 4 걸린 시간: {end - start:.3f}초\n")
                
            except DisConnectBatteryException as e:
                self.process.batteryDisConnected = True
                # Data Memory 탭이 열려있을 수 있으므로 닫음. 닫혀있을 때 닫으려고 하면 예외가 발생할 수 있으므로 제외
                # 작업이 정상적으로 완료되지 않았는데 시리얼 값이 증가했을 수 있으므로 시리얼 값을 되돌림
                if step >= 3 and step != 4:
                    self.process.serial_number = before_serial_number
                self.error_message(e, "배터리 연결 불안정")
                continue

            except MisMatchFirmwareVersionException as e:
                self.error_message(e, "버전 불일치")
                continue

            except OutRangeOCVOrSOCException as e:
                self.error_message(e, "OCV, SOC 이상치")
                continue

            except Exception as e:
                # 작업이 정상적으로 완료되지 않았는데 시리얼 값이 증가했을 수 있으므로 시리얼 값을 되돌림
                if step >= 3 and step != 4:
                    self.process.serial_number = before_serial_number
                self.process.stopDetect()
                self.ui_error = UI_error("예기치 못한 에러", e)
                self.ui_error.show()
                raise Exception(f"예기치 못한 예외가 발생했습니다. 프로그램을 다시 시작해주세요.")
            
    def error_message(self, e, error_title):
        battery_notice_text = "작업을 다시 시작합니다\n배터리를 뽑고 잠시 기다려 주세요.\n(지금 배터리를 꽂으면 안됩니다.)"
        self.uiProcessing.mark_battery_notice(battery_notice_text)
        self.uiProcessing.deiconify()
        self.ui_error = UI_error(error_title, e)
        self.ui_error.show()
        self.process.waitBatteryConnect(self.uiProcessing, e)
        self.uiProcessing.mark_battery_notice("", False)

if __name__ == "__main__":
    main = Main()
