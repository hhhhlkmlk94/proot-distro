"""Backup and run dialogs."""

from __future__ import annotations

import flet as ft

from components.ui import house_field
from core import tokens


def ask_backup(page: ft.Page, methods, container: str) -> None:
    dest = house_field(
        label="归档文件名",
        value=f"{container}-backup.tar.gz",
    )
    compress = ft.Dropdown(
        options=[
            ft.dropdown.Option(c, text=t)
            for c, t in (
                ("", "根据文件扩展名自动识别"),
                ("gzip", "gzip"),
                ("bzip2", "bzip2"),
                ("xz", "xz"),
                ("zstd", "zstd（需 Python 3.14+ libzstd）"),
                ("none", "不压缩"),
            )
        ],
        value="",
        width=tokens.DIALOG_COPY_WIDTH,
        tooltip="指定压缩方式（-c/--compress）；默认按文件名推断",
    )

    def _save(_e) -> None:
        page.pop_dialog()
        page.run_task(
            methods.backup_container, container, compress.value or None, dest.value or None
        )

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(f"备份容器 {container}", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Column(controls=[dest, compress], spacing=tokens.SPACE_XS, tight=True),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "备份",
                    on_click=_save,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
        )
    )


def ask_run(page: ft.Page, methods, container: str) -> None:
    """`proot-distro run` — Entrypoint/Cmd plus args, captured on a PTY."""
    args_field = house_field(
        label="运行参数（-- 之后，追加到 Entrypoint 并替换 Cmd）",
        hint="例如 -c 'echo hi'（留空则使用镜像默认命令）",
        multiline=True,
        autofocus=True,
    )

    user_field = house_field(label="用户（留空则使用镜像默认）")
    workdir_field = house_field(label="工作目录（留空则使用镜像默认）")
    env_field = house_field(
        label="环境变量（每行一个 KEY=VALUE）",
        multiline=True,
        min_lines=2,
    )

    def _save(_e) -> None:
        page.pop_dialog()
        options: dict = {}
        if user_field.value and user_field.value.strip():
            options["user"] = user_field.value.strip()
        if workdir_field.value and workdir_field.value.strip():
            options["work_dir"] = workdir_field.value.strip()
        env_lines = [ln.strip() for ln in (env_field.value or "").splitlines() if ln.strip()]
        if env_lines:
            options["env"] = env_lines
        page.run_task(methods.run_container, container, args_field.value or "", options or None)
        from components.install_progress_modal import show_run_dialog

        show_run_dialog(page, container, args_field.value or "")

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(f"在 {container} 中运行", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Column(
                controls=[
                    args_field,
                    ft.ExpansionTile(
                        title=ft.Text("高级运行选项", size=tokens.FONT_SM),
                        expanded=False,
                        controls=[user_field, workdir_field, env_field],
                    ),
                ],
                spacing=tokens.SPACE_XS,
                tight=True,
                scroll=ft.ScrollMode.AUTO,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "运行",
                    on_click=_save,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
        )
    )
