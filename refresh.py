import find
import time
import constants
from typing import Sequence
from pywinauto import Desktop
import re
import function

from exception import NotFoundControlException

#버튼을 재사용 하기 위함
_REFRESH_BTN_WRAPPER = None

_BTN_CACHE: dict[str, object] = {}



#매게변수의 핸들이름 + 역할이름 을 string으로 반환
def _make_cache_key(win, role: str) -> str:
    try:
        #WrapperObject로 전부 만들어줌
        top = _as_wrapper(win)
        h = getattr(top, "handle", None)
        return f"{h or 'unknown'}::{role.lower()}"
    except Exception:
        return f"unknown::{role.lower()}"

#Refresh 버튼을 찾아 래핑한 스펙(_WrapperSpec)을 돌려줌. 이후
def _get_refresh_button_spec(
    win,
    *,
    role: str = "refresh",
    control_types: tuple[str, str] = ("Button", "SplitButton"),
    partial_keys: list[str] | None = None,
    exact_keys: list[str] | None = None,
    select_tab: bool = True,
):
    """
    지정된 role(기능명)에 맞는 UI 컨트롤을 찾아 _WrapperSpec으로 반환.
    (탭이나 버튼 등 모두 대응 가능)
    """
    # 기본 비교 키워드 설정
    if partial_keys is None:
        partial_keys = [role, "refresh"]
    if exact_keys is None:
        exact_keys = ["Refresh All", "Refresh"]

    # 캐시 키 생성
    key = _make_cache_key(win, role)

    # 1️⃣ 캐시 히트 검사
    try:
        btn = _BTN_CACHE.get(key)
        if btn and btn.is_enabled():
            print("캐시히트 ", key)
            return _WrapperSpec(btn)
    except Exception:
        _BTN_CACHE.pop(key, None)

    # 2️⃣ 필요 시 탭 전환
    if select_tab:
        try:
            find._select_registers_tab(win)
            print("탭 전환")
        except Exception as e:
            pass
        time.sleep(0.4)

    # 3️⃣ 창 전역 탐색
    wbtn = _find_refresh_button_wrapper(
        win, *control_types, role, partial_keys, exact_keys
    )
    if wbtn:
        print("전역탐색 히트", wbtn)
        _BTN_CACHE[key] = wbtn
        return _WrapperSpec(wbtn)

    # 4️⃣ 관련 컨테이너 탐색
    for c in find._collect_register_containers(win):
        wbtn = _find_refresh_button_wrapper(
            c, *control_types, role, partial_keys, exact_keys
        )
        if wbtn:
            _BTN_CACHE[key] = wbtn
            print("관련 컨테이너 탐색 히트", wbtn)
            return _WrapperSpec(wbtn)

    # 5️⃣ 실패 시 덤프
    try:
        for c in find._collect_register_containers(win):
            _dump_buttons(c, tag=f"REGISTERS-CONTAINERS({role})")
    except Exception:
        pass
    _dump_buttons(win, tag=f"WINDOW-ALL({role})")

    raise NotFoundControlException(f"{role} 컨트롤을 찾지 못했습니다.")



def get_object_expression(
    win,
    pattern: str | None = None,
    *,
    func,
    control_type: str = "Text",
    select_tab: bool = True,
    near_window: int = 160  # mV와 %가 이 글자수 이내면 한 쌍으로 간주
):
    key = f"{control_type or 'unknown'}::{pattern or 'default'}"

    # 1) 캐시 히트
    try:
        t0 = time.time()
        cached = _BTN_CACHE.get(key)
        if cached is not None:
            print("캐시 히트", key)
            end0 = time.time()
            print(f"SOC캐시히트 걸린 시간: {end0 - t0:.3f}초")
            return cached
    except Exception:
        _BTN_CACHE.pop(key, None)

    # 2) 탭 전환
    if select_tab:
        try:
            find._select_registers_tab(win)
        except Exception:
            pass
        time.sleep(0.3)

    #전역탐색
    print("전역탐색 SOC")
    t0 = time.time()
    ob = func.readOCVAndSOC(pattern)
    _BTN_CACHE[key] = ob
    end0 = time.time()
    print(f"전역탐색 SOC 걸린 시간: {end0 - t0:.3f}초")
    return ob


