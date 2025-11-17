import tkinter as tk
from tkinter import ttk, messagebox

class UI_main(tk.Tk):
    s_s, e_s, s_o, e_o, ver, number = None, None, None, None, None, None
    result = False

    def __init__(self):
        super().__init__()
        self.title("Medes Write Tool")
        self.geometry("600x700")
        self.resizable(False, False)

        # 공통 폰트/스타일
        style = ttk.Style()
        style.configure("TLabel", font=("맑은 고딕", 12))
        style.configure("TButton",
                        font=("맑은 고딕", 12, "bold"),
                        )
        style.configure("TEntry",  font=("맑은 고딕", 12))

        #함수
        #입력 할 때 마다 0~9만 입력 되는지 확인
        def is_digit_or_empty(s: str) -> bool:
            return s.isdigit() or s == ""
        vcmd = (self.register(is_digit_or_empty), "%P")

        # 그리드 기본
        self.columnconfigure(0, weight=1)

        # ----- 상단 텍스트 -----
        #제목
        title_label = ttk.Label(
            self,
            text="medes_write_tool",
            font=("맑은 고딕", 20, "bold"),
            anchor="center"    # 글자 자체 가운데 정렬
        )
        title_label.grid(row=0, column=0, sticky="ew", pady=(16, 40))

        #버전 입력
        verFrame = ttk.Frame(self)
        verFrame.grid(row=1, column=0, sticky="w")

        ttk.Label(verFrame, text="버전을 입력하세요.").grid(row=0, column=0, sticky="w", padx=18, pady=(2, 8))
        self.ver_var = tk.StringVar(value="2")
        verEntry = ttk.Entry(verFrame, width=10, textvariable=self.ver_var,
                       validate="key", validatecommand=vcmd).grid(row=1, column=0, sticky="w", padx=18, pady=(2, 8))
        
        

        # ----- 숫자만 입력되는 두 박스 -----
        #soc랑 voc포함 프레임
        frame = ttk.Frame(self)
        frame.grid(row=2, column=0, padx=18, pady=(0, 16), sticky="w")
        

        self.start_var_soc = tk.StringVar()
        self.end_var_soc = tk.StringVar()
        self.start_var_ocv = tk.StringVar()
        self.end_var_ocv = tk.StringVar()

        ttk.Label(
            frame,
            text="State Of Charge범위를 입력하세요"
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(16, 2))

        #soc프레임
        soc_row = ttk.Frame(frame)
        soc_row.grid(row=1, column=0, sticky="w")

        e1_soc = ttk.Entry(soc_row, width=10, textvariable=self.start_var_soc,
                       validate="key", validatecommand=vcmd)
        e2_soc = ttk.Entry(soc_row, width=10, textvariable=self.end_var_soc,
                       validate="key", validatecommand=vcmd)
        
        e1_soc.grid(row=1, column=0, sticky="w")
        ttk.Label(soc_row, text="~").grid(row=1, column=1, sticky="w", padx=4)
        e2_soc.grid(row=1, column=2, sticky="w")

        
        ttk.Label(
            frame,
            text="Voltage 범위를 입력하세요(단위 : mV)"
            ).grid(row=2, column=0, columnspan=3, sticky="w", pady=(16, 2))

        #ocv프레임
        soc_ocv = ttk.Frame(frame)
        soc_ocv.grid(row=3, column=0, sticky="w")

        e1_ocv = ttk.Entry(soc_ocv, width=10, textvariable=self.start_var_ocv,
                       validate="key", validatecommand=vcmd)
        e2_ocv = ttk.Entry(soc_ocv, width=10, textvariable=self.end_var_ocv,
                       validate="key", validatecommand=vcmd)


        e1_ocv.grid(row=3, column=0)
        ttk.Label(soc_ocv, text="~").grid(row=3, column=1)
        e2_ocv.grid(row=3, column=2)

        # ----시작번호 ----
        number_frame = ttk.Frame(self)
        number_frame.grid(row=3, column=0, padx=18, pady=(0, 16), sticky="w")
        
        ttk.Label(number_frame, text="시작 숫자를 입력하세요.").grid(row=0, column=0, sticky="w", pady=(2, 8))
        self.startNumber = tk.StringVar()
        verEntry = ttk.Entry(number_frame, width=10, textvariable=self.startNumber,
                       validate="key", validatecommand=vcmd).grid(row=1, column=0, sticky="w",pady=(2, 8))
        

        # ----- 버튼 -----
        btns = ttk.Frame(self)
        btns.grid(row=4, column=0, pady=4)

        ok_btn = ttk.Button(btns, text="확인", command=self.on_ok)
        cancel_btn = ttk.Button(btns, text="취소", command=self.on_cancel)
        ok_btn.grid(row=0, column=0, padx=(0, 16))
        cancel_btn.grid(row=0, column=1)

        # 단축키
        self.bind("<Return>", lambda e: self.on_ok())
        self.bind("<Escape>", lambda e: self.on_cancel())

        # 시작 포커스
        e1_soc.focus_set()

    #확인버튼 클릭시 실행 함수
    def on_ok(self):
        s_s = self.start_var_soc.get().strip()
        e_s = self.end_var_soc.get().strip()
        s_o = self.start_var_ocv.get().strip()
        e_o = self.end_var_ocv.get().strip()
        ver = self.ver_var.get().strip()
        number = self.startNumber.get().strip()

        # 빈칸 검사
        if s_s == "" or e_s == "" or s_o == "" or e_o == "" or ver == "" or number == "":
            messagebox.showwarning("알림", "빈칸을 모두 채우세요")
            return

        # 정수형 변환
        s_s, e_s, s_o, e_o = int(s_s), int(e_s), int(s_o), int(e_o)

        # 최소값이 최대값보다 큰 경우 검사
        if s_s > e_s or s_o > e_o:
            messagebox.showwarning("알림", "최대값보다 최소값이 더 큽니다.")
            return
        self.s_s, self.e_s, self.s_o, self.e_o, self.ver, self.number = s_s, e_s, s_o, e_o, ver, number

        # 정상일 때만 진행
        self.result = True
        self.destroy()
        messagebox.showinfo(
            "결과",
            f"입력한 범위 soc: {s_s} ~ {e_s}\n"
            f"입력한 범위 ocv: {s_o} ~ {e_o}\n"
            f"버전 : {ver}\n"
            f"시작숫자 {number}"
        )

    #취소버튼 클릭시 실행 함수
    def on_cancel(self):
        self.destroy()

if __name__ == "__main__":
    app = RangeForm()
    #프로그램이 꺼질 때 까지 사용자의 입력을 확인하는 함수
    app.mainloop()
