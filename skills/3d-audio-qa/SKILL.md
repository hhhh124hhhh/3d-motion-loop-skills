---
name: 3d-audio-qa
description: >
  Universal 3D audio quality assurance and mix checklist for games, interactive apps,
  and animations. Uses an engine-agnostic offline analyzer (ffmpeg + numpy) to detect
  clipping, silence, DC offset, loudness imbalances, and high-frequency harshness without
  needing ears, plus guidance on footsteps, layering, spatial falloff, and repetition.
---

# 3D Audio QA & Mix Check (Universal)

动作自然度的一半来自“听感”。即使暂时无法人工全程试听，也可以先用离线脚本把**削波、静音、偏置、刺耳高频和响度失衡**筛出来，再做最终人耳试听确认。

## 1. 离线音频体检（无需人工试听）

```bash
python "<skill>/scripts/analyze_audio_qa.py" --input captures/current.mp4
# 也支持直接传入 .wav / .ogg / .mp3
python "<skill>/scripts/analyze_audio_qa.py" --input assets/audio/footstep_01.wav --json-out captures/audio_qa.json
```

脚本会报告：
- `peak_dbfs`（接近 `0 dBFS` 代表有爆音风险）
- `rms_dbfs`（整体响度参考）
- `clipped_samples`（满幅削波采样数）
- `dc_offset`（直流偏置）
- `silence_ratio`（静音占比，识别漏音或首尾过长空白）
- `hf_ratio_above_4khz`（4 kHz 以上能量占比，提示潜在刺耳感）

> 仪器检查能拦住硬伤，**不能替代最终人耳试听**（音色是否贴合角色、情绪与材质是否对味）。交付前务必标明“是否经人耳试听”。

## 2. 跨品类 3D 音频质检清单

- **首次交互解锁**：浏览器 / 移动端必须在第一次用户手势后正确解锁 AudioContext，并验证真的出声。
- **动作-声音同步**：脚步、起跳、落地、开关门、碰撞、施法、受击、UI 确认都应与画面接触/触发帧对齐。
- **避免机械重复**：高频音效（脚步、打击、呼吸、金属碰撞）至少准备 3–5 个变体，并做小幅音高/音量随机。
- **分总线与优先级（Buses / Limiter）**：区分 `Master / SFX / Ambience / Music / Voice`，给关键提示或主角反馈留出清晰频段，避免多音效同时叠爆。
- **空间衰减与距离感**：远近声音有合理衰减和声像（panning），远处动作不要盖过贴脸反馈。
- **循环缝隙检查**：环境底噪、风声、引擎声、呼吸循环必须首尾平滑无咔哒声（click/pop）。
- **材质匹配**：草地、石板、木头、金属、水面的脚步与碰撞尽量区分音色。
