# 3D Motion Loop Skills

A **universal, engine-agnostic** set of AI agent skills for building, diagnosing, and polishing **3D characters, animals, creatures, monsters, environments, and articulated props** across **any 3D project** — games, interactive apps, cinematics, or real-time simulations.

Works with **Godot, Unity, Unreal Engine, Three.js / WebGL, Blender**, or any engine that outputs video. Covers **locomotion, idle, traversal, interaction, emotes, flying/swimming, camera work, audio, performance, physics parity, and combat**.

---

## Core Idea: Video-Loop Harness

Prompts only start the work. What actually drives 3D quality to converge is a **closed feedback loop**:

```
Script Harness        Screenshot Harness        Video-Loop Harness
(runs & no errors) → (looks & placement ok) → (moves, sounds, runs & feels right)
```

1. **Define** — What should the viewer understand, and what counts as pass?
2. **Capture** — Record deterministic, comparable continuous video (with audio when applicable).
3. **Inspect** — Analyze motion/audio peaks, extract timestamped contact sheets for peak windows, and watch continuous sequences — never judge motion from stills alone.
4. **Triage** — Isolate the earliest failing layer: geometry → rest pose → skin weights → rig/IK → tracks → scene/collision → timing → audio → performance → camera → identity.
5. **Fix** — Make the smallest root-cause fix.
6. **Retest** — Re-record the exact same action and compare against the baseline.
7. **Blind Review** — Optional fresh-context review with no leading labels or filenames.

---

## Included Skills (7)

| Skill | Purpose |
| :--- | :--- |
| [`skills/3d-motion-loop`](./skills/3d-motion-loop/SKILL.md) | **Core video-loop director.** General motion design, continuous video & audio analysis (`analyze_take.py` with Godot & Blender adapters), peak-window contact sheets (`extract_contact_sheet.py`), Three.js Playwright capture template (`capture_threejs_playwright.mjs`), and blind-review protocol. |
| [`skills/3d-rig-and-deformation`](./skills/3d-rig-and-deformation/SKILL.md) | **Universal rigging & deformation triage.** Layer isolation + archetype checklists for **bipeds, quadrupeds, winged/flying creatures, multi-limb/serpentine bodies, and articulated props**. |
| [`skills/3d-animation-library-audit`](./skills/3d-animation-library-audit/SKILL.md) | **Animation library, track & timeline hygiene.** Skeleton-family manifests, retargeting vs. keyframing, single-owner property rules, unified action timelines, interruption cleanup, plus an optional Godot 4 static auditor. |
| [`skills/3d-asset-acceptance`](./skills/3d-asset-acceptance/SKILL.md) | **End-to-end 3D asset gate.** Purpose validation before spending credits, A/T/quadruped/wing rest-pose prep, mesh normalization, real-engine PBR checks, and four-layer value hierarchy. |
| [`skills/3d-scene-and-physics-audit`](./skills/3d-scene-and-physics-audit/SKILL.md) | **Scene geometry, collision parity & navigation.** Grounding/floating/buried checks, Z-fighting, bidirectional collision parity, clearance sized to largest body, stairs/slopes, camera-inside-solid, and planted-defect self-tests. |
| [`skills/3d-performance-budget`](./skills/3d-performance-budget/SKILL.md) | **Performance budgets & stability.** P95/P99 frame-time tails, draw calls, triangle/texture/bone budgets, shader warm-up, overdraw, whole-tab memory, and soak testing. |
| [`skills/3d-audio-qa`](./skills/3d-audio-qa/SKILL.md) | **Offline audio QA & mix checklist.** Engine-agnostic analyzer (`analyze_audio_qa.py`) checking peak dBFS, RMS, clipping, DC offset, silence ratio, and >4 kHz harshness — plus footsteps, layering, buses, and loop cleanliness. |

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

- **Video & contact sheets** (`analyze_take.py`, `extract_contact_sheet.py`): Python 3, `opencv-python`, `numpy`, `ffmpeg`, `ffprobe`.
  - Analysis mode works on **any** video (`--video path/to/clip.mp4`).
  - Built-in capture adapters: `--engine godot` and `--engine blender`.
- **Three.js / WebGL capture template** (`capture_threejs_playwright.mjs`): Node.js, `playwright`, `ffmpeg`.
- **Audio QA** (`analyze_audio_qa.py`): Python 3, `numpy`, `ffmpeg`.
- **Godot 4 static track audit** (`godot_check_3d_library.gd`): Optional for Godot 4.x projects.

---

## License

[MIT](./LICENSE)
