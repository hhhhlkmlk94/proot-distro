"""Help — ONE reference surface for the whole app."""

from __future__ import annotations

import flet as ft

from components.ui import search_field
from core import theme, tokens
from core.constants import (
    APP_BUILD_NUMBER,
    APP_NAME,
    APP_VERSION,
    GITHUB_RELEASES_URL,
    REPO_NAME,
    REPO_OWNER,
)
from core.state import state

REPO_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}"


def _kbd(text: str) -> ft.Control:
    return ft.Container(
        content=ft.Text(
            text,
            font_family=tokens.MONO_FONT,
            size=tokens.FONT_XXS,
            weight=ft.FontWeight.W_600,
            color=theme.text(),
        ),
        padding=ft.Padding(tokens.SPACE_XS, 0, tokens.SPACE_XS, 0),
        border_radius=tokens.RADIUS_XS,
        bgcolor=theme.surface_alt(),
    )


def _row(icon: ft.IconData, title: str, what: str) -> ft.Control:
    return ft.Row(
        controls=[
            ft.Icon(icon, size=tokens.ICON_SM, color=theme.primary()),
            ft.Column(
                controls=[
                    ft.Text(title, size=tokens.FONT_SM, weight=ft.FontWeight.W_600),
                    ft.Text(what, size=tokens.FONT_XXS, color=theme.text_dim()),
                ],
                spacing=tokens.SPACE_NONE,
                expand=True,
            ),
        ],
        vertical_alignment=ft.CrossAxisAlignment.START,
        spacing=tokens.SPACE_SM,
    )


def _key_row(keycaps: str, what: str) -> ft.Control:
    return ft.Row(
        controls=[
            _kbd(keycaps),
            ft.Text(what, size=tokens.FONT_XXS, color=theme.text_dim(), expand=True),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=tokens.SPACE_SM,
    )


def _link_row(icon: ft.IconData, title: str, url: str) -> ft.Control:
    def _open(_e=None) -> None:
        from core import shared_services

        page = ft.context.page
        page.run_task(shared_services.launch_url, url)

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(icon, size=tokens.ICON_SM, color=theme.primary()),
                ft.Text(title, size=tokens.FONT_SM, expand=True),
                ft.Icon(ft.Icons.OPEN_IN_NEW_ROUNDED, size=tokens.ICON_SM),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=tokens.SPACE_SM,
        ),
        on_click=_open,
        ink=True,
    )


