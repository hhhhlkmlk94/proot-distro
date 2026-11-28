from __future__ import annotations

import flet as ft

from components import section_header
from components.ui import house_field, pill_dropdown, switch_row
from core import layout, theme, tokens
from core.shared_services import launch_url
from core.state import DEFAULT_TERMINAL_SETTINGS, state
from screens.settings_components import _setting_row, _settings_card
from state.controller_ctx import ControllerMethodsCtx

from . import dialogs
from .sections import build_app_maintenance_card


@ft.component
def SettingsView() -> ft.Control:
    st, _ = ft.use_state(state)
    methods = ft.use_context(ControllerMethodsCtx)
    page = ft.context.page
    token, set_token = ft.use_state(st.docker_token)
    term, set_term = ft.use_state({**DEFAULT_TERMINAL_SETTINGS, **(state.terminal_settings or {})})
    is_narrow = layout.is_narrow(page)
    _debug_rev, set_debug_rev = ft.use_state(0)

    if st.settings_section == "build":
        from screens.build_view import BuildView

        def _back(_e=None) -> None:
            page.run_task(methods.open_settings_section, "")

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            ft.Icons.ARROW_BACK_ROUNDED,
                            tooltip="返回设置",
                            on_click=_back,
                        ),
                        ft.Text("构建与推送", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(content=BuildView(), expand=True),
            ],
            spacing=tokens.SPACE_SM,
            expand=True,
        )

    def _save_token() -> None:
        page.run_task(methods.set_docker_token, token)

    def _clear_cache() -> None:
        dialogs.confirm_clear_cache(page, lambda: page.run_task(methods.clear_cache))

    def _sweep_orphans() -> None:
        dialogs.confirm_simple(
            page,
            "确认清理孤立镜像层？",
            "将删除未被任何容器引用的缓存镜像层，不会影响已有容器。",
            "清理",
            lambda: page.run_task(methods.clear_orphan_layers),
        )

    def _clear_build_cache() -> None:
        dialogs.confirm_simple(
            page,
            "确认清除构建缓存？",
            "将删除 Dockerfile 层级缓存，下次构建将从头执行。",
            "清除",
            lambda: page.run_task(methods.clear_build_cache),
        )

    def _confirm_remove_cached(identifier: str) -> None:
        dialogs.confirm_remove_cached(
            page, identifier, lambda: page.run_task(methods.remove_cached_image, identifier)
        )

    def _open_changelog(_e=None) -> None:
        dialogs.open_changelog(page)

    def _open_help(_e=None) -> None:
        from screens.help import show_help_sheet

        show_help_sheet(page, methods)

    def _open_storage_detail(_e=None) -> None:
        dialogs.open_storage_detail(page, methods)

    def _open_live_terminal(_e=None) -> None:
        dialogs.open_debugging_output(page)

    def _report_problem(_e=None) -> None:
        """Copy the app log, then open GitHub Issues to paste it."""
        from core.constants import GITHUB_ISSUES_URL

        async def _do() -> None:
            from components.snack import show_snack
            from core.logger_handler import in_memory_log_handler

            clipboard = getattr(page, "clipboard", None)
            if clipboard is not None:
                await clipboard.set("\n".join(in_memory_log_handler.get_logs()))
            await launch_url(GITHUB_ISSUES_URL, page)
            show_snack(page, "日志已复制，可在新建 GitHub Issue 时粘贴")

        page.run_task(_do)

    def _open_probe_dialog(_e=None) -> None:
        dialogs.open_probe_dialog(page, st.probe_passed, st.probe_summary, methods.check_probe)

    def _licenses(_e=None) -> None:
        dialogs.open_licenses(page)

    # 1. Appearance & Theme Card
    from .appearance_card import build_appearance_card

    appearance_card = build_appearance_card(
        st.theme_mode,
        lambda mode: page.run_task(methods.set_theme_mode, mode),
    )

    # 2. Container Storage & Cache Card
    from .storage_card import build_storage_card

    storage_card = build_storage_card(
        st,
        narrow=is_narrow,
        on_layout=_open_storage_detail,
        on_sweep=_sweep_orphans,
        on_build_cache=_clear_build_cache,
        on_clear_app=lambda: page.run_task(methods.clear_app_cache),
        on_clear_all=_clear_cache,
        on_remove_cached=_confirm_remove_cached,
    )

    # 3. Registry Authentication Card
    auth_card = _settings_card(
        [
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Icon(
                                ft.Icons.VPN_KEY_ROUNDED,
                                size=tokens.ICON_MD,
                                color=theme.primary(),
                            ),
                            width=tokens.CONTROL_MD,
                            height=tokens.CONTROL_MD,
                            border_radius=tokens.RADIUS_SM,
                            bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary()),
                            alignment=ft.Alignment.CENTER,
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(
                                    "Docker Hub 凭据",
                                    size=tokens.FONT_MD,
                                    weight=ft.FontWeight.W_500,
                                    color=theme.text(),
                                ),
                                ft.Text(
                                    "格式为「用户名:令牌」（密码处填 Personal Access Token），可解除匿名拉取频率限制。",
                                    size=tokens.FONT_XS,
                                    color=theme.text_dim(),
                                ),
                            ],
                            spacing=tokens.SPACE_XXS,
                            expand=True,
                        ),
                    ],
                    spacing=tokens.SPACE_MD,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding(
                    left=tokens.SPACE_LG,
                    right=tokens.SPACE_LG,
                    top=tokens.SPACE_MD,
                    bottom=tokens.SPACE_SM,
                ),
            ),
            ft.Container(
                content=ft.Row(
                    controls=[
                        house_field(
                            value=token,
                            hint="用户名:令牌（可选）",
                            password=True,
                            can_reveal_password=True,
                            expand=True,
                            on_change=lambda e: set_token(e.control.value),
                            on_submit=lambda _e: _save_token(),
                        ),
                        ft.FilledButton(
                            "保存",
                            on_click=lambda _e: _save_token(),
                            height=tokens.CONTROL_INPUT,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_SM)
                            ),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                ),
                padding=ft.Padding(
                    left=tokens.SPACE_LG,
                    right=tokens.SPACE_LG,
                    top=0,
                    bottom=tokens.SPACE_MD,
                ),
            ),
        ]
    )

    def _open_environment(_e=None) -> None:
        from .env_dialog import open_env_dialog

        open_env_dialog(page, methods)

    def _open_running(_e=None) -> None:
        page.run_task(methods.list_sessions)

    def _open_notifications(_e=None) -> None:
        page.run_task(methods.open_notification_settings)

    def _check_updates(_e=None) -> None:
        page.run_task(methods.check_updates_now)

    def _replay_intro(_e=None) -> None:
        page.run_task(methods.replay_onboarding)

    def _open_build(_e=None) -> None:
        page.run_task(methods.open_developer_tools, True)

    def _set_term(key: str, value: object) -> None:
        """Terminal defaults save on change."""
        updated = {**term, key: value}
        set_term(updated)
        state.terminal_settings = updated
        state.terminal_theme_rev += 1
        page.run_task(methods.save_terminal_settings)

    def _set_term_size(text: str) -> None:
        try:
            size = float((text or "").strip() or 0)
        except ValueError:
            return
        term["font_size"] = max(0.0, min(32.0, size))
        _set_term("font_size", term["font_size"])

    def _terminal_summary() -> str:
        size = float(term.get("font_size") or 0)
        saved_theme = str(term.get("theme") or "")
        return " · ".join(
            [
                saved_theme or "跟随应用主题",
                f"{size:g}pt" if size else "默认字号",
                "光标闪烁开启" if term.get("cursor_blink", True) else "光标闪烁关闭",
            ]
        )

    def _notifications_value() -> str:
        if st.notifications_enabled is None:
            return "点击检查"
        return "已允许" if st.notifications_enabled else "已拦截：点击去开启"

    def _running_value() -> str:
        if st.running_sessions is None:
            return "点击查看"
        count = len(st.running_sessions)
        return "无运行中进程" if count == 0 else f"{count} 个运行中"

    def _env_value() -> str:
        from .env_dialog import env_rows_summary

        return env_rows_summary()

    def _debug_lines() -> list[str]:
        from core.logger_handler import in_memory_log_handler

        return in_memory_log_handler.get_logs()[-20:]

    def _copy_debug(_e=None) -> None:
        from components.snack import show_snack
        from core.logger_handler import in_memory_log_handler

        async def _do() -> None:
            clipboard = getattr(page, "clipboard", None)
            if clipboard is None:
                return
            await clipboard.set("\n".join(in_memory_log_handler.get_logs()))
            show_snack(page, "已复制调试日志")

        page.run_task(_do)

    def _clear_debug(_e=None) -> None:
        from core.logger_handler import in_memory_log_handler

        in_memory_log_handler.clear_logs()
        set_debug_rev(_debug_rev + 1)

    from screens.terminal_controls import _THEME_PRESETS

    from .display_defaults import build_display_defaults

    def _persist_display() -> None:
        page.run_task(methods.save_display_settings)

    terminal_controls_row = ft.Container(
        content=ft.Row(
            controls=[
                pill_dropdown(
                    "配色主题",
                    ft.Icons.PALETTE_ROUNDED,
                    ["auto", *(_THEME_PRESETS)],
                    str(term.get("theme") or "auto"),
                    lambda value: _set_term("theme", "" if value == "auto" else value),
                    tooltip="新建终端使用的默认配色（auto 表示跟随应用明暗模式）",
                    labels={"auto": "自动 (Dracula / Colab Light)"},
                ),
                house_field(
                    value=(
                        f"{float(term['font_size']):g}" if float(term.get("font_size") or 0) else ""
                    ),
                    hint="字号",
                    width=tokens.FIELD_COMPACT_WIDTH,
                    height=tokens.CONTROL_CHIP,
                    dense=True,
                    text_size=tokens.FONT_XS,
                    keyboard_type=ft.KeyboardType.NUMBER,
                    suffix=ft.Text("pt", size=tokens.FONT_XS, color=theme.text_dim()),
                    tooltip="字体大小 (pt)，留空则使用组件默认值",
                    on_blur=lambda e: _set_term_size(e.control.value),
                    on_submit=lambda e: _set_term_size(e.control.value),
                ),
                switch_row(
                    "光标闪烁",
                    bool(term.get("cursor_blink", True)),
                    lambda e: _set_term("cursor_blink", bool(e.control.value)),
                ),
            ],
            spacing=tokens.SPACE_MD,
            wrap=False,
            scroll=ft.ScrollMode.AUTO,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding(tokens.SPACE_LG, 0, tokens.SPACE_LG, tokens.SPACE_SM),
    )

    experience_card = _settings_card(
        [
            _setting_row(
                ft.Icons.DESKTOP_WINDOWS_ROUNDED,
                "显示默认设置",
                "应用于每个新启动的桌面与图形应用显示",
            ),
            ft.Container(
                content=build_display_defaults(_persist_display),
                padding=ft.Padding(tokens.SPACE_LG, 0, tokens.SPACE_LG, tokens.SPACE_SM),
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.TERMINAL_ROUNDED,
                "终端默认设置",
                "新打开终端时默认使用的主题、字号与光标状态",
                value=_terminal_summary(),
                stacked=is_narrow,
            ),
            terminal_controls_row,
        ]
    )

    system_card = _settings_card(
        [
            _setting_row(
                ft.Icons.NOTIFICATIONS_ROUNDED,
                "后台常驻通知",
                "持久通知可保证终端和显示会话在后台不被系统清理",
                value=_notifications_value(),
                on_tap=_open_notifications,
                stacked=is_narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.MEMORY_ROUNDED,
                "运行中的进程",
                "查看所有正在运行的容器进程，支持单独或全部停止",
                value=_running_value(),
                on_tap=_open_running,
                stacked=is_narrow,
            ),
        ]
    )

    from .developer_card import build_developer_card

    developer_card = build_developer_card(
        st,
        narrow=is_narrow,
        lines=_debug_lines(),
        env_value=_env_value(),
        on_build=_open_build,
        on_probe=_open_probe_dialog,
        on_environment=_open_environment,
        on_copy=_copy_debug,
        on_clear=_clear_debug,
        on_full_log=_open_live_terminal,
        on_report=_report_problem,
    )

    maintenance_card = build_app_maintenance_card(
        page,
        on_help=_open_help,
        on_changelog=_open_changelog,
        on_licenses=_licenses,
        on_update=_check_updates,
        on_intro=_replay_intro,
        on_exit=lambda _e: dialogs.confirm_exit(page, lambda: page.run_task(methods.exit_app)),
        on_debug=_open_live_terminal,
        probe_summary=st.probe_summary,
        update_available=st.update_available,
    )

    return ft.Column(
        controls=[
            section_header("外观与主题"),
            appearance_card,
            section_header("显示与终端"),
            experience_card,
            section_header("系统状态"),
            system_card,
            section_header("开发者工具"),
            developer_card,
            section_header("存储与缓存"),
            storage_card,
            section_header("镜像仓库认证"),
            auth_card,
            section_header("应用与维护"),
            maintenance_card,
            ft.Container(height=tokens.NAV_BAR_CLEARANCE),
        ],
        spacing=tokens.SPACE_SM,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )
