---
name: 3d-animation-library-audit
description: >
  Universal 3D animation library, track compatibility, retargeting, and action timeline
  hygiene for Godot, Unity, Unreal, Three.js, and Blender projects. Use when organizing
  shared animation libraries, debugging missing bone/node tracks, resolving root-motion vs
  code-displacement conflicts, aligning audio/VFX/events on one timeline, or cleaning up
  interrupted animations and state resets.
---

# 3D Animation Library Audit (Universal)

当项目从“单个测试模型”成长到“多角色 / 多生物 / 多动作库”时，动作错乱往往不是美术问题，而是**轨道路径、所有权、时间基准或状态清理**出了问题。

## 核心规则

1. **一个属性只有一个最终写入者**：动画播放器、状态机、程序化叠加、IK、Tween 或物理系统不要同时抢写同一属性；附加姿势按每帧基姿计算，避免累积漂移。
2. **先做最小样本**：从源资产到目标引擎先跑通 1 条代表性动作，确认静姿、轴向、路径前缀和根骨映射，再批量扩充动作库。
3. **改字符串只修路径，不修静姿**：重写轨道节点路径前缀只能解决节点层级差异；静姿和局部轴不同必须做重定向（retarget）或在目标骨架上烘焙。
4. **只读共享，可变复制**：本体与分身/同族实例共享只读动作资源即可；运行时如需改循环、速度、轨道等属性，复制需要改的那一份并验证不影响其他实例。
5. **显式报告回退来源**：保留默认内嵌库作为兜底时，必须打印实际挂载来源，防止静默回退掩盖缺库或路径错误。

## 参考与工具

- [library-and-timeline.md](references/library-and-timeline.md) — 骨架族清单管理、统一动作时间轴、打断/重开/切场景清理清单
- [godot_check_3d_library.gd](scripts/godot_check_3d_library.gd) — 可选的 **Godot 4.x** 离线静态轨道检查器（退出码 `0/1/2`）
  ```bash
  godot --headless --path . --script "<skill>/scripts/godot_check_3d_library.gd" -- res://actors/hero.glb res://clips/hero.tres - Idle Walk
  ```
  > 离线检查只能确认轨道/节点/骨名/BlendShape 是否存在，不能代替实机播放、混合、中断与连续录像验收。
