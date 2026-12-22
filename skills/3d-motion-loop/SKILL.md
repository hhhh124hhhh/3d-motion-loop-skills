---
name: 3d-motion-loop
description: >
  Universal, engine-agnostic 3D motion diagnosis and continuous-video iteration loop.
  Works for Godot, Unity, Unreal, Three.js, Blender, and any 3D renderer. Supports
  bipeds, quadrupeds, winged/flying creatures, monsters, and articulated props across
  locomotion, idle, traversal, interaction, emotes, cinematics, and combat.
  Use when designing 3D motion, reviewing gameplay/demo recordings, fixing foot sliding,
  clipping, stiff transitions, camera occlusion, or running iterative blind video reviews.
---

# 3D Motion Loop (Universal)

先确认任务范围：**只评审**、**修复指定问题**、还是**按轮数迭代**。
- 只评审时只读录像并给出时间轴诊断，不修改项目。
- 修复时保留基线版本，修最小根因，并重录同一动作对齐复测。
- 不要把自动化测试片段当作完整流程验证。

## 核心闭环（Video-Loop Harness）

1. **Define（定目标）**  
   用一句话写清观众应该看懂什么、角色/生物的身份与重量感是什么、什么算通过。
2. **Capture（留录像）**  
   保持机位、输入顺序、目标状态与帧率可比。调试镜头只用于定位，不能代替正式视角。
   参考 [engine-adapters.md](references/engine-adapters.md) 选择对应引擎的录制入口。
3. **Inspect（看连续视频）**  
   用 [analyze_take.py](scripts/analyze_take.py) 生成 `summary.json`、`motion.csv`（及有音轨时的 `audio.csv`）。
   ```bash
   # 任意引擎录屏均可直接分析
   python "<skill>/scripts/analyze_take.py" --video captures/current.mp4 --before captures/previous.mp4
   ```
   - 运动峰值和音量峰值只用于提示回看窗口（运镜、闪白、BGM 也会造成峰值）。
   - 用 [extract_contact_sheet.py](scripts/extract_contact_sheet.py) 从峰值窗或指定区间导出带时间戳的连续帧拼图（contact sheet）与可选慢放片段，大幅节省视觉评审成本。
   - 先用正常速度看完整段（含音轨），慢放只用于解释已发现的问题。
   - **禁止**仅凭静帧、帧差、脚本断言或“骨骼在动”就宣布动作自然。
4. **Triage（分层定位）**  
   按以下顺序找**最早出错的那一层**，避免在下游打补丁：
   1. 目标朝向与模型前轴
   2. 动画状态 / 混合权重 / 播放进度与暂停时间基准
   3. 轨道路径 / 骨名 / 根运动与代码位移是否重复
   4. 骨架静姿 / 权重变形（转到 `3d-rig-and-deformation`）
   5. 动作设计 / 节奏 / 相机遮挡与信息可读性（见 [motion-direction.md](references/motion-direction.md)）
5. **Fix（修最小根因）**  
   每轮记录：时间段、可见问题、修改点、复测证据。问题已解决时停止无依据的微调。
6. **Retest（对齐复测）**  
   按同一事件对齐基线与新版，先查改动窗口与相邻过渡，再看整段连续效果。
7. **Blind Review（按需盲评）**  
   需要独立盲评时，按 [blind-review-protocol.md](references/blind-review-protocol.md) 执行。

## 常见跨品类通用检查

- **地面/接触**：支撑脚、爪尖、轮子、底座与地面相对运动（移动镜头下用地面参照或世界坐标核实滑步）。
- **次级运动与穿插**：衣摆、长袖、毛发、尾巴、翅膀、武器与身体/地面之间是否穿模或过度僵硬。
- **轮廓与边界**：主体关键姿态是否清晰可辨，是否被前景、特效或画面边缘裁切。
- **音画与事件**：脚步、起跳、落地、交互、受击、音效、粒子、停顿与状态变化是否落在同一时间基准上。

## 参考文档

- [motion-direction.md](references/motion-direction.md) — 通用动作设计（移动、交互、跳跃/飞行/游泳、生物、镜头、战斗）
- [blind-review-protocol.md](references/blind-review-protocol.md) — 盲评流程、评分维度与可复用题面
- [engine-adapters.md](references/engine-adapters.md) — Godot / Unity / Unreal / Three.js / Blender 录制与分析适配
