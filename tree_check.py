# tree_check.py
import time
import re
import ctypes
from pywinauto import Application
from pywinauto.controls.common_controls import TreeViewWrapper

# ---------- 사용방법 ----------
# 전역 인스턴스(싱글턴처럼 재사용)



class tree_select:
    # === 찾을 타깃들 ===
    TARGETS = {
        "fw_item": [
            r"Manufacturer Data\Firmware Version",
            r"제조사 데이터\펌웨어 버전",
            r"Manufacturer\Firmware Version",
        ],
        "sernum_item": [
            r"\Ser. Num.",
            r"\Serial Number",
            r"\S/N",
            r"Manufacturer Data\Ser. Num.",
            r"Manufacturer Data\Serial Number",
            r"제조사 데이터\시리얼 번호",
            r"Manufacturer\Ser. Num.",
            r"Device Info\Ser. Num.",
            r"Manufacturing\Ser. Num.",
            r"Gas Gauge\Ser. Num.",
        ],
    }

    def __init__(self):
        # ---------- 캐시 ----------
        self._CACHE = {}       # 객체 캐시
        self._PATH_CACHE = {}  # 경로 캐시

        # ---------- 싱글턴 핸들들 ----------
        self._WIN = None
        self._TREE_HWND = None
        self._TV = None

    # ---------- 캐시 헬퍼 ----------
    def set_cached_item(self, key, item):
        self._CACHE[key] = item

    def get_cached_item(self, key):
        try:
            it = self._CACHE[key]
            if it and it.exists():
                return it
        except Exception:
            pass
        return None

    def set_cached_path(self, key, path):
        self._PATH_CACHE[key] = path

    def get_cached_path(self, key):
        return self._PATH_CACHE.get(key)

    # ---------- 창/트리 ----------
    def get_bqstudio_window(self):  # bqStudio 윈도우 연결
        app = Application(backend="uia").connect(title_re=".*Battery Management Studio.*")
        return app.window(title_re=".*Battery Management Studio.*")

    def get_data_memory_tree_uia(self, win):  # Data Memory에서 Tree 컨트롤 반환
        try:
            anchor = win.child_window(title_re=r"Read\s+all\s+items\s+from\s+DF", control_type="Button")
            if anchor.exists(timeout=0.8):
                cur = anchor
                for _ in range(6):
                    cur = cur.parent()
                    if not cur:
                        break
                    trees = cur.descendants(control_type="Tree")
                    if trees:
                        return trees[0]
        except Exception:
            pass
        try:
            trees = win.descendants(control_type="Tree")
            if trees:
                return trees[0]
        except Exception:
            pass
        return None

    @staticmethod
    def ensure_abs(p):
        """트리 경로 문자열이 항상 '\'로 시작하도록 보정"""
        return p if p.startswith("\\") else "\\" + p

    # ---------- 선택 관련 ----------
    # 매개변수(트리 컨트롤러, 후보경로)
    # 반환값: item(객체) / used_path(절대경로)
    def try_select_by_tail(self, tv, tail):   # 꼬리 경로로 트리를 탐색 (선택은 하지 않음: select() 주석)
        abs_tail = self.ensure_abs(tail)
        try:
            item = tv.get_item(abs_tail)
            # item.select(); time.sleep(0.03)
            return item, abs_tail
        except Exception:
            pass
        for root in tv.roots():
            try:
                rname = root.text()
            except Exception:
                continue
            full = self.ensure_abs(rf"{rname}\{tail}")
            try:
                root.expand()
                parts = full.strip("\\").split("\\")
                cur = tv.get_item("\\" + parts[0])
                for p in parts[1:]:
                    cur.expand()
                    cur = cur.get_child(p)
                # cur.select(); time.sleep(0.03)
                return cur, full
            except Exception:
                continue
        return None, None

    # ---------- 싱글턴 ----------
    @staticmethod
    def _is_alive(h):
        try:
            return h and ctypes.windll.user32.IsWindow(h)
        except Exception:
            return False

    # 반환값: 재사용 가능한 TreeViewWrapper 객체
    # 객체가 살아있으면 바로 반환, 아니면 찾아서 반환
    def get_tv_singleton(self):
        if self._TV:
            try:
                _ = self._TV.item_count()
                return self._TV
            except Exception:
                self._TV = None

        if self._TREE_HWND and self._is_alive(self._TREE_HWND):
            try:
                self._TV = TreeViewWrapper(self._TREE_HWND)
                return self._TV
            except Exception:
                self._TV = None
                self._TREE_HWND = None

        self._WIN = self.get_bqstudio_window()
        t0 = time.time()
        tree = self.get_data_memory_tree_uia(self._WIN)
        if not tree:
            raise RuntimeError("Tree not found")
        hwnd = getattr(tree.element_info, "handle", None)
        self._TREE_HWND = hwnd
        self._TV = TreeViewWrapper(hwnd)
        return self._TV

    # ---------- 라벨 전역 탐색 ----------
    # 매개변수(트리 컨트롤러, 라벨)
    # 반환값: item(객체) / path(경로)
    def select_by_label_anywhere(self, tv, label, max_depth=4, max_per_root=3000):
        target = (label or "").strip()
        for root in tv.roots():
            try:
                root.expand()
            except Exception:
                pass
            stack = [(root, "\\" + (root.text() or ""))]
            visited = 0
            while stack:
                node, path = stack.pop()
                visited += 1
                if visited > max_per_root:
                    break
                try:
                    name = node.text().strip()
                except Exception:
                    name = ""
                if name == target:
                    # node.select(); time.sleep(0.03)
                    return node, path
                try:
                    children = node.children()
                except Exception:
                    children = []
                for ch in children:
                    if path.count("\\") - 1 < max_depth:
                        try:
                            ch.expand()
                        except Exception:
                            pass
                    stack.append((ch, path + "\\" + (ch.text() or "")))
        return None, None

    # ---------- 공통 선택 ----------
    # 위의 실행 방법 중 가장 빠른 것을 선택해서 실행
    # 매개변수 (트리, 캐시 키, 후보 경로 리스트)
    #반환값 객체, 경로 (여기서 반환된 경로는 그냥 print해서 확인하는데만 사용됨)
    def select_target(self, tv, key, candidates):
        it = self.get_cached_item(key)
        if it:
            try:
                # it.select()
                return it, self.get_cached_path(key)
            except Exception:
                pass

        path = self.get_cached_path(key)
        if path:
            try:
                item = tv.get_item(self.ensure_abs(path))
                # item.select()
                self.set_cached_item(key, item)
                return item, path
            except Exception:
                pass

        for tail in candidates:
            item, used = self.try_select_by_tail(tv, tail)
            if item:
                self.set_cached_item(key, item)
                if used:
                    self.set_cached_path(key, used)
                return item, used

        if key == "sernum_item":
            item, used = self.select_by_label_anywhere(tv, "Ser. Num.")
            if item:
                self.set_cached_item(key, item)
                if used:
                    self.set_cached_path(key, used)
                return item, used

        return None, None



ts = tree_select()
def slehang():
    start = time.time()
    # 객체가 이미 있으면 바로 객체 반환
    tv = ts.get_tv_singleton()

    fw_item, fw_path = ts.select_target(tv, "fw_item", ts.TARGETS["fw_item"])
    if fw_item:
        pass
    else:
        pass

    sn_item, sn_path = ts.select_target(tv, "sernum_item", ts.TARGETS["sernum_item"])
    if sn_item:
        pass
    else:
        pass
    #클릭 sn_item.click_input()

