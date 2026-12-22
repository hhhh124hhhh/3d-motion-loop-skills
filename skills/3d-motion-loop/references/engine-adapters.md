# 引擎录制与分析适配

`scripts/analyze_take.py` 的核心分析部分完全**引擎无关**，传入任意 MP4 / MOV / AVI 录像即可生成：
- `summary.json`（帧数、分辨率、帧率、时长、有无音轨、中位/峰值运动量）
- `motion.csv`（逐帧缩小画面平均灰度差，用于定位变化峰值窗口）
- `audio.csv`（有音轨时，每 10 ms RMS 音量，用于核对音画事件）

配合 `scripts/extract_contact_sheet.py` 可直接把峰值窗或任意 `[start, end]` 区间导出成带时间戳的**连续帧拼图（contact sheet）**和慢放短片，大幅减少视觉评审开销：

```bash
python "<skill>/scripts/extract_contact_sheet.py" \
  --video captures/current.mp4 \
  --from-motion-csv captures/motion-*/motion.csv \
  --top-peaks 3 --window-sec 1.2 --count 12 --slowmo 4
```

## 1. 通用分析模式（任意引擎）

```bash
python "<skill>/scripts/analyze_take.py" --video captures/current.mp4 --before captures/previous.mp4
```

适用来源：Unity Recorder、Unreal Movie Render Queue / Take Recorder、OBS 固定帧率录屏等。

## 2. Godot 确定性录制（内置）

```bash
python "<skill>/scripts/analyze_take.py" \
  --engine godot \
  --godot /path/to/godot \
  --project /path/to/project \
  --scene res://path/to/check.tscn \
  --fps 60 --frames 900 --size 1280x720 \
  --marker CHECK_COMPLETE \
  --game-arg=--demo
```

## 3. Blender 动作动画渲染（内置）

```bash
python "<skill>/scripts/analyze_take.py" \
  --engine blender \
  --blender /path/to/blender \
  --blend /path/to/character.blend \
  --fps 30 --frame-start 1 --frames 120 --size 1280x720
```

## 4. Three.js / WebGL 抓帧合成（模板脚本）

见 [capture_threejs_playwright.mjs](../scripts/capture_threejs_playwright.mjs)。若页面暴露 `window.__CAPTURE_STEP__(dtSeconds)`，可按固定时间步长确定性抓帧：

```bash
node "<skill>/scripts/capture_threejs_playwright.mjs" \
  --url http://127.0.0.1:4173 --out captures/threejs --frames 180 --fps 30
```

## 5. 跨引擎录制原则

- **固定帧率优先**：变帧率录像以解码时间戳为准，对比时先按同一事件对齐。
- **不要用无画面 headless 验收视觉效果**：headless 只用于脚本、状态机和轨道兼容性检查。
- **保留可重放信息**：记录引擎版本、场景路径、输入参数/种子和录制命令。
