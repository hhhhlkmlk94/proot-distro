"""Dialogs and actions used by the container file browser."""

from __future__ import annotations

import asyncio
import os
import posixpath
import shlex
import shutil
from collections.abc import Callable
from pathlib import Path

import flet as ft

from components.ui import house_field
from core import theme, tokens
from screens.files.components import binary_preview_card
from screens.files.run_dialog import open_file_run_dialog
from services import container_files_service


async def handle_paste_image(page: ft.Page, container: str, guest_dir: str, refresh) -> None:
    """Paste a clipboard IMAGE into the container as a PNG file.

    `Clipboard.get_image()` is Flet's Android/iOS/web API; bytes go straight to
    the files service (no base64 round-trip)."""
    import time

    from components.snack import show_snack

    clipboard = getattr(page, "clipboard", None)
    if clipboard is None:
        return
    try:
        data = await clipboard.get_image()
    except Exception as exc:
        show_snack(page, f"无法读取剪贴板图片：{exc}")
        return
    if not data:
        show_snack(page, "剪贴板中没有图片")
        return
    name = f"clipboard-{int(time.time())}.png"
    try:
        await asyncio.to_thread(
            container_files_service.write_file_bytes, container, guest_dir, name, data
        )
    except Exception as exc:
        show_snack(page, f"保存图片失败：{exc}")
        return
    show_snack(page, f"已粘贴 {name}")
    refresh()


def preview_file(page: ft.Page, container: str, file_path: str) -> None:
    folder = posixpath.dirname(file_path) or "/"
    name = posixpath.basename(file_path)
    # Quoted, and every run uses the FILE'S folder as its working directory, so
    # ./name resolves even outside /root (device 2026-11-17). The editable
    # command lives in the Run dialog, so this preview stays: buttons + file.
    command = shlex.quote(f"./{name}")

    async def _read() -> None:
        try:
            data = await asyncio.to_thread(
                container_files_service.read_file_preview, container, file_path
            )
            if data["type"] == "image":
                dialog_content = ft.Image(
                    src=data["base64"],
                    fit=ft.BoxFit.CONTAIN,
                    width=tokens.DIALOG_WIDTH_LG,
                )
            elif data["type"] == "binary":
                dialog_content = binary_preview_card(
                    name,
                    str(data.get("mime") or "application/octet-stream"),
                    int(data.get("size") or 0),
                )
            else:
                dialog_content = ft.TextField(
                    value=data["content"],
                    read_only=True,
                    multiline=True,
                    text_size=tokens.FONT_XS,
                    text_style=ft.TextStyle(size=tokens.FONT_XS, font_family=tokens.MONO_FONT),
                    height=tokens.FILE_LIST_HEIGHT,
                    border=ft.NoInputBorder(),
                )

            actions = [ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog())]

            def _run_in_dialog(_e) -> None:
                page.pop_dialog()
                open_file_run_dialog(page, container, folder, command)

            def _run_in_display(_e) -> None:
                page.pop_dialog()
                controller = getattr(page, "_controller", None)
                if controller is not None:
                    page.run_task(
                        controller.start_display,
                        container,
                        command,
                        None,
                        {"work_dir": folder},
                    )

            def _run_in_terminal(_e) -> None:
                page.pop_dialog()
                controller = getattr(page, "_controller", None)
                if controller is None:
                    return

                async def _open_and_write() -> None:
                    # The shell starts in the file's folder; wait until it is
                    # actually ready before typing (a proot shell can take
                    # seconds on emulated images, which the old fixed 1.5 s
                    # delay silently missed).
                    await controller.open_session_with_options(container, {"work_dir": folder})
                    from core.state import state

                    key = state.active_session
                    entry = None
                    for _ in range(80):
                        entry = controller.session_manager.entries.get(key or "")
                        if entry is not None and entry.ready and entry.session is not None:
                            break
                        await asyncio.sleep(0.25)
                    if entry is not None and entry.session is not None:
                        entry.session.write(f"{command}\n".encode())

                page.run_task(_open_and_write)

            # Three buttons, then the file. The run controls sit at the TOP of
            # the dialog body (owner ruling 2026-11-17): the soft keyboard can
            # push bottom actions out of reach, and Run is the primary action.
            run_actions = ft.Row(
                controls=[
                    ft.FilledButton(
                        "运行",
                        icon=ft.Icons.PLAY_CIRCLE_ROUNDED,
                        on_click=_run_in_dialog,
                        height=tokens.CONTROL_SM,
                        tooltip="在此窗口中直接运行并查看输出（不切换界面）",
                    ),
                    ft.OutlinedButton(
                        "在显示中运行",
                        icon=ft.Icons.DESKTOP_WINDOWS_ROUNDED,
                        on_click=_run_in_display,
                        height=tokens.CONTROL_SM,
                        tooltip="在 X11 查看器中运行（适用于图形界面程序）",
                    ),
                    ft.OutlinedButton(
                        "在终端运行",
                        icon=ft.Icons.TERMINAL_ROUNDED,
                        on_click=_run_in_terminal,
                        height=tokens.CONTROL_SM,
                        tooltip="在交互式终端中运行（适用于全屏命令行程序）",
                    ),
                ],
                spacing=tokens.SPACE_XS,
                wrap=False,
                scroll=ft.ScrollMode.AUTO,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )

            content_controls: list[ft.Control] = []
            if data["type"] != "image":
                content_controls.extend(
                    [
                        run_actions,
                        ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
                    ]
                )
            content_controls.append(dialog_content)

            page.show_dialog(
                ft.AlertDialog(
                    title=ft.Text(
                        name,
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.BOLD,
                    ),
                    content=ft.Container(
                        content=ft.Column(
                            controls=content_controls,
                            spacing=tokens.SPACE_SM,
                            tight=True,
                        ),
                        width=tokens.DIALOG_WIDTH_LG,
                    ),
                    actions=actions,
                )
            )
        except Exception as exc:
            from components.snack import show_snack

            show_snack(page, f"无法预览文件：{exc}")

    page.run_task(_read)


def open_new_folder_dialog(
    page: ft.Page,
    container: str,
    current_path: str,
    load_dir: Callable[[], None],
    _e=None,
) -> None:
    folder_field = house_field(label="文件夹名称", hint="例如 scripts", autofocus=True)

    def _create(_e=None) -> None:
        name = (folder_field.value or "").strip()
        if not name:
            return
        page.pop_dialog()

        async def _do_create() -> None:
            try:
                await asyncio.to_thread(
                    container_files_service.create_folder,
                    container,
                    current_path,
                    name,
                )
                load_dir()
            except Exception as exc:
                from components.snack import show_snack

                show_snack(page, f"创建文件夹失败：{exc}")

        page.run_task(_do_create)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text("新建文件夹", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
            content=folder_field,
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "创建",
                    on_click=_create,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
        )
    )


def open_delete_dialog(
    page: ft.Page,
    container: str,
    selected_items: set[str],
    set_selected_items: Callable[[set[str]], None],
    set_selection_mode: Callable[[bool], None],
    load_dir: Callable[[], None],
    _e=None,
) -> None:
    if not selected_items:
        return
    items_list = list(selected_items)

    def _confirm_delete(_e=None) -> None:
        page.pop_dialog()

        async def _do_delete() -> None:
            try:
                errors = await asyncio.to_thread(
                    container_files_service.delete_items, container, items_list
                )
                if errors:
                    from components.snack import show_snack

                    show_snack(page, f"删除出错：{', '.join(errors)}")
                set_selected_items(set())
                set_selection_mode(False)
                load_dir()
            except Exception as exc:
                from components.snack import show_snack

                show_snack(page, f"删除失败：{exc}")

        page.run_task(_do_delete)

    page.show_dialog(
        ft.AlertDialog(
            title=ft.Text(
                f"确认删除选中的 {len(items_list)} 项？",
                size=tokens.FONT_LG,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Text(
                "此操作将永久从容器中删除所选文件与文件夹。",
                size=tokens.FONT_SM,
            ),
            actions=[
                ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                ft.FilledButton(
                    "删除",
                    on_click=_confirm_delete,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL),
                        bgcolor=theme.warn(),
                    ),
                ),
            ],
        )
    )


async def handle_upload(
    page: ft.Page,
    container: str,
    current_path: str,
    load_dir: Callable[[], None],
) -> None:
    picker = getattr(page, "file_picker", None)
    if picker is None:
        from components.snack import show_snack

        show_snack(page, "此版本未提供文件选择器")
        return
    picked = await picker.pick_files(
        dialog_title="选择要上传到容器的文件",
        allow_multiple=True,
        with_data=True,
    )
    if not picked:
        return
    for file in picked:
        try:
            if file.bytes is not None:
                await asyncio.to_thread(
                    container_files_service.write_file_bytes,
                    container,
                    current_path,
                    file.name,
                    file.bytes,
                )
            elif file.path is not None:
                await asyncio.to_thread(
                    container_files_service.copy_local_file_in,
                    container,
                    current_path,
                    file.path,
                )
        except Exception as exc:
            from components.snack import show_snack

            show_snack(page, f"上传失败：{exc}")
    load_dir()


async def _remove_later(path: Path, delay: float = 30.0) -> None:
    """Delete a staged export after the hand-off; a no-op if it is gone."""
    import asyncio

    try:
        await asyncio.sleep(delay)
        path.unlink(missing_ok=True)
    except OSError:
        pass


async def handle_download(
    page: ft.Page,
    container: str,
    selected_items: set[str],
    listing: list[dict],
    set_selected_items: Callable[[set[str]], None],
    set_selection_mode: Callable[[bool], None],
) -> None:
    """Download selected files/folders to a staged path, then hand them over.

    Writing to /storage/emulated/0/Download needs a storage permission this app
    does not request (the write just failed), so on mobile the export is staged
    in app storage and offered through the system share sheet — no permission,
    and the user picks the real destination. Folders are zipped first. A
    progress dialog (ProgressBar + status) shows while it runs."""
    if not selected_items:
        return
    from components.snack import show_snack

    mobile = bool(getattr(page, "platform", None) and page.platform.is_mobile() and not page.web)

    def _unique_local_path(default_name: str) -> Path:
        if mobile:
            from core import storage_paths

            dl_dir = storage_paths.exports_root()
        else:
            dl_dir = Path.home() / "Downloads"
        dl_dir.mkdir(parents=True, exist_ok=True)
        name_part, ext_part = os.path.splitext(default_name)
        unique = default_name
        counter = 1
        while (dl_dir / unique).exists():
            unique = f"{name_part} ({counter}){ext_part}"
            counter += 1
        return dl_dir / unique

    for item_path in list(selected_items):
        base = posixpath.basename(item_path)
        meta = next((item for item in listing if item["path"] == item_path), None)
        is_dir = meta.get("is_dir", False) if meta else False
        default_name = f"{base}.zip" if is_dir else base

        if mobile:
            local_path = _unique_local_path(default_name)
        else:
            picker = getattr(page, "file_picker", None)
            if picker is None:
                show_snack(page, "此版本未提供文件选择器")
                continue
            local_path_str = await picker.save_file(
                dialog_title=f"保存 {default_name}", file_name=default_name
            )
            if not local_path_str:
                continue
            local_path = Path(local_path_str)

        prog_bar = ft.ProgressBar(
            color=theme.primary(),
            bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary()),
        )
        status_text = ft.Text(
            ("正在打包目录…请稍候" if is_dir else f"正在保存 {default_name}…"),
            size=tokens.FONT_XS,
            color=theme.text_dim(),
        )
        dl_dialog = ft.AlertDialog(
            title=ft.Text(f"正在下载 {default_name}", size=tokens.FONT_SM),
            content=ft.Column(
                controls=[prog_bar, status_text], spacing=tokens.SPACE_SM, tight=True
            ),
        )
        page.show_dialog(dl_dialog)
        try:
            if is_dir:
                await asyncio.to_thread(
                    container_files_service.zip_folder, container, item_path, str(local_path)
                )
            else:
                _, host_file = container_files_service.resolve_guest_path(container, item_path)
                await asyncio.to_thread(shutil.copyfile, host_file, local_path)
            if mobile:
                share = getattr(page, "share", None)
                if share is not None:
                    try:
                        await share.share_files(
                            [ft.ShareFile.from_path(str(local_path))],
                            title=f"{container}: {default_name}",
                        )
                        show_snack(page, "文件已就绪，请选择保存位置")
                        page.run_task(_remove_later, local_path)
                    except Exception as exc:
                        show_snack(page, f"导出已暂存至 {local_path}（{exc}）")
                else:
                    show_snack(page, f"导出已暂存至 {local_path}")
            else:
                show_snack(page, f"已保存至 {local_path}")
        except Exception as exc:
            show_snack(page, f"{base} 下载失败：{exc}")
        finally:
            try:
                page.pop_dialog()
            except Exception:
                pass

    set_selected_items(set())
    set_selection_mode(False)
