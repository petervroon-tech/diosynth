#!/usr/bin/env python3
"""
Bouwt de 18 zuiver gestemde polyfone Synth- & 80s Roland/Akai Akkoordpresets (100% ZONDER piano/EP!)
voor de ASM Diosynth:
- Behoudt uitsluitend de pure polyfone synthesizer- & 80s Roland/Akai presets:
  2 DAW Studio Poly-Synths (DAWPad MajMin C, 80s DAW PolyChd) +
  16 Jaren-'80 Roland & Akai Poly-Synths (Juno-60/106, Jupiter-8, D-50, JX-8P, MKS-80,
  Akai AX60, AX73, AX80, VX90, S900, S1000).
- Verwijdert alle 14 piano / vleugel / Fender Rhodes / EP presets uit Bank F.
- Plaatst de 18 polyfone synths aaneengesloten in Bank F op slots 67..84 (#068 t/m #085)
  en zet slots 85..127 (#086 t/m #128) netjes terug op Init.
- Schrijft ook de losse bank Polyfone_80s_Roland_En_Akai_Synths_18.diobank.
"""
import copy
import gzip
import hashlib
import json
import os
from datetime import datetime, timezone

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANKS_DIR = os.path.join(REPO_DIR, "banks")
BANK_F_PATH = os.path.join(BANKS_DIR, "Bank F - Floyd.diobank")
PACK_18_PATH = os.path.join(BANKS_DIR, "Polyfone_80s_Roland_En_Akai_Synths_18.diobank")

# Remove obsolete piano / 16-pack files from banks/ if present
for old_fn in ("Polyfone_Piano_En_DAW_Akkoorden_16.diobank", "80s_Roland_En_Akai_Poly_Synths_16.diobank"):
    old_p = os.path.join(BANKS_DIR, old_fn)
    if os.path.exists(old_p):
        os.remove(old_p)

with gzip.open(BANK_F_PATH, "rt", encoding="utf-8") as f:
    bank = json.load(f)

# Slot 13 (Brecker Xpander4) as clean base template; Slot 120 as clean Init entry
template_hash = bank["preset_index"][13]["hash"]
template_patch = copy.deepcopy(bank["patches"][template_hash])

init_entry = copy.deepcopy(bank["preset_index"][120])
assert init_entry["name"] == "Init", f"Expected Init at slot 120, got {init_entry['name']}"
init_hash = init_entry["hash"]
init_patch = copy.deepcopy(bank["patches"][init_hash])

# Verify slot 66 (#067 ContraBass FlDr) is untouched right before our polyphonic section
assert bank["preset_index"][66]["name"] == "ContraBass FlDr", "Expected ContraBass FlDr at #067 (slot 66)"

now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def set_mod(part_list, mod_name, **kwargs):
    for item in part_list:
        if item["name"] == mod_name:
            item["parameters"].update({k: str(v) for k, v in kwargs.items()})
            return
    raise KeyError(f"Module {mod_name} not found")


def set_global(patch_dict, mod_name, **kwargs):
    for item in patch_dict["patch"]["global"]:
        if item["name"] == mod_name:
            item["parameters"].update({k: str(v) for k, v in kwargs.items()})
            return
    raise KeyError(f"Global module {mod_name} not found")


def set_mfx(patch_dict, slot_name, fx_type, sub_name, sub_params):
    for item in patch_dict["patch"]["global"]:
        if item["name"] == slot_name:
            item["parameters"]["type"] = str(fx_type)
            if int(fx_type) == 0:
                item["subModules"] = [{"name": "bypass"}]
            else:
                item["subModules"] = [
                    {"name": sub_name, "parameters": {k: str(v) for k, v in sub_params.items()}}
                ]
            return


def set_bypass_ifx(part_list):
    for item in part_list:
        if item["name"] == "insertFxParam":
            item["parameters"] = {"type": "0"}
            item["subModules"] = [{"name": "bypass"}]
            return


def set_reverb(patch_dict, rev_time="4200", pre_delay="38", lo_cut="6.50KHz"):
    for item in patch_dict["patch"]["global"]:
        if item["name"] == "globalReverb":
            item["subModules"] = [
                {
                    "name": "globalReverb",
                    "parameters": {
                        "reverbTime": str(rev_time),
                        "preDelay": str(pre_delay),
                        "hiCutoff": "70Hz",
                        "loCutoff": str(lo_cut),
                    },
                }
            ]
            return


