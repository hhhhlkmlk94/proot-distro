"""Terminal FAB (page-level floating action button) + new-session sheet.

Mirrors CollabShell's `build_session_fab`: a mini FAB wrapping a
PopupMenuButton, with grouped items (bold disabled headers, checked theme
presets) — no hamburger in the header.
"""

from __future__ import annotations

import re

import flet as ft

from core import theme, tokens
from core.state import state
from screens.terminal.wiring import copy_selection
from screens.terminal_controls import _THEME_PRESETS, _confirm_close, _theme_name

# Terminal escape sequences: CSI (\x1b[…m], cursor moves, [6n replies, [J
# clears), OSC (window title), charset shifts and lone ESC+char. The scrollback
# is the RAW PTY stream, so prompts repeat and every escape the shell/terminal
# exchanged sits in it — the readable copy strips all of it.
_ANSI_RE = re.compile(
    r"\x1b\[[0-?]*[ -/]*[@-~]"  # CSI … final byte
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?"  # OSC … BEL or ST
    r"|\x1b[=>cNOM78]"  # keypad / charset / RIS singles
)

_THEME_ICONS = {
    "Dracula": ft.Icons.DARK_MODE_ROUNDED,
    "JetBrains Dark": ft.Icons.CODE_ROUNDED,
    "Matrix Green": ft.Icons.GRID_ON_ROUNDED,
    "Colab Light": ft.Icons.LIGHT_MODE_ROUNDED,
}


def strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text)


def show_full_output_dialog(page: ft.Page, entry) -> None:
    """Copy FULL OUTPUT — the whole scrollback, not just what's on screen.

    flet-terminal's native select_all only reaches the rendered viewport on
    device, and the package exposes no buffer-dump API — but we own every
    byte: SessionEntry.scrollback holds the complete PTY stream (capped at
    SCROLLBACK_BYTES). Decode it, strip the escape-sequence noise ([6n
    cursor queries, [J clears, SGR colors), then hand the clean text to the
    clipboard."""
    raw = b"".join(entry.scrollback)
    text = strip_ansi(raw.decode("utf-8", "replace"))
    # Collapse the blank runs the stripped clears leave behind.
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    def _copy(_e) -> None:
        from components.snack import show_snack

        # The ONE app-wide Clipboard (mounted by shared_services) — a fresh
        # ft.Clipboard() is an unmounted Service and its set() raises while
        # the snack still claims success (device audit 2026-11-13).
        clipboard = getattr(page, "clipboard", None)
        if clipboard is None:
            show_snack(page, "剪贴板不可用")
            return

        async def _do() -> None:
            await clipboard.set(text)
            show_snack(page, "已将完整输出复制到剪贴板")

        page.run_task(_do)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                f"完整输出：{entry.title or entry.key}",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                content=ft.Text(
                    text or "（无输出内容）",
                    font_family=tokens.MONO_FONT,
                    size=tokens.FONT_XXS,
                    selectable=True,
                ),
                width=tokens.DIALOG_WIDTH_LG,
                height=360,
            ),
            actions=[
                ft.FilledButton(
                    f"全部复制（{len(text):,} 字符）",
                    icon=ft.Icons.COPY_ALL_ROUNDED,
                    on_click=_copy,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
                ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog()),
            ],
        )
    )


def _item(content: str, icon, on_click, checked: bool | None = None) -> ft.PopupMenuItem:
    return ft.PopupMenuItem(content=content, icon=icon, on_click=on_click, checked=checked)


def _header(label: str) -> ft.PopupMenuItem:
    return ft.PopupMenuItem(content=ft.Text(label, weight=ft.FontWeight.BOLD), disabled=True)


def _clear_terminal(entry, mt) -> None:
    """Real clear, CollabShell's way: Ctrl+L to the shell (clears screen and
    redraws the prompt at top) plus a widget-side buffer/scrollback clear."""
    from screens.terminal_controls import _write

    _write(entry, b"\x0c")
    entry.clear_scrollback()
    if mt is not None:
        mt.clear()


