from pywinauto import Desktop
import time

APP_TITLE_RE = r".*Battery Management Studio.*"   # bqStudio 창 제목 정규식
REGISTER_TAB_KEYWORDS = ["Registers", "Register", "레지스터"]
REFRESH_TEXT_CANDIDATES = ["Refresh", "새로 고침", "갱신"]


def _pick_bqstudio_window():
    """중복 창들 중에서 실제 Registers 탭이 있는 메인 창을 고른다."""
    desktop = Desktop(backend="uia")
    candidates = desktop.windows(title_re=APP_TITLE_RE, visible_only=True)
    if not candidates:
        raise RuntimeError("열린 bqStudio 창을 찾지 못했습니다.")

    # 1) Registers 탭이 있는 창을 찾아서 화면에 띄움
    for w in candidates:
        if any(_has_tab(w, key) for key in REGISTER_TAB_KEYWORDS):
            return w

    # 2) 활성 창이 후보에 있으면 그걸 사용
    try:
        active = desktop.get_active()
        if active and any(w.handle == active.handle for w in candidates):
            return active
    except Exception:
        pass

    # 3) 가장 앞(Z-order 높은) 창 반환
    return candidates[0]


def _has_tab(win, keyword):
    """탭 이름 중 keyword가 들어 있는지 확인"""
    try:
        for t in win.descendants(control_type="TabItem"):
            if keyword.lower() in (t.window_text() or "").lower():
                return True
    except Exception:
        pass
    return False


def _select_registers_tab(win):
    """Registers 탭을 선택"""
    for name in REGISTER_TAB_KEYWORDS:
        try:
            tabitem = win.child_window(title=name, control_type="TabItem")
            if tabitem.exists(timeout=0.8):
                time.sleep(0.2)
                return True
        except Exception:
            pass

    # 부분일치
    try:
        for t in win.descendants(control_type="TabItem"):
            title = (t.window_text() or "").strip()
            if any(k.lower() in title.lower() for k in ["register", "레지스터"]):
                t.select()
                time.sleep(0.2)
                return True
    except Exception:
        pass
    return False


def _find_refresh_button(container):
    """Refresh 버튼 찾기"""
    # 정확 일치
    for text in REFRESH_TEXT_CANDIDATES:
        try:
            btn = container.child_window(title=text, control_type="Button")
            if btn.exists(timeout=0.5):
                return btn
        except Exception:
            pass

    # 부분/정규식
    try:
        btn = container.child_window(title_re=r".*Refresh.*", control_type="Button")
        if btn.exists(timeout=0.5):
            return btn
    except Exception:
        pass

    # 모든 버튼 탐색
    try:
        for b in container.descendants(control_type="Button"):
            name = (b.window_text() or "").strip()
            if any(k.lower() in (name.lower() or "") for k in ["refresh", "새로 고침", "갱신"]):
                return b
            try:
                props = b.get_properties()
                for key in ("help_text", "automation_id", "legacy_properties", "name"):
                    val = props.get(key)
                    if isinstance(val, dict):
                        val = " ".join(str(v) for v in val.values())
                    val = (str(val) or "").lower()
                    if "refresh" in val:
                        return b
            except Exception:
                continue
    except Exception:
        pass

    # Toolbar 내부 검색
    try:
        for tb in container.descendants(control_type="ToolBar"):
            for b in tb.descendants(control_type="Button"):
                name = (b.window_text() or "").strip()
                if "refresh" in (name or "").lower():
                    return b
                try:
                    props = b.get_properties()
                    tip = (props.get("help_text") or "").lower()
                    if "refresh" in tip:
                        return b
                except Exception:
                    continue
    except Exception:
        pass
    return None


def _collect_register_containers(win):
    """
    Registers 관련 컨테이너(Pane, Group, Custom)를 모두 수집해서 반환한다.
    """
    candidates = []
    try:
        conts = win.descendants(control_type="Pane") + \
                win.descendants(control_type="Group") + \
                win.descendants(control_type="Custom")
        for c in conts:
            title = (c.window_text() or "").strip()
            if any(k.lower() in title.lower() for k in ["register", "레지스터"]):
                candidates.append(c)
    except Exception:
        pass
    return candidates
