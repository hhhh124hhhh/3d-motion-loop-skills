# 3D 性能预算与排查清单

## 1. 常用参考预算（按目标平台调整）

| 指标 | WebGL / 移动端（保守） | 普通笔记本 / 集显 | 桌面独显 |
| :--- | :--- | :--- | :--- |
| 目标帧时间 | ≤ 33 ms (30 fps) | ≤ 16.6 ms (60 fps) | ≤ 16.6 ms (60 fps+) |
| 单帧 Draw Calls | ≤ 100–200 | ≤ 300–600 | ≤ 1500 |
| 单角色三角面 | 5k–15k | 15k–45k | 45k–120k |
| 角色贴图尺寸 | 512–1024 px | 1024–2048 px | 2048–4096 px |
| 单骨骼顶点最大影响 | ≤ 4 骨 | ≤ 4 骨 | ≤ 4 骨 |
| 实时投射阴影主光源 | 1 盏 | 1–2 盏 | 2–4 盏 |

> 具体数值以目标设备实测为准，最重要的是**写下基线并防止回归**。

## 2. 高发卡顿根因排查

1. **Draw Calls 过高**：相同材质的静态树木/岩石/草地未实例化（Instancing）或未合并网格；动态对象每帧重建几何体。
2. **首次交互掉帧 / Hitch**：着色器未预热（shader warm-up）、大图首次上传 GPU、音频首次解码。
3. **阴影闪烁或开销爆炸**：动态阴影距离过大、级联太多、相机轻微移动时阴影贴图纹素未对齐（texel snapping）。
4. **透明层过绘（Overdraw）**：大面积叠加半透明雾片、粒子、树叶和毛发；在手机和集显上尤为致命。
5. **物理与骨骼开销**：大量远景生物仍跑高频骨骼更新、IK 或刚体碰撞；对屏幕外/远距单位降频或冻结更新。
6. **内存与标签页崩溃**：WebGL/移动端释放不再使用的贴图与 CPU 副本，控制并发纹理解码与总显存。

## 3. 跨引擎快速测量入口
- **Godot**：Monitor（FPS / Process / Physics / Draw Calls / VRAM）+ Profiler
- **Unity**：Profiler + Frame Debugger + Memory Profiler
- **Unreal**：`stat unit` / `stat fps` / Unreal Insights / GPU Visualizer
- **Three.js / WebGL**：`renderer.info`（calls / triangles / textures / geometries）+ Chrome Performance 面板
- **Blender**：Statistics 叠加（Verts / Faces / Tris）+ VRAM 监控

## 4. 稳定性基线
- **零未捕获异常**作为发布底线，保留崩溃/报错上下文。
- 区分“加载慢”和“死循环卡死”，避免看门狗误杀正常冷启动。
- **在目标硬件上实测长跑（soak test）**：反复切换场景、重开和触发高负载动作，确认内存和帧时间不持续爬升。
