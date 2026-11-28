"""Bundled changelog — the offline "What's New" for the current build."""

from __future__ import annotations

CHANGELOG: dict[str, str] = {
    "1.2.1": (
        "• 移除桌面环境固定安装：可在独立显示器中直接运行任意命令（如 startxfce4 即为桌面）\n"
        "• 麦克风默认关闭，仅通过工具栏按钮切换并在开启时向 Android 请求授权\n"
        "• 预设列表支持自动刷新，并在启动页与「显示」标签页提供手动刷新按钮\n"
        "• 各容器页面仅展示自身预设；检测到的应用新增「--no-sandbox」复选框\n"
        "• 无需公网隧道也可分享：本机与局域网链接支持打开访问码登录页面\n"
        "• 软键盘通过 noVNC 面板呼出；全屏模式下自动隐藏系统状态栏与导航栏\n"
        "• 访客桌面应用通知可尽量转发为 Android 系统通知\n"
        "• Arch 容器下 pacman 已兼容 PRoot（自动禁用沙盒并固定下载用户）\n"
        "• 终端默认配色跟随应用主题（深色为 Dracula，浅色为 Colab Light）\n"
        "• 彻底去除应用内广告、AdMob 权限及作者个人信息推广，完整简体中文化"
    ),
    "1.2.0": (
        "• 显示引擎重构：TigerVNC 的 X 服务器（Xvnc）直接在应用内运行\n"
        "• 为访客应用提供音频输出与麦克风采集支持（PulseAudio 按显示实例隔离）\n"
        "• 内置原生 noVNC 查看器，支持软键盘正常输入\n"
        "• 支持屏幕自适应等比缩放完整显示桌面\n"
        "• 内置 QEMU 用户态模拟器，支持跨架构容器镜像运行\n"
        "• 启动 X 显示器时自动向对应容器的 Shell 注入 DISPLAY 环境变量\n"
        "• 开放色深、帧率、画质、压缩、多端连接、剪切板及音频等全量参数\n"
        "• 支持自定义应用启动预设与容器内已安装应用自动检测"
    ),
    "1.1.0": (
        "• 新增 X11 显示支持：应用内直接串流 GUI 应用与完整桌面\n"
        "• 支持单应用独立显示模式与多显示器并发运行\n"
        "• 完整触控输入支持及剪切板同步，支持局域网分享\n"
        "• 内置 Pillow XCB 支持与全屏/实时日志面板"
    ),
    "1.0.1": (
        "• 后台常驻运行：通过持久前台通知保持 Linux 会话不断线\n"
        "• 设置页新增安全退出应用入口及实时诊断日志查看器\n"
        "• 修复命名空间镜像容器命名及文件弹窗上传下载问题"
    ),
    "1.0.0": (
        "• 无需 Root、无需 Termux，直接在 Android 上运行真实 Linux 容器\n"
        "• 支持安装并搜索任意 Docker Hub 镜像\n"
        "• 内置带扩展按键栏的交互式 PTY 终端及容器完整生命周期管理"
    ),
}


def _version_key(version: str) -> tuple[tuple[int, ...], str]:
    """Stdlib-only dotted-int sort key ('1.10.0' > '1.9.0'); odd suffixes
    sort by their raw string so ordering stays deterministic."""
    head = version.split("-", 1)[0].split("+", 1)[0]
    parts = head.split(".")
    if all(p.isdigit() for p in parts):
        return (tuple(int(p) for p in parts), version)
    return ((), version)


def notes_for(version: str) -> str:
    """The changelog entry for a version, falling back to the newest one.

    Newest = highest version key (dict insertion order is not guaranteed to
    be newest-first once older versions are appended below the head).
    """
    if version in CHANGELOG:
        return CHANGELOG[version]
    if not CHANGELOG:
        return ""
    newest = max(CHANGELOG, key=_version_key)
    return CHANGELOG[newest]
