"""Copy and sync dialogs."""

from __future__ import annotations

import flet as ft

from components.ui import house_field
from core import tokens


def ask_copy(page: ft.Page, methods, container: str) -> None:
    source = house_field(hint="源路径（container:/path）")
    destination = house_field(hint="目标路径（container:/path）")

    use_move = ft.Checkbox(label="移动（复制后删除源文件）", value=False)
    use_recursive = ft.Checkbox(label="递归复制目录", value=True)

    def _save(_e) -> None:
        page.pop_dialog()
        page.run_task(
            methods.copy_path,
            source.value or "",
            destination.value or "",
            bool(use_move.value),
            bool(use_recursive.value),
        )

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("复制路径", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Column(
                controls=[source, destination, use_move, use_recursive],
                spacing=tokens.SPACE_XS,
                tight=True,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "复制",
                    on_click=_save,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
        )
    )


def ask_sync(page: ft.Page, methods, container: str) -> None:
    source = house_field(hint="源目录（宿主机路径或 container:/path）")
    dest = house_field(hint="目标目录")
    use_checksum = ft.Checkbox(label="使用校验和对比差异", value=False)
    prune_dest = ft.Checkbox(label="清理目标中已从源删除的文件", value=False)

    def _save(_e) -> None:
        page.pop_dialog()
        page.run_task(
            methods.sync_path,
            source.value or "",
            dest.value or "",
            bool(use_checksum.value),
            bool(prune_dest.value),
        )

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("同步目录", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Column(
                controls=[source, dest, use_checksum, prune_dest],
                spacing=tokens.SPACE_XS,
                tight=True,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "同步",
                    on_click=_save,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
        )
    )
