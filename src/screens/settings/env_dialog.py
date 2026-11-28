"""Guest-default environment dialog."""

from __future__ import annotations

import contextlib
import re

import flet as ft

from components.ui import house_field
from core import theme, tokens
from core.state import state

_ENV_KEY_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

_DRAFT_ATTR = "_env_draft"


def env_rows_summary() -> str:
    """The row's live value: how many defaults are set."""
    count = len(state.env_defaults or {})
    if not count:
        return "暂无默认变量"
    return f"已设置 {count} 个变量"


def open_env_dialog(page: ft.Page, methods=None) -> None:
    """Manage the KEY=VALUE defaults injected into every new shell and display."""
    with contextlib.suppress(Exception):
        page.pop_dialog()

    draft = getattr(page, _DRAFT_ATTR, None)
    if draft is None:
        draft = [(str(k), str(v)) for k, v in (state.env_defaults or {}).items()]
        setattr(page, _DRAFT_ATTR, draft)

    def _reopen(rows: list[tuple[str, str]] | None = None) -> None:
        if rows is not None:
            setattr(page, _DRAFT_ATTR, rows)
        open_env_dialog(page, methods)

    def _row(index: int, key: str, value: str) -> ft.Control:
        key_field = house_field(label="变量名 (KEY)", value=key, expand=True)
        value_field = house_field(
            label="值 (VALUE)", value=value, expand=True, password=True, can_reveal_password=True
        )

        def _store(_e=None) -> None:
            rows = list(getattr(page, _DRAFT_ATTR) or [])
            if index < len(rows):
                rows[index] = ((key_field.value or "").strip(), value_field.value or "")
                setattr(page, _DRAFT_ATTR, rows)

        key_field.on_blur = _store
        key_field.on_submit = _store
        value_field.on_blur = _store
        value_field.on_submit = _store

        def _remove(_e) -> None:
            _store()
            rows = list(getattr(page, _DRAFT_ATTR) or [])
            _reopen([pair for i, pair in enumerate(rows) if i != index])

        return ft.Column(
            controls=[
                ft.Row(controls=[key_field, value_field], spacing=tokens.SPACE_SM),
                ft.Row(
                    controls=[
                        ft.Text(
                            "将自动注入到新建的终端与显示会话中",
                            size=tokens.FONT_XXS,
                            color=theme.text_dim(),
                            italic=True,
                        ),
                        ft.Container(expand=True),
                        ft.TextButton("删除", on_click=_remove),
                    ],
                    spacing=tokens.SPACE_SM,
                ),
            ],
            spacing=tokens.SPACE_XXS,
        )

    def _add(_e=None) -> None:
        rows = list(getattr(page, _DRAFT_ATTR) or [])
        _reopen([*rows, ("", "")])

    def _clear(_e=None) -> None:
        _reopen([])

    def _cancel(_e=None) -> None:
        setattr(page, _DRAFT_ATTR, None)
        page.pop_dialog()

    def _save(_e=None) -> None:
        parsed: dict[str, str] = {}
        for key, value in getattr(page, _DRAFT_ATTR) or []:
            name = (key or "").strip()
            if not name and not value:
                continue
            if "=" in name or not _ENV_KEY_RE.fullmatch(name):
                from components.snack import show_snack

                show_snack(
                    page,
                    f"无效的变量名 {name!r}：仅支持字母、数字和下划线，且不能以数字开头。",
                )
                return
            parsed[name] = value
        setattr(page, _DRAFT_ATTR, None)
        page.pop_dialog()
        if methods is not None:
            page.run_task(methods.save_env_defaults, parsed)

    body = ft.Column(
        controls=[_row(i, k, v) for i, (k, v) in enumerate(draft)],
        spacing=tokens.SPACE_MD,
        tight=True,
        scroll=ft.ScrollMode.AUTO,
    )

    page.show_dialog(
        ft.AlertDialog(
            modal=True,
            title=ft.Text("默认环境变量", weight=ft.FontWeight.W_700),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "将在启动每个终端与图形显示时自动注入。DISPLAY/XAUTHORITY 等显示专用变量仍以显示引擎自动配置为准。",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(),
                        ),
                        body
                        if body.controls
                        else ft.Text(
                            "暂无默认环境变量。",
                            size=tokens.FONT_XS,
                            color=theme.text_dim(),
                            italic=True,
                        ),
                    ],
                    spacing=tokens.SPACE_SM,
                    tight=True,
                ),
                width=tokens.DIALOG_WIDTH,
            ),
            actions=[
                ft.TextButton("添加一行", on_click=_add),
                ft.TextButton("清空", on_click=_clear),
                ft.TextButton("取消", on_click=_cancel),
                ft.FilledButton(
                    "保存",
                    on_click=_save,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_PILL)
                    ),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
    )
