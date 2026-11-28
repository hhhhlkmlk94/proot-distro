"""Building blocks of the display sheet (kept out of launcher_sheet.py).

`launcher_sheet.py` owns the sheet's state and repaint; these are pure
builders: a display setting pill, the shared display options, the shared
"Run as / advanced" block, the preset row and form, and the sandbox helper.
"""

from __future__ import annotations

import flet as ft

from components.ui import house_field, pill_dropdown
from core import theme, tokens
from core.state import state
from screens.display_sheets.common import _set_setting


def with_sandbox(cmd: str, enabled: bool) -> str:
    """The command to run, with --no-sandbox appended when the row asks for it.

    Nothing is injected silently, and unchecking it (for an app that rejects
    the flag) removes it again."""
    if enabled and "--no-sandbox" not in cmd:
        return f"{cmd} --no-sandbox"
    return cmd


# Chromium and Electron families are the ones that refuse to run as root
# without --no-sandbox. GTK apps (Firefox, Nautilus, LibreOffice) reject an
# unknown long option, so the checkbox must NOT start checked for them.
_SANDBOX_FAMILIES = (
    "chromium",
    "chromium-browser",
    "google-chrome",
    "chrome",
    "electron",
    "brave",
    "code",
    "vscode",
    "cursor",
    "antigravity",
    "zcode",
    "opencode",
)


def _real_binary(cmd: str) -> str:
    """The executable a command actually launches (skip `env VAR=…`)."""
    tokens = (cmd or "").strip().split()
    while tokens and (tokens[0] == "env" or "=" in tokens[0]):
        tokens.pop(0)
    return tokens[0].rsplit("/", 1)[-1].lower() if tokens else ""


def sandbox_default(cmd: str) -> bool:
    """True when the checkbox should START checked for this detected app."""
    base = _real_binary(cmd)
    return any(base.startswith(family) for family in _SANDBOX_FAMILIES)


def settings_pill(
    key: str, label: str, icon: ft.IconData, choices: tuple[tuple[str, str], ...]
) -> ft.Control:
    """A display setting as a house pill; a saved custom value stays selectable."""
    current = str((state.display_settings or {}).get(key, choices[0][0]))
    values = [value for value, _text in choices]
    if current not in values:
        values.append(current)
    return pill_dropdown(
        label,
        icon,
        values,
        current,
        lambda value, k=key: _set_setting(k, value),
        tooltip=label,
        labels=dict(choices),
    )


def add_display_options(display_no: dict) -> list[ft.Control]:
    """The display/viewer options (the ONE place the display number lives)."""
    from services.desk_service import manager as desk_manager

    from .common import _switch_row

    numbers = range(desk_manager.MAX_DISPLAY_NUMBER + 1)
    return [
        ft.Text("显示选项", size=tokens.FONT_XS, color=theme.text_dim()),
        ft.Row(
            controls=[
                pill_dropdown(
                    "显示器",
                    ft.Icons.TAG_ROUNDED,
                    [str(n) for n in numbers],
                    str(display_no["value"]),
                    lambda value: display_no.__setitem__("value", int(value or 0)),
                    tooltip="显示器编号 (:N)，用于区分不同显示会话",
                    labels={str(n): f":{n}" for n in numbers},
                ),
                settings_pill(
                    "quality",
                    "画质",
                    ft.Icons.HIGH_QUALITY_ROUNDED,
                    (("50", "50"), ("70", "70"), ("85", "85"), ("95", "95")),
                ),
                settings_pill(
                    "compression",
                    "压缩",
                    ft.Icons.COMPRESS_ROUNDED,
                    (("2", "快速"), ("6", "均衡"), ("9", "最小体积")),
                ),
            ],
            spacing=tokens.SPACE_SM,
            wrap=True,
        ),
        ft.Row(
            controls=[
                settings_pill(
                    "geometry",
                    "分辨率",
                    ft.Icons.ASPECT_RATIO_ROUNDED,
                    (
                        ("auto", "匹配当前屏幕"),
                        ("1280x720", "1280 x 720"),
                        ("1600x900", "1600 x 900"),
                        ("1920x1080", "1920 x 1080"),
                    ),
                ),
                settings_pill(
                    "resize",
                    "缩放适配",
                    ft.Icons.FIT_SCREEN_ROUNDED,
                    (
                        ("scale", "缩放适应屏幕"),
                        ("remote", "远程自适应尺寸"),
                        ("off", "原始尺寸"),
                    ),
                ),
                settings_pill(
                    "orientation",
                    "全屏方向",
                    ft.Icons.SCREEN_LOCK_LANDSCAPE_ROUNDED,
                    (
                        ("landscape", "横屏"),
                        ("portrait", "竖屏"),
                        ("auto", "跟随系统"),
                    ),
                ),
            ],
            spacing=tokens.SPACE_SM,
            wrap=True,
        ),
        ft.Row(
            controls=[
                _switch_row("局域网分享：开放给同一 Wi-Fi 设备", "lan", False),
                _switch_row("公网隧道：localhost.run", "tunnel", False),
            ],
            spacing=tokens.SPACE_MD,
            wrap=True,
        ),
        ft.Text(
            "局域网模式会将显示绑定到本机 Wi-Fi 地址；公网隧道则会生成 *.lhr.life 公网链接。两者均受访问码保护，请仅向自己的设备分享。",
            size=tokens.FONT_XXS,
            color=theme.text_dim(),
        ),
    ]


