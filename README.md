<!-- en-overview-added -->
> **English Overview** · *Full Chinese documentation is preserved below.*

# ZeroPad

Wireless mini Stream Deck (4×10 keys) for **M5Stack CardputerZero** with UDP auto-discovery and built-in LAN web key editor.

- **Hardware / Platform**: M5Stack CardputerZero (ARM64 Linux, 320×170)
- **Author**: [Hebian (`wwhebian-sudo`)](https://github.com/wwhebian-sudo)

---

# ZeroPad 零控台 — CardputerZero 无线迷你 Stream Deck

把你的 **M5Stack CardputerZero**（`320×170` LCD + 46 键键盘）变成摆在电脑旁边的 **无线 Stream Deck 快捷控制台**！

## 特性
- **原生直刷帧缓冲**：`/dev/fb0`（RGB565）+ `tca8418c` evdev 直读，无 X11/Wayland 依赖，开机秒启。
- **4 套默认场景页（40 个快捷位）**：`影音` / `办公` / `开发` / `系统`，`TAB` 一键翻页。
- **顺手按键操作**：`1-9 / 0` 直接触发对应按钮（带发光按压回弹动画），`F/Z/X/C` 移动选择（无需按 `Fn`），`Enter` 执行，`ESC` 退出。
- **4 套原创主题**：`青锋` / `琥珀` / `霓紫` / `霜绿`（系统页键 `0` 实时切换）。
- **零依赖 PC 伴侣 + 网页配键器**：电脑运行 `python pc/zeropad_pc.py`，打开 `http://localhost:8765` 可视化修改按钮文字和快捷键，Zero 端 2 秒内自动同步！

## 运行
### 1. 电脑端伴侣服务（Windows）
```powershell
python C:\Users\hebia\.gemini\antigravity\scratch\ZeroPad\pc\zeropad_pc.py
```
### 2. CardputerZero 端
在启动器点击 **ZeroPad** 图标即可启动（也可 SSH：`python3 /home/hebian/ZeroPad/main.py --fb --server http://<你的PC-IP>:8765`）。
