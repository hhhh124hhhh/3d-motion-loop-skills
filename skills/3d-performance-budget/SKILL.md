---
name: 3d-performance-budget
description: >
  Universal 3D performance budgeting, profiling, and stability discipline across Godot,
  Unity, Unreal, Three.js/WebGL, and mobile/desktop targets. Use when a 3D scene stutters,
  hitches on first load, drops frame-rate tails, exceeds VRAM/draw-call budgets, or needs
  repeatable performance regression checks.
---

# 3D Performance Budget & Stability (Universal)

打磨完“好看、好动”之后，决定项目能否真正交付的是**帧率尾延迟、加载速度与内存稳定性**。

## 核心规则

1. **看尾延迟（P95 / P99），不只看平均 FPS**：平均 60 FPS 但每几秒卡顿一次 120 ms，体感远差于稳定的 45 FPS。
2. **先量成本，再动优化**：固定机位、固定负载做 bare timing 基线，不要凭感觉删特效或降画质。
3. **区分首帧卡顿和稳态开销**：首次出现材质/粒子/动作时的尖峰通常是**着色器编译或贴图上传**，不是稳态渲染太重。
4. **先降远景和环境，最后才动主体可读性**：缩减远景阴影、重复装饰和后处理开销，尽量保护主角、交互目标与关键反馈清晰度。
5. **只降不升的预算表**：贴图尺寸、三角面、骨骼数、Draw Calls、整包体积与内存上限写成数字，每次合并前核对。

## 详细预算与排查表

见 [budgets-and-profiling.md](references/budgets-and-profiling.md)。
