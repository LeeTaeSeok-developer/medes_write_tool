import tkinter as tk
from tkinter import messagebox
import winsound
import threading


class UI_error:
    def __init__(self, title="에러 발생", message="알 수 없는 오류가 발생했습니다."):
        self.title = title
        self.message = message

    def _beep(self):
        """삐삐삐삐 소리"""
        for _ in range(4):
            winsound.Beep(1000, 200)  # (주파수, 지속시간)
    
    def show(self):
        """에러창 표시"""
        # 소리 스레드로 재생 (창 멈추지 않게)
        threading.Thread(target=self._beep, daemon=True).start()

        # 팝업 창 생성
        root = tk.Tk()
        root.withdraw()  # 메인 창 숨기기
        messagebox.showerror(self.title, self.message)
        root.destroy()


# === 사용 예시 ===
if __name__ == "__main__":
    err = UI_error("파일 오류", "지정한 파일을 찾을 수 없습니다!")
    err.show()