def make_hash(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.md5(raw).hexdigest()


DUAL_CHORUS_MFX2 = (1536, "chorus", {"speed": "0.22Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "64"})
STEREO_DELAY_MFX2 = (1284, "panDelay", {"dlytimeL": "420ms", "dlytimeR": "630ms", "feedback": "34", "dryWet": "64"})

POLY_SYNTH_SPECS = [
    # ==========================================================================
    # DE 2 BEHOUDEN POLYFONE DAW SYNTH-PRESETS (0% PIANO!)
    # ==========================================================================
    {
        "name": "DAWPad MajMin C",
        "split": ("0", "57", "58", "127"),
        "pans": ("-16", "16"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.40Hz", "depth": "24", "feedback": "24", "phase": "-180", "dryWet": "62"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("150", "95"),
        "rev": ("4500", "40", "6.50KHz"),
        "rev_send": "190",
        "p1": {
            "sample": ("Strings", 7, 54, 24, 12),
            "o1": ("Horizon1", "Horizon2", "Off", "1.4", 60, 15, 0),
            "o2": ("TriSaw", "Pulse 2", "Off", "1.3", 58, 19, 2),
            "pwm_lfo": ("0.28Hz", 42),
            "flt": ("LP Ladder24", 26, 12, 22, 80, 44),
            "e1": (2, 48, 30, 42),
            "e2": (3, 62, 50, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Strings", 7, 54, 24, 0),
            "o1": ("Horizon1", "Horizon2", "Off", "1.4", 60, 4, -2),
            "o2": ("TriSaw", "Pulse 2", "Off", "1.3", 58, 7, 2),
            "pwm_lfo": ("0.28Hz", 42),
            "flt": ("LP Ladder24", 26, 12, 22, 80, 44),
            "e1": (2, 48, 30, 42),
            "e2": (3, 62, 50, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },
    {
        "name": "80s DAW PolyChd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("60", "58"),
        "mute_third_jleft": True,
        "mfx1": (1568, "chorus", {"speed": "0.42Hz", "depth": "24", "feedback": "22", "phase": "-180", "dryWet": "64"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("155", "95"),
        "rev": ("4200", "38", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("SyncLav2", "Saw", "Off", "1.3", 56, -12, 0),
            "o2": ("TriSaw", "Pulse 2", "Off", "1.4", 64, 0, -2),
            "pwm_lfo": ("0.35Hz", 48),
            "flt": ("LP Ladder24", 26, 12, 22, 80, 52),
            "e1": (0, 40, 24, 36),
            "e2": (0, 56, 44, 42),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("TriSaw", "Pulse 3", "Off", "1.4", 60, 4, 0),
            "o2": ("Cluster1", "Horizon1", "Off", "1.4", 56, 7, 2),
            "pwm_lfo": ("0.35Hz", 48),
            "flt": ("LP Ladder24", 28, 12, 20, 80, 50),
            "e1": (0, 40, 22, 36),
            "e2": (0, 56, 42, 42),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },

    # ==========================================================================
    # GROEP 1: 6 SLIMME MAJEUR / MINEUR SPLIT 80s ROLAND & AKAI POLY-SYNTHS
    # ==========================================================================
    {
        "name": "Juno106 MajMin",
        "split": ("0", "57", "58", "127"),
        "pans": ("-16", "16"),
        "levels": ("62", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.42Hz", "depth": "28", "feedback": "22", "phase": "-180", "dryWet": "68"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("165", "110"),
        "rev": ("4200", "36", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Pulse 1", "Pulse 3", "Pulse 5", "2.0", 64, 12, 0),
            "o2": ("Saw", "TriSaw", "Off", "1.3", 60, 15, 3),
            "pwm_lfo": ("0.42Hz", 72),
            "flt": ("LP Fat24", 26, 12, 22, 82, 50),
            "e1": (0, 44, 28, 38),
            "e2": (0, 60, 52, 42),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Pulse 1", "Pulse 3", "Pulse 5", "2.0", 64, 0, 0),
            "o2": ("Saw", "TriSaw", "Off", "1.3", 60, 4, -3),
            "pwm_lfo": ("0.42Hz", 72),
            "flt": ("LP Fat24", 26, 12, 22, 82, 50),
            "e1": (0, 44, 28, 38),
            "e2": (0, 60, 52, 42),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "Jupiter8 BrsMM",
        "split": ("0", "57", "58", "127"),
        "pans": ("-14", "14"),
        "levels": ("62", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.32Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "56"}),
        "mfx2": STEREO_DELAY_MFX2,
        "mfx_sends": ("135", "36"),
        "rev": ("4000", "34", "6.50KHz"),
        "rev_send": "180",
        "p1": {
            "sample": ("Brass", 0, 46, 18, 12),
            "o1": ("Saw", "TriSaw", "Off", "1.4", 62, 15, -3),
            "o2": ("TriSaw", "Pulse 2", "Off", "1.3", 62, 19, 3),
            "pwm_lfo": ("0.28Hz", 32),
            "flt": ("LP Fat24", 22, 10, 26, 86, 62),
            "e1": (2, 38, 24, 34),
            "e2": (1, 56, 50, 38),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Brass", 0, 46, 18, 0),
            "o1": ("Saw", "TriSaw", "Off", "1.4", 62, 4, -3),
            "o2": ("TriSaw", "Pulse 2", "Off", "1.3", 62, 7, 3),
            "pwm_lfo": ("0.28Hz", 32),
            "flt": ("LP Fat24", 22, 10, 26, 86, 62),
            "e1": (2, 38, 24, 34),
            "e2": (1, 56, 50, 38),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "RolandD50 MajMn",
        "split": ("0", "57", "58", "127"),
        "pans": ("-16", "16"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "24", "feedback": "18", "phase": "-180", "dryWet": "62"}),
        "mfx2": STEREO_DELAY_MFX2,
        "mfx_sends": ("150", "48"),
        "rev": ("5400", "44", "6.50KHz"),
        "rev_send": "215",
        "p1": {
            "sample": ("Saxophones", 68, 48, 22, 12),
            "o1": ("Klangor 1", "Horizon1", "Off", "1.4", 58, 15, 0),
            "o2": ("Horizon1", "TriSaw", "Off", "1.5", 60, 19, 2),
            "pwm_lfo": ("0.24Hz", 44),
            "flt": ("LP Fat12", 30, 8, 14, 78, 52),
            "e1": (0, 44, 26, 44),
            "e2": (0, 60, 46, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "1", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
        "p2": {
            "sample": ("Saxophones", 68, 48, 22, 0),
            "o1": ("Klangor 1", "Horizon1", "Off", "1.4", 58, 4, -2),
            "o2": ("Horizon1", "TriSaw", "Off", "1.5", 60, 7, 2),
            "pwm_lfo": ("0.24Hz", 44),
            "flt": ("LP Fat12", 30, 8, 14, 78, 52),
            "e1": (0, 44, 26, 44),
            "e2": (0, 60, 46, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "1", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },
    {
        "name": "AkaiAX80 MajMin",
        "split": ("0", "57", "58", "127"),
        "pans": ("-14", "14"),
        "levels": ("62", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.35Hz", "depth": "22", "feedback": "12", "phase": "0", "dryWet": "58"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("145", "90"),
        "rev": ("3900", "34", "6.50KHz"),
        "rev_send": "175",
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Saw", "SquRoo1", "Pulse 2", "1.6", 62, 12, -2),
            "o2": ("SquRoo2", "Saw", "Off", "1.4", 60, 15, 3),
            "pwm_lfo": ("0.35Hz", 48),
            "flt": ("LP Ladder24", 24, 16, 28, 84, 58),
            "e1": (0, 38, 22, 34),
            "e2": (0, 56, 48, 38),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Saw", "SquRoo1", "Pulse 2", "1.6", 62, 0, -2),
            "o2": ("SquRoo2", "Saw", "Off", "1.4", 60, 4, 3),
            "pwm_lfo": ("0.35Hz", 48),
            "flt": ("LP Ladder24", 24, 16, 28, 84, 58),
            "e1": (0, 38, 22, 34),
            "e2": (0, 56, 48, 38),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "AkaiAX60 StrMM",
        "split": ("0", "57", "58", "127"),
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.40Hz", "depth": "26", "feedback": "24", "phase": "-180", "dryWet": "66"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("165", "105"),
        "rev": ("4800", "40", "6.50KHz"),
        "rev_send": "200",
        "p1": {
            "sample": ("Strings", 6, 54, 28, 12),
            "o1": ("TriSaw", "Pulse 3", "Off", "1.5", 60, 15, 0),
            "o2": ("Saw", "Pulse 2", "Off", "1.4", 58, 19, 3),
            "pwm_lfo": ("0.28Hz", 54),
            "flt": ("LP Stein12", 26, 12, 22, 82, 44),
            "e1": (3, 48, 34, 42),
            "e2": (4, 62, 54, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Strings", 6, 54, 28, 0),
            "o1": ("TriSaw", "Pulse 3", "Off", "1.5", 60, 4, -2),
            "o2": ("Saw", "Pulse 2", "Off", "1.4", 58, 7, 3),
            "pwm_lfo": ("0.28Hz", 54),
            "flt": ("LP Stein12", 26, 12, 22, 82, 44),
            "e1": (3, 48, 34, 42),
            "e2": (4, 62, 54, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "JX8P Soundtrack",
        "split": ("0", "57", "58", "127"),
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.30Hz", "depth": "26", "feedback": "20", "phase": "-180", "dryWet": "64"}),
        "mfx2": STEREO_DELAY_MFX2,
        "mfx_sends": ("160", "44"),
        "rev": ("5600", "46", "6.50KHz"),
        "rev_send": "220",
        "p1": {
            "sample": ("Strings", 7, 52, 32, 12),
            "o1": ("Horizon1", "Horizon2", "SyncLav2", "1.5", 60, 15, 0),
            "o2": ("TriSaw", "Resyn 1", "Off", "1.4", 58, 22, 2),
            "pwm_lfo": ("0.24Hz", 60),
            "flt": ("LP Fat24", 24, 12, 18, 84, 48),
            "e1": (8, 54, 38, 48),
            "e2": (6, 64, 56, 50),
            "amp": (44, 32),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Strings", 7, 52, 32, 0),
            "o1": ("Horizon1", "Horizon2", "SyncLav2", "1.5", 60, 7, -2),
            "o2": ("TriSaw", "Resyn 1", "Off", "1.4", 58, 11, 2),
            "pwm_lfo": ("0.24Hz", 60),
            "flt": ("LP Fat24", 24, 12, 18, 84, 48),
            "e1": (8, 54, 38, 48),
            "e2": (6, 64, 56, 50),
            "amp": (44, 32),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },

    # ==========================================================================
    # GROEP 2: 5 UNIVERSELE OPEN "NOOIT-VALS" 80s SYNTH-AKKOORDEN
    # ==========================================================================
    {
        "name": "JP8 Fifth Power",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("62", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "24", "feedback": "20", "phase": "-180", "dryWet": "62"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("155", "95"),
        "rev": ("4500", "38", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Saw", "SquRoo1", "Off", "1.3", 58, -12, 0),
            "o2": ("TriSaw", "Saw", "Off", "1.4", 64, 0, -2),
            "pwm_lfo": ("0.28Hz", 40),
            "flt": ("LP Fat24", 24, 12, 26, 86, 56),
            "e1": (1, 44, 30, 38),
            "e2": (0, 58, 52, 42),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Saw", "Pulse 2", "Off", "1.5", 62, 7, 2),
            "o2": ("Pulse 1", "Pulse 3", "Pulse 5", "2.0", 54, 12, -2),
            "pwm_lfo": ("0.35Hz", 64),
            "flt": ("LP Fat24", 26, 12, 24, 86, 54),
            "e1": (1, 44, 28, 38),
            "e2": (0, 58, 50, 42),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },
    {
        "name": "Juno60 PWM Sus2",
        "split": ("0", "127", "0", "127"),
        "pans": ("-26", "26"),
        "levels": ("62", "58"),
        "mfx1": (1568, "chorus", {"speed": "0.42Hz", "depth": "28", "feedback": "24", "phase": "-180", "dryWet": "68"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("170", "115"),
        "rev": ("4600", "38", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Square", "Pulse 2", "Off", "1.2", 56, -12, 0),
            "o2": ("Pulse 1", "Pulse 3", "Pulse 5", "2.0", 64, 0, 0),
            "pwm_lfo": ("0.42Hz", 78),
            "flt": ("LP Fat24", 26, 10, 20, 82, 52),
            "e1": (0, 42, 26, 38),
            "e2": (0, 58, 50, 44),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Saw", "Pulse 3", "Off", "1.5", 58, 2, -2),
            "o2": ("Pulse 1", "Pulse 3", "Pulse 5", "2.0", 62, 7, 2),
            "pwm_lfo": ("0.35Hz", 74),
            "flt": ("LP Fat24", 28, 10, 18, 82, 50),
            "e1": (0, 42, 26, 38),
            "e2": (0, 58, 48, 44),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },
    {
        "name": "AkaiVX90 4thChd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-22", "22"),
        "levels": ("62", "58"),
        "mfx1": (1546, "chorus", {"speed": "0.30Hz", "depth": "22", "feedback": "10", "phase": "0", "dryWet": "56"}),
        "mfx2": STEREO_DELAY_MFX2,
        "mfx_sends": ("140", "42"),
        "rev": ("3800", "34", "6.50KHz"),
        "rev_send": "175",
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("SquRoo1", "Saw", "Off", "1.4", 56, -12, 0),
            "o2": ("Saw", "Pulse 2", "Off", "1.5", 64, 0, -2),
            "pwm_lfo": ("0.28Hz", 44),
            "flt": ("LP Ladder24", 24, 14, 28, 88, 56),
            "e1": (0, 40, 26, 34),
            "e2": (0, 56, 50, 38),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("TriSaw", "Pulse 3", "Off", "1.4", 60, 5, 2),
            "o2": ("Saw", "Horizon1", "Off", "1.4", 58, 10, -2),
            "pwm_lfo": ("0.35Hz", 44),
            "flt": ("LP Ladder24", 26, 14, 24, 88, 54),
            "e1": (0, 40, 24, 34),
            "e2": (0, 56, 48, 38),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "D50 Digital Sus",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("60", "58"),
        "mfx1": (1568, "chorus", {"speed": "0.34Hz", "depth": "24", "feedback": "18", "phase": "-180", "dryWet": "62"}),
        "mfx2": STEREO_DELAY_MFX2,
        "mfx_sends": ("155", "54"),
        "rev": ("5600", "46", "6.50KHz"),
        "rev_send": "220",
        "p1": {
            "sample": ("Saxophones", 68, 48, 24, 0),
            "o1": ("SyncLav1", "Horizon1", "Off", "1.4", 56, -12, 0),
            "o2": ("Horizon1", "Horizon2", "Off", "1.5", 62, 0, 0),
            "pwm_lfo": ("0.24Hz", 52),
            "flt": ("LP Fat12", 28, 10, 16, 80, 50),
            "e1": (0, 46, 28, 44),
            "e2": (0, 60, 48, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "1", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Cluster1", "Resyn 1", "Off", "1.5", 56, 5, 0),
            "o2": ("Klangor 1", "Horizon2", "Off", "1.6", 60, 7, 2),
            "pwm_lfo": ("0.28Hz", 56),
            "flt": ("LP Fat12", 30, 8, 14, 80, 48),
            "e1": (0, 44, 26, 44),
            "e2": (0, 58, 46, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "1", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },
    {
        "name": "AkaiS1000 Add9",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("60", "58"),
        "mfx1": (1568, "chorus", {"speed": "0.28Hz", "depth": "24", "feedback": "18", "phase": "-180", "dryWet": "60"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("150", "95"),
        "rev": ("5200", "44", "6.50KHz"),
        "rev_send": "210",
        "p1": {
            "sample": ("Strings", 10, 54, 30, 0),
            "o1": ("SyncLav1", "TriSaw", "Off", "1.3", 56, -12, 0),
            "o2": ("Horizon1", "Horizon2", "Off", "1.4", 60, 0, 0),
            "pwm_lfo": ("0.24Hz", 42),
            "flt": ("LP Fat24", 28, 8, 16, 78, 46),
            "e1": (2, 46, 30, 44),
            "e2": (2, 60, 50, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Strings", 7, 48, 30, 0),
            "o1": ("Resyn 1", "TriSaw", "Off", "1.5", 60, 7, 2),
            "o2": ("Horizon2", "Cluster2", "Off", "1.4", 54, 14, 0),
            "pwm_lfo": ("0.28Hz", 44),
            "flt": ("LP Fat24", 30, 8, 16, 78, 44),
            "e1": (2, 46, 28, 44),
            "e2": (2, 60, 48, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },

    # ==========================================================================
    # GROEP 3: 5 VOLLE 80s HIT-AKKOORDEN (MET JOYSTICK <- TERTS-MUTE!)
    # ==========================================================================
    {
        "name": "Jump Poly Brass",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("62", "60"),
        "mute_third_jleft": True,
        "mfx1": (1546, "chorus", {"speed": "0.34Hz", "depth": "22", "feedback": "10", "phase": "0", "dryWet": "54"}),
        "mfx2": STEREO_DELAY_MFX2,
        "mfx_sends": ("135", "38"),
        "rev": ("4200", "36", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "sample": ("Brass", 0, 48, 18, 0),
            "o1": ("Saw", "TriSaw", "Off", "1.3", 58, -12, 0),
            "o2": ("Saw", "Pulse 2", "Off", "1.4", 64, 0, -3),
            "pwm_lfo": ("0.35Hz", 36),
            "flt": ("LP Fat24", 24, 10, 28, 88, 64),
            "e1": (0, 38, 24, 34),
            "e2": (0, 56, 50, 38),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Saw", "TriSaw", "Off", "1.4", 62, 4, 2),
            "o2": ("TriSaw", "Saw", "Off", "1.4", 62, 7, -3),
            "pwm_lfo": ("0.35Hz", 36),
            "flt": ("LP Fat24", 26, 10, 26, 88, 62),
            "e1": (0, 38, 24, 34),
            "e2": (0, 56, 48, 38),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },
    {
        "name": "80s Synthwave m",
        "split": ("0", "127", "0", "127"),
        "pans": ("-26", "26"),
        "levels": ("62", "58"),
        "mute_third_jleft": True,
        "mfx1": (2049, "phaser", {"speed": "0.18Hz", "depth": "34", "feedback": "28", "phase": "90", "dryWet": "48"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("125", "115"),
        "rev": ("5000", "42", "6.50KHz"),
        "rev_send": "205",
        "p1": {
            "sample": ("Strings", 7, 46, 28, 0),
            "o1": ("Saw", "SquRoo1", "Off", "1.4", 58, -12, 0),
            "o2": ("Pulse 1", "Pulse 3", "Pulse 5", "2.0", 62, 7, 2),
            "pwm_lfo": ("0.35Hz", 68),
            "flt": ("LP Ladder24", 24, 14, 24, 84, 50),
            "e1": (3, 48, 32, 44),
            "e2": (3, 60, 52, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("TriSaw", "Pulse 2", "Off", "1.5", 60, 3, -2),
            "o2": ("Horizon1", "Horizon2", "Off", "1.5", 54, 14, 2),
            "pwm_lfo": ("0.28Hz", 58),
            "flt": ("LP Ladder24", 26, 12, 22, 84, 48),
            "e1": (3, 46, 30, 44),
            "e2": (3, 60, 50, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },
    {
        "name": "AkaiS900 OrchHt",
        "split": ("0", "127", "0", "127"),
        "pans": ("-20", "20"),
        "levels": ("62", "60"),
        "mute_third_jleft": True,
        "mfx1": (1546, "chorus", {"speed": "0.30Hz", "depth": "18", "feedback": "0", "phase": "0", "dryWet": "46"}),
        "mfx2": STEREO_DELAY_MFX2,
        "mfx_sends": ("110", "46"),
        "rev": ("4400", "38", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "sample": ("Strings", 6, 62, 16, 0),
            "o1": ("SyncLav2", "Saw", "Off", "1.3", 58, -12, 0),
            "o2": ("Saw", "Cluster1", "Off", "1.5", 62, 0, 0),
            "pwm_lfo": ("0.28Hz", 24),
            "flt": ("LP Fat24", 26, 12, 28, 86, 68),
            "e1": (0, 32, 14, 28),
            "e2": (0, 46, 26, 32),
            "amp": (46, 40),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Brass", 2, 58, 16, 0),
            "o1": ("Saw", "Horizon1", "Off", "1.4", 60, 3, -2),
            "o2": ("TriSaw", "Klangor 1", "Off", "1.3", 60, 7, 2),
            "pwm_lfo": ("0.28Hz", 24),
            "flt": ("LP Fat24", 28, 12, 26, 86, 66),
            "e1": (0, 32, 14, 28),
            "e2": (0, 46, 26, 32),
            "amp": (46, 40),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "4", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "MKS80 SuperJx7",
        "split": ("0", "127", "0", "127"),
        "pans": ("-26", "26"),
        "levels": ("60", "58"),
        "mute_third_jleft": True,
        "mfx1": (1568, "chorus", {"speed": "0.32Hz", "depth": "26", "feedback": "22", "phase": "-180", "dryWet": "64"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("165", "110"),
        "rev": ("5200", "44", "6.50KHz"),
        "rev_send": "210",
        "p1": {
            "sample": ("Strings", 7, 48, 30, 0),
            "o1": ("TriSaw", "Saw", "Off", "1.3", 56, -12, 0),
            "o2": ("Pulse 1", "Pulse 3", "Pulse 5", "2.0", 60, 7, 2),
            "pwm_lfo": ("0.35Hz", 62),
            "flt": ("LP Fat24", 26, 10, 20, 82, 48),
            "e1": (4, 48, 34, 44),
            "e2": (4, 62, 54, 48),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("TriSaw", "Horizon1", "Off", "1.4", 60, 4, -2),
            "o2": ("Horizon2", "Triangle", "Off", "1.5", 56, 11, 2),
            "pwm_lfo": ("0.28Hz", 52),
            "flt": ("LP Fat24", 28, 10, 18, 82, 46),
            "e1": (4, 48, 32, 44),
            "e2": (4, 62, 52, 48),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "4"},
        },
    },
    {
        "name": "AkaiAX73 Analog",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("62", "58"),
        "mute_third_jleft": True,
        "mfx1": (1568, "chorus", {"speed": "0.40Hz", "depth": "24", "feedback": "20", "phase": "-180", "dryWet": "62"}),
        "mfx2": DUAL_CHORUS_MFX2,
        "mfx_sends": ("155", "105"),
        "rev": ("4300", "38", "6.50KHz"),
        "rev_send": "190",
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("SquRoo1", "Saw", "Pulse 2", "1.5", 56, -12, 0),
            "o2": ("Saw", "Pulse 2", "Horizon1", "1.4", 64, 0, -2),
            "pwm_lfo": ("0.35Hz", 54),
            "breath_ws": "28",
            "flt": ("LP Stein12", 24, 14, 26, 86, 54),
            "e1": (1, 42, 26, 36),
            "e2": (1, 58, 50, 42),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Saw", "Pulse 3", "Horizon1", "1.4", 60, 4, 2),
            "o2": ("TriSaw", "Pulse 2", "Horizon2", "1.5", 62, 7, -2),
            "pwm_lfo": ("0.28Hz", 54),
            "breath_ws": "28",
            "flt": ("LP Stein12", 26, 14, 24, 86, 52),
            "e1": (1, 42, 26, 36),
            "e2": (1, 58, 48, 42),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
]


def build_poly_patch(spec):
    p = copy.deepcopy(template_patch)
    name = spec["name"]
    assert len(name) <= 15, f"Name too long: {name}"

    p["metadata"]["name"] = name
    p["metadata"]["category"] = "Chord"
    p["metadata"]["created"] = now_iso
    p["metadata"]["modified"] = now_iso

    p1_lo, p1_hi, p2_lo, p2_hi = spec["split"]
    jleft_func = "ModMatrix" if spec.get("mute_third_jleft") else "Vibrato"

    set_global(
        p,
        "systemParameters",
        englishName=name,
        chineseName=name,
        patchCategory="Chord",
        tuning="440",
        transpose="0",
        octave="0",
        scale="Chromat",
        part1LowNote=p1_lo,
        part1TopNote=p1_hi,
        part2LowNote=p2_lo,
        part2TopNote=p2_hi,
        biteFunc="Off",
        joystickLeftFunc=jleft_func,
        joystickRightFunc="ModMatrix",
    )

    pan1, pan2 = spec["pans"]
    lvl1, lvl2 = spec["levels"]
    s1_mfx, s2_mfx = spec["mfx_sends"]
    set_global(
        p,
        "globalParameters",
        part1Level=lvl1,
        part2Level=lvl2,
        part1Pan=pan1,
        part2Pan=pan2,
        glide="Off",
        glideTime="0",
        mfx1SendLevel=s1_mfx,
        mfx2SendLevel=s2_mfx,
        reverbSendLevel=spec["rev_send"],
        reverbLevel="900",
        dryLevel="1024",
        patchLevel="800",
    )

    set_mfx(p, "masterFx1Param", *spec["mfx1"])
    set_mfx(p, "masterFx2Param", *spec["mfx2"])
    set_reverb(p, *spec["rev"])

    for part_key, cfg in [("part1", spec["p1"]), ("part2", spec["p2"])]:
        plist = p["patch"][part_key]
        set_bypass_ifx(plist)

        set_mod(plist, "osc3", level=0, semitone=0, fineTune=0)
        set_mod(plist, "noise", level=0, pan=0)
        set_mod(plist, "breathnoise", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "others", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "keyoff", sampleBank="Mute", samplePc=0, level=0)

        sb, pc, slev, srel, ssemi = cfg["sample"]
        set_mod(plist, "sample", sampleBank=sb, samplePc=pc, level=slev, samplerelease=srel, semi=ssemi)
        set_mod(plist, "sampleEnv", legatoMode=0, ampenvAtk=0, ampenvHold=127)

        bws = cfg.get("breath_ws", "14")
        w1a, w1b, w1c, ws1, l1, s1, f1 = cfg["o1"]
        set_mod(
            plist,
            "osc1",
            wav1=w1a,
            wav2=w1b,
            wav3=w1c,
            wavescan=ws1,
            breathTowavescan=bws,
            level=l1,
            semitone=s1,
            fineTune=f1,
        )

        w2a, w2b, w2c, ws2, l2, s2, f2 = cfg["o2"]
        set_mod(
            plist,
            "osc2",
            wav1=w2a,
            wav2=w2b,
            wav3=w2c,
            wavescan=ws2,
            breathTowavescan=bws,
            level=l2,
            semitone=s2,
            fineTune=f2,
        )

        lfo_spd, pwm_depth = cfg["pwm_lfo"]
        set_mod(plist, "lfo1", type="SINE", speed=lfo_spd, trigsync="Free", gain=64, bpmSync=0, mode="LFO")

        ftype, cut, res, drv, bcut, env1_amt = cfg["flt"]
        set_mod(
            plist,
            "filter",
            filterType=ftype,
            cutoff=cut,
            resonance=res,
            drive=drv,
            breathTocutoff=bcut,
            env1Amt=env1_amt,
            keytrack=100,
        )

        a1, d1, sus1, r1 = cfg["e1"]
        set_mod(plist, "env1", attack=a1, decay=d1, sustain=sus1, release=r1, legato=0)

        a2, d2, sus2, r2 = cfg["e2"]
        set_mod(plist, "env2", attack=a2, decay=d2, sustain=sus2, release=r2, legato=0)

        slev_amp, init_amp = cfg["amp"]
        set_mod(plist, "amp", synthLevel=slev_amp, ampInitLevel=init_amp)
        set_mod(plist, "eq", **cfg["eq"])

        set_mod(plist, "mod1", source="Breath", destination="Synth Level", depth=26)
        set_mod(plist, "mod2", source="LFO1", destination="OSC1 Wavescan", depth=pwm_depth)
        set_mod(plist, "mod3", source="Joystick ->", destination="Filter Cutoff", depth=40)
        if part_key == "part2" and spec.get("mute_third_jleft"):
            set_mod(plist, "mod4", source="Joystick <-", destination="OSC1 Level", depth=-256)
        else:
            set_mod(plist, "mod4", source="LFO1", destination="OSC2 Wavescan", depth=max(20, pwm_depth // 2))

    return p


# 1. Reset slots 67..127 (#068..#128) cleanly to Init first (removes all 14 piano presets!)
bank["patches"][init_hash] = init_patch
for slot in range(67, 128):
    e = copy.deepcopy(init_entry)
    e["slot"] = slot
    bank["preset_index"][slot] = e

# 2. Place all 18 pure polyphonic synth presets into slots 67..84 (#068..#085)
start_slot = 67
built_synths = []
bank["metadata"]["modified"] = now_iso

for i, spec in enumerate(POLY_SYNTH_SPECS):
    slot = start_slot + i
    p_obj = build_poly_patch(spec)
    h = make_hash(p_obj)
    bank["patches"][h] = p_obj
    entry = {
        "slot": slot,
        "hash": h,
        "name": spec["name"],
        "category": "Chord",
        "isEmpty": False,
    }
    bank["preset_index"][slot] = entry
    built_synths.append((entry, p_obj))

# 3. Garbage-collect all unreferenced piano patch hashes from bank["patches"]
used_hashes = {e["hash"] for e in bank["preset_index"]}
bank["patches"] = {h: v for h, v in bank["patches"].items() if h in used_hashes}

with gzip.open(BANK_F_PATH, "wt", encoding="utf-8") as f:
    json.dump(bank, f, indent=4)

# 4. Build standalone 18-patch Polyfone 80s Roland & Akai Synths pack
pack = {
    "version": 1,
    "metadata": {
        "name": "Polyfone 80s Roland Akai Synths",
        "isFactory": False,
        "modified": now_iso,
        "created": now_iso,
    },
    "preset_index": [],
    "patches": {init_hash: init_patch},
}
for idx, (entry, patch_obj) in enumerate(built_synths):
    e = copy.deepcopy(entry)
    e["slot"] = idx
    pack["preset_index"].append(e)
    pack["patches"][e["hash"]] = patch_obj

for idx in range(len(built_synths), 128):
    e = copy.deepcopy(init_entry)
    e["slot"] = idx
    pack["preset_index"].append(e)

with gzip.open(PACK_18_PATH, "wt", encoding="utf-8") as f:
    json.dump(pack, f, indent=4)

print(
    f"Removed all piano presets! Placed {len(built_synths)} pure Polyphonic 80s & DAW Synth patches "
    f"into Bank F (slots 67-84 / #068-#085) and Polyfone_80s_Roland_En_Akai_Synths_18.diobank!"
)
