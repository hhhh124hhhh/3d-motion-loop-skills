# 引擎录制与分析适配

`scripts/analyze_take.py` 的核心分析部分完全**引擎无关**，只需传入任意 MP4 / MOV / AVI 录像即可生成：
- `summary.json`（帧数、分辨率、帧率、时长、有无音轨、中位/峰值运动量）
- `motion.csv`（逐帧缩小画面平均灰度差，用于定位变化峰值窗口）
- `audio.csv`（有音轨时，每 10 ms RMS 音量，用于核对音画事件）

## 1. 通用模式（任意引擎）

```bash
python "<skill>/scripts/analyze_take.py" --video captures/current.mp4 --before captures/previous.mp4
```

适用来源：
- **Unity**：Unity Recorder / Play Mode 录屏 / OBS 固定帧率录制
- **Unreal Engine**：Sequencer Movie Render Queue / Take Recorder / OBS
- **Three.js / WebGL**：Playwright 视频录制 / MediaRecorder / 离屏逐帧 ffmpeg 合成
- **Blender**：Viewport Render Animation / Cycles / EEVEE 输出 MP4
- **实机录屏**：OBS / 系统录屏（尽量关闭动态码率跳帧，以解码时间戳为准）

## 2. Godot 确定性录制模式（可选内置）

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

- 会把原始 AVI、转码 MP4、完整命令行和 `godot.log` 保存在时间戳输出目录下。
- 若日志出现错误、缺完成标记或视频解码不完整，脚本会直接退出并报错，避免把残缺录像当成通过。

## 3. 录制规范（跨引擎通用）

- **固定帧率优先**：变帧率录像以解码时间戳为准，对比时先按同一事件对齐。
- **不要用无画面 headless 验收视觉效果**：headless 只用于脚本、状态机和轨道兼容性检查。
- **保留可重放信息**：记录引擎版本、场景路径、输入参数/种子和录制命令，方便下轮复测。
- **控制成本**：先把全片用 `motion.csv` / `audio.csv` 圈出峰值与异常窗，再重点抽看异常窗口及前后过渡。
