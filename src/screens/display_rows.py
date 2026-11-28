"""Row builders for the Display tab's Running and Failed sections."""

from __future__ import annotations

import flet as ft

from components import card
from core import theme, tokens
from services.desk_service import DeskStatus


def session_rows(sessions: list, *, page, methods) -> list[ft.Control]:
    """One card per live session: key, port, Open, and the session menu."""
    rows = []
    for session in sessions:
        row_icon = (
            ft.Icons.DESKTOP_WINDOWS if session.mode == "display" else ft.Icons.WINDOW_ROUNDED
        )
        stopping = session.status is DeskStatus.STOPPING

        def _resume(_e, key=session.key) -> None:
            page.run_task(methods.resume_display, key)

        def _stop(_e, key=session.key) -> None:
            page.run_task(methods.stop_display, key)

        if stopping:
            row_controls = [
                ft.ProgressRing(width=tokens.PROGRESS_RING_MD, height=tokens.PROGRESS_RING_MD),
                ft.Text(
                    session.key,
                    size=tokens.FONT_LG,
                    weight=ft.FontWeight.W_600,
                    color=theme.text(),
                    expand=True,
                ),
                ft.Text("正在停止…", size=tokens.FONT_SM, color=theme.text_dim()),
            ]
        else:
            row_controls = [
                ft.Icon(row_icon, size=tokens.ICON_MD, color=theme.ok()),
                ft.Text(
                    session.key,
                    size=tokens.FONT_LG,
                    weight=ft.FontWeight.W_600,
                    color=theme.text(),
                    expand=True,
                ),
                ft.Text(
                    f"端口 {session.port}",
                    size=tokens.FONT_SM,
                    color=theme.text_dim(),
                ),
                ft.FilledButton(
                    "打开",
                    on_click=_resume,
                    height=tokens.CONTROL_MD,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
                ft.PopupMenuButton(
                    icon=ft.Icons.MORE_VERT_ROUNDED,
                    icon_size=tokens.ICON_MD,
                    tooltip="更多",
                    items=[
                        ft.PopupMenuItem(
                            content=ft.Text("分享"),
                            on_click=lambda _e, k=session.key: page.run_task(
                                methods.share_display, k
                            ),
                        ),
                        ft.PopupMenuItem(
                            content=ft.Text("日志"),
                            on_click=lambda _e, k=session.key: page.run_task(
                                methods.show_display_logs, k
                            ),
                        ),
                        ft.PopupMenuItem(
                            content=ft.Text("停止"),
                            on_click=_stop,
                        ),
                    ],
                ),
            ]
        rows.append(
            card(
                ft.Container(
                    content=ft.Row(
                        controls=row_controls,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=tokens.SPACE_SM,
                    ),
                    on_click=None if stopping else _resume,
                    ink=not stopping,
                ),
                padding=tokens.SPACE_SM,
            )
        )
    return rows


def failed_rows(sessions: list, *, page, methods) -> list[ft.Control]:
    """Crash honesty: a failed display is a VISIBLE row."""
    rows = []
    for session in sessions:

        def _retry(_e, s=session) -> None:
            page.run_task(methods.retry_display, s.key)

        def _logs(_e, key=session.key) -> None:
            page.run_task(methods.show_display_logs, key)

        def _dismiss(_e, key=session.key) -> None:
            page.run_task(methods.stop_display, key)

        rows.append(
            card(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.ERROR_OUTLINE,
                                size=tokens.ICON_MD,
                                color=theme.warn(),
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        session.key,
                                        size=tokens.FONT_LG,
                                        weight=ft.FontWeight.W_600,
                                        color=theme.text(),
                                    ),
                                    ft.Text(
                                        session.error or "显示会话启动失败",
                                        size=tokens.FONT_XS,
                                        color=theme.text_dim(),
                                        max_lines=tokens.MAX_LINES_TWO,
                                        overflow=ft.TextOverflow.ELLIPSIS,
                                    ),
                                ],
                                spacing=tokens.SPACE_XXS,
                                expand=True,
                            ),
                            ft.TextButton("日志", on_click=_logs),
                            ft.TextButton("重试", on_click=_retry),
                            ft.IconButton(
                                icon=ft.Icons.CLOSE_ROUNDED,
                                icon_color=theme.warn(),
                                tooltip="关闭（停止失败的显示）",
                                on_click=_dismiss,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=tokens.SPACE_SM,
                    ),
                ),
                padding=tokens.SPACE_SM,
            )
        )
    return rows