#이미 있는 객체를 스팩(객체 명세서)으로 포장
class _WrapperSpec:
    def __init__(self, wrapper):
        self._w = wrapper
    def wrapper_object(self):
        return self._w
    def exists(self, timeout=0.0):
        try:
            return bool(self._w and self._w.exists(timeout=timeout))
        except Exception:
            return False

#주어진 UI안에서 객체이름과 같은 걸 찾아서 WrapperObject
#ex ("Button", "SplitButton", 객체 이름 / "refresh", 객체 이름과 최대한 비슷한것[str], 객체 이름과 똑가은것 [str])
def _find_refresh_button_wrapper(container, type1, type2, Objectname, comparison, comparison_deep):
    #container가 WindowSpecification일수도 있고 WrapperObject일수도 있어서 WrapperObject로 만들어줌
    cont = _as_wrapper(container)  # ✅ 추가

    #type1과 type2를 전부 찾음
    try:
        for ct in (type1, type2):
            btns = cont.descendants(control_type=ct)  # ✅ cont 사용
            #각 버튼의 이름을 가져옴
            for b in btns:
                name = (b.window_text() or "").strip()
                #이름 안에 refresh라는 단어가 포함되어 있으면 로그찍음
                if Objectname in (name or "").lower():
                    pass
                #첫번째로 이름과 매칭된 버튼을 반환
                if _looks_like_refresh(name, comparison, comparison_deep):
                    return b
    except Exception as e:
        pass

    # ToolBar 내부
    try:
        #컨테이너 안의 모든 ToolBar컨트롤을 찾음
        for tb in cont.descendants(control_type="ToolBar"):  # ✅ cont 사용
            #전부 훑으면서 이름 같은거 찾
            for ct in (type1, type2):
                for b in tb.descendants(control_type=ct):
                    name = (b.window_text() or "").strip()
                    #이름 같은거 있으면 바로 반환
                    if _looks_like_refresh(name, comparison, comparison_deep):
                        return b
    except Exception as e:
        pass

    return None

#넘겨준 이름이 내가찾는 이름하고 일치하는지 확인
def _looks_like_refresh(
    name: str,
    partial_keys: Sequence[str],    #가져온 name이 부분 일치하는 지 확인
    refresh_text_candidates: Sequence[str]  #가져온 name이 완전 일치하는지 확인
) -> bool:
    # 이름 정리 (공백, 대소문자, None 방지)
    n = (name or "").strip().lower().replace(" ", "")

    # ✅ 완전 일치 후보 검사
    for cand in refresh_text_candidates:
        if n == (cand or "").strip().lower().replace(" ", ""):
            return True

    # ✅ 부분 일치 후보 검사
    for key in partial_keys:
        k = (key or "").strip().lower().replace(" ", "")
        if k and k in n:
            return True

    # ✅ 해당 없음
    return False

#어떤 객체가 들어와도 WrapperObject반환해줌
def _as_wrapper(win_or_spec):
    try:
        if hasattr(win_or_spec, "wrapper_object"):
            # handle 기준 spec이면 문제 없이 wrapper로 resolve됨
            return win_or_spec.wrapper_object()
        return win_or_spec  # 이미 Wrapper
    except Exception:
        return win_or_spec








def _dump_buttons(container, tag="DUMP"):
    """실패 시 버튼 후보 전량 덤프(디버그)"""
    try:
        for ct in ("Button", "SplitButton"):
            for b in container.descendants(control_type=ct):
                try:
                    name = (b.window_text() or "").strip()
                except Exception:
                    name = ""
                try:
                    props = b.get_properties()
                except Exception:
                    props = {}
                help_text = (props.get("help_text") or "")
                auto_id   = (props.get("automation_id") or "")
                enabled   = getattr(b, "is_enabled", lambda: None)()
                visible   = getattr(b, "is_visible", lambda: None)()
    except Exception as e:
        pass
