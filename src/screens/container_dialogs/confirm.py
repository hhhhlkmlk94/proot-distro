"""Destructive confirmations (reset/remove/restore/rename)."""

from __future__ import annotations

import flet as ft

from components.ui import house_field
from core import theme, tokens


def ask_reset(page: ft.Page, methods, container: str) -> None:
    def _yes(_e) -> None:
        page.pop_dialog()
        page.run_task(methods.reset_container, container)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                f"确认重置 {container}？", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD
            ),
            content=ft.Text(
                "容器内所有文件将被清空并还原为初始基础镜像状态。",
                size=tokens.FONT_SM,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "重置",
                    on_click=_yes,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL),
                        bgcolor=theme.warn(),
                    ),
                ),
            ],
        )
    )


def ask_remove(page: ft.Page, methods, container: str) -> None:
    clean_cache_cb = ft.Checkbox(
        label="同时删除缓存的镜像下载层",
        value=True,
    )

    def _yes(_e) -> None:
        page.pop_dialog()
        should_clean = bool(clean_cache_cb.value)
        from core.state import state as _state

        image_ref = next(
            (
                str(row.get("image") or "")
                for row in (_state.containers or [])
                if row.get("name") == container
            ),
            "",
        )

        async def _do_remove() -> None:
            await methods.remove_container(container)
            if should_clean and image_ref:
                await methods.remove_cached_image(image_ref)

        page.run_task(_do_remove)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                f"确认移除 {container}？", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD
            ),
            content=ft.Column(
                controls=[
                    ft.Text(
                        "确定要移除吗？此操作将永久删除该容器内的全部文件。",
                        size=tokens.FONT_SM,
                    ),
                    clean_cache_cb,
                ],
                tight=True,
                spacing=tokens.SPACE_SM,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "移除",
                    on_click=_yes,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL),
                        bgcolor=theme.warn(),
                    ),
                ),
            ],
        )
    )


def _confirm_restore(page: ft.Page, methods) -> None:
    """A restore REPLACES the container's filesystem with the archive's."""

    def _choose(_e) -> None:
        page.pop_dialog()
        page.run_task(methods.restore_container)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("从备份恢复容器？", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=ft.Text(
                "恢复操作将使用归档内容完全覆盖目标容器文件系统，容器内现有数据会全部丢失。",
                size=tokens.FONT_SM,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton("选择归档文件…", on_click=_choose),
            ],
        )
    )


def ask_rename(page: ft.Page, methods, container: str) -> None:
    new_name = house_field(label="新名称", value=container)

    def _save(_e) -> None:
        page.pop_dialog()
        page.run_task(methods.rename_container, container, new_name.value or "")

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(f"重命名 {container}", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=new_name,
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "重命名",
                    on_click=_save,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
        )
    )


def browse_files(page: ft.Page, container: str) -> None:
    from screens.files.modal import show_manage_files_modal

    show_manage_files_modal(page, container)
