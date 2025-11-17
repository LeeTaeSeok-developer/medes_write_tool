import tkinter as tk
from tkinter import ttk

class UI_processing(tk.Tk):
    def __init__(self, notice_text="(배터리를 교체해 주세요)"):
        super().__init__()
        self.title("medes_write_tool")
        self.geometry("560x570")
        self.resizable(False, False)

        # 공통 폰트/스타일
        style = ttk.Style()
        style.configure("TLabel", font=("맑은 고딕", 12))
        style.configure("TButton", font=("맑은 고딕", 12, "bold"))

        # 그리드 기본
        self.columnconfigure(0, weight=1)

        # ----- 상태 텍스트 (진행중 ↔ 완료) -----
        self.status_text = tk.StringVar(value="진행중...")
        self.status_label = ttk.Label(
            self, textvariable=self.status_text, font=("맑은 고딕", 20, "bold"), anchor="center"
        )
        self.status_label.grid(row=0, column=0, sticky="ew", pady=(16, 10))

        # ----- 배터리 교체 안내 (완료 때만 표시) -----
        self.notice_label = ttk.Label(
            self, text=notice_text, font=("맑은 고딕", 12), foreground="red"
        )
        self._notice_visible = False  # 현재 안내문 표시 여부
        # 초기는 '진행중...' 상태이므로 안내문 표시하지 않음

        # ----- 현재 번호 표시 -----
        frame = ttk.Frame(self)
        frame.grid(row=1, column=0, padx=18, pady=(10, 8))
        ttk.Label(frame, text="현재 번호").grid(row=0, column=0, padx=(0, 8))
        self.serial_num = tk.StringVar()
        ttk.Label(frame, textvariable=self.serial_num).grid(row=0, column=1)

        # ----- 버튼 영역 -----
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=2, column=0, pady=(24, 0))
        ttk.Button(btn_frame, text="끝내기", command=self.on_stop).grid(row=0, column=2, padx=8)

        # 배터리 관련 문구 영역
        self.battery_notice_text = tk.StringVar(value="")
        self.battery_notice_label = ttk.Label(
            self, textvariable=self.battery_notice_text, font=("맑은 고딕", 20, "bold"), anchor="center"
        )

        # 하단 여백용 자리(안내문이 row=3에 표시될 예정)
        # 아무 것도 하지 않음


        # 창이 최소화되지 않도록 띄워주는 역할
        # self.lift()
        # self.focus_force()
        # self.attributes('-topmost', True)
        # self.after(500, lambda: self.attributes('-topmost', False))

    # === 상태 전환 메서드들 ===
    def mark_complete(self, text="완료 ✅"):
        """상태를 '완료'로 바꾸고 안내문 표시"""
        self.status_text.set(text)
        if not self._notice_visible:
            self.notice_label.grid(row=3, column=0, pady=(10, 0))  # 표시
            self._notice_visible = True

    def mark_in_progress(self, text="진행중..."):
        """상태를 '진행중'으로 바꾸고 안내문 숨김"""
        self.status_text.set(text)
        if self._notice_visible:
            self.notice_label.grid_remove()  # 숨김 (geometry 기억)
            self._notice_visible = False

    def mark_battery_notice(self, text, visible=True):
        if visible:
            self.battery_notice_text.set(text)
            self.battery_notice_label.grid(row=4, column=0, pady=(12, 0))
        else:
            self.battery_notice_label.grid_remove()
    
    # === 새로 추가된 부분 ===
    def minimize_window(self):
        """창을 최소화"""
        self.iconify()

    def restore_window(self):
        """최소화된 창을 다시 표시"""
        self.deiconify()
        self.lift()
        self.focus_force()

    def on_stop(self):
        self.destroy()
    
    def setSerialNumber(self, serial_number):
        self.serial_num.set(serial_number)


if __name__ == "__main__":
    app = UI_processing("(배터리를 교체해 주세요)")
    # 완료로 바꾸는 함수
    #app.mark_complete()
    # 다시 '진행중'으로 바꾸는 함수
    # app.mark_in_progress()
    app.mark_insert_battery()
    app.mainloop()
