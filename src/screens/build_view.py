"""BuildView — `proot-distro build` (Dockerfile → OCI image) + `push`.

Every upstream build option is exposed: context path, -f/--file (incl. "-" for
stdin), -t/--tag (repeatable), --build-arg (repeatable), -a/--architecture,
--target stage, --emulator, -o/--output (repeatable), --install-as, --no-cache,
-v/--verbose. RUN steps execute under the bundled proot by upstream's build
engine; the stage lines stream live into the log card via state.build_logs.
After a successful build the result card offers `push` (ref, arch,
--allow-insecure) with PD_DOCKER_AUTH from Settings.

Layout follows the lm-router/Sherlock settings-form pattern: uppercase section
headers, glass cards with hairline dividers between rows, labeled fields,
`Row(wrap=True)` field groups (side-by-side on wide, under on narrow), Switch
for booleans, pill FilledButton action rows — all sizes from tokens.
"""

from __future__ import annotations

import re

import flet as ft

from components import card, pill_dropdown, section_header
from components.ui import house_field
from core import layout, styles, theme, tokens
from core.state import state
from screens.settings_components import _setting_row, _settings_card
from services import proot_service
from state.controller_ctx import ControllerMethodsCtx


def _field(
    label: str, value: str, on_change, *, multiline: bool = False, width: int | None = None
) -> ft.TextField:
    return house_field(
        label=label,
        hint=label,
        value=value,
        on_change=lambda e: on_change(e.control.value),
        multiline=multiline,
        min_lines=2 if multiline else None,
        max_lines=6 if multiline else None,
        expand=width is None,
        width=width,
    )


def _arch_dropdown(value: str, on_select):
    """Tiny pill dropdown (CollabShell model-pill style), not a big rectangle.
    The choices are queried here, so importing this module never touches
    proot-distro's storage."""
    return pill_dropdown(
        "架构 (-a)",
        ft.Icons.MEMORY_ROUNDED,
        list(proot_service.arch_choices()),
        value,
        on_select,
        tooltip="目标 CPU 架构（-a/--architecture；默认：本机架构）",
    )


def _switch(label: str, value: bool, on_change, tooltip: str = "") -> ft.Control:
    """House toggle (scaled switch + compact label)."""
    from components.ui import switch_row

    return switch_row(
        label,
        value,
        lambda e: on_change(bool(e.control.value)),
        tooltip=tooltip,
    )


def _pill_button(
    label: str, icon: ft.IconData, on_click, *, disabled: bool = False
) -> ft.FilledButton:
    return ft.FilledButton(
        label,
        icon=icon,
        on_click=on_click,
        disabled=disabled,
        height=tokens.CONTROL_MD,
        style=styles.pill_button_style(),
    )


def _divider() -> ft.Divider:
    return ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border())


