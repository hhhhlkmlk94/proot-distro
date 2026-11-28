"""OnboardingScreen — First-launch presentation matching CollabShell and DDGS house design.

Three structured slides with feature rows, step guides, animated indicator dots,
back/next navigation controls, and full-screen swipe support.
"""

from __future__ import annotations

import flet as ft

from components.brand_hero import build_brand_hero
from core import theme, tokens
from state.controller_ctx import ControllerMethodsCtx

TOTAL_SLIDES = 3


def _feature_row(icon: ft.IconData, title: str, subtitle: str) -> ft.Container:
    """Feature row with icon container and description matching CollabShell."""
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Container(
                    content=ft.Icon(icon, size=tokens.ICON_LG, color=theme.primary()),
                    width=tokens.ONBOARDING_ICON,
                    height=tokens.ONBOARDING_ICON,
                    border_radius=tokens.RADIUS_MD,
                    bgcolor=ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.primary()),
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Column(
                    controls=[
                        ft.Text(
                            title,
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(),
                        ),
                        ft.Text(
                            subtitle,
                            size=tokens.FONT_XS,
                            color=theme.text_dim(),
                        ),
                    ],
                    spacing=tokens.SPACE_XXS,
                    expand=True,
                ),
            ],
            spacing=tokens.SPACE_LG,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=tokens.SPACE_NONE, vertical=tokens.SPACE_SM),
    )


