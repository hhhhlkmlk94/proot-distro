"""Settings -> Storage & Cache card (split out to keep the view under 500 lines)."""

from __future__ import annotations

import flet as ft

from core import theme, tokens
from screens.formatting import format_size as _fmt_size
from screens.settings_components import _setting_row, _settings_card


def build_storage_card(
    st,
    *,
    narrow: bool = False,
    on_layout,
    on_sweep,
    on_build_cache,
    on_clear_app,
    on_clear_all,
    on_remove_cached,
) -> ft.Control:
    """Honest numbers: containers vs OCI cache + reclaim actions."""
    cached_rows: list[ft.Control] = []
    images = [
        img for img in (st.cached_images or []) if str(img.get("identifier", "")) not in ("", "?")
    ]
    if images:
        cached_rows.append(
            ft.Container(
                content=ft.Text(
                    "已缓存的镜像",
                    size=tokens.FONT_XS,
                    weight=ft.FontWeight.W_600,
                    color=theme.text_dim(),
                ),
                padding=ft.Padding(tokens.SPACE_LG, 0, tokens.SPACE_LG, tokens.SPACE_XXS),
            )
        )
    for img in images:
        ident = str(img.get("identifier", ""))
        arch = str(img.get("arch", ""))
        size = _fmt_size(img["size_bytes"]) if img.get("size_bytes") else "大小未知"
        cached_rows.append(
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LAYERS_ROUNDED, size=tokens.ICON_XS, color=theme.primary()
                        ),
                        ft.Text(
                            f"{ident}" + (f" ({arch})" if arch else "") + f" · {size}",
                            size=tokens.FONT_XS,
                            expand=True,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                            icon_size=tokens.ICON_SM,
                            tooltip=f"移除缓存镜像 {ident}",
                            on_click=lambda _e, i=ident: on_remove_cached(i),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.Padding(tokens.SPACE_LG, 0, tokens.SPACE_LG, 0),
            )
        )

    return _settings_card(
        [
            _setting_row(
                ft.Icons.STORAGE_ROUNDED,
                "已用存储空间",
                f"容器 {_fmt_size(st.storage_containers_bytes)} · "
                f"OCI 缓存 {_fmt_size(st.storage_cache_bytes)}",
                value=_fmt_size(st.storage_bytes),
                on_tap=on_layout,
                stacked=narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            *cached_rows,
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.CLEANING_SERVICES_ROUNDED,
                "清理孤立镜像层",
                "清理未被任何容器引用的残留层（如中断的拉取、未标记数据块）",
                ft.TextButton("清理", on_click=lambda _e: on_sweep()),
                stacked=narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.BUILD_ROUNDED,
                "清除构建缓存",
                "清除 Dockerfile 构建缓存及其独占的数据层",
                ft.TextButton("清除", on_click=lambda _e: on_build_cache()),
                stacked=narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.CLEANING_SERVICES_ROUNDED,
                "清除应用缓存",
                "清除环境探测缓存和临时文件，下次使用时将自动重建",
                ft.TextButton("清除", on_click=lambda _e: on_clear_app()),
                stacked=narrow,
            ),
            ft.Divider(height=tokens.HAIRLINE, color=theme.glass_border()),
            _setting_row(
                ft.Icons.DELETE_SWEEP_ROUNDED,
                "清除全部缓存",
                "清除所有已缓存的镜像层和清单，不影响已安装的容器",
                ft.TextButton("全部清除", on_click=lambda _e: on_clear_all()),
                stacked=narrow,
            ),
        ]
    )