def run_as_block(fields: dict) -> ft.Control:
    """The login/run options (upstream `pd login` flags)."""

    def _field(key: str, label: str, hint: str = "", multiline: bool = False) -> ft.TextField:
        tf = house_field(label=label, hint=hint, multiline=multiline, text_size=tokens.FONT_XS)
        fields[key] = tf
        return tf

    def _toggle(key: str, label: str) -> ft.Control:
        sw = ft.Switch(value=False, scale=tokens.SWITCH_SCALE)
        fields[key] = sw
        return ft.Row(
            controls=[ft.Text(label, size=tokens.FONT_XS, color=theme.text()), sw],
            spacing=tokens.SPACE_XXS,
            tight=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    fields["user"] = house_field(
        label="用户 (-u)",
        hint="root",
        text_size=tokens.FONT_XS,
        dense=True,
    )
    return ft.ExpansionTile(
        title=ft.Text("运行身份 / 高级参数", size=tokens.FONT_SM, weight=ft.FontWeight.W_600),
        subtitle=ft.Text(
            "用户、工作目录、环境变量、挂载、主机名、内核、模拟器与隔离选项（等价于 proot-distro login 参数）。",
            size=tokens.FONT_XXS,
            color=theme.text_dim(),
        ),
        expanded=False,
        controls=[
            fields["user"],
            _field("work_dir", "工作目录 (-w)", "/root"),
            _field("env", "环境变量 (-e VAR=VALUE)", "每行一条", multiline=True),
            _field("bind", "目录挂载 (-b HOST[:GUEST])", "每行一条", multiline=True),
            _field("hostname", "主机名 (--hostname)", "容器主机名"),
            _field("kernel", "内核版本 (--kernel)", "uname -r 字符串"),
            _field("emulator", "模拟器 (--emulator PATH)", "qemu-user 路径（跨架构容器）"),
            _toggle("shared_tmp", "共享 tmp"),
            _toggle("shared_home", "共享主目录"),
            _toggle("isolated", "环境隔离"),
            _toggle("fix_low_ports", "修复低端口"),
        ],
    )


def preset_row(
    preset: dict,
    on_run,
    on_delete,
    *,
    sandbox_checked: bool = False,
    on_sandbox=None,
) -> ft.Control:
    """One saved preset: tap to start it, dustbin to forget it."""
    cmd = str(preset.get("cmd", ""))
    subtitle = ft.Text(
        with_sandbox(cmd, sandbox_checked),
        size=tokens.FONT_XS,
        color=theme.text_dim(),
    )

    def _toggle(e) -> None:
        if on_sandbox is not None:
            on_sandbox(bool(e.control.value))

    return ft.ListTile(
        is_three_line=True,
        leading=ft.Icon(ft.Icons.BOOKMARK_ROUNDED, color=theme.primary()),
        title=ft.Text(
            str(preset.get("name", "")),
            size=tokens.FONT_SM,
            weight=ft.FontWeight.W_600,
        ),
        subtitle=ft.Column(
            controls=[
                subtitle,
                # Checkbox and delete share a line UNDER the text, never the
                # trailing edge (narrow-screen house rule).
                ft.Row(
                    controls=[
                        ft.Checkbox(
                            label="无沙盒模式",
                            value=sandbox_checked,
                            scale=tokens.SWITCH_SCALE,
                            tooltip="为此应用添加 --no-sandbox 参数（Chromium 和 Electron 应用需要）",
                            on_change=_toggle,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                            icon_size=tokens.ICON_SM,
                            tooltip="删除预设",
                            on_click=on_delete,
                        ),
                    ],
                    spacing=tokens.SPACE_XXS,
                    tight=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=tokens.SPACE_XXS,
            tight=True,
        ),
        on_click=on_run,
    )


def new_preset_dialog(page: ft.Page, methods, container: str, default_cmd: str, on_saved) -> None:
    """The preset form: what to run, what to call it, and its own options."""
    name_field = house_field(label="显示名称", hint="例如 我的编辑器")
    cmd_field = house_field(label="启动命令", hint="例如 gvim ~/notes.txt", value=default_cmd)
    work_field = house_field(label="工作目录（可选）", hint="/root")
    env_field = house_field(label="环境变量（可选）", hint="每行一个 KEY=VALUE", multiline=True)

    async def _save(_ev=None) -> None:
        page.pop_dialog()
        env_lines = [line.strip() for line in (env_field.value or "").splitlines() if line.strip()]
        await methods.save_app_preset(
            {
                "name": name_field.value or "",
                "cmd": cmd_field.value or "",
                "container": container,
                "work_dir": work_field.value or "",
                "env": env_lines,
            }
        )
        on_saved()

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("新建预设", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Column(
                controls=[name_field, cmd_field, work_field, env_field],
                spacing=tokens.SPACE_XS,
                tight=True,
                width=min(tokens.DIALOG_WIDTH, 420),
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _ev: page.pop_dialog()),
                ft.FilledButton("保存", on_click=lambda _ev: page.run_task(_save)),
            ],
        )
    )