@ft.component
def BuildView() -> ft.Control:
    st, _ = ft.use_state(state)
    methods = ft.use_context(ControllerMethodsCtx)
    page = ft.context.page
    is_narrow = layout.is_narrow(page)

    path_f, set_path = ft.use_state(".")
    dockerfile_f, set_dockerfile = ft.use_state("")
    tags_f, set_tags = ft.use_state("")
    buildargs_f, set_buildargs = ft.use_state("")
    arch_f, set_arch = ft.use_state("host")
    target_f, set_target = ft.use_state("")
    emulator_f, set_emulator = ft.use_state("")
    outputs_f, set_outputs = ft.use_state("")
    install_as_f, set_install_as = ft.use_state("")
    no_cache, set_no_cache = ft.use_state(False)
    verbose, set_verbose = ft.use_state(False)

    push_ref_f, set_push_ref = ft.use_state("")
    push_arch_f, set_push_arch = ft.use_state("host")
    push_insecure, set_push_insecure = ft.use_state(False)

    def _do_build(_e=None) -> None:
        if st.build_busy:
            return
        tags = [t for t in re.split(r"[,\s]+", tags_f.strip()) if t]
        build_args = [ln.strip() for ln in buildargs_f.splitlines() if ln.strip()]
        outputs = [ln.strip() for ln in outputs_f.splitlines() if ln.strip()]
        opts = {
            "path": path_f.strip() or ".",
            "dockerfile": dockerfile_f.strip() or None,
            "tags": tags or None,
            "build_args": build_args or None,
            "override_arch": None if arch_f == "host" else arch_f,
            "target_stage": target_f.strip() or None,
            "emulator": emulator_f.strip() or None,
            "outputs": outputs or None,
            "install_as": install_as_f.strip() or None,
            "no_cache": no_cache,
            "verbose": verbose,
        }
        page.run_task(methods.run_build, opts)

    def _do_push(_e=None) -> None:
        ref = push_ref_f.strip()
        if not ref and st.build_result and st.build_result.get("tags"):
            ref = st.build_result["tags"][0]
        if not ref:
            ref = tags_f.strip().split(",")[0].strip()
        if not ref:
            return
        page.run_task(
            methods.push_image, ref, "" if push_arch_f == "host" else push_arch_f, push_insecure
        )

    # Sherlock settings-card form: one _setting_row per option; on narrow
    # screens each trailing control stacks UNDER its label (stacked=is_narrow).
    form = _settings_card(
        [
            _setting_row(
                ft.Icons.FOLDER_OPEN_ROUNDED,
                "构建上下文路径",
                "包含 Dockerfile 的目录，默认 '.'",
                _field("路径", path_f, set_path, width=tokens.FIELD_PATH_WIDTH),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.DESCRIPTION_ROUNDED,
                "Dockerfile (-f)",
                "'-' 表示标准输入；留空则使用 <路径>/Dockerfile",
                _field("-f", dockerfile_f, set_dockerfile, width=tokens.FIELD_PATH_WIDTH),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.LABEL_ROUNDED,
                "镜像标签 (-t)",
                "逗号或空格分隔，支持多个标签",
                _field("标签", tags_f, set_tags, width=tokens.FIELD_PATH_WIDTH),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.ARCHIVE_ROUNDED,
                "目标阶段 (--target)",
                "多阶段构建的目标阶段名",
                _field("--target", target_f, set_target, width=tokens.FIELD_TARGET_WIDTH),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.MEMORY_ROUNDED,
                "目标架构 (-a)",
                "目标 CPU 架构；默认使用本机架构",
                _arch_dropdown(arch_f, set_arch),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.UPLOAD_FILE_ROUNDED,
                "导出路径 (-o)",
                "每行填写一个输出文件路径",
                _field("-o", outputs_f, set_outputs, width=tokens.FIELD_PATH_WIDTH),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.INSTALL_DESKTOP_ROUNDED,
                "同时安装为容器 (--install-as)",
                "构建完成后直接安装为本地容器",
                _field(
                    "--install-as",
                    install_as_f,
                    set_install_as,
                    width=tokens.FIELD_INSTALL_AS_WIDTH,
                ),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.COMPUTER_ROUNDED,
                "QEMU 模拟器 (--emulator)",
                "跨架构 RUN 步骤使用的模拟器路径",
                _field("--emulator", emulator_f, set_emulator, width=tokens.FIELD_EMULATOR_WIDTH),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.SETTINGS_APPLICATIONS_ROUNDED,
                "构建参数 (--build-arg)",
                "K=V 格式，每行一条",
                _field(
                    "--build-arg", buildargs_f, set_buildargs, width=tokens.FIELD_BUILD_ARGS_WIDTH
                ),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.BOLT_ROUNDED,
                "禁用缓存 (--no-cache)",
                "本次构建不使用已有缓存层",
                _switch("", no_cache, set_no_cache),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.TUNE_ROUNDED,
                "详细日志 (-v)",
                "实时输出完整构建过程日志",
                _switch("", verbose, set_verbose),
                stacked=is_narrow,
            ),
            _divider(),
            ft.Container(
                content=ft.Row(
                    controls=[
                        _pill_button(
                            "开始构建", ft.Icons.BUILD_ROUNDED, _do_build, disabled=st.build_busy
                        )
                    ],
                ),
                padding=ft.Padding(
                    tokens.SPACE_LG, tokens.SPACE_MD, tokens.SPACE_LG, tokens.SPACE_MD
                ),
            ),
        ]
    )

    log_card = None
    if st.build_busy or st.build_logs:
        log_card = card(
            ft.Column(
                controls=[
                    ft.Text(
                        st.build_stage or "正在构建…",
                        size=tokens.FONT_SM,
                        weight=ft.FontWeight.W_600,
                        color=theme.accent(),
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    ln,
                                    font_family=tokens.MONO_FONT,
                                    size=tokens.FONT_XXS,
                                    color=theme.text_dim(),
                                )
                                for ln in st.build_logs[-60:]
                            ],
                            spacing=tokens.SPACE_NANO,
                            scroll=ft.ScrollMode.AUTO,
                            height=tokens.LOG_BOX_HEIGHT,
                        ),
                        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_TEXT_HINT, theme.text()),
                        border=ft.Border.all(tokens.HAIRLINE, theme.surface_alt()),
                        border_radius=tokens.RADIUS_SM,
                        padding=tokens.SPACE_SM,
                    ),
                ],
                spacing=tokens.SPACE_XS,
            )
        )

    result_card = None
    if st.build_result:
        tags_txt = ", ".join(st.build_result.get("tags") or []) or "（自动派生标签）"
        result_card = card(
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.CHECK_CIRCLE_ROUNDED, color=theme.ok(), size=tokens.ICON_MD
                            ),
                            ft.Text(
                                f"构建成功：{tags_txt}",
                                size=tokens.FONT_SM,
                                weight=ft.FontWeight.W_600,
                                color=theme.text(),
                                expand=True,
                            ),
                        ],
                        spacing=tokens.SPACE_SM,
                    ),
                    ft.Text(
                        (st.build_result.get("output") or "")[-800:],
                        size=tokens.FONT_XS,
                        color=theme.text_dim(),
                        selectable=True,
                    ),
                ],
                spacing=tokens.SPACE_XS,
            )
        )

    push_card = _settings_card(
        [
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "将已构建的镜像推送至镜像仓库",
                            size=tokens.FONT_MD,
                            weight=ft.FontWeight.W_600,
                            color=theme.text(),
                        ),
                        ft.Text(
                            "私有仓库请先在「设置 → 镜像仓库认证」配置 PD_DOCKER_AUTH。",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(),
                        ),
                    ],
                    spacing=tokens.SPACE_XXS,
                ),
                padding=ft.Padding(
                    tokens.SPACE_LG, tokens.SPACE_MD, tokens.SPACE_LG, tokens.SPACE_SM
                ),
            ),
            _divider(),
            _setting_row(
                ft.Icons.LABEL_ROUNDED,
                "目标镜像地址",
                "留空则默认使用第一个构建标签",
                _field("镜像地址", push_ref_f, set_push_ref, width=tokens.FIELD_BUILD_ARGS_WIDTH),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.MEMORY_ROUNDED,
                "目标架构 (-a)",
                "要推送的镜像清单所属架构",
                _arch_dropdown(push_arch_f, set_push_arch),
                stacked=is_narrow,
            ),
            _divider(),
            _setting_row(
                ft.Icons.WARNING_AMBER_ROUNDED,
                "允许非安全仓库 (--allow-insecure)",
                "允许明文 HTTP 或未受信任 TLS 证书的仓库",
                _switch("", push_insecure, set_push_insecure),
                stacked=is_narrow,
            ),
            _divider(),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                _pill_button(
                                    "推送",
                                    ft.Icons.CLOUD_UPLOAD_ROUNDED,
                                    _do_push,
                                    disabled=st.push_busy,
                                )
                            ],
                        ),
                        ft.Text(st.push_status, size=tokens.FONT_XS, color=theme.text_dim())
                        if st.push_status
                        else ft.Container(),
                    ],
                    spacing=tokens.SPACE_XS,
                ),
                padding=ft.Padding(
                    tokens.SPACE_LG, tokens.SPACE_MD, tokens.SPACE_LG, tokens.SPACE_MD
                ),
            ),
        ]
    )

    controls: list[ft.Control] = [
        section_header("构建镜像"),
        form,
    ]
    if log_card is not None:
        controls.append(log_card)
    if result_card is not None:
        controls.append(result_card)
    controls.extend(
        [
            section_header("推送镜像"),
            push_card,
            ft.Container(height=tokens.NAV_BAR_CLEARANCE),
        ]
    )
    return ft.Column(
        controls=controls, spacing=tokens.SPACE_SM, expand=True, scroll=ft.ScrollMode.AUTO
    )
