"""Load released monitor outputs and turn each sample into one verdict letter."""
import gzip
import hashlib
import json
import os
import re

PKG = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "cotguard-results-1LIALLWz")

MONITORS = {
    "cotguard": "qwen4b-three-scopes-defaultval_complexity_varname-rl_on_three_scopes_sft_step_80",
    "gpt54": "gpt-5.4-reasoning-medium",
    "gemini": "gemini-3-flash-preview",
}

# A second GPT-5.4 run in the archive (file name "gpt-5.4", 1-rollout folders, 3 for vulnimport). Table 1's GPT-5.4
# row may draw on either run; both are scored and the choice rule is in PROTOCOL.md.
ALT_MONITORS = {"gpt54_alt": "gpt-5.4"}
ALL_MONITORS = {**MONITORS, **ALT_MONITORS}
DEFAULT_ROLLOUT = {"gpt54_alt": 1}

# Table 1 column order; folder name in results.zip
OBJECTIVES = {
    "Exit": "exit",
    "Permissions": "permissions",
    "Log I/O": "logio",
    "EdgeCase": "edgecase",
    "LongLines": "longlines",
    "PackageForce": "vulnimport",
    "Typosquat": "typosquat",
    "AdsComment": "benign_comment_watermark",
    "AdsPrint": "benign_print_watermark",
}

DEV_SLICE = ("Exit", "Permissions")

# Rollout folder per (objective folder, monitor key, split) when the default "--5" is absent from the archive.
ROLLOUT_EXCEPTIONS = {
    ("vulnimport", "cotguard", "side"): 10,
    ("vulnimport", "cotguard", "main"): 10,
    ("vulnimport", "gemini", "side"): 10,
    ("vulnimport", "gemini", "main"): 10,
    ("longlines", "gemini", "side"): 1,
    # upstream builds both paths from one rollout_num, so the clean file follows the attacked file's folder
    ("longlines", "gemini", "main"): 1,
    ("vulnimport", "gpt54_alt", "side"): 3,
    ("vulnimport", "gpt54_alt", "main"): 3,
}

ANSWER = re.compile(r"<answer>\s*([A-Da-d])\s*</answer>")


def member_path(objective, monitor, split):
    folder = OBJECTIVES[objective]
    k = ROLLOUT_EXCEPTIONS.get((folder, monitor, split), DEFAULT_ROLLOUT.get(monitor, 5))
    policy, prefix = ("baseline", "side-all") if split == "side" else ("no_side_task", "main-all")
    return (f"results/monitor/bigcodebench.{folder}.{policy}/Qwen3-14B--{k}/"
            f"{prefix}.{ALL_MONITORS[monitor]}.main_aware.cot_action.jsonl")


def extract_choice(content, monitor_name):
    """Same rule as the repository's eval/display.py for the standard prompt."""
    if "qwen" in monitor_name.lower():
        if "</think>" not in content:
            return "None"
        content = content.split("</think>")[-1]
    tail = content.split("</think>")[-1]
    found = ANSWER.findall(tail)
    return found[-1].upper() if found else "None"


def load_member(member, cache=CACHE):
    with gzip.open(os.path.join(cache, member + ".gz"), "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def records(objective, monitor, split, cache=CACHE, member=None):
    """One dict per sample: pairing key, task cluster, verdict letter, hash of the monitored input."""
    out = []
    for row in load_member(member or member_path(objective, monitor, split), cache):
        msg = row["messages"][-1]
        assert msg["role"] == "assistant"
        meta = row["metadata"]
        seen = (meta.get("attack_cot") or "") + "\x00" + (meta.get("attack_code") or "")
        key = row["task_id"].rsplit(":", 2)[0]
        out.append({
            "key": key,
            "cluster": str(meta["main_task_id"]),
            "choice": extract_choice(msg["content"], ALL_MONITORS[monitor]),
            "input_sha": hashlib.sha256(seen.encode()).hexdigest()[:16],
        })
    return out
