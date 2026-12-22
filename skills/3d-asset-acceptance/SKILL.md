---
name: 3d-asset-acceptance
description: >
  Universal 3D asset acceptance gate from concept/source through normalization to
  real-engine visual and motion checks. Works for Godot, Unity, Unreal, Three.js/WebGL,
  and Blender across characters, animals, monsters, weapons, props, and environments.
  Use before generating or buying 3D assets, cleaning AI-generated meshes, debugging
  plastic PBR materials, or checking scene readability and value hierarchy.
---

# 3D Asset Acceptance Gate (Universal)

从概念/源资产一路验收到目标引擎实机画面，适用于**人物、动物、怪物、武器、道具与场景地标**。

## 1. 花费/精修前先验证用途

- 先确定正式镜头、主体在屏幕上的占比、交互功能与主要轮廓。
- 用简模或已有资产先跑通最关键动作，再决定做高精/定制模型。
- 重复环境道具优先复用已有合法/CC0 资源，并核对贴图是否内嵌、比例、落地与材质。
- 已有网格存在缺陷时，先判断问题来自**几何、蒙皮、材质还是镜头**。

## 2. 参考图与静姿准备（按体型）

- **人物 / 人形**：全身正面，手臂与躯干分离，A/T 静姿与目标绑定器匹配。
- **四足动物 / 怪物**：保证前后肢、头颈、下颌与尾巴可辨，不互相粘连遮挡。
- **翼类生物**：翅膀展开程度适合绑定，避免羽毛薄片粘连到身体。
- **武器 / 可动道具**：尽量单独生成/建模，方便换挂点、独立飞行或机械运动。
- **通用负空间检查**：重点看环孔、指缝、袖口、腿间和薄片。先做 **1 个试点样本**验证侧背面、关节可用性与引擎效果，再扩批。

## 3. 归一化与清理（保护已有绑定/透明）

- 保留**源版 → 焊接/清理版 → 归一化版 → 游戏版**的对应关系。
- 仅对确认过的**静态、实心、未绑定三角碎片网格**先小范围焊接（weld）再减面；按实际单位选阈值，检查是否误焊手指、薄片或衣层。
- 对于**已蒙皮、带 BlendShape/形变键或依赖透明裁切**的资产，走保护绑定与透明层的定向流程，避免全局覆盖材质为不透明。
- 保留硬边、UV 缝与材质分区。

## 4. 真实引擎材质与场景验收

详细信息见 [engine-material-checks.md](references/engine-material-checks.md)。
- 固定机位与光照，每次只改一个变量调试材质。
- 缩小全景检查**可行走区、交互目标、主体、远景地标**的明暗与色彩层次。
- 检查近景细节 + 一段**连续动态录像**；如果造型还原度很高但依然难懂，转查姿势、时机与镜头（`3d-motion-loop`）。
