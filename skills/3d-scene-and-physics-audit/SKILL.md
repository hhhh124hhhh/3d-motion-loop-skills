---
name: 3d-scene-and-physics-audit
description: >
  Universal 3D scene geometry, collision parity, and navigation audit for Godot, Unity,
  Unreal, Three.js/WebGL, and Blender projects. Use when objects float or sink, walls
  flicker (Z-fighting), players hit invisible walls or pass through geometry, creatures
  get stuck on stairs/doorways, or cameras clip inside solids.
---

# 3D Scene & Physics Audit (Universal)

动作和单模型再精致，放进场景后一旦出现**悬空、埋地、闪烁、穿墙或空气墙**，真实感就会立刻崩塌。

## 核心原则

1. **视觉与碰撞双向一致**：能看见的固体应有对应碰撞体，能撞到的阻挡应有可见依据。
2. **通行尺寸按最大体型定**：门洞、走廊、楼梯、转向半径必须适配场景里实际通行的最大单位（双足 / 四足 / 有翼 / 大型 Boss / 载具）。
3. **美术迭代不得悄悄改坏碰撞**：替换或缩放视觉网格后，必须重新跑碰撞与贴地检查。
4. **验证检查器本身有效**：写自动化场景审计脚本时，用**人工植入缺陷**（比如把一个道具抬高 0.5m 或删掉一个碰撞体）证明检查器真的能报出来。

## 快速审计清单

详见 [checklists.md](references/checklists.md)，覆盖：
- 贴地 / 悬空 / 埋地 / 重叠穿插
- 共面闪烁（Z-fighting）
- 碰撞体与画面双向一致性
- 楼梯 / 斜坡 / 门洞 / 导航卡死恢复
- 相机穿墙 / 初始生成点安全校验
- 动态物体防隧穿与刚体/布娃娃失控保护
