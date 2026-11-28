"""The advanced display options (every control threads into Xvnc/PulseAudio).

Every enum uses the house pill (components/ui.pill_dropdown) so these match the
Home/Build controls; booleans are switches. All values are the real option keys
— labels are display-only, and a saved custom value is never hidden.
"""

from __future__ import annotations

import logging

import flet as ft

from components.ui import pill_dropdown
from core import theme, tokens
from core.state import state

from .common import _set_setting, _switch_row

logger = logging.getLogger(__name__)


def _pill(
    key: str,
    label: str,
    icon: ft.IconData,
    choices: tuple[tuple[str, str], ...],
    *,
    default: str,
    tooltip: str = "",
) -> ft.Control:
    current = str((state.display_settings or {}).get(key, default))
    values = [value for value, _text in choices]
    if current not in values:
        values.append(current)  # a saved custom value must stay selectable
    labels = dict(choices)
    return pill_dropdown(
        label,
        icon,
        values,
        current,
        lambda value, k=key: _set_setting(k, value),
        tooltip=tooltip,
        labels=labels,
    )


def _row(controls: list[ft.Control]) -> ft.Row:
    return ft.Row(controls=controls, spacing=tokens.SPACE_SM, wrap=True)


def _advanced_display_controls() -> ft.Control:
    """Real Xvnc/PulseAudio options — each thread 1:1 into the argv/module
    lines (depth → -depth, frame rate → -FrameRate, viewers →
    -AlwaysShared/-NeverShared, auto-close → -MaxDisconnectionTime, clipboard →
    -AcceptCutText/-SendCutText, audio → the PulseAudio module args)."""
    return ft.ExpansionTile(
        title=ft.Text("高级显示选项", size=tokens.FONT_SM, weight=ft.FontWeight.W_600),
        subtitle=ft.Text(
            "色深、帧率、多端连接、隐私与音频参数，将在启动显示时生效。",
            size=tokens.FONT_XXS,
            color=theme.text_dim(),
        ),
        expanded=False,
        controls=[
            _row(
                [
                    _pill(
                        "depth",
                        "色深",
                        ft.Icons.LAYERS_ROUNDED,
                        (("16", "16 位"), ("24", "24 位"), ("32", "32 位")),
                        default="24",
                        tooltip="Xvnc -depth",
                    ),
                    _pill(
                        "fps",
                        "帧率",
                        ft.Icons.SPEED_ROUNDED,
                        (("15", "15 帧/秒"), ("30", "30 帧/秒"), ("60", "60 帧/秒")),
                        default="30",
                        tooltip="Xvnc -FrameRate (1-60)",
                    ),
                    _pill(
                        "shared_policy",
                        "多端查看",
                        ft.Icons.GROUPS_ROUNDED,
                        (("always", "允许多人"), ("never", "仅限单人")),
                        default="always",
                        tooltip="Xvnc -AlwaysShared / -NeverShared",
                    ),
                ]
            ),
            _row(
                [
                    _pill(
                        "compare_fb",
                        "像素差异比较",
                        ft.Icons.DIFFERENCE_ROUNDED,
                        (("2", "自动对比"), ("1", "按区域"), ("0", "始终发送")),
                        default="2",
                        tooltip="Xvnc -CompareFB",
                    ),
                    _pill(
                        "dpi",
                        "DPI",
                        ft.Icons.STRAIGHTEN_ROUNDED,
                        (("0", "默认"), ("96", "96"), ("120", "120"), ("144", "144")),
                        default="0",
                        tooltip="Xvnc -dpi（0 为默认，最高 480）",
                    ),
                    _pill(
                        "disconnect_timeout",
                        "断开后自动关闭",
                        ft.Icons.TIMER_OFF_ROUNDED,
                        (
                            ("0", "从不"),
                            ("900", "15 分钟"),
                            ("1800", "30 分钟"),
                            ("3600", "1 小时"),
                        ),
                        default="0",
                        tooltip="Xvnc -MaxDisconnectionTime",
                    ),
                ]
            ),
            _row(
                [
                    _pill(
                        "idle_timeout",
                        "空闲超时",
                        ft.Icons.HOURGLASS_EMPTY_ROUNDED,
                        (("0", "从不"), ("300", "5 分钟"), ("900", "15 分钟")),
                        default="0",
                        tooltip="Xvnc -IdleTimeout（断开长时间空闲的查看端）",
                    ),
                    _pill(
                        "max_connection_time",
                        "最长会话时长",
                        ft.Icons.TIMELAPSE_ROUNDED,
                        (("0", "不限"), ("1800", "30 分钟"), ("7200", "2 小时")),
                        default="0",
                        tooltip="Xvnc -MaxConnectionTime",
                    ),
                    _pill(
                        "max_cut_text",
                        "剪贴板上限",
                        ft.Icons.CONTENT_PASTE_ROUNDED,
                        (
                            ("0", "默认"),
                            ("65536", "64 KiB"),
                            ("262144", "256 KiB"),
                            ("1048576", "1 MiB"),
                        ),
                        default="0",
                        tooltip="Xvnc -MaxCutText（字节，最高 16 MiB）",
                    ),
                ]
            ),
            _row(
                [
                    _switch_row("剪贴板同步", "clipboard", True),
                    _switch_row("麦克风", "mic", False),
                    _switch_row("仅限本机访问", "restrict_local", False),
                    _switch_row("仅查看模式", "view_only", False),
                    _switch_row("踢出其他查看端", "disconnect_clients", False),
                ]
            ),
            _row(
                [
                    _pill(
                        "audio_pm",
                        "音频模式",
                        ft.Icons.GRAPHIC_EQ_ROUNDED,
                        (("2", "低延迟"), ("1", "省电"), ("0", "均衡")),
                        default="2",
                        tooltip="AAudio 性能模式 (pm=)",
                    ),
                    _pill(
                        "audio_latency_ms",
                        "音频延迟",
                        ft.Icons.AV_TIMER_ROUNDED,
                        (("0", "默认"), ("40", "40 ms"), ("80", "80 ms"), ("125", "125 ms")),
                        default="0",
                        tooltip="AAudio latency= (0-2000 ms)",
                    ),
                    _pill(
                        "audio_rate",
                        "扬声器采样率",
                        ft.Icons.SPEAKER_ROUNDED,
                        (("0", "默认"), ("44100", "44.1 kHz"), ("48000", "48 kHz")),
                        default="0",
                        tooltip="AAudio sink rate=",
                    ),
                ]
            ),
            _row(
                [
                    _pill(
                        "mic_rate",
                        "麦克风采样率",
                        ft.Icons.MIC_ROUNDED,
                        (
                            ("0", "默认"),
                            ("16000", "16 kHz"),
                            ("44100", "44.1 kHz"),
                            ("48000", "48 kHz"),
                        ),
                        default="0",
                        tooltip="sles-source rate=",
                    ),
                    _pill(
                        "mic_format",
                        "麦克风格式",
                        ft.Icons.GRAPHIC_EQ_ROUNDED,
                        (("", "默认"), ("s16le", "s16le"), ("float32le", "float32le")),
                        default="",
                        tooltip="sles-source format=",
                    ),
                    _pill(
                        "mic_channels",
                        "麦克风声道",
                        ft.Icons.SURROUND_SOUND_ROUNDED,
                        (("0", "默认"), ("1", "单声道"), ("2", "立体声")),
                        default="0",
                        tooltip="sles-source channels= (0-8)",
                    ),
                ]
            ),
            _row(
                [
                    _pill(
                        "resample_method",
                        "重采样器",
                        ft.Icons.TUNE_ROUNDED,
                        (
                            ("", "默认"),
                            ("speex-float-1", "Speex 快速"),
                            ("speex-float-5", "Speex 高品质"),
                            ("soxr-hq", "SoXR 高品质"),
                        ),
                        default="",
                        tooltip="PulseAudio --resample-method",
                    ),
                    _pill(
                        "viewer_logging",
                        "查看器日志",
                        ft.Icons.BUG_REPORT_ROUNDED,
                        (
                            ("error", "错误"),
                            ("warn", "警告"),
                            ("info", "信息"),
                            ("debug", "调试"),
                        ),
                        default="warn",
                        tooltip="noVNC 客户端日志级别",
                    ),
                    _switch_row("AAudio 兼容模式", "audio_no_close_hack", False),
                    _switch_row("查看器提示音", "viewer_bell", True),
                    _switch_row("显示鼠标圆点", "show_dot", False),
                    _switch_row(
                        "转发访客应用通知",
                        "forward_guest_notifications",
                        True,
                    ),
                ]
            ),
        ],
    )