def show_help_sheet(page: ft.Page, methods=None) -> None:
    """Open the Help sheet (searchable, grouped, actionable rows)."""
    from .diagnostics import copy_diagnostics, report_problem, share_diagnostics

    def _open_dialog(fn) -> None:
        page.pop_dialog()
        fn(page)

    def _settings_dialog(name: str):
        def _handler(_e) -> None:
            from screens.settings import dialogs

            _open_dialog(getattr(dialogs, name))

        return _handler

    def _notification_settings(_e=None) -> None:
        from core import shared_services

        if methods is not None:
            ft.context.page.run_task(methods.open_notification_settings)
        else:
            shared_services.logger.debug("notification settings unavailable")

    def _share_diagnostics(_e=None) -> None:
        share_diagnostics(page)

    def _copy_diagnostics(_e=None) -> None:
        copy_diagnostics(page, methods)

    def _report_problem(_e=None) -> None:
        report_problem(page, methods)

    sections: list[tuple[str, list[tuple[str, ft.Control]]]] = [
        (
            "快速上手",
            [
                (
                    "pick search distro install 选择 搜索 发行版 安装",
                    _row(
                        ft.Icons.SEARCH_ROUNDED,
                        "1 · 选择或搜索发行版",
                        "可搜索 Docker Hub，或直接点击常用发行版卡片。支持任意公开容器镜像。",
                    ),
                ),
                (
                    "install one tap rootfs 安装 下载",
                    _row(
                        ft.Icons.DOWNLOAD_ROUNDED,
                        "2 · 一键下载安装",
                        "proot-distro 自动下载 rootfs 镜像层，并实时流式显示安装进度。",
                    ),
                ),
                (
                    "launch shell display terminal 启动 终端 显示",
                    _row(
                        ft.Icons.TERMINAL_ROUNDED,
                        "3 · 启动运行",
                        "点击「打开终端」进入命令行，点击「打开显示」运行单个应用或完整桌面。",
                    ),
                ),
            ],
        ),
        (
            "终端使用",
            [
                (
                    "extra keys ctrl alt escape tab arrows 扩展键 快捷键",
                    _key_row(
                        "ESC  TAB  CTRL  ALT  ← ↑ ↓ →  ↵  ⌫",
                        "终端扩展按键栏。CTRL/ALT 支持粘滞按住：轻点后对下一个按键生效。",
                    ),
                ),
                (
                    "fab actions new shell copy paste clear zoom search files fullscreen 菜单",
                    _row(
                        ft.Icons.MORE_HORIZ_ROUNDED,
                        "右下角悬浮菜单包含所有终端操作",
                        "新建终端、复制选区、复制全部输出、粘贴、清屏、配色、缩放、搜索、文件管理、全屏与关闭。",
                    ),
                ),
                (
                    "cross architecture qemu speed tb size 跨架构 模拟",
                    _row(
                        ft.Icons.MEMORY_ROUNDED,
                        "跨架构容器模拟",
                        "应用内已内置 QEMU 用户态模拟器。如需提速，可在终端环境变量中添加 QEMU_TB_SIZE=64M。",
                    ),
                ),
                (
                    "long press select copy 长按 选择 复制",
                    _row(
                        ft.Icons.CONTENT_COPY_ROUNDED,
                        "选择与复制文本",
                        "长按终端界面即可唤起文本选择菜单；「复制全部输出」会复制完整历史缓冲内容。",
                    ),
                ),
            ],
        ),
        (
            "显示查看器",
            [
                (
                    "tap click long press right click two finger scroll pinch 点击 右键 滚轮 缩放",
                    _key_row(
                        "单击",
                        "鼠标左键。长按（或双指轻点）= 右键，三指轻点 = 中键。",
                    ),
                ),
                (
                    "two finger drag scroll wheel one finger drag mouse 双指 滚动 鼠标",
                    _key_row(
                        "双指滑动",
                        "在应用内上下滚动滚轮。单指滑动用于移动并拖拽鼠标，请用双指滚动页面。",
                    ),
                ),
                (
                    "pinch zoom ctrl wheel 双指捏合 缩放",
                    _key_row("双指捏合", "在支持的应用中执行 Ctrl+滚轮缩放。"),
                ),
                (
                    "toolbar keyboard clipboard extra keys reconnect settings 工具栏 键盘 剪贴板",
                    _row(
                        ft.Icons.TUNE_ROUNDED,
                        "查看器内置工具栏",
                        "可呼出软键盘、剪贴板面板、扩展键、缩放适配设置以及断线自动重连开关。",
                    ),
                ),
            ],
        ),
        (
            "文件与备份",
            [
                (
                    "backup share save folder archive 备份 归档",
                    _row(
                        ft.Icons.ARCHIVE_ROUNDED,
                        "备份不会占用内存",
                        "打包完成后可直接选择设备目录保存，或通过系统分享面板发送到其他应用。",
                    ),
                ),
                (
                    "restore overwrite container archive 恢复 覆盖",
                    _row(
                        ft.Icons.UNARCHIVE_ROUNDED,
                        "恢复将覆盖现有容器",
                        "恢复备份会先清空容器文件系统再解压归档，因此执行前会要求二次确认。",
                    ),
                ),
                (
                    "paste image clipboard png files 粘贴 图片",
                    _row(
                        ft.Icons.IMAGE_ROUNDED,
                        "粘贴图片到容器目录",
                        "在文件管理器点击图片图标，可将剪贴板中的图片保存为当前目录下的 PNG 文件。",
                    ),
                ),
            ],
        ),
        (
            "相关资源",
            [
                (
                    "repository github source 仓库 源码",
                    _link_row(ft.Icons.CODE_ROUNDED, "项目仓库地址", REPO_URL),
                ),
                (
                    "releases downloads changelog 发布 版本",
                    _link_row(ft.Icons.NEW_RELEASES_ROUNDED, "版本发布页", GITHUB_RELEASES_URL),
                ),
                (
                    "licenses open source 开源 许可",
                    ft.TextButton(
                        "开源许可协议",
                        icon=ft.Icons.GAVEL_ROUNDED,
                        on_click=_settings_dialog("open_licenses"),
                    ),
                ),
                (
                    "changelog whats new 更新日志",
                    ft.TextButton(
                        "更新日志",
                        icon=ft.Icons.HISTORY_ROUNDED,
                        on_click=_settings_dialog("open_changelog"),
                    ),
                ),
            ],
        ),
        (
            "诊断与排查",
            [
                (
                    "version build 版本 构建",
                    _row(
                        ft.Icons.INFO_OUTLINE_ROUNDED,
                        f"{APP_NAME} v{APP_VERSION}（构建 {APP_BUILD_NUMBER}）",
                        "Python 3.14 · Flet 1.1 · proot-distro",
                    ),
                ),
                (
                    "probe environment status 环境 探测 状态",
                    _row(
                        ft.Icons.MONITOR_HEART_ROUNDED,
                        "环境探测状态",
                        state.probe_summary or "尚未探测",
                    ),
                ),
                (
                    "debugging output live logs activity terminal 调试 日志",
                    ft.TextButton(
                        "调试输出",
                        icon=ft.Icons.TERMINAL_ROUNDED,
                        on_click=_settings_dialog("open_debugging_output"),
                    ),
                ),
                (
                    "copy diagnostics support 复制 诊断",
                    ft.TextButton(
                        "复制诊断信息",
                        icon=ft.Icons.CONTENT_COPY_ROUNDED,
                        on_click=_copy_diagnostics,
                    ),
                ),
                (
                    "share diagnostics support send 分享 诊断",
                    ft.TextButton(
                        "分享诊断信息",
                        icon=ft.Icons.SHARE_ROUNDED,
                        on_click=_share_diagnostics,
                    ),
                ),
                (
                    "report problem bug issue github log 反馈",
                    ft.TextButton(
                        "到 GitHub 反馈问题",
                        icon=ft.Icons.BUG_REPORT_ROUNDED,
                        on_click=_report_problem,
                    ),
                ),
                (
                    "notifications permission settings alerts 通知 权限",
                    ft.TextButton(
                        "通知权限设置",
                        icon=ft.Icons.NOTIFICATIONS_ROUNDED,
                        on_click=_notification_settings,
                    ),
                ),
            ],
        ),
        (
            "常见问题",
            [
                (
                    "gpu opengl chromium software rendering 软件渲染",
                    _row(
                        ft.Icons.MEMORY_ROUNDED,
                        "暂不支持 GPU 硬件加速 OpenGL",
                        "内置 X 服务器无 GPU 硬件通路（无 DRI3/GBM），浏览器与 3D 应用采用软件渲染。"
                        "Chromium 系列推荐参数：--disable-gpu  ·  LIBGL_ALWAYS_SOFTWARE=1",
                    ),
                ),
                (
                    "zypper metadata empty document repomd opensuse",
                    _row(
                        ft.Icons.DOWNLOAD_ROUNDED,
                        "openSUSE 提示 'repomd.xml Document is empty'",
                        "通常是镜像站缓存损坏或返回空响应。可执行 "
                        "zypper clean -a && zypper ref --force，或更换为 mirrorcache.opensuse.org。",
                    ),
                ),
                (
                    "pacman seccomp sandbox arch",
                    _row(
                        ft.Icons.SECURITY_ROUNDED,
                        "Arch：pacman 沙盒报错",
                        "pacman 7 默认启用 seccomp 与独立下载用户沙盒，PRoot 环境不支持。"
                        "应用已在 /etc/pacman.conf 中自动禁用沙盒以确保 pacman -Sy 正常使用。",
                    ),
                ),
                (
                    "emulated x86_64 chromium qemu trap 闪退",
                    _row(
                        ft.Icons.MEMORY_ROUNDED,
                        "跨架构模拟运行浏览器可能崩溃",
                        "Chromium/Electron 在非本机架构下通过 QEMU 运行可能触发信号异常。"
                        "建议浏览器类应用使用与手机相同架构的容器镜像。",
                    ),
                ),
                (
                    "fonts boxes gibberish unreadable 乱码 方块 字体",
                    _row(
                        ft.Icons.FONT_DOWNLOAD_ROUNDED,
                        "文字显示方块或乱码",
                        "应用已内置 DejaVu 字体并挂载到容器 /root/.fonts；如需中文字体显示，请在容器内自行安装中文字体包（如 fonts-noto-cjk）。",
                    ),
                ),
            ],
        ),
        (
            "关于说明",
            [
                (
                    "proot distro license 许可",
                    _row(
                        ft.Icons.INFO_OUTLINE_ROUNDED,
                        f"{APP_NAME}：Android 免 Root Linux 容器环境",
                        "基于 PRoot 用户态虚拟化，GPL 相关源码声明及开源协议详见仓库与许可页面。",
                    ),
                ),
            ],
        ),
    ]
    body = ft.Column(spacing=tokens.SPACE_XS, tight=True, width=tokens.DIALOG_WIDTH_LG)

    def _render(query: str) -> None:
        q = query.strip().lower()

        def _visible(text: str) -> bool:
            return not q or q in text

        rows: list[ft.Control] = []
        for title, items in sections:
            hits = [
                (text, control) for text, control in items if _visible(f"{title.lower()} {text}")
            ]
            if not hits:
                continue
            rows.append(
                ft.ExpansionTile(
                    title=ft.Text(title, size=tokens.FONT_SM, weight=ft.FontWeight.W_600),
                    expanded=bool(q),
                    controls=[control for _text, control in hits],
                )
            )
        if not rows:
            rows.append(
                ft.Text(
                    "没有匹配该搜索关键词的内容",
                    size=tokens.FONT_SM,
                    color=theme.text_dim(),
                )
            )
        body.controls = rows
        try:
            dlg.update()
        except Exception:
            pass

    search = search_field(
        hint="搜索帮助内容",
        on_change=lambda e: _render(e.control.value or ""),
    )

    dlg = ft.AlertDialog(
        title=ft.Text("帮助与使用说明", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
        content=ft.Column(
            controls=[search, body],
            spacing=tokens.SPACE_SM,
            tight=True,
            scroll=ft.ScrollMode.AUTO,
            width=tokens.DIALOG_WIDTH_LG,
        ),
        actions=[ft.TextButton("关闭", on_click=lambda _e: page.pop_dialog())],
    )
    _render("")
    page.show_dialog(dlg)
