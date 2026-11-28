"""Settings — Display defaults, rendered INLINE on the Settings screen."""

from __future__ import annotations

import flet as ft

from components.ui import pill_dropdown
from core import theme, tokens
from core.state import state
from screens.display_sheets.advanced import _advanced_display_controls
from screens.display_sheets.common import _set_setting, _switch_row


def _pill(key: str, label: str, icon: ft.IconData, choices: tuple[tuple[str, str], ...], on_change):
    settings = state.display_settings or {}
    current = str(settings.get(key, choices[0][0]))
    values = [value for value, _text in choices]
    if current not in values:
        values.append(current)

    def _select(value: str, k: str = key) -> None:
        _set_setting(k, value)
        if on_change is not None:
            on_change()

    return pill_dropdown(
        label,
        icon,
        values,
        current,
        _select,
        tooltip=label,
        labels=dict(choices),
    )


def _line(controls: list[ft.Control]) -> ft.Control:
    return ft.Row(
        controls=controls,
        spacing=tokens.SPACE_MD,
        wrap=True,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def _tiny(label: str) -> ft.Control:
    return ft.Text(label, size=tokens.FONT_XS, color=theme.text_dim())


def build_display_defaults(on_change=None) -> ft.Control:
    """The display-default surface, inline: image → viewer → advanced."""
    return ft.Column(
        controls=[
            _tiny("画面参数"),
            _line(
                [
                    _pill(
                        "depth",
                        "色深",
                        ft.Icons.LAYERS_ROUNDED,
                        (("16", "16 位"), ("24", "24 位"), ("32", "32 位")),
                        on_change,
                    ),
                    _pill(
                        "quality",
                        "画质",
                        ft.Icons.HIGH_QUALITY_ROUNDED,
                        (("50", "50"), ("70", "70"), ("85", "85"), ("95", "95")),
                        on_change,
                    ),
                    _pill(
                        "compression",
                        "压缩",
                        ft.Icons.COMPRESS_ROUNDED,
                        (("2", "快速"), ("6", "均衡"), ("9", "最小体积")),
                        on_change,
                    ),
                    _pill(
                        "fps",
                        "帧率",
                        ft.Icons.SPEED_ROUNDED,
                        (("15", "15 帧/秒"), ("30", "30 帧/秒"), ("60", "60 帧/秒")),
                        on_change,
                    ),
                ]
            ),
            _line(
                [
                    _pill(
                        "geometry",
                        "分辨率",
                        ft.Icons.ASPECT_RATIO_ROUNDED,
                        (
                            ("auto", "匹配当前屏幕"),
                            ("1280x720", "1280 x 720"),
                            ("1600x900", "1600 x 900"),
                            ("1920x1080", "1920 x 1080"),
                        ),
                        on_change,
                    ),
                    _pill(
                        "resize",
                        "缩放适配",
                        ft.Icons.FIT_SCREEN_ROUNDED,
                        (
                            ("scale", "缩放适应屏幕"),
                            ("remote", "远程自适应尺寸"),
                            ("off", "原始尺寸"),
                        ),
                        on_change,
                    ),
                    _pill(
                        "orientation",
                        "全屏方向",
                        ft.Icons.SCREEN_LOCK_LANDSCAPE_ROUNDED,
                        (
                            ("landscape", "横屏"),
                            ("portrait", "竖屏"),
                            ("auto", "跟随系统"),
                        ),
                        on_change,
                    ),
                ]
            ),
            _tiny("查看器与输入"),
            _line(
                [
                    _switch_row("剪贴板同步", "clipboard", True),
                    _switch_row("仅查看模式", "view_only", False),
                    _switch_row("踢出其他查看端", "disconnect_clients", False),
                    _switch_row("局域网：Wi-Fi 设备可访问", "lan", False),
                    _switch_row("公网 URL 隧道", "tunnel", False),
                ]
            ),
            _advanced_display_controls(),
        ],
        spacing=tokens.SPACE_XS,
        tight=True,
    )