def _onboarding_step_row(num: str, title: str, desc: str) -> ft.Row:
    """Numbered step row for slide 2 guide."""
    return ft.Row(
        controls=[
            ft.Container(
                content=ft.Text(
                    num,
                    size=tokens.FONT_SM,
                    weight=ft.FontWeight.BOLD,
                    color=theme.WHITE,
                ),
                width=tokens.ONBOARDING_ICON_SM,
                height=tokens.ONBOARDING_ICON_SM,
                border_radius=tokens.RADIUS_PILL,
                bgcolor=theme.primary(),
                alignment=ft.Alignment.CENTER,
            ),
            ft.Column(
                controls=[
                    ft.Text(
                        title,
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(),
                    ),
                    ft.Text(
                        desc,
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
    )


def _build_slide_1() -> ft.Column:
    """Slide 1: Brand welcome and core capabilities."""
    return ft.Column(
        controls=[
            build_brand_hero("在 Android 上免 Root 运行 Linux"),
            ft.Container(height=tokens.SPACE_MD),
            _feature_row(
                ft.Icons.SECURITY_ROUNDED,
                "免 Root Linux 容器",
                "在设备上的隔离用户空间中直接运行 Debian、Ubuntu 或 Alpine。",
            ),
            _feature_row(
                ft.Icons.TERMINAL_ROUNDED,
                "原生交互式终端",
                "完整 PTY 终端体验，支持包管理器、开发工具与扩展按键栏。",
            ),
            _feature_row(
                ft.Icons.DESKTOP_WINDOWS_ROUNDED,
                "桌面与图形应用 (X11)",
                "直接运行完整 X11 桌面或单个图形应用（仅支持 X11，暂不支持纯 Wayland 应用）。",
            ),
            _feature_row(
                ft.Icons.FOLDER_COPY_ROUNDED,
                "容器备份与同步",
                "支持创建 tar 快照备份、同步目录以及管理本地 OCI 镜像。",
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=tokens.SPACE_SM,
        scroll=ft.ScrollMode.AUTO,
    )


def _build_slide_2() -> ft.Column:
    """Slide 2: How it works step guide."""
    return ft.Column(
        controls=[
            ft.Container(height=tokens.SPACE_LG),
            ft.Icon(
                ft.Icons.ROCKET_LAUNCH_ROUNDED,
                size=tokens.ICON_XXXL,
                color=theme.primary(),
            ),
            ft.Container(height=tokens.SPACE_SM),
            ft.Text(
                "使用指南",
                size=tokens.FONT_XL,
                weight=ft.FontWeight.BOLD,
                color=theme.text(),
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(height=tokens.SPACE_MD),
            _onboarding_step_row(
                "1",
                "选择发行版",
                "选用 Debian、Ubuntu、Alpine 或输入任意公开容器镜像地址。",
            ),
            ft.Container(height=tokens.SPACE_SM),
            _onboarding_step_row(
                "2",
                "一键下载安装",
                "从镜像仓库直接拉取官方层到本机私有目录。",
            ),
            ft.Container(height=tokens.SPACE_SM),
            _onboarding_step_row(
                "3",
                "立即启动",
                "打开终端进入命令行，或打开显示运行单个应用 / 完整 X11 桌面。",
            ),
            ft.Container(height=tokens.SPACE_LG),
            ft.Container(
                content=ft.Text(
                    "提示：支持同时运行多个容器，并可随时在会话与显示器之间切换。",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(),
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=tokens.SPACE_MD,
                border_radius=tokens.RADIUS_MD,
                bgcolor=ft.Colors.with_opacity(tokens.OPACITY_TEXT_HINT, theme.text()),
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=tokens.SPACE_NONE,
        scroll=ft.ScrollMode.AUTO,
    )


def _build_slide_3() -> ft.Column:
    """Slide 3: Privacy, security, and local sandbox verification."""
    return ft.Column(
        controls=[
            ft.Container(height=tokens.SPACE_LG),
            ft.Icon(
                ft.Icons.SHIELD_ROUNDED,
                size=tokens.ICON_XXXL,
                color=theme.primary(),
            ),
            ft.Container(height=tokens.SPACE_SM),
            ft.Text(
                "隐私安全 · 本地沙盒",
                size=tokens.FONT_XL,
                weight=ft.FontWeight.BOLD,
                color=theme.text(),
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(height=tokens.SPACE_SM),
            ft.Text(
                "所有容器数据、已安装软件包和终端会话均严格保存在您的本机设备中。",
                size=tokens.FONT_SM,
                color=theme.text_dim(),
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(height=tokens.SPACE_XL),
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.CHECK_CIRCLE_ROUNDED,
                            size=tokens.ICON_MD,
                            color=theme.ok(),
                        ),
                        ft.Text(
                            "您的文件与会话始终留在本机",
                            size=tokens.FONT_SM,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(),
                        ),
                    ],
                    spacing=tokens.SPACE_MD,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                padding=tokens.SPACE_MD,
                border_radius=tokens.RADIUS_MD,
                bgcolor=ft.Colors.with_opacity(tokens.OPACITY_LIGHT, theme.ok()),
            ),
            ft.Container(height=tokens.SPACE_LG),
            ft.Text(
                "无需注册或登录账号。PRoot 在用户空间免 Root 转换系统调用；除镜像拉取与更新检查外无额外联网。",
                size=tokens.FONT_XS,
                color=theme.text_dim(),
                text_align=ft.TextAlign.CENTER,
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=tokens.SPACE_NONE,
        scroll=ft.ScrollMode.AUTO,
    )


@ft.component
def OnboardingView() -> ft.Control:
    page = ft.context.page
    methods = ft.use_context(ControllerMethodsCtx)
    slide_index, set_slide_index = ft.use_state(0)
    is_last = slide_index == TOTAL_SLIDES - 1

    def _next(_e=None) -> None:
        if is_last:
            page.run_task(methods.finish_onboarding)
        else:
            set_slide_index(slide_index + 1)

    def _back(_e=None) -> None:
        if slide_index > 0:
            set_slide_index(slide_index - 1)

    def _skip(_e=None) -> None:
        page.run_task(methods.finish_onboarding)

    def _open_help(_e=None) -> None:
        from screens.help import show_help_sheet

        show_help_sheet(page, methods)

    def _swipe(e: ft.DragEndEvent) -> None:
        v = getattr(e, "primary_velocity", 0) or 0
        if v < -200 and slide_index < TOTAL_SLIDES - 1:
            set_slide_index(slide_index + 1)
        elif v > 200 and slide_index > 0:
            set_slide_index(slide_index - 1)

    def _render_current_slide() -> ft.Control:
        if slide_index == 0:
            return _build_slide_1()
        if slide_index == 1:
            return _build_slide_2()
        return _build_slide_3()

    # Indicator dots matching CollabShell / DDGS
    dots = [
        ft.Container(
            width=tokens.DOT_ACTIVE if i == slide_index else tokens.DOT_INACTIVE,
            height=tokens.DOT_HEIGHT,
            border_radius=tokens.DOT_RADIUS,
            bgcolor=theme.primary()
            if i == slide_index
            else ft.Colors.with_opacity(tokens.OPACITY_SELECTED, theme.text()),
            animate=ft.Animation(tokens.ANIM_MD_MS, ft.AnimationCurve.EASE_OUT),
        )
        for i in range(TOTAL_SLIDES)
    ]

    nav_row = ft.Container(
        content=ft.Row(
            controls=[
                ft.TextButton(
                    "上一步",
                    on_click=_back,
                    visible=slide_index > 0,
                ),
                ft.Row(
                    controls=dots,
                    spacing=tokens.SPACE_XS,
                ),
                ft.Row(
                    controls=[
                        # The Help sheet is the canonical reference — first-run
                        # users get a shortcut to it right where they finish.
                        ft.TextButton(
                            "帮助",
                            on_click=_open_help,
                            visible=is_last,
                        ),
                        ft.FilledButton(
                            "开始使用" if is_last else "下一步",
                            on_click=_next,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                            ),
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding(tokens.SPACE_LG, tokens.SPACE_SM, tokens.SPACE_LG, tokens.SPACE_MD),
    )

    gesture_area = ft.GestureDetector(
        on_horizontal_drag_end=_swipe,
        content=_render_current_slide(),
        expand=True,
    )

    return ft.SafeArea(
        content=ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(expand=True),
                                ft.TextButton("跳过", on_click=_skip, visible=not is_last),
                            ]
                        ),
                        padding=ft.Padding(tokens.SPACE_SM, 0, tokens.SPACE_MD, 0),
                    ),
                    ft.Container(
                        content=gesture_area,
                        expand=True,
                        padding=ft.Padding(tokens.SPACE_LG, 0, tokens.SPACE_LG, 0),
                    ),
                    nav_row,
                ],
                spacing=tokens.SPACE_NONE,
                expand=True,
            ),
            bgcolor=theme.bg(),
            expand=True,
        ),
        expand=True,
    )