def build_terminal_fab(
    page: ft.Page,
    methods,
    entry,
    manager,
    fullscreen: bool,
    on_toggle_fullscreen,
    on_browse_files,
    on_new_terminal,
) -> ft.FloatingActionButton:
    """The terminal FAB: all session/terminal actions in one overflow menu."""
    mt = entry.mt

    def _mt(fn):
        """Run a widget action only when the terminal exists (flet-terminal can
        be absent; the pane says so and the FAB must not raise)."""

        def _go(_e):
            if mt is not None:
                fn()

        return _go

    # The REAL current theme: an explicit choice on this entry wins over the
    # saved default, which wins over the app-mode fallback. Reading
    # _theme_name() first made the menu show "Colab Light" while the terminal
    # was actually Matrix Green.
    cur_theme = (
        getattr(entry, "terminal_theme", "")
        or str((getattr(state, "terminal_settings", None) or {}).get("theme") or "")
        or (getattr(mt, "theme_name", None) if mt is not None else "")
        or _theme_name()
    )

    def _set_theme(name: str):
        def _go(_e):
            if mt is not None:
                mt.set_theme(name)
            # Persist the choice (per entry + as the default) and refresh the
            # menu so its check mark follows immediately.
            entry.terminal_theme = name
            state.terminal_settings = {
                **(getattr(state, "terminal_settings", None) or {}),
                "theme": name,
            }
            state.terminal_theme_rev = (getattr(state, "terminal_theme_rev", 0) or 0) + 1
            page.run_task(methods.save_terminal_settings)

        return _go

    items: list[ft.PopupMenuItem] = [
        _item("新建终端", ft.Icons.ADD_ROUNDED, lambda _e: on_new_terminal()),
        _item(
            "复制选区",
            ft.Icons.COPY_ALL_ROUNDED,
            lambda _e: page.run_task(copy_selection, page, mt),
        ),
        _item(
            "复制全部输出",
            ft.Icons.COPY_ALL_ROUNDED,
            lambda _e: show_full_output_dialog(page, entry),
        ),
        _item("粘贴", ft.Icons.CONTENT_PASTE_ROUNDED, _mt(lambda: page.run_task(mt.paste_async))),
        _item(
            "清空终端",
            ft.Icons.CLEAR_ALL_ROUNDED,
            on_click=lambda _e: _clear_terminal(entry, mt),
        ),
        ft.PopupMenuItem(),
        _header("配色主题"),
        *[
            _item(name, _THEME_ICONS[name], _set_theme(name), cur_theme == name)
            for name in _THEME_PRESETS
        ],
        ft.PopupMenuItem(),
        _header("字体与缩放"),
        _item("放大", ft.Icons.ADD_ROUNDED, on_click=_mt(lambda: mt.zoom_in())),
        _item("缩小", ft.Icons.REMOVE_ROUNDED, on_click=_mt(lambda: mt.zoom_out())),
        _item("重置缩放", ft.Icons.FIT_SCREEN_ROUNDED, on_click=_mt(lambda: mt.reset_zoom())),
        ft.PopupMenuItem(),
        _header("开关选项"),
        _item(
            "光标闪烁",
            ft.Icons.VISIBILITY_ROUNDED,
            on_click=_mt(lambda: mt.toggle_cursor_blink()),
            checked=bool(getattr(getattr(mt, "_terminal", None), "cursor_blink", True)),
        ),
        _item(
            "搜索栏",
            ft.Icons.SEARCH_ROUNDED,
            on_click=_mt(lambda: mt.toggle_search()),
            checked=bool(getattr(mt, "show_search", False)),
        ),
        ft.PopupMenuItem(),
        _item("浏览文件", ft.Icons.FOLDER_OPEN_ROUNDED, on_click=lambda _e: on_browse_files()),
        _item(
            "启动 X 显示（在此运行 GUI 应用）",
            ft.Icons.DESKTOP_WINDOWS_ROUNDED,
            on_click=lambda _e: page.run_task(methods.start_x_display, entry.key),
        ),
        _item(
            "帮助与快捷键",
            ft.Icons.HELP_OUTLINE_ROUNDED,
            on_click=lambda _e: _open_help(page, methods),
        ),
        _item(
            "退出全屏" if fullscreen else "全屏显示",
            ft.Icons.FULLSCREEN_EXIT_ROUNDED if fullscreen else ft.Icons.FULLSCREEN_ROUNDED,
            on_click=lambda _e: on_toggle_fullscreen(),
        ),
        _item(
            "关闭终端",
            ft.Icons.CLOSE_ROUNDED,
            on_click=lambda _e: _confirm_close(
                page, methods, entry.key, entry.title or entry.container
            ),
        ),
    ]

    return ft.FloatingActionButton(
        content=ft.PopupMenuButton(
            items=items,
            icon=ft.Icons.MORE_VERT_ROUNDED,
            icon_color=theme.WHITE,
            icon_size=tokens.ICON_MD,
        ),
        bgcolor=theme.primary(),
        mini=True,
        tooltip="终端菜单",
    )


def _open_help(page: ft.Page, methods) -> None:
    """The in-session Help entry — the header (and its help icon) is hidden
    while a shell owns the screen, so the reference must be reachable here."""
    from screens.help import show_help_sheet

    show_help_sheet(page, methods)


def open_new_session_sheet(page: ft.Page, methods, manager) -> None:
    """New Terminal: every installed container — one already running gets a
    SECOND shell on the same container (tmux-style; no artificial cap,
    the OS fd/memory limits are the only bound)."""
    installed = [r.get("name", "") for r in state.containers if r.get("name")]
    if not installed:
        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("新建终端", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
                content=ft.Text("请先安装一个容器后再打开终端。", size=tokens.FONT_SM),
                actions=[ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog())],
            )
        )
        return

    def _launch(c: str) -> None:
        page.pop_dialog()
        page.run_task(methods.open_session, c)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                "新建终端",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Column(
                controls=[
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.TERMINAL_ROUNDED, color=theme.primary()),
                        title=ft.Text(c, size=tokens.FONT_MD, weight=ft.FontWeight.W_600),
                        subtitle=ft.Text(
                            "将在该容器上额外开启一个新终端会话"
                            if manager and any(e.container == c for e in manager.entries.values())
                            else "",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(),
                        ),
                        on_click=lambda _e, name=c: _launch(name),
                    )
                    for c in installed
                ],
                spacing=tokens.SPACE_XS,
                tight=True,
                scroll=ft.ScrollMode.AUTO,
            ),
            actions=[ft.TextButton("取消", on_click=lambda _e: page.pop_dialog())],
        )
    )
