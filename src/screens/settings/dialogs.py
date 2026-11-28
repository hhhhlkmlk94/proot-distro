"""Settings dialogs as module-level functions."""

from __future__ import annotations

import contextlib

import flet as ft

from core import theme, tokens
from core.constants import APP_NAME, APP_VERSION, GITHUB_ISSUES_URL
from core.state import state
from screens.license_view import licenses_view

_TERMINAL_DISPLAY_LINES = 500


def open_debugging_output(page: ft.Page) -> None:
    """The full diagnostic log."""
    from core.logger_handler import in_memory_log_handler
    from core.shared_services import launch_url

    with contextlib.suppress(Exception):
        page.pop_dialog()

    logs_list = in_memory_log_handler.get_logs()[-_TERMINAL_DISPLAY_LINES:]
    log_text = ft.Text(
        value="\n".join(logs_list)
        if logs_list
        else "暂无运行日志记录。\n应用日志将显示在此处。",
        size=tokens.FONT_XS,
        font_family=tokens.MONO_FONT,
        color=theme.ok(),
        selectable=True,
    )

    def _copy_logs(_e):
        from components.snack import show_snack

        async def _do_copy():
            clipboard = getattr(page, "clipboard", None)
            if clipboard is None:
                return
            await clipboard.set("\n".join(in_memory_log_handler.get_logs()))
            show_snack(page, "日志已复制到剪贴板")

        page.run_task(_do_copy)

    def _report(_e):
        """Copy the logs, then open the issue tracker: paste and send."""
        from components.snack import show_snack

        async def _do_report():
            clipboard = getattr(page, "clipboard", None)
            if clipboard is not None:
                await clipboard.set("\n".join(in_memory_log_handler.get_logs()))
            await launch_url(GITHUB_ISSUES_URL, page)
            show_snack(page, "日志已复制，可在新建 GitHub Issue 时粘贴")

        page.run_task(_do_report)

    def _clear_logs(_e):
        in_memory_log_handler.clear_logs()
        with contextlib.suppress(Exception):
            page.pop_dialog()
        open_debugging_output(page)

    terminal_dlg = ft.AlertDialog(
        modal=False,
        title=ft.Row(
            controls=[
                ft.Icon(ft.Icons.TERMINAL_ROUNDED, color=theme.primary(), size=tokens.ICON_MD),
                ft.Text(
                    "调试输出",
                    size=tokens.FONT_MD,
                    weight=ft.FontWeight.BOLD,
                    color=theme.primary(),
                    expand=True,
                ),
            ],
            spacing=tokens.SPACE_SM,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        content=ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "应用诊断日志：会话、安装与错误记录。遇到问题时可点击「复制日志」并反馈到 GitHub。",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(),
                    ),
                    ft.Container(height=tokens.SPACE_XS),
                    ft.Container(
                        content=ft.Column(
                            controls=[log_text],
                            scroll=ft.ScrollMode.AUTO,
                        ),
                        bgcolor=theme.TRANSPARENT,
                        border=ft.Border.all(
                            1,
                            ft.Colors.with_opacity(tokens.OPACITY_LIGHT, theme.text()),
                        ),
                        border_radius=tokens.RADIUS_SM,
                        padding=tokens.SPACE_MD,
                        height=tokens.DIALOG_LOG_HEIGHT,
                    ),
                ],
                spacing=0,
            ),
            width=tokens.DIALOG_WIDTH_LG,
        ),
        actions=[
            ft.TextButton("复制日志", icon=ft.Icons.COPY_ROUNDED, on_click=_copy_logs),
            ft.TextButton("到 GitHub 反馈", icon=ft.Icons.BUG_REPORT_ROUNDED, on_click=_report),
            ft.TextButton("清空", icon=ft.Icons.DELETE_SWEEP_ROUNDED, on_click=_clear_logs),
            ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog()),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.show_dialog(terminal_dlg)


def open_changelog(page: ft.Page) -> None:
    from components.ui import changelog_rows

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                f"{APP_NAME} v{APP_VERSION} 更新说明",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Column(
                controls=changelog_rows(APP_VERSION),
                spacing=tokens.SPACE_SM,
                tight=True,
                scroll=ft.ScrollMode.AUTO,
            ),
            actions=[ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog())],
        )
    )


