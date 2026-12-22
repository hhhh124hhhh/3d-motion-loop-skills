---
name: 3d-rig-and-deformation
description: >
  Universal 3D rigging, skinning, and deformation triage across Blender, Godot, Unity,
  Unreal, and WebGL. Diagnoses joint collapse, clipping, weight bleeding, foot sliding,
  IK flips, and rest-pose mismatches for bipeds, quadrupeds, winged/flying creatures,
  monsters, and multi-limb or articulated props before rebinding.
---

# 3D Rig & Deformation Triage (Universal)

先识别：**工作骨架**、**变形骨架**、**静姿（A/T/四足/展翼）**和**目标引擎规范**。
如果任务只是修权重或调动作，优先复用现有骨架；重建骨架会打断原有网格绑定、约束和动作引用。

## 核心原则：先隔离首错层，再动刀

保留原始网格、已绑版本和可回放动作，在**相同机位**下依次对比：

1. **未变形原网格**（检查拓扑、比例、负空间、手指/脚爪/衣袖是否粘连）
2. **绑定静姿**（检查骨轴、父链、缩放、逆绑定矩阵）
3. **单关节孤立旋转**（检查串权重、未归一化权重、关节塌陷）
4. **DCC 内完整动作**（检查 IK 极向量、根位移、重心与次级运动）
5. **目标引擎实机播放**（检查导入映射、骨名、轴向、挂点与缩放）

定位到**第一个出错的状态**再修，不要在引擎里掩盖 Blender 里就错了的静姿，也不要因为单条动作怪就推倒重绑。

## 动作来源选择

- **可复用的走跑/待机**：先用一条短片段做重定向样本验证，确认静姿和轴向匹配。
- **精细手势 / 宽袖遮挡 / 专属武器接触**：优先在目标骨架上关键帧制作或离线 IK 烘焙。
- **自动绑定模型**：保留可靠的骨骼关节，回到原纹理网格上修权重；先修局部问题，再判断是否真的缺少变形自由度。

## 按体型排查与压力测试

详细症状表和 **双足 / 四足 / 翼类 / 多足与触手 / 机械道具** 的压力姿势清单见：
- [archetype-triage.md](references/archetype-triage.md)

最终验收必须包含**目标引擎中的连续运动录像**；压力静帧只能证明对应姿势不穿帮。记录没能测试到的关节。
