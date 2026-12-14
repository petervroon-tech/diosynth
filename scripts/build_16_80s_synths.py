#!/usr/bin/env python3
"""
Bouwt 18 puur harmonische, warme MAJEUR 80s Roland, Akai & Studio Poly-Synth presets
voor de ASM Diosynth ("alleen majeur en mooi, geen ge-experimenteer"):
- 100% Puur Majeur Drieklank (Grondtoon 0, Zoete Grote Terts +4 [-4c], Reine Kwint +7 [+2c] + -12/+12 octaaf)
  over het VOLLEDIGE bereik (0..127) — GEEN splits, GEEN mineur, GEEN kwarten/sus/7th spanningen!
- Uitsluitend warme, klassieke analoge golfvormen (Saw, TriSaw, Pulse 1/2/3, Square, Triangle, Sine, Horizon1)
  en bewezen zachte ensemble-samples (Lush Strings, String Ensemble, Choir Oohs, Warm Brass) — GEEN metalige
  of experimentele wavetables (0% Klangor, 0% Cluster, 0% SquRoo, 0% SyncLav).
- Natuurlijke, vloeiende blaasrespons zoals 'Shine On Pad' (ampInitLevel=0, sustain=64, geen wegvallende decay,
  geen botsende delay-echo's tussen akkoorden, dubbele Roland BBD / Dimension-D stereo chorus).
- 100% valsheid-vrij: biteFunc="Off", glide="Off", osc3.level="0".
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

with gzip.open(BANK_F_PATH, "rt", encoding="utf-8") as f:
    bank = json.load(f)

# Use Slot 13 as clean base structure; Slot 120 as clean Init entry
template_hash = bank["preset_index"][13]["hash"]
template_patch = copy.deepcopy(bank["patches"][template_hash])

init_entry = copy.deepcopy(bank["preset_index"][120])
assert init_entry["name"] == "Init", f"Expected Init at slot 120, got {init_entry['name']}"
init_hash = init_entry["hash"]
init_patch = copy.deepcopy(bank["patches"][init_hash])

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


def set_reverb(patch_dict, rev_time="4200", pre_delay="42", lo_cut="6.50KHz"):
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


# Roland Dimension-D / Juno BBD Stereo Chorus op MFX2 (0% botsende delay-echo's!)
DIMENSION_D_MFX2 = (1536, "chorus", {"speed": "0.22Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "64"})
WARM_EQ_LOW = {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "2"}
WARM_EQ_TOP = {"lowFreq": "102Hz", "lowGain": "1", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"}

# ELKE preset heeft:
# - Volledig bereik 0..127 (geen split!)
# - Uitsluitend pure MAJEUR-intervallen: -12 (warme sub-grondtoon), 0 (grondtoon), +4 (zuivere grote terts, -4c),
#   +7 (reine kwint, +2c), of +12 (zacht boven-octaaf).
MAJOR_80S_SPECS = [
    {
        "name": "Juno106 Maj Pad",
        "pans": ("-16", "16"),
        "levels": ("62", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "28", "feedback": "18", "phase": "-180", "dryWet": "64"}),
        "mfx_sends": ("155", "110"),
        "rev": ("4200", "40", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "sample": ("Mute", 0, 0),
            "o1": ("Pulse 2", "Off", "1.0", 48, -12, 0),   # Juno sub-octaaf (-12)
            "o2": ("TriSaw", "Saw", "1.2", 64, 0, -2),     # Warme Juno DCO grondtoon (0)
            "flt": ("LP Fat24", 30, 10, 26, 88, 0),
            "atk_rel": (4, 38),
            "synth_lvl": 52,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Pulse 1", "Pulse 2", "1.4", 60, 4, -4),  # Zoete grote terts (+4)
            "o2": ("TriSaw", "Saw", "1.2", 62, 7, 2),        # Reine kwint (+7)
            "flt": ("LP Fat24", 32, 10, 24, 88, 0),
            "atk_rel": (4, 38),
            "synth_lvl": 50,
            "pwm": ("0.35Hz", 28),
        },
    },
    {
        "name": "Juno60 Warm Maj",
        "pans": ("-18", "18"),
        "levels": ("62", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.40Hz", "depth": "30", "feedback": "20", "phase": "-180", "dryWet": "66"}),
        "mfx_sends": ("165", "115"),
        "rev": ("4400", "42", "6.50KHz"),
        "rev_send": "190",
        "p1": {
            "sample": ("Mute", 0, 0),
            "o1": ("Square", "Off", "1.0", 46, -12, 0),      # Klassieke Juno-60 Square Sub (-12)
            "o2": ("Pulse 1", "Pulse 2", "1.4", 64, 0, 0),   # Romige PWM grondtoon (0)
            "flt": ("LP Fat12", 32, 10, 28, 86, 0),
            "atk_rel": (3, 40),
            "synth_lvl": 52,
            "pwm": ("0.28Hz", 30),
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Saw", "Off", "1.0", 60, 4, -4),          # Grote terts (+4)
            "o2": ("Pulse 2", "Pulse 3", "1.3", 62, 7, 2),   # Reine kwint (+7)
            "flt": ("LP Fat12", 34, 10, 26, 86, 0),
            "atk_rel": (3, 40),
            "synth_lvl": 50,
            "pwm": ("0.35Hz", 26),
        },
    },
    {
        "name": "Jupiter8 MajPad",
        "pans": ("-18", "18"),
        "levels": ("62", "60"),
        "mfx1": (1546, "chorus", {"speed": "0.28Hz", "depth": "24", "feedback": "0", "phase": "0", "dryWet": "58"}),
        "mfx_sends": ("145", "105"),
        "rev": ("4600", "44", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "sample": ("Mute", 0, 0),
            "o1": ("Saw", "Off", "1.0", 50, -12, -2),        # Jupiter-8 VCO bas (-12)
            "o2": ("Saw", "TriSaw", "1.3", 64, 0, 2),        # Jupiter-8 VCO grondtoon (0)
            "flt": ("LP Fat24", 28, 12, 30, 88, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 52,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Saw", "TriSaw", "1.3", 60, 4, -4),       # Grote terts (+4)
            "o2": ("Saw", "Off", "1.0", 62, 7, 2),           # Reine kwint (+7)
            "flt": ("LP Fat24", 30, 12, 28, 88, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 50,
        },
    },
    {
        "name": "Jupiter8 MajBrs",
        "pans": ("-16", "16"),
        "levels": ("62", "60"),
        "mfx1": (1546, "chorus", {"speed": "0.30Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "54"}),
        "mfx_sends": ("135", "95"),
        "rev": ("3800", "36", "6.50KHz"),
        "rev_send": "175",
        "p1": {
            "sample": ("Brass", 0, 44),                      # Warme koperlaag op grondtoon (0)
            "o1": ("Saw", "Off", "1.0", 48, -12, 0),         # Analoge brass-bas (-12)
            "o2": ("Saw", "Off", "1.0", 64, 0, -3),          # Grondtoon Saw (0)
            "flt": ("LP Fat24", 28, 10, 32, 90, 14),
            "atk_rel": (2, 34),
            "synth_lvl": 52,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Saw", "Off", "1.0", 60, 4, -4),          # Grote terts (+4)
            "o2": ("TriSaw", "Off", "1.0", 62, 7, 2),        # Reine kwint (+7)
            "flt": ("LP Fat24", 30, 10, 30, 90, 14),
            "atk_rel": (2, 34),
            "synth_lvl": 52,
        },
    },
    {
        "name": "JX8P Warm Maj",
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.30Hz", "depth": "26", "feedback": "16", "phase": "-180", "dryWet": "62"}),
        "mfx_sends": ("155", "110"),
        "rev": ("4800", "45", "6.50KHz"),
        "rev_send": "205",
        "p1": {
            "sample": ("Strings", 7, 54),                    # Lush Strings op grondtoon (0)
            "o1": ("Triangle", "Off", "1.0", 48, -12, 0),    # Fluweelzachte sub (-12)
            "o2": ("Horizon1", "Off", "1.0", 62, 0, -2),     # Warme JX DCO grondtoon (0)
            "flt": ("LP Fat24", 30, 10, 22, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 46,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Horizon1", "Off", "1.0", 58, 4, -4),     # Grote terts (+4)
            "o2": ("TriSaw", "Off", "1.0", 60, 7, 2),        # Reine kwint (+7)
            "flt": ("LP Fat24", 32, 10, 22, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 50,
        },
    },
    {
        "name": "SuperJX10 Maj",
        "pans": ("-20", "20"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.28Hz", "depth": "26", "feedback": "18", "phase": "-180", "dryWet": "64"}),
        "mfx_sends": ("160", "115"),
        "rev": ("5000", "46", "6.50KHz"),
        "rev_send": "210",
        "p1": {
            "sample": ("Strings", 6, 52),                    # String Ensemble op grondtoon (0)
            "o1": ("TriSaw", "Off", "1.0", 64, 0, -2),       # Grondtoon (0)
            "o2": ("Triangle", "Off", "1.0", 48, 12, 0),     # Zachte +12 octaaf-glans
            "flt": ("LP Fat12", 32, 10, 24, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 46,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Saw", "TriSaw", "1.3", 58, 4, -4),       # Grote terts (+4)
            "o2": ("Horizon1", "Off", "1.0", 62, 7, 2),      # Reine kwint (+7)
            "flt": ("LP Fat12", 34, 10, 24, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 50,
        },
    },
    {
        "name": "RolandD50 MajPd",
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.32Hz", "depth": "24", "feedback": "16", "phase": "-180", "dryWet": "62"}),
        "mfx_sends": ("155", "110"),
        "rev": ("5200", "48", "6.50KHz"),
        "rev_send": "215",
        "p1": {
            "sample": ("Strings", 10, 52),                   # D-50 warme Choir Oohs grondtoon (0)
            "o1": ("Sine", "Off", "1.0", 48, -12, 0),        # Zuivere sub-fundament (-12)
            "o2": ("Horizon1", "Off", "1.0", 62, 0, 0),      # Warme LA-synth grondtoon (0)
            "flt": ("LP Fat12", 34, 8, 20, 84, 0),
            "atk_rel": (8, 46),
            "synth_lvl": 46,
        },
        "p2": {
            "sample": ("Strings", 7, 46),                    # Zachte Lush Strings op grondtoon (0)
            "o1": ("TriSaw", "Off", "1.0", 58, 4, -4),       # Grote terts (+4)
            "o2": ("Horizon1", "Off", "1.0", 60, 7, 2),      # Reine kwint (+7)
            "flt": ("LP Fat12", 34, 8, 20, 84, 0),
            "atk_rel": (8, 46),
            "synth_lvl": 48,
        },
    },
    {
        "name": "MKS80 SuperMaj",
        "pans": ("-18", "18"),
        "levels": ("62", "60"),
        "mfx1": (1546, "chorus", {"speed": "0.26Hz", "depth": "24", "feedback": "0", "phase": "0", "dryWet": "58"}),
        "mfx_sends": ("145", "105"),
        "rev": ("4500", "42", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "sample": ("Mute", 0, 0),
            "o1": ("TriSaw", "Off", "1.0", 50, -12, 0),      # MKS-80 VCO bas (-12)
            "o2": ("Saw", "Pulse 2", "1.3", 64, 0, -2),      # MKS-80 VCO grondtoon (0)
            "flt": ("LP Fat24", 30, 12, 28, 88, 0),
            "atk_rel": (6, 42),
            "synth_lvl": 52,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("TriSaw", "Off", "1.0", 60, 4, -4),       # Grote terts (+4)
            "o2": ("Pulse 1", "Pulse 2", "1.3", 62, 7, 2),   # Reine kwint (+7)
            "flt": ("LP Fat24", 32, 12, 26, 88, 0),
            "atk_rel": (6, 42),
            "synth_lvl": 50,
            "pwm": ("0.28Hz", 24),
        },
    },
    {
        "name": "VP330 Choir Maj",
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.34Hz", "depth": "28", "feedback": "20", "phase": "-180", "dryWet": "66"}),
        "mfx_sends": ("165", "115"),
        "rev": ("5000", "46", "6.50KHz"),
        "rev_send": "210",
        "p1": {
            "sample": ("Strings", 10, 58),                   # Roland VP-330 Human Choir Oohs (0)
            "o1": ("Triangle", "Off", "1.0", 48, -12, 0),    # Warme bas (-12)
            "o2": ("TriSaw", "Off", "1.0", 58, 0, 0),        # Ensemble grondtoon (0)
            "flt": ("LP Fat12", 32, 8, 20, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 44,
        },
        "p2": {
            "sample": ("Strings", 6, 50),                    # VP-330 String Ensemble laag (0)
            "o1": ("TriSaw", "Off", "1.0", 58, 4, -4),       # Grote terts (+4)
            "o2": ("Saw", "Off", "1.0", 60, 7, 2),           # Reine kwint (+7)
            "flt": ("LP Fat12", 34, 8, 20, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 46,
        },
    },
    {
        "name": "AkaiAX80 MajSyn",
        "pans": ("-16", "16"),
        "levels": ("62", "60"),
        "mfx1": (1546, "chorus", {"speed": "0.32Hz", "depth": "22", "feedback": "10", "phase": "0", "dryWet": "56"}),
        "mfx_sends": ("140", "100"),
        "rev": ("4000", "38", "6.50KHz"),
        "rev_send": "180",
        "p1": {
            "sample": ("Mute", 0, 0),
            "o1": ("Square", "Off", "1.0", 46, -12, 0),      # AX80 Sub-Square (-12)
            "o2": ("Saw", "Pulse 2", "1.4", 64, 0, -2),      # AX80 VCO grondtoon (0)
            "flt": ("LP Ladder24", 28, 14, 32, 88, 10),
            "atk_rel": (2, 36),
            "synth_lvl": 52,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Saw", "Off", "1.0", 60, 4, -4),          # Grote terts (+4)
            "o2": ("Pulse 2", "Off", "1.0", 62, 7, 2),       # Reine kwint (+7)
            "flt": ("LP Ladder24", 30, 14, 30, 88, 10),
            "atk_rel": (2, 36),
            "synth_lvl": 52,
        },
    },
    {
        "name": "AkaiAX60 MajStr",
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "26", "feedback": "20", "phase": "-180", "dryWet": "64"}),
        "mfx_sends": ("160", "110"),
        "rev": ("4600", "42", "6.50KHz"),
        "rev_send": "200",
        "p1": {
            "sample": ("Strings", 6, 56),                    # Akai S900/AX60 Sampler-Strings (0)
            "o1": ("Triangle", "Off", "1.0", 46, -12, 0),    # Sub-grondtoon (-12)
            "o2": ("TriSaw", "Off", "1.0", 60, 0, -2),       # AX60 VCO grondtoon (0)
            "flt": ("LP Stein12", 30, 10, 24, 86, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 46,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("TriSaw", "Pulse 2", "1.3", 58, 4, -4),   # Grote terts (+4)
            "o2": ("Saw", "Off", "1.0", 60, 7, 2),           # Reine kwint (+7)
            "flt": ("LP Stein12", 32, 10, 22, 86, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 50,
        },
    },
    {
        "name": "AkaiAX73 MajPad",
        "pans": ("-18", "18"),
        "levels": ("62", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.34Hz", "depth": "24", "feedback": "18", "phase": "-180", "dryWet": "62"}),
        "mfx_sends": ("155", "105"),
        "rev": ("4400", "40", "6.50KHz"),
        "rev_send": "190",
        "p1": {
            "sample": ("Mute", 0, 0),
            "o1": ("TriSaw", "Off", "1.0", 48, -12, 0),      # AX73 VCO sub (-12)
            "o2": ("Saw", "Pulse 1", "1.4", 64, 0, -2),      # AX73 VCO grondtoon (0)
            "flt": ("LP Stein12", 30, 12, 26, 88, 0),
            "atk_rel": (5, 40),
            "synth_lvl": 52,
            "pwm": ("0.28Hz", 24),
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Pulse 2", "Saw", "1.3", 60, 4, -4),      # Grote terts (+4)
            "o2": ("TriSaw", "Off", "1.0", 62, 7, 2),        # Reine kwint (+7)
            "flt": ("LP Stein12", 32, 12, 24, 88, 0),
            "atk_rel": (5, 40),
            "synth_lvl": 50,
        },
    },
    {
        "name": "AkaiVX90 MajVCO",
        "pans": ("-16", "16"),
        "levels": ("62", "60"),
        "mfx1": (1546, "chorus", {"speed": "0.28Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "56"}),
        "mfx_sends": ("140", "100"),
        "rev": ("4000", "38", "6.50KHz"),
        "rev_send": "180",
        "p1": {
            "sample": ("Brass", 2, 42),                      # Warme Akai EWI/VX90 koperkern (0)
            "o1": ("Saw", "Off", "1.0", 46, -12, 0),         # VX90 VCO bas (-12)
            "o2": ("TriSaw", "Off", "1.0", 64, 0, -2),       # VX90 VCO grondtoon (0)
            "flt": ("LP Ladder24", 28, 12, 30, 90, 8),
            "atk_rel": (3, 36),
            "synth_lvl": 50,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Saw", "Off", "1.0", 60, 4, -4),          # Grote terts (+4)
            "o2": ("Pulse 2", "Off", "1.0", 62, 7, 2),       # Reine kwint (+7)
            "flt": ("LP Ladder24", 30, 12, 28, 90, 8),
            "atk_rel": (3, 36),
            "synth_lvl": 52,
        },
    },
    {
        "name": "AkaiS900 MajStr",
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.30Hz", "depth": "24", "feedback": "16", "phase": "-180", "dryWet": "60"}),
        "mfx_sends": ("150", "105"),
        "rev": ("4800", "44", "6.50KHz"),
        "rev_send": "205",
        "p1": {
            "sample": ("Strings", 7, 60),                    # S900 Lush Strings Section (0)
            "o1": ("Sine", "Off", "1.0", 46, -12, 0),        # Warme bas (-12)
            "o2": ("TriSaw", "Off", "1.0", 58, 0, 0),        # Grondtoon (0)
            "flt": ("LP Fat24", 32, 8, 22, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 44,
        },
        "p2": {
            "sample": ("Strings", 6, 52),                    # S900 String Ensemble (0)
            "o1": ("Horizon1", "Off", "1.0", 58, 4, -4),     # Grote terts (+4)
            "o2": ("TriSaw", "Off", "1.0", 60, 7, 2),        # Reine kwint (+7)
            "flt": ("LP Fat24", 34, 8, 22, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 48,
        },
    },
    {
        "name": "AkaiS1000 Choir",
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.26Hz", "depth": "24", "feedback": "14", "phase": "-180", "dryWet": "60"}),
        "mfx_sends": ("150", "110"),
        "rev": ("5200", "46", "6.50KHz"),
        "rev_send": "215",
        "p1": {
            "sample": ("Strings", 10, 60),                   # S1000 16-bit Choir Oohs (0)
            "o1": ("Triangle", "Off", "1.0", 48, -12, 0),    # Zachte bas (-12)
            "o2": ("Horizon1", "Off", "1.0", 58, 0, 0),      # Grondtoon (0)
            "flt": ("LP Fat24", 32, 8, 20, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 44,
        },
        "p2": {
            "sample": ("Strings", 7, 48),                    # Lush Strings ondersteuning (0)
            "o1": ("TriSaw", "Off", "1.0", 58, 4, -4),       # Grote terts (+4)
            "o2": ("Triangle", "Off", "1.0", 60, 7, 2),      # Reine kwint (+7)
            "flt": ("LP Fat24", 34, 8, 20, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 48,
        },
    },
    {
        "name": "80s Poly Brass",
        "pans": ("-18", "18"),
        "levels": ("62", "60"),
        "mfx1": (1546, "chorus", {"speed": "0.34Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "54"}),
        "mfx_sends": ("135", "100"),
        "rev": ("4000", "38", "6.50KHz"),
        "rev_send": "180",
        "p1": {
            "sample": ("Brass", 2, 50),                      # Klassieke 80s Brass sectie (0)
            "o1": ("Saw", "Off", "1.0", 48, -12, 0),         # Analoge Saw bas (-12)
            "o2": ("Saw", "Off", "1.0", 64, 0, -3),          # Grondtoon Saw (0)
            "flt": ("LP Fat24", 28, 10, 32, 90, 12),
            "atk_rel": (2, 34),
            "synth_lvl": 50,
        },
        "p2": {
            "sample": ("Brass", 0, 42),                      # Warme Trumpet-glans op grondtoon (0)
            "o1": ("Saw", "Off", "1.0", 60, 4, -4),          # Grote terts (+4)
            "o2": ("TriSaw", "Off", "1.0", 62, 7, 2),        # Reine kwint (+7)
            "flt": ("LP Fat24", 30, 10, 30, 90, 12),
            "atk_rel": (2, 34),
            "synth_lvl": 50,
        },
    },
    {
        "name": "80s Dream Maj",
        "pans": ("-20", "20"),
        "levels": ("60", "60"),
        "mfx1": (2049, "phaser", {"speed": "0.18Hz", "depth": "42", "feedback": "24", "phase": "-180", "dryWet": "50"}),
        "mfx_sends": ("110", "115"),
        "rev": ("5400", "48", "6.50KHz"),
        "rev_send": "215",
        "p1": {
            "sample": ("Strings", 7, 56),                    # Shine-On / Vangelis Lush Strings (0)
            "o1": ("Saw", "TriSaw", "1.3", 62, 0, -3),       # Warme CS-80/Roland Saw grondtoon (0)
            "o2": ("Sine", "Off", "1.0", 48, 12, 0),         # Kristalhelder +12 boven-octaaf
            "flt": ("LP Fat12", 30, 12, 28, 88, 0),
            "atk_rel": (12, 48),
            "synth_lvl": 46,
        },
        "p2": {
            "sample": ("Strings", 6, 48),                    # String Ensemble (0)
            "o1": ("TriSaw", "Off", "1.0", 58, 4, -4),       # Grote terts (+4)
            "o2": ("Saw", "Off", "1.0", 60, 7, 2),           # Reine kwint (+7)
            "flt": ("LP Fat12", 32, 12, 26, 88, 0),
            "atk_rel": (12, 48),
            "synth_lvl": 48,
        },
    },
    {
        "name": "DAW Lush MajPad",
        "pans": ("-18", "18"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.32Hz", "depth": "26", "feedback": "18", "phase": "-180", "dryWet": "62"}),
        "mfx_sends": ("155", "110"),
        "rev": ("4600", "42", "6.50KHz"),
        "rev_send": "200",
        "p1": {
            "sample": ("Strings", 7, 54),                    # Fluweelzachte Studio Strings (0)
            "o1": ("Triangle", "Off", "1.0", 48, -12, 0),    # Sub-octaaf (-12)
            "o2": ("TriSaw", "Horizon1", "1.3", 62, 0, -2),  # Grondtoon (0)
            "flt": ("LP Ladder24", 30, 10, 24, 86, 0),
            "atk_rel": (6, 44),
            "synth_lvl": 48,
        },
        "p2": {
            "sample": ("Mute", 0, 0),
            "o1": ("Horizon1", "Off", "1.0", 58, 4, -4),     # Grote terts (+4)
            "o2": ("TriSaw", "Off", "1.0", 60, 7, 2),        # Reine kwint (+7)
            "flt": ("LP Ladder24", 32, 10, 22, 86, 0),
            "atk_rel": (6, 44),
            "synth_lvl": 50,
        },
    },
]


def build_major_patch(spec):
    p = copy.deepcopy(template_patch)
    name = spec["name"]
    assert len(name) <= 15, f"Name too long: {name}"

    p["metadata"]["name"] = name
    p["metadata"]["category"] = "Chord"
    p["metadata"]["created"] = now_iso
    p["metadata"]["modified"] = now_iso

    # Volledig bereik (0..127) op BEIDE parts -> overal 100% Majeur, nooit onverwachte splits!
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
        part1LowNote="0",
        part1TopNote="127",
        part2LowNote="0",
        part2TopNote="127",
        biteFunc="Off",
        joystickLeftFunc="Vibrato",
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
        mfx1Level="1024",
        mfx2Level="900",
        reverbLevel="860",
        dryLevel="1024",
        patchLevel="780",
    )

    set_mfx(p, "masterFx1Param", *spec["mfx1"])
    set_mfx(p, "masterFx2Param", *DIMENSION_D_MFX2)
    set_reverb(p, *spec["rev"])

    for part_key, cfg, eq_cfg in [
        ("part1", spec["p1"], WARM_EQ_LOW),
        ("part2", spec["p2"], WARM_EQ_TOP),
    ]:
        plist = p["patch"][part_key]
        set_bypass_ifx(plist)

        # Schakel ringmodulatie-growl en alle bijgeluiden 100% uit
        set_mod(plist, "osc3", level=0, semitone=0, fineTune=0)
        set_mod(plist, "noise", level=0, pan=0)
        set_mod(plist, "breathnoise", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "others", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "keyoff", sampleBank="Mute", samplePc=0, level=0)

        sb, pc, slev = cfg["sample"]
        set_mod(plist, "sample", sampleBank=sb, samplePc=pc, level=slev, samplerelease=24, semi=0)
        set_mod(
            plist,
            "sampleEnv",
            legatoMode=0,
            pitchenvHold=64,
            pitchenvAtk=10,
            pitchenvDepth=1,
            ampenvHold=20,
            ampenvAtk=10,
        )

        w1a, w1b, ws1, l1, s1, f1 = cfg["o1"]
        assert s1 in (-12, 0, 4, 7, 12), f"Niet-majeur interval {s1} in {name}!"
        set_mod(
            plist,
            "osc1",
            wav1=w1a,
            wav2=w1b,
            wav3="Off",
            wavescan=ws1,
            breathTowavescan=0,
            level=l1,
            semitone=s1,
            fineTune=f1,
        )

        w2a, w2b, ws2, l2, s2, f2 = cfg["o2"]
        assert s2 in (-12, 0, 4, 7, 12), f"Niet-majeur interval {s2} in {name}!"
        set_mod(
            plist,
            "osc2",
            wav1=w2a,
            wav2=w2b,
            wav3="Off",
            wavescan=ws2,
            breathTowavescan=0,
            level=l2,
            semitone=s2,
            fineTune=f2,
        )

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

        atk, rel = cfg["atk_rel"]
        set_mod(plist, "env1", attack=atk, decay=28, sustain=54, release=rel, legato=0)
        set_mod(plist, "env2", attack=atk, decay=0, sustain=64, release=rel, legato=0)

        # Natuurlijke blaasdynamiek zoals Shine On Pad (ampInitLevel=0, sustain=64)
        set_mod(plist, "amp", synthLevel=cfg["synth_lvl"], lfo2Amount=0, ampInitLevel=0)
        set_mod(plist, "eq", **eq_cfg)

        set_mod(plist, "mod1", source="Breath", destination="Synth Level", depth=24)
        set_mod(plist, "mod2", source="Joystick ->", destination="Filter Cutoff", depth=32)
        if "pwm" in cfg:
            lfo_spd, pwm_depth = cfg["pwm"]
            set_mod(plist, "lfo1", type="SINE", speed=lfo_spd, trigsync="Free", gain=64, bpmSync=0, mode="LFO")
            set_mod(plist, "mod3", source="LFO1", destination="OSC1 Wavescan", depth=pwm_depth)
        else:
            set_mod(plist, "mod3", source="NONE", destination="NONE", depth=0)
        set_mod(plist, "mod4", source="NONE", destination="NONE", depth=0)

    return p


# 1. Reset slots 67..127 (#068..#128) cleanly to Init
bank["patches"][init_hash] = init_patch
for slot in range(67, 128):
    e = copy.deepcopy(init_entry)
    e["slot"] = slot
    bank["preset_index"][slot] = e

# 2. Write all 18 pure warm Major 80s synths into slots 67..84 (#068..#085)
start_slot = 67
built_synths = []
bank["metadata"]["modified"] = now_iso

for i, spec in enumerate(MAJOR_80S_SPECS):
    slot = start_slot + i
    p_obj = build_major_patch(spec)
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

# 3. Garbage-collect unused hashes
used_hashes = {e["hash"] for e in bank["preset_index"]}
bank["patches"] = {h: v for h, v in bank["patches"].items() if h in used_hashes}

with gzip.open(BANK_F_PATH, "wt", encoding="utf-8") as f:
    json.dump(bank, f, indent=4)

# 4. Write standalone 18-patch Major 80s Roland & Akai pack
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
    f"Built {len(built_synths)} 100% pure warm MAJOR 80s Roland, Akai & Studio Synth presets "
    f"into Bank F (#068-#085) and Polyfone_80s_Roland_En_Akai_Synths_18.diobank!"
)
