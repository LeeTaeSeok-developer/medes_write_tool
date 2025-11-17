# constants.py

# bqStudio 창 제목 정규식
APP_TITLE_RE: str = r".*Battery Management Studio.*"

# Registers 탭 키워드(다국어/변형 포함)
REGISTER_TAB_KEYWORDS: tuple[str, ...] = (
    "Registers", "Register", "레지스터",
)

# Refresh 버튼 텍스트 후보(다국어/변형 포함)
REFRESH_TEXT_CANDIDATES: tuple[str, ...] = (
    "Refresh All", "Refresh", "새로 고침", "새로고침", "갱신",
)

# 필요하면 정규식 패턴도 중앙관리
REFRESH_REGEX_PATTERNS: tuple[str, ...] = (
    r"(?i).*refresh.*",
    r".*새로\s*고침.*",
    r".*새로고침.*",
    r".*갱신.*",
)

__all__ = [
    "APP_TITLE_RE",
    "REGISTER_TAB_KEYWORDS",
    "REFRESH_TEXT_CANDIDATES",
    "REFRESH_REGEX_PATTERNS",
]

REFRESH_PARTIAL_KEYS = ("refresh", "새로고침", "새로", "갱신")
