"""DistroView — home: install, containers, search. Sections live in sections.py."""

from __future__ import annotations

import flet as ft

from components import card, empty_state, pill_dropdown, probe_banner, section_header
from components.brand_hero import build_brand_hero
from components.ui import house_field, search_field
from core import layout, theme, tokens
from core.constants import SEARCH_LIMIT_DEFAULT
from core.state import state
from screens.container_card import build_container_card
from services import proot_service
from state.controller_ctx import ControllerMethodsCtx

from . import sections


@ft.component
def DistroView() -> ft.Control:
    st, _ = ft.use_state(state)
    methods = ft.use_context(ControllerMethodsCtx)
    page = ft.context.page
    query, set_query = ft.use_state("")
    name, set_name = ft.use_state("")
    arch_choice, set_arch_choice = ft.use_state("host")
    insecure, set_insecure = ft.use_state(False)
    search_limit, set_search_limit = ft.use_state("25")
    # Sherlock's email/username swap: one bar, two modes.
    mode, set_mode = ft.use_state("install")  # "install" | "search"

    # Upstream's own accepted architectures: the list is DERIVED from
    # proot_distro.arch (native names, Docker names and linux/ platform
    # strings, each validated through normalize_arch), never hardcoded here.
    _ARCH_CHOICES = proot_service.arch_choices()

    is_narrow = layout.is_mobile_layout(page)

    def _consent_install(target_ref: str | None = None, target_name: str | None = None) -> None:
        image = (target_ref or query).strip()
        if not image or st.installing:
            return
        container_tag = (target_name or name or "").strip()
        arch_sel = "" if arch_choice == "host" else arch_choice
        extras = []
        if arch_sel:
            extras.append(f"架构 {arch_sel}")
        if insecure:
            extras.append("允许非安全镜像源")
        note = (" · " + "，".join(extras)) if extras else ""

        def _confirm(_e) -> None:
            page.pop_dialog()
            page.run_task(methods.install_distro, image, container_tag, arch_sel, insecure)
            from components.install_progress_modal import show_install_progress_modal

            show_install_progress_modal(page, container_tag or image)

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(f"安装 {image}", size=tokens.FONT_LG, weight=ft.FontWeight.BOLD),
                content=ft.Text(
                    "将从官方镜像仓库拉取 rootfs 层至应用私有存储。点击「下载并安装」后才会开始下载。"
                    + note,
                    size=tokens.FONT_XS,
                    color=theme.text_dim(),
                ),
                actions=[
                    ft.TextButton("取消", on_click=lambda _e: page.pop_dialog()),
                    ft.FilledButton(
                        "下载并安装",
                        on_click=_confirm,
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL),
                        ),
                    ),
                ],
            )
        )

    async def _on_paste(_e=None) -> None:
        clipboard = getattr(page, "clipboard", None)
        if clipboard is not None:
            pasted = await clipboard.get()
            if pasted and isinstance(pasted, str):
                set_query(pasted.strip())

    def _on_search(_e=None) -> None:
        q = query.strip()
        if not q:
            return
        try:
            # No ceiling — the limit is passed straight through to upstream,
            # which forwards it to the Docker Hub API.
            limit = max(1, int(search_limit or SEARCH_LIMIT_DEFAULT))
        except ValueError:
            limit = SEARCH_LIMIT_DEFAULT
        if ":" in q:
            _consent_install(q)
        else:
            page.run_task(methods.search_distro, q, limit)

    def _distro_tile(label: str, ref: str) -> ft.Container:
        # The container name is upstream derive_alias(ref): the last path
        # component, tag stripped ("kalilinux/kali-rolling" → "kali-rolling",
        # "opensuse/tumbleweed" → "tumbleweed", bare names unchanged). Compare
        # THAT, not the raw ref — namespaced refs never equal the name, so
        # Kali/openSUSE used to show Install while already installed.
        alias = ref.strip().split("@")[0].split(":")[0].rsplit("/", 1)[-1]
        installed_names = {r.get("name", "") for r in (st.containers or [])}
        already = alias in installed_names

        def _action(_e, r=ref) -> None:
            if already:
                page.run_task(methods.open_session, r)
            else:
                _consent_install(r, ref)

        return card(
            ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.TERMINAL_ROUNDED if already else ft.Icons.APPS_ROUNDED,
                            size=tokens.ICON_MD,
                            color=theme.primary(),
                        ),
                        width=tokens.CONTROL_LG,
                        height=tokens.CONTROL_LG,
                        border_radius=tokens.RADIUS_SM,
                        bgcolor=ft.Colors.with_opacity(tokens.OPACITY_TINT, theme.primary()),
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.Text(
                        label,
                        size=tokens.FONT_MD,
                        weight=ft.FontWeight.W_600,
                        color=theme.text(),
                        expand=True,
                    ),
                    ft.FilledButton(
                        "打开" if already else "安装",
                        icon=ft.Icons.TERMINAL_ROUNDED if already else None,
                        on_click=_action,
                        height=tokens.CONTROL_SM,
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL),
                        ),
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=tokens.SPACE_SM,
            ),
            padding=tokens.SPACE_SM,
        )

    # One full-width SearchBar with an Install | Search swap (Sherlock's
    # email/username segmented pattern). Trailing controls swap with the mode:
    # install → insecure switch (inside the box, like the limit in search);
    # search → tiny limit dropdown. Both keep paste.
    limit_dropdown = pill_dropdown(
        "数量",
        ft.Icons.FILTER_ALT_ROUNDED,
        [str(n) for n in (25, 50, 100)],
        search_limit if search_limit in ("25", "50", "100") else str(SEARCH_LIMIT_DEFAULT),
        set_search_limit,
        tooltip="最大搜索结果数（不超过 Docker Hub 单页上限）",
    )
    # Tiny insecure toggle inside the bar (shield icon; lit when on).
    insecure_switch = ft.IconButton(
        icon=ft.Icons.SHIELD_ROUNDED if insecure else ft.Icons.SHIELD_OUTLINED,
        icon_size=tokens.ICON_SM,
        icon_color=theme.warn() if insecure else theme.text_dim(),
        tooltip="允许非安全仓库（--allow-insecure）：已开启"
        if insecure
        else "允许非安全仓库（--allow-insecure）",
        on_click=lambda _e: set_insecure(not insecure),
    )

    def _mode_pill(value: str, label: str, icon: ft.IconData) -> ft.Container:
        """One pill of Sherlock's email/username swap (home_screen.py:860-933)."""
        active = mode == value
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(
                        icon,
                        size=tokens.ICON_SM,
                        color=theme.WHITE if active else theme.text_dim(),
                    ),
                    ft.Text(
                        label,
                        size=tokens.FONT_SM,
                        weight=ft.FontWeight.BOLD,
                        color=theme.WHITE if active else theme.text_dim(),
                    ),
                ],
                spacing=tokens.SPACE_XS,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            bgcolor=theme.primary() if active else theme.TRANSPARENT,
            border_radius=tokens.RADIUS_SM,
            padding=ft.Padding(tokens.SPACE_MD, tokens.SPACE_XS, tokens.SPACE_MD, tokens.SPACE_XS),
            ink=True,
            expand=True,
            alignment=ft.Alignment.CENTER,
            on_click=lambda _e, v=value: set_mode(v),
        )

    # Sherlock's exact swap: a bordered track with two equal pills, CENTERED.
    mode_swap = ft.Container(
        alignment=ft.Alignment.CENTER,
        content=ft.Container(
            border=ft.Border.all(
                tokens.HAIRLINE, ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, theme.text())
            ),
            border_radius=tokens.RADIUS_SM,
            padding=ft.Padding.all(tokens.SPACE_XXS),
            content=ft.Row(
                controls=[
                    _mode_pill("install", "安装", ft.Icons.DOWNLOAD_ROUNDED),
                    _mode_pill("search", "搜索", ft.Icons.SEARCH_ROUNDED),
                ],
                spacing=tokens.SPACE_XS,
            ),
        ),
    )
    main_bar = ft.Container(
        alignment=ft.Alignment.CENTER,  # centered like Sherlock's search bar
        content=search_field(
            hint=(
                "Docker 镜像地址（如 debian）"
                if mode == "install"
                else "搜索 Docker Hub（如 archlinux）"
            ),
            value=query,
            # No leading icon (owner ruling) — the action icon at the end IS
            # the mode: big Download in install, Search in search.
            trailing=[
                insecure_switch if mode == "install" else limit_dropdown,
                ft.IconButton(
                    icon=ft.Icons.CONTENT_PASTE_ROUNDED,
                    icon_size=tokens.ICON_SM,
                    tooltip="从剪贴板粘贴",
                    on_click=lambda _e: page.run_task(_on_paste),
                ),
                ft.IconButton(
                    icon=ft.Icons.DOWNLOAD_ROUNDED
                    if mode == "install"
                    else ft.Icons.SEARCH_ROUNDED,
                    icon_size=tokens.ICON_MD,
                    icon_color=theme.primary(),
                    tooltip="安装" if mode == "install" else "搜索",
                    on_click=lambda _e: _consent_install() if mode == "install" else _on_search(),
                ),
            ],
            on_submit=lambda _e: _consent_install() if mode == "install" else _on_search(),
            on_change=lambda e: set_query(e.control.value),
        ),
        expand=True,
        padding=ft.Padding(tokens.SPACE_MD, tokens.SPACE_XS, tokens.SPACE_SM, tokens.SPACE_XS),
    )

    _POPULAR_DISTROS = (
        ("Alpine", "alpine"),
        ("Fedora", "fedora"),
        ("openSUSE", "opensuse/tumbleweed"),
        ("Kali", "kalilinux/kali-rolling"),
        ("Ubuntu", "ubuntu"),
        ("Debian", "debian"),
    )

    controls: list[ft.Control] = [
        build_brand_hero("在 Android 上免 Root 运行完整 Linux"),
    ]
    if not st.probe_passed:
        controls.append(probe_banner(st.probe_summary))

    from components.install_progress_modal import build_active_install_banner

    active_banner = build_active_install_banner(page)
    if active_banner:
        controls.append(active_banner)

    controls.append(section_header("已安装容器"))
    if st.containers:
        controls.extend(
            build_container_card(row, page, methods, is_narrow) for row in st.containers
        )
    else:
        controls.append(
            empty_state(
                "暂无容器",
                "安装任意 Docker 镜像即可开始使用。",
                icon=ft.Icons.INVENTORY_2_OUTLINED,
            )
        )
    if st.data_note:
        controls.append(
            ft.Text(st.data_note, size=tokens.FONT_XS, color=theme.warn(), selectable=True)
        )

    install_options = ft.Container(
        visible=mode == "install",  # arch + name apply to installs only
        content=ft.Row(
            controls=[
                pill_dropdown(
                    "架构 (-a)",
                    ft.Icons.MEMORY_ROUNDED,
                    list(_ARCH_CHOICES),
                    arch_choice,
                    set_arch_choice,
                    tooltip="目标 CPU 架构（-a/--architecture；默认：本机架构）",
                    labels={"host": f"本机 ({proot_service.host_arch()})"},
                ),
                house_field(
                    hint="容器名称 (-n，可选)",
                    value=name,
                    on_change=lambda e: set_name(e.control.value),
                    height=tokens.CONTROL_SM,
                    text_size=tokens.FONT_XS,
                    width=tokens.FIELD_NAME_WIDTH,
                    tooltip="自定义容器名称 (-n)；留空则从镜像名自动生成",
                ),
            ],
            wrap=False,
            scroll=ft.ScrollMode.AUTO,
            alignment=ft.MainAxisAlignment.START,
            spacing=tokens.SPACE_SM,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding(tokens.SPACE_LG, tokens.SPACE_XS, tokens.SPACE_LG, 0),
    )

    controls.append(section_header("安装" if mode == "install" else "搜索 Docker Hub"))
    controls.append(mode_swap)
    controls.append(main_bar)
    controls.append(install_options)
    if mode == "install":
        controls.append(
            ft.Text(
                "本机架构以原生全速运行；其他架构通过 QEMU 模拟运行，速度会较慢。",
                size=tokens.FONT_XXS,
                color=theme.text_dim(),
            )
        )
        controls.extend([_distro_tile(label, ref) for label, ref in _POPULAR_DISTROS])

    if mode == "install" and (st.installing or st.busy_note):
        progress = (
            f"正在安装 {st.installing}：{st.install_stage}" if st.installing else st.busy_note
        )
        controls.append(ft.Text(progress, size=tokens.FONT_SM, color=theme.accent()))

    if st.search_status:
        controls.append(ft.Text(st.search_status, size=tokens.FONT_XS, color=theme.text_dim()))
    result_cards = sections.build_search_results(st, _consent_install)
    if result_cards:
        controls.extend(result_cards)

    controls.append(ft.Container(height=tokens.NAV_BAR_CLEARANCE))

    return ft.Column(
        controls=controls, spacing=tokens.SPACE_SM, expand=True, scroll=ft.ScrollMode.AUTO
    )
