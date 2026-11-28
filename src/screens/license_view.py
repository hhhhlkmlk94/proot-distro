"""Open-source license notices and bundled license texts."""

from __future__ import annotations

import importlib.metadata as importlib_metadata
from pathlib import Path

import flet as ft

from core import theme, tokens
from core.constants import APP_NAME, APP_VERSION

_LICENSES_DIR = Path(__file__).resolve().parent.parent / "LICENSES"
_NATIVE_LICENSES = {
    "proot": "GPL-2.0",
    "libtalloc": "GPL-3.0",
    "libandroid-shmem": "BSD-3-Clause",
}
_PY_DISTS = (
    "proot-distro",
    "flet",
    "flet-terminal",
    "msgpack",
    "anyio",
    "httpx",
    "httpcore",
    "h11",
    "idna",
    "certifi",
    "typing-extensions",
    "oauthlib",
    "repath",
    "six",
)
_TEXT_FILES = (
    ("GPL-2.0.txt", "GPL-2.0"),
    ("GPL-3.0.txt", "GPL-3.0"),
    ("Apache-2.0.txt", "Apache-2.0"),
    ("MIT.txt", "MIT"),
    ("BSD-3-Clause.txt", "BSD-3-Clause"),
    ("MPL-2.0.txt", "MPL-2.0"),
    ("PSF-2.0.txt", "PSF-2.0"),
)


def _dist_license(dist: str) -> tuple[str, str]:
    try:
        meta = importlib_metadata.metadata(dist)
    except Exception:
        return ("", "")
    version = meta.get("Version", "")
    lic = meta.get("License-Expression") or meta.get("License") or ""
    return (version, lic)


def licenses_view() -> ft.Control:
    rows: list[ft.Control] = [
        ft.Text(
            f"{APP_NAME} v{APP_VERSION} 包含基于自由及 Copyleft 开源协议授权的第三方组件。",
            size=tokens.FONT_SM,
        ),
        ft.Divider(),
        ft.Text(
            "GPL §6(b) Source Code Offer（源码提供声明）",
            size=tokens.FONT_MD,
            weight=ft.FontWeight.BOLD,
        ),
        ft.Text(
            "Source code offer (GPL-2.0 §3(b) / GPL-3.0 §6(b)). The complete "
            "machine-readable Corresponding Source for the GPL-licensed "
            "components above, including this application, is available "
            "at https://github.com/hhhhlkmlk94/proot-distro and will remain "
            "available for at least three (3) years from the date of each "
            "release. Upstream: github.com/termux/proot, "
            "github.com/termux/proot-distro, github.com/termux/termux-packages "
            "(build recipes), talloc.samba.org.",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
            selectable=True,
        ),
        ft.Divider(),
        ft.Text(
            "Debian 是 Software in the Public Interest, Inc. 的注册商标，本应用与其无官方关联或赞助关系。",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
        ),
        ft.Text(
            "Ubuntu 和 Canonical 是 Canonical Ltd. 的注册商标，本应用与其无官方关联或赞助关系。",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
        ),
        ft.Text(
            "Alpine Linux 是 Alpine Linux Foundation 的注册商标，本应用与其无官方关联或赞助关系。",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
        ),
        ft.Text(
            "本应用是基于 Flet 构建的第三方客户端，与 Termux 或 PRoot-Distro 官方项目无关。",
            size=tokens.FONT_XS,
            color=theme.text_dim(),
        ),
        ft.Divider(),
        ft.Text("原生组件", size=tokens.FONT_MD, weight=ft.FontWeight.BOLD),
    ]
    for pkg, lic in _NATIVE_LICENSES.items():
        rows.append(
            ft.ListTile(
                title=ft.Text(pkg, size=tokens.FONT_SM, weight=ft.FontWeight.BOLD),
                subtitle=ft.Text(f"许可证：{lic}", size=tokens.FONT_XS, color=theme.text_dim()),
            )
        )
    # License TEXTS before the dependency inventory (owner ruling 2026-11-15):
    # the full notices are the substance; the Python list is an index.
    rows.append(ft.Divider())
    rows.append(ft.Text("许可证全文", size=tokens.FONT_MD, weight=ft.FontWeight.BOLD))
    for fname, label in _TEXT_FILES:
        path = _LICENSES_DIR / fname
        text = (
            path.read_text(encoding="utf-8", errors="replace") if path.is_file() else "(缺少文本)"
        )
        rows.append(
            ft.ExpansionTile(
                title=ft.Text(label, size=tokens.FONT_SM, weight=ft.FontWeight.BOLD),
                controls=[
                    ft.Container(
                        content=ft.Text(text, size=tokens.FONT_XS, font_family=tokens.MONO_FONT),
                        padding=tokens.SPACE_SM,
                    )
                ],
            )
        )
    rows.append(ft.Divider())
    rows.append(ft.Text("Python 依赖组件", size=tokens.FONT_MD, weight=ft.FontWeight.BOLD))
    for dist in _PY_DISTS:
        ver, lic = _dist_license(dist)
        rows.append(
            ft.ListTile(
                title=ft.Text(
                    f"{dist} {ver}".strip(), size=tokens.FONT_SM, weight=ft.FontWeight.BOLD
                ),
                subtitle=ft.Text(
                    f"许可证：{lic or '见上方许可证全文'}",
                    size=tokens.FONT_XS,
                    color=theme.text_dim(),
                ),
            )
        )
    return ft.Column(controls=rows, scroll=ft.ScrollMode.AUTO, expand=True)
