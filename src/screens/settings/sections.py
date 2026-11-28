"""Settings -> App management & maintenance card (no ads / no personal promo)."""

from __future__ import annotations

import flet as ft

from core import theme, tokens
from core.constants import APP_BUILD_NUMBER, APP_NAME, APP_VERSION
from screens.settings_components import _setting_row, _settings_card


def _in_app_icon() -> ft.Control:
    """Marks a row that opens an in-app sheet or dialog (never a browser)."""
    return ft.Icon(
        ft.Icons.CHEVRON_RIGHT_ROUNDED,
        size=tokens.ICON_SM,
        color=theme.text_dim(),
    )


def build_app_maintenance_card(
    page: ft.Page,
    *,
    on_help,
    on_changelog,
    on_licenses,
    on_update,
    on_intro,
    on_exit,
    on_debug=None,
    probe_summary: str = "",
    update_available: bool = False,
) -> ft.Control:
    """Version info, diagnostics, help, licenses, onboarding replay, and exit."""
    del page
    version_line = (
        "发现新版本 · 点击查看"
        if update_available
        else f"版本 {APP_VERSION} · 构建 {APP_BUILD_NUMBER} · Flet {ft.__version__}"
    )

    return _settings_card(
        [
            _setting_row(
                ft.Icons.INFO_OUTLINE_ROUNDED,
                APP_NAME,
                version_line,
                _in_app_icon(),
                on_tap=on_update if update_available else on_changelog,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.HELP_OUTLINE_ROUNDED,
                "帮助与快捷键",
                "快速上手、终端扩展键、显示手势与故障排查",
                on_tap=on_help,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.GAVEL_ROUNDED,
                "开源许可协议",
                "PRoot、talloc 及各项 Python 依赖许可证",
                on_tap=on_licenses,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
        ]
        + (
            [
                _setting_row(
                    ft.Icons.BUG_REPORT_ROUNDED,
                    "诊断日志",
                    probe_summary or "查看环境探测结果与应用实时日志",
                    _in_app_icon(),
                    on_tap=on_debug,
                ),
                ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            ]
            if on_debug is not None
            else []
        )
        + [
            _setting_row(
                ft.Icons.REPLAY_ROUNDED,
                "重新播放引导页",
                "再次查看初次使用引导介绍",
                on_tap=on_intro,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.POWER_SETTINGS_NEW_ROUNDED,
                "退出应用",
                "停止所有运行中的终端和显示会话并退出",
                ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=tokens.ICON_SM, color=theme.danger()),
                on_tap=on_exit,
            ),
        ]
    )
