"""Settings -> Developer tools card with the inline debugging output."""

from __future__ import annotations

import flet as ft

from core import theme, tokens
from screens.settings_components import _setting_row, _settings_card


def build_developer_card(
    st,
    *,
    narrow: bool = False,
    lines: list[str],
    env_value: str,
    on_build,
    on_probe,
    on_environment,
    on_copy,
    on_clear,
    on_full_log,
    on_report=None,
) -> ft.Control:
    """Rows carry their live value; the log tail is the value of Debugging
    output, not a button that hides it behind a dialog."""
    debug_box = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "\n".join(lines) if lines else "暂无运行日志记录。",
                    size=tokens.FONT_XXS,
                    font_family=tokens.MONO_FONT,
                    color=theme.ok() if lines else theme.text_dim(),
                    selectable=True,
                ),
                ft.Row(
                    controls=[
                        ft.TextButton("复制", icon=ft.Icons.COPY_ROUNDED, on_click=on_copy),
                        *(
                            [
                                ft.TextButton(
                                    "反馈",
                                    icon=ft.Icons.BUG_REPORT_ROUNDED,
                                    tooltip="复制日志并打开 GitHub Issues",
                                    on_click=on_report,
                                )
                            ]
                            if on_report is not None
                            else []
                        ),
                        ft.TextButton(
                            "清空", icon=ft.Icons.DELETE_SWEEP_ROUNDED, on_click=on_clear
                        ),
                        ft.TextButton(
                            "完整日志",
                            icon=ft.Icons.OPEN_IN_FULL_ROUNDED,
                            on_click=on_full_log,
                        ),
                    ],
                    spacing=tokens.SPACE_XS,
                ),
            ],
            spacing=tokens.SPACE_XS,
            tight=True,
        ),
        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_SUBTLE, theme.text()),
        border=ft.Border.all(tokens.HAIRLINE, theme.glass_border()),
        border_radius=tokens.RADIUS_SM,
        padding=tokens.SPACE_MD,
    )

    return _settings_card(
        [
            _setting_row(
                ft.Icons.BUILD_ROUNDED,
                "构建与推送镜像",
                "从 Dockerfile 构建镜像阶段、打标签、导出并推送到镜像仓库",
                value="构建 · 标签 · 推送",
                on_tap=on_build,
                stacked=narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED
                if st.probe_passed
                else ft.Icons.WARNING_ROUNDED,
                "环境检测",
                st.probe_summary or "原生库目录与 PRoot 运行组件已就绪",
                value="正常" if st.probe_passed else "需检查",
                on_tap=on_probe,
                stacked=narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.TUNE_ROUNDED,
                "默认环境变量",
                "自动注入到每个新建终端与显示会话",
                ft.FilledButton(
                    "管理",
                    on_click=on_environment,
                    height=tokens.CONTROL_SM,
                ),
                value=env_value,
                stacked=narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.NEWSPAPER_ROUNDED,
                "调试输出",
                "最近 20 条应用日志：会话、安装与错误记录",
            ),
            ft.Container(
                content=debug_box,
                padding=ft.Padding(tokens.SPACE_LG, 0, tokens.SPACE_LG, tokens.SPACE_MD),
            ),
        ]
    )
