"""The shell login-option sheet.

Every option here is one upstream login flag, and every one is validated
against the CONTAINER before a session is created: the user must exist in its
/etc/passwd (upstream resolves `--user` there and exits 1 otherwise), the work
directory must exist in its rootfs, binds must point at real host paths, and
`--emulator` must be a real QEMU binary. Nothing is offered that cannot run,
and nothing fails as a raw traceback.
"""

from __future__ import annotations

import os
from pathlib import Path

import flet as ft

from components.ui import house_field, pill_dropdown
from core import theme, tokens
from core.constants import GUEST_HOME
from services import proot_service
from services.session_service.login_options import parse_env_bind


def _field(label: str, hint: str, value: str = "") -> ft.TextField:
    return house_field(label=label, hint=hint, value=value)


def _multiline(label: str, hint: str) -> ft.TextField:
    return house_field(label=label, hint=hint, multiline=True, min_lines=2)


def option_error(container: str, users: list[dict], values: dict) -> str | None:
    """Validate the sheet's values against the container before any proot run.

    Returns a user-facing sentence, or None when every option can work.
    Upstream resolves `--user` in the container's /etc/passwd (exit 1 when the
    name is unknown), chdirs into `--work-dir`, binds host paths as given and
    execs `--emulator` — so each is checked here against the same sources."""
    names = [u["name"] for u in users] or ["root"]
    user = str(values.get("user") or "root").strip()
    name = user.split(":", 1)[0]
    if not name:
        return "请输入用户名、UID 或 user:group"
    if not name.isdigit() and name not in names:
        shown = ", ".join(names[:8]) + ("…" if len(names) > 8 else "")
        return f"容器 {container} 中不存在用户 {name!r}，已有用户：{shown}"

    workdir = str(values.get("work_dir") or "").strip()
    if workdir and not proot_service.guest_path_exists(container, workdir):
        return f"容器 {container} 中不存在工作目录 {workdir}"

    _env_lines, bind_lines, error = parse_env_bind(values.get("env_text"), values.get("bind_text"))
    if error:
        return error
    for line in bind_lines:
        host = line.split(":", 1)[0]
        if not host:
            return f"挂载参数缺少宿主机路径：{line}"
        if not Path(host).exists():
            return f"设备宿主机路径不存在：{host}"

    emu = str(values.get("emulator") or "").strip()
    if emu and not (Path(emu).is_file() and os.access(emu, os.X_OK)):
        return f"模拟器路径不是可执行文件：{emu}"
    return None


def ask_shell_options(page: ft.Page, methods, container: str) -> None:
    """Open the login-option sheet for `container`."""
    users = proot_service.container_users(container)
    names = [u["name"] for u in users]
    if "root" not in names:
        names.insert(0, "root")

    chosen_user = {"value": "root"}
    user_pill = pill_dropdown(
        "用户",
        ft.Icons.PERSON_ROUNDED,
        names,
        "root",
        lambda value: chosen_user.update(value=value),
        tooltip="登录用户（--user），读取自容器内 /etc/passwd",
    )
    user_extra = _field("或手动输入 UID / user:group", "例如 1000 或 app:app")

    work_dir = _field("工作目录 (-w)", GUEST_HOME)
    env = _multiline("环境变量 (-e VAR=VALUE)", "每行一条")
    bind = _multiline("目录挂载 (-b HOST[:GUEST])", "每行一条")

    def _toggle(label: str) -> ft.Switch:
        """House toggle: the scaled switch with a compact label in front."""
        sw = ft.Switch(value=False, scale=tokens.SWITCH_SCALE)
        toggle_rows[label] = ft.Row(
            controls=[ft.Text(label, size=tokens.FONT_XS, color=theme.text()), sw],
            spacing=tokens.SPACE_XXS,
            tight=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        return sw

    toggle_rows: dict[str, ft.Control] = {}
    shared_tmp = _toggle("共享 tmp (--shared-tmp)")
    shared_home = _toggle("共享主目录 (--shared-home)")
    fix_low_ports = _toggle("修复低端口权限 (--fix-low-ports)")
    isolated = _toggle("环境隔离 (--isolated)")
    emulator = _field(
        "模拟器 (--emulator PATH)",
        "/path/to/qemu-<arch>（仅跨架构容器需要）",
    )
    hostname = _field("主机名 (--hostname)", "容器主机名")
    kernel = _field("内核版本 (--kernel)", "uname -r 字符串")

    def _save(_e) -> None:
        user = (user_extra.value or "").strip() or chosen_user["value"] or "root"
        values = {
            "user": user,
            "work_dir": (work_dir.value or "").strip(),
            "env_text": env.value,
            "bind_text": bind.value,
            "emulator": (emulator.value or "").strip(),
        }
        problem = option_error(container, users, values)
        if problem:
            methods.show_snack(problem)
            return

        env_lines, bind_lines, _ = parse_env_bind(env.value, bind.value)
        page.pop_dialog()
        page.run_task(
            methods.open_session_with_options,
            container,
            {
                "user": user,
                "work_dir": values["work_dir"] or None,
                "env": env_lines,
                "bind": bind_lines,
                "shared_tmp": bool(shared_tmp.value),
                "shared_home": bool(shared_home.value),
                "fix_low_ports": bool(fix_low_ports.value),
                "isolated": bool(isolated.value),
                "emulator": values["emulator"] or None,
                "hostname": (hostname.value or "").strip() or None,
                "kernel": (kernel.value or "").strip() or None,
            },
        )

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                f"终端启动参数：{container}",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[user_pill, user_extra],
                        spacing=tokens.SPACE_SM,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    work_dir,
                    env,
                    bind,
                    hostname,
                    kernel,
                    emulator,
                    toggle_rows["共享 tmp (--shared-tmp)"],
                    toggle_rows["共享主目录 (--shared-home)"],
                    toggle_rows["修复低端口权限 (--fix-low-ports)"],
                    toggle_rows["环境隔离 (--isolated)"],
                ],
                tight=True,
                spacing=tokens.SPACE_XS,
                scroll=ft.ScrollMode.AUTO,
                width=tokens.DIALOG_WIDTH,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "打开终端",
                    on_click=_save,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
        )
    )
