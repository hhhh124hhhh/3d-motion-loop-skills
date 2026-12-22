# 3D Motion Loop Skills

A **universal, engine-agnostic** set of AI agent skills for building, diagnosing, and polishing **3D characters, animals, creatures, monsters, and articulated props** across **any 3D project** — games, interactive apps, cinematics, or real-time simulations.

Works with **Godot, Unity, Unreal Engine, Three.js / WebGL, Blender**, or any engine that outputs video. Covers **locomotion, idle, traversal, interaction, emotes, flying/swimming, camera work, and combat**.

---

## Core Idea: Video-Loop Harness

Prompts only start the work. What actually drives 3D quality to converge is a **closed feedback loop**:

```
Script Harness        Screenshot Harness        Video-Loop Harness
(runs & no errors) → (looks & placement ok) → (moves, reads & feels right)
```

1. **Define** — What should the viewer understand, and what counts as pass?
2. **Capture** — Record deterministic, comparable continuous video (with audio when applicable).
3. **Inspect** — Analyze frame motion peaks, audio peaks, and watch continuous sequences — never judge motion from stills alone.
4. **Triage** — Isolate the earliest failing layer: geometry → rest pose → skin weights → rig/IK → tracks → timing → camera → identity.
5. **Fix** — Make the smallest root-cause fix.
6. **Retest** — Re-record the exact same action and compare against the baseline.
7. **Blind Review** — Optional fresh-context review with no leading labels or filenames.

---

## Included Skills

| Skill | Purpose |
| :--- | :--- |
| [`skills/3d-motion-loop`](./skills/3d-motion-loop/SKILL.md) | **Core video-loop director.** General motion design, continuous video & audio analysis (`analyze_take.py`), root-cause triage, and blind-review protocol. |
| [`skills/3d-rig-and-deformation`](./skills/3d-rig-and-deformation/SKILL.md) | **Universal rigging & deformation triage.** Layer isolation + archetype checklists for **bipeds, quadrupeds, winged/flying creatures, and multi-limb / articulated props**. |
| [`skills/3d-animation-library-audit`](./skills/3d-animation-library-audit/SKILL.md) | **Animation library, track & timeline hygiene.** Skeleton-family manifests, retargeting vs. keyframing, single-owner property rules, unified action timelines, interruption cleanup, plus an optional Godot 4 static auditor. |
| [`skills/3d-asset-acceptance`](./skills/3d-asset-acceptance/SKILL.md) | **End-to-end 3D asset gate.** Purpose validation before spending credits, A/T/quadruped/wing rest-pose prep, mesh normalization, real-engine PBR checks, and silhouette/value hierarchy. |

---

## Installation

Copy any or all folders inside `skills/` into your agent's skills directory:

- **Codex**: `~/.codex/skills/`
- **Shared / Agents / Antigravity**: `~/.agents/skills/`
- **Claude Code / Cursor**: copy to your configured skills folder

Example (PowerShell):

```powershell
Copy-Item -Recurse .\skills\* "$HOME\.agents\skills\"
```

Example (macOS / Linux):

```bash
cp -r skills/* ~/.agents/skills/
```

---

## Tools & Requirements

- `skills/3d-motion-loop/scripts/analyze_take.py`: Python 3, `opencv-python`, `numpy`, `ffmpeg`, `ffprobe`.
  - Works on **any** video file (`--video path/to/clip.mp4 [--before path/to/prev.mp4]`), independent of engine.
  - Also includes an optional Godot deterministic recording adapter (`--engine godot --scene res://...`).
- `skills/3d-animation-library-audit/scripts/godot_check_3d_library.gd`: Optional offline static track checker for **Godot 4.x** projects.

---

## License

[MIT](./LICENSE)