def show_storage_dialog(page: ft.Page, detail: dict) -> None:
    roots = detail.get("roots", {})
    rows: list[ft.Control] = [
        ft.Text(
            "应用存储根目录",
            size=tokens.FONT_SM,
            weight=ft.FontWeight.BOLD,
            color=theme.text(),
        ),
        ft.Text(
            f"data:   {roots.get('data', '?')}",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
            selectable=True,
        ),
        ft.Text(
            f"cache:  {roots.get('cache', '?')}",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
            selectable=True,
        ),
        ft.Text(
            f"temp:   {roots.get('temp', '?')}",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
            selectable=True,
        ),
        ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
        ft.Text(
            "proot-distro 占用分布",
            size=tokens.FONT_SM,
            weight=ft.FontWeight.BOLD,
            color=theme.text(),
        ),
    ]
    from screens.formatting import format_size as _fmt_size

    for key, label in (
        ("containers", "containers/"),
        ("locks", "locks/"),
        ("sessions", "sessions/"),
        ("oci_layers", "cache oci_layers/"),
        ("oci_manifests", "cache oci_manifests/"),
        ("build_index", "build_cache_index.json"),
        ("temp_exports", "temp exports/"),
    ):
        area = detail.get(key) or {}
        rows.append(
            ft.Text(
                f"{label}  {_fmt_size(area.get('bytes', 0))} · {area.get('count', 0)} 个文件",
                size=tokens.FONT_XS,
                color=theme.text_dim(),
                selectable=True,
            )
        )
    busy = detail.get("busy_locks") or []
    rows.append(ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()))
    rows.append(
        ft.Text(
            "活动锁：" + (", ".join(busy) if busy else "无"),
            size=tokens.FONT_XS,
            color=theme.warn() if busy else theme.text_dim(),
            selectable=True,
        )
    )
    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("存储分布详情", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Column(
                controls=rows, spacing=tokens.SPACE_XS, tight=True, scroll=ft.ScrollMode.AUTO
            ),
            actions=[ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog())],
        )
    )


def open_storage_detail(page: ft.Page, methods) -> None:
    """Refresh state.storage_detail, then show the layout dialog."""

    async def _load() -> None:
        await methods.refresh_storage_detail()
        show_storage_dialog(page, state.storage_detail or {})

    page.run_task(_load)


def open_probe_dialog(page: ft.Page, probe_passed: bool, probe_summary: str, check_probe) -> None:
    async def _force_check_probe() -> None:
        await check_probe(True)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                "系统环境探测", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD
            ),
            content=ft.Column(
                controls=[
                    ft.Text(
                        f"探测状态：{'通过' if probe_passed else '警告'}",
                        size=tokens.FONT_SM,
                        weight=ft.FontWeight.BOLD,
                        color=theme.ok() if probe_passed else theme.warn(),
                    ),
                    ft.Text(
                        probe_summary or "环境探测通过。",
                        size=tokens.FONT_XS,
                        color=theme.text_dim(),
                    ),
                ],
                tight=True,
                spacing=tokens.SPACE_SM,
            ),
            actions=[
                ft.TextButton(
                    "重新检测",
                    on_click=lambda _e: (page.pop_dialog(), page.run_task(_force_check_probe)),
                ),
                ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog()),
            ],
        )
    )


def open_licenses(page: ft.Page) -> None:
    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("开源许可协议", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=licenses_view(),
            actions=[ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog())],
        )
    )


def confirm_exit(page: ft.Page, on_yes) -> None:
    """Exit kills every shell and display, so it asks first."""

    def _yes(_e) -> None:
        page.pop_dialog()
        on_yes()

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("确认退出应用？", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Text(
                "这将终止所有运行中的终端和显示会话，但容器文件仍安全保留在设备上。",
                size=tokens.FONT_SM,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton("退出", on_click=_yes),
            ],
        )
    )


def confirm_clear_cache(page: ft.Page, on_yes) -> None:
    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                "确认清除下载缓存？", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD
            ),
            content=ft.Text(
                "将移除已下载的 OCI 镜像缓存层，已安装的容器不会受到任何影响。",
                size=tokens.FONT_SM,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "清除",
                    on_click=lambda _e: (page.pop_dialog(), on_yes()),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL),
                        bgcolor=theme.warn(),
                    ),
                ),
            ],
        )
    )


def confirm_remove_cached(page: ft.Page, identifier: str, on_yes) -> None:
    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                f"确认移除缓存镜像 {identifier}？", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD
            ),
            content=ft.Text(
                f"将移除 {identifier} 的缓存数据层，已安装的容器仍可正常运行。",
                size=tokens.FONT_SM,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "移除",
                    on_click=lambda _e: (page.pop_dialog(), on_yes()),
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL),
                        bgcolor=theme.warn(),
                    ),
                ),
            ],
        )
    )


def confirm_simple(page: ft.Page, title: str, body: str, label: str, on_yes) -> None:
    """A one-step destructive confirmation (sweep/build-cache parity)."""

    def _yes(_e) -> None:
        page.pop_dialog()
        on_yes()

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(title, size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Text(body, size=tokens.FONT_SM),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(label, on_click=_yes),
            ],
        )
    )
