#!/usr/bin/env python3
"""Synchroniseert alle .diobank bestanden tussen deze repo (banks/) en ASM Diosynth Manager."""
import os
import shutil

REPO_BANKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "banks")
USER_DIR = os.path.expanduser("~/Documents/ASM/Diosynth/Patch/User")

if __name__ == "__main__":
    os.makedirs(USER_DIR, exist_ok=True)
    for fn in sorted(os.listdir(REPO_BANKS)):
        if fn.endswith(".diobank"):
            src = os.path.join(REPO_BANKS, fn)
            dst = os.path.join(USER_DIR, fn)
            shutil.copy2(src, dst)
            print(f"✓ Gesynchroniseerd naar Diosynth Manager: {fn}")
