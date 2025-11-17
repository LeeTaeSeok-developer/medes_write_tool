from pywinauto import Application
from pywinauto.keyboard import send_keys
from pywinauto.findwindows import ElementNotFoundError
from exception import *
import time
import re
import refresh
from comtypes import COMError

_UIA_STALE_HRESULTS = {0x80040201}  # UIA_E_ELEMENTNOTAVAILABLE

def is_uia_stale_error(e: Exception) -> bool:
    # 1) COMError + hresult 체크 (가장 신뢰도 높음)
    if isinstance(e, COMError):
        hr = getattr(e, "hresult", None)
        if hr in _UIA_STALE_HRESULTS:
            return True
    # 2) 로캘/문구 기반 백업 체크
    s = str(e)
    if ("이벤트에서 가입자를 불러낼 수 없습니다" in s or
        "Element not available" in s or
        "ElementFromHandle" in s):
        return True
    return False

class Function:
    app, win = None, None

    def __init__(self):
        self.app = Application(backend="uia").connect(title_re=".*Battery Management Studio.*")
        self.win = self.app.top_window()

    def foundControl(self, title, controlType, regex=False, found_index=0, retries=5):
        for attempt in range(1, retries + 1):
            try:
                if regex:
                    control = self.win.child_window(
                        title_re=title, control_type=controlType, found_index=found_index
                    )
                else:
                    control = self.win.child_window(
                        title=title, control_type=controlType, found_index=found_index
                    )

                if control.exists():
                    return control
                else:
                    raise NotFoundControlException(
                        f"title : {title}, controlType : {controlType}, regex : {regex}, "
                        f"found_index : {found_index}에 해당하는 컨트롤을 찾을 수 없습니다."
                    )
            except NotFoundControlException as e:
                raise NotFoundControlException(f"foundControl 예외 발생\n{e}")
            except Exception as e:
                if is_uia_stale_error(e):
                    # 이 에러일 때만 재시도
                    if attempt < retries:
                        time.sleep(0.2)
                        continue
                # 그 외 예외는 바로 밖으로 던짐
                raise Exception(f"foundControl 예외 발생\n{e}")
    
    def readValue(self, title, controlType, regex):
        try:
            control = self.foundControl(title, controlType, regex)
            return control.element_info.name
        except Exception as e:
            raise Exception(f"readValue 예외 발생\n{e}")
            
        
    def readOCVAndSOC(self, title):
        try:
            value = self.readValue(title, "Text", True)
            numbers = re.findall(r'\d+', str(value))
            numbers = [int(n) for n in numbers]
            return numbers
        except Exception as e:
            raise DisConnectBatteryException(f'readOCVAndSOC 예외 발생\n{e}')
    
    #공사
    #def clickButton(self, title):
    def click(self, role="refresh", control_types=("Button", "SplitButton"),
              partial_keys=None, exact_keys=None):
        t0 = time.time()
        while True:  # ✅ break를 쓸 수 있는 반복문 시작
            try:
                btnSpec = refresh._get_refresh_button_spec(
                    self.win,
                    role=role,
                    control_types=control_types,
                    partial_keys=partial_keys,
                    exact_keys=exact_keys,
                )
                click = btnSpec.wrapper_object()
                click.click_input()

                end0 = time.time()
                print(f"click button 걸린 시간: {end0 - t0:.3f}초", role)
                break  # ✅ 성공하면 반복 종료 (이게 while 안에 있어야 함)

            except Exception as e:
                if "이벤트에서 가입자를 불러낼 수 없습니다" in str(e):
                    time.sleep(0.2)
                    continue  # 다시 시도
                else:
                    raise Exception(f"clickButton 예외 발생\n{e}")
        
    def waitProgress(self):
        t0 = time.time()
        was_visible = False
        while True:
            try:
                ctrl = self.win.child_window(control_type="ProgressBar")
                ctrlExist = ctrl.exists()
                if ctrlExist:  # 존재하면
                    if not was_visible:
                        was_visible = True
                        end0 = time.time()
                        print(f"waitProgress 걸린 시간: {end0 - t0:.3f}초")
                else:
                    if was_visible:
                        was_visible = False
                        end0 = time.time()
                        print(f"waitProgress 걸린 시간: {end0 - t0:.3f}초")
                        break 
                    else:
                        end0 = time.time()
                        print(f"waitProgress 걸린 시간: {end0 - t0:.3f}초")
                        break
            except ElementNotFoundError:
                if was_visible:
                    was_visible = False
            except Exception as e:
                raise Exception(f"waitProgress 예외 발생: {e}")
        time.sleep(0.5)
