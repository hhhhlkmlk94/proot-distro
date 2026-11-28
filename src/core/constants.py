"""Identity + distribution constants.

The version truth lives here (the app's own copy — pyproject.toml does not
ship inside the APK), and CI checks it against pyproject + the workflow
(the house's release-identity guard).
"""

from __future__ import annotations

APP_NAME = "Proot Distro X11"
APP_VERSION = "1.2.1"
APP_BUILD_NUMBER = 5

REPO_OWNER = "hhhhlkmlk94"
REPO_NAME = "proot-distro"
GITHUB_RELEASES_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/latest"
UPDATE_CONFIG_URL = f"https://raw.githubusercontent.com/{REPO_OWNER}/{REPO_NAME}/zh-cn/version.json"
GITHUB_REPO_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}"
GITHUB_ISSUES_URL = f"{GITHUB_REPO_URL}/issues"

STORAGE_ONBOARDING_DONE = "proot_onboarding_done"

# ── Preferences (SharedPreferences keys) ────────────────────────────────────
PREF_THEME_MODE = "theme_mode"
PREF_DOCKER_TOKEN = "docker_token"  # noqa: S105 - a preference key, not a secret
PREF_DISPLAY_SETTINGS = "display_settings"
PREF_TERMINAL_SETTINGS = "terminal_settings"
PREF_UPDATE_CHECKED_AT = "update_checked_at"
PREF_ENV_DEFAULTS = "env_defaults"
# User-made launch presets for the display sheet: name, command, work dir, env.
PREF_APP_PRESETS = "app_presets"

# ── Android notifications ───────────────────────────────────────────────────
NOTIFICATION_ICON = "ic_stat_prootdistro"
NOTIFICATION_ID_FGS = 1
NOTIFICATION_ID_GUEST_BASE = 3000  # guest-app notification ids cycle above this
NOTIFICATION_ACTION_EXIT = "exit"
NOTIFICATION_CHANNEL_SESSIONS = "sessions"
NOTIFICATION_CHANNEL_SESSIONS_NAME = "会话保持"
NOTIFICATION_CHANNEL_GUEST = "guest-apps"
NOTIFICATION_CHANNEL_GUEST_NAME = "访客应用通知"

# ── Guest paths ────────────────────────────────────────────────────────────
GUEST_HOME = "/root"
GUEST_X11_DIR = "/tmp/x11"  # noqa: S108 - guest rootfs path

# ── Archive formats (one map: the dialog, the name check and the backup use it)
COMPRESS_EXT = {
    "gzip": ".tar.gz",
    "bzip2": ".tar.bz2",
    "xz": ".tar.xz",
    "zstd": ".tar.zst",
    "none": ".tar",
}
ARCHIVE_SUFFIXES = (".tar.gz", ".tar.bz2", ".tar.xz", ".tar.zst", ".tar")

APP_PRESETS = (
    ("终端", "xterm"),
    ("文件管理", "thunar"),
    ("浏览器", "firefox"),
    ("文本编辑器", "mousepad"),
    ("图像编辑", "gimp"),
    ("办公套件", "libreoffice"),
    ("VS Code", "code"),
)
SEARCH_LIMIT_DEFAULT = 25
UPDATE_CHECK_INTERVAL_SEC = 6 * 3600.0
LOW_BATTERY_PCT = 20
BATTERY_SAVER_DISPLAY = {"fps": 15, "quality": 60, "compression": 4}
