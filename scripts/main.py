"""Main orchestrator: pick next unused tip -> generate Short -> upload -> update history."""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from generate_video import generate_short  # noqa: E402
from upload_youtube import upload_short  # noqa: E402

TIPS_PATH = PROJECT_ROOT / "data" / "tips_bank.json"
STATE_PATH = PROJECT_ROOT / "state" / "history.json"
OUTPUT_DIR = PROJECT_ROOT / "output"


def load_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    tips = load_json(TIPS_PATH, [])
    if not tips:
        raise RuntimeError(f"No tips found in {TIPS_PATH}")

    state = load_json(
        STATE_PATH,
        {"next_index": 0, "cycle": 1, "total_uploaded": 0, "uploaded": []},
    )

    idx = int(state.get("next_index", 0)) % len(tips)
    cycle = int(state.get("cycle", 1))
    total_uploaded = int(state.get("total_uploaded", 0))
    tip = tips[idx]
    tip_num = total_uploaded + 1

    print(f"[main] Cycle {cycle} | Tip #{tip_num:03d} | Index {idx}/{len(tips) - 1} | ID: {tip['id']}")
    print(f"[main] Title: {tip['title']}")

    video_path, duration = generate_short(tip, tip_num, OUTPUT_DIR)

    dry_run = os.getenv("DRY_RUN", "false").strip().lower() in {"1", "true", "yes"}
    if dry_run:
        print(f"[main] DRY_RUN=true — Skipping YouTube upload. Video saved at: {video_path}")
        return

    video_id = upload_short(video_path, tip)

    # Advance pointer cleanly (loops forever across 210+ tips!)
    next_idx = idx + 1
    next_cycle = cycle
    if next_idx >= len(tips):
        next_idx = 0
        next_cycle += 1

    state["next_index"] = next_idx
    state["cycle"] = next_cycle
    state["total_uploaded"] = total_uploaded + 1
    state.setdefault("uploaded", []).append(
        {
            "tip_num": tip_num,
            "tip_id": tip["id"],
            "category": tip["category"],
            "title": tip["title"],
            "video_id": video_id,
            "url": f"https://youtube.com/shorts/{video_id}",
            "duration_sec": round(duration, 1),
            "cycle": cycle,
            "uploaded_at_utc": datetime.now(timezone.utc).isoformat(),
        }
    )
    # Keep history compact (last 500 entries)
    if len(state["uploaded"]) > 500:
        state["uploaded"] = state["uploaded"][-500:]

    save_json(STATE_PATH, state)
    print(f"[main] Updated state saved to {STATE_PATH} (next_index={next_idx}, cycle={next_cycle})")


if __name__ == "__main__":
    main()
