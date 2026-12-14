#!/usr/bin/env python3
"""
Bouwt 18 puur elektronische, warme ROLAND Majeur Synthesizer-presets voor de ASM Diosynth:
- 0% Akai, 0% akoestische strijkers/koor/trompet-samples (sampleBank="Mute" op ALLE 18 presets:
  100% ECHTE SYNTH SOUNDS uit de oscillatoren, analoge filters en Roland BBD/Dimension-D chorus!).
- 100% Puur Majeur Drieklank (Grondtoon 0, Zoete Grote Terts +4 [-4c], Reine Kwint +7 [+2c] + -12/+12 octaaf)
  over het VOLLEDIGE bereik (0..127) — geen splits, geen mineur, geen ge-experimenteer.
- 18 iconische Roland synthesizers: Juno-106, Juno-60, Jupiter-8 (Pad & Brass), Jupiter-6, Jupiter-4,
  JX-3P, JX-8P, Super JX-10, MKS-80, MKS-70, Alpha Juno-2, D-50 LA Synth, JD-800, RS-505, VP-330,
  SH-101 Poly & System-100M.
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
ROLAND_PACK_PATH = os.path.join(BANKS_DIR, "Polyfone_80s_Roland_Majeur_Synths_18.diobank")

# Verwijder oude Akai-bank uit banks/ indien aanwezig
old_akai = os.path.join(BANKS_DIR, "Polyfone_80s_Roland_En_Akai_Synths_18.diobank")
if os.path.exists(old_akai):
    os.remove(old_akai)

with gzip.open(BANK_F_PATH, "rt", encoding="utf-8") as f:
    bank = json.load(f)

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


def set_reverb(patch_dict, rev_time="4200", pre_delay="40", lo_cut="6.50KHz"):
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


# Roland Dimension-D / Juno BBD Stereo Chorus op MFX2 (dik analoog stereobeeld zonder botsende echo's)
DIMENSION_D_MFX2 = (1536, "chorus", {"speed": "0.22Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "64"})
SYNTH_EQ_P1 = {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"}
SYNTH_EQ_P2 = {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"}

ROLAND_MAJOR_SPECS = [
    {
        "name": "Juno106 Maj Pad",
        "pans": ("-18", "18"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "30", "feedback": "18", "phase": "-180", "dryWet": "66"}),
        "mfx_sends": ("165", "115"),
        "rev": ("4200", "40", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "o1": ("Pulse 2", "Off", "1.0", 50, -12, 0),
            "o2": ("TriSaw", "Saw", "1.3", 64, 0, -2),
            "flt": ("LP Fat24", 32, 12, 28, 88, 0),
            "atk_rel": (4, 38),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Pulse 1", "Pulse 2", "1.4", 62, 4, -4),
            "o2": ("Saw", "TriSaw", "1.3", 64, 7, 2),
            "flt": ("LP Fat24", 34, 12, 26, 88, 0),
            "atk_rel": (4, 38),
            "synth_lvl": 56,
            "pwm": ("0.35Hz", 32),
        },
    },
    {
        "name": "Juno60 PWM Maj",
        "pans": ("-20", "20"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.40Hz", "depth": "32", "feedback": "20", "phase": "-180", "dryWet": "68"}),
        "mfx_sends": ("170", "120"),
        "rev": ("4400", "42", "6.50KHz"),
        "rev_send": "190",
        "p1": {
            "o1": ("Square", "Off", "1.0", 48, -12, 0),
            "o2": ("Pulse 1", "Pulse 2", "1.5", 64, 0, 0),
            "flt": ("LP Fat12", 34, 10, 30, 86, 0),
            "atk_rel": (3, 40),
            "synth_lvl": 58,
            "pwm": ("0.28Hz", 36),
        },
        "p2": {
            "o1": ("Pulse 2", "Pulse 3", "1.4", 62, 4, -4),
            "o2": ("Saw", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Fat12", 36, 10, 28, 86, 0),
            "atk_rel": (3, 40),
            "synth_lvl": 56,
            "pwm": ("0.35Hz", 34),
        },
    },
    {
        "name": "Jupiter8 MajPad",
        "pans": ("-20", "20"),
        "levels": ("64", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.28Hz", "depth": "24", "feedback": "0", "phase": "0", "dryWet": "58"}),
        "mfx_sends": ("145", "110"),
        "rev": ("4600", "44", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "o1": ("Saw", "Off", "1.0", 52, -12, -2),
            "o2": ("Saw", "TriSaw", "1.3", 64, 0, 2),
            "flt": ("LP Fat24", 30, 12, 32, 88, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Saw", "TriSaw", "1.3", 62, 4, -4),
            "o2": ("Saw", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Fat24", 32, 12, 30, 88, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 56,
        },
    },
    {
        "name": "Jupiter8 SynBrs",
        "pans": ("-18", "18"),
        "levels": ("64", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.30Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "54"}),
        "mfx_sends": ("135", "95"),
        "rev": ("3800", "36", "6.50KHz"),
        "rev_send": "175",
        # 100% pure analoge Jupiter-8 Saw Synth-Brass (géén trompet-sample!)
        "p1": {
            "o1": ("Saw", "Off", "1.0", 52, -12, 0),
            "o2": ("Saw", "Off", "1.0", 64, 0, -3),
            "flt": ("LP Fat24", 26, 12, 36, 92, 22),
            "atk_rel": (2, 34),
            "synth_lvl": 60,
        },
        "p2": {
            "o1": ("Saw", "Off", "1.0", 62, 4, -4),
            "o2": ("TriSaw", "Saw", "1.4", 64, 7, 3),
            "flt": ("LP Fat24", 28, 12, 34, 92, 22),
            "atk_rel": (2, 34),
            "synth_lvl": 58,
        },
    },
    {
        "name": "Jupiter6 MajSyn",
        "pans": ("-18", "18"),
        "levels": ("64", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.32Hz", "depth": "22", "feedback": "10", "phase": "0", "dryWet": "56"}),
        "mfx_sends": ("140", "105"),
        "rev": ("4000", "38", "6.50KHz"),
        "rev_send": "180",
        "p1": {
            "o1": ("Pulse 1", "Off", "1.0", 50, -12, 0),
            "o2": ("Saw", "Pulse 2", "1.4", 64, 0, -2),
            "flt": ("LP Stein12", 30, 14, 32, 88, 12),
            "atk_rel": (2, 36),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Saw", "Off", "1.0", 62, 4, -4),
            "o2": ("Pulse 2", "Saw", "1.4", 64, 7, 2),
            "flt": ("LP Stein12", 32, 14, 30, 88, 12),
            "atk_rel": (2, 36),
            "synth_lvl": 56,
        },
    },
    {
        "name": "Jupiter4 WarmMj",
        "pans": ("-18", "18"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.34Hz", "depth": "28", "feedback": "18", "phase": "-180", "dryWet": "66"}),
        "mfx_sends": ("165", "115"),
        "rev": ("4200", "40", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "o1": ("Square", "Off", "1.0", 50, -12, -2),
            "o2": ("TriSaw", "Saw", "1.3", 64, 0, 3),
            "flt": ("LP Ladder24", 30, 12, 34, 88, 8),
            "atk_rel": (4, 40),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("TriSaw", "Off", "1.0", 62, 4, -4),
            "o2": ("Saw", "Pulse 1", "1.3", 64, 7, 2),
            "flt": ("LP Ladder24", 32, 12, 32, 88, 8),
            "atk_rel": (4, 40),
            "synth_lvl": 56,
        },
    },
    {
        "name": "JX3P Chorus Maj",
        "pans": ("-18", "18"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "26", "feedback": "16", "phase": "-180", "dryWet": "64"}),
        "mfx_sends": ("160", "110"),
        "rev": ("4100", "38", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "o1": ("Pulse 2", "Off", "1.0", 48, -12, 0),
            "o2": ("Saw", "Off", "1.0", 64, 0, -2),
            "flt": ("LP Fat24", 32, 10, 26, 88, 6),
            "atk_rel": (3, 38),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Pulse 1", "Pulse 2", "1.3", 62, 4, -4),
            "o2": ("Saw", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Fat24", 34, 10, 26, 88, 6),
            "atk_rel": (3, 38),
            "synth_lvl": 56,
        },
    },
    {
        "name": "JX8P Analog Maj",
        "pans": ("-20", "20"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.30Hz", "depth": "28", "feedback": "18", "phase": "-180", "dryWet": "64"}),
        "mfx_sends": ("160", "115"),
        "rev": ("4700", "44", "6.50KHz"),
        "rev_send": "200",
        "p1": {
            "o1": ("Triangle", "Off", "1.0", 50, -12, 0),
            "o2": ("Horizon1", "TriSaw", "1.3", 64, 0, -2),
            "flt": ("LP Fat24", 32, 10, 26, 86, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Horizon1", "Off", "1.0", 62, 4, -4),
            "o2": ("TriSaw", "Saw", "1.3", 64, 7, 2),
            "flt": ("LP Fat24", 34, 10, 24, 86, 0),
            "atk_rel": (8, 44),
            "synth_lvl": 56,
        },
    },
    {
        "name": "SuperJX10 Maj",
        "pans": ("-22", "22"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.28Hz", "depth": "28", "feedback": "18", "phase": "-180", "dryWet": "66"}),
        "mfx_sends": ("165", "115"),
        "rev": ("5000", "46", "6.50KHz"),
        "rev_send": "210",
        "p1": {
            "o1": ("TriSaw", "Saw", "1.3", 64, 0, -2),
            "o2": ("Pulse 2", "Off", "1.0", 50, 12, 2),
            "flt": ("LP Fat12", 34, 10, 26, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Saw", "TriSaw", "1.3", 62, 4, -4),
            "o2": ("Horizon1", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Fat12", 36, 10, 24, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 56,
        },
    },
    {
        "name": "MKS80 SuperMaj",
        "pans": ("-20", "20"),
        "levels": ("64", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.26Hz", "depth": "24", "feedback": "0", "phase": "0", "dryWet": "58"}),
        "mfx_sends": ("145", "110"),
        "rev": ("4500", "42", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "o1": ("TriSaw", "Off", "1.0", 52, -12, 0),
            "o2": ("Saw", "Pulse 2", "1.3", 64, 0, -2),
            "flt": ("LP Fat24", 30, 12, 30, 88, 8),
            "atk_rel": (5, 42),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("TriSaw", "Saw", "1.3", 62, 4, -4),
            "o2": ("Pulse 1", "Pulse 2", "1.4", 64, 7, 2),
            "flt": ("LP Fat24", 32, 12, 28, 88, 8),
            "atk_rel": (5, 42),
            "synth_lvl": 56,
            "pwm": ("0.28Hz", 28),
        },
    },
    {
        "name": "MKS70 Dual Maj",
        "pans": ("-22", "22"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.25Hz", "depth": "26", "feedback": "16", "phase": "-180", "dryWet": "64"}),
        "mfx_sends": ("160", "115"),
        "rev": ("4800", "44", "6.50KHz"),
        "rev_send": "205",
        "p1": {
            "o1": ("Saw", "Off", "1.0", 50, -12, 0),
            "o2": ("Horizon1", "Off", "1.0", 64, 0, -2),
            "flt": ("LP Fat24", 32, 10, 26, 86, 0),
            "atk_rel": (7, 44),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Pulse 2", "Pulse 3", "1.3", 62, 4, -4),
            "o2": ("Horizon1", "TriSaw", "1.3", 64, 7, 2),
            "flt": ("LP Fat24", 34, 10, 24, 86, 0),
            "atk_rel": (7, 44),
            "synth_lvl": 56,
            "pwm": ("0.24Hz", 26),
        },
    },
    {
        "name": "AlphaJuno2 Maj",
        "pans": ("-18", "18"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.42Hz", "depth": "30", "feedback": "20", "phase": "-180", "dryWet": "66"}),
        "mfx_sends": ("165", "115"),
        "rev": ("4100", "38", "6.50KHz"),
        "rev_send": "185",
        "p1": {
            "o1": ("Pulse 3", "Off", "1.0", 52, -12, 0),
            "o2": ("Pulse 2", "Pulse 3", "1.4", 64, 0, -2),
            "flt": ("LP Fat24", 30, 12, 32, 90, 10),
            "atk_rel": (2, 36),
            "synth_lvl": 58,
            "pwm": ("0.35Hz", 32),
        },
        "p2": {
            "o1": ("TriSaw", "Saw", "1.3", 62, 4, -4),
            "o2": ("Pulse 1", "Pulse 2", "1.4", 64, 7, 2),
            "flt": ("LP Fat24", 32, 12, 30, 90, 10),
            "atk_rel": (2, 36),
            "synth_lvl": 56,
            "pwm": ("0.28Hz", 30),
        },
    },
    {
        "name": "RolandD50 SynMj",
        "pans": ("-20", "20"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.32Hz", "depth": "26", "feedback": "16", "phase": "-180", "dryWet": "62"}),
        "mfx_sends": ("155", "115"),
        "rev": ("5400", "48", "6.50KHz"),
        "rev_send": "215",
        "p1": {
            "o1": ("Horizon1", "Off", "1.0", 64, 0, -2),
            "o2": ("Triangle", "Off", "1.0", 52, 12, 0),
            "flt": ("LP Fat12", 36, 8, 22, 84, 0),
            "atk_rel": (8, 48),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("TriSaw", "Horizon1", "1.4", 62, 4, -4),
            "o2": ("Horizon1", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Fat12", 38, 8, 22, 84, 0),
            "atk_rel": (8, 48),
            "synth_lvl": 56,
        },
    },
    {
        "name": "JD800 Lush Maj",
        "pans": ("-22", "22"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.30Hz", "depth": "26", "feedback": "18", "phase": "-180", "dryWet": "64"}),
        "mfx_sends": ("160", "115"),
        "rev": ("5200", "46", "6.50KHz"),
        "rev_send": "210",
        "p1": {
            "o1": ("Triangle", "Off", "1.0", 48, -12, 0),
            "o2": ("Saw", "Horizon1", "1.4", 64, 0, -2),
            "flt": ("LP Fat24", 34, 10, 26, 86, 0),
            "atk_rel": (6, 46),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Horizon1", "Off", "1.0", 62, 4, -4),
            "o2": ("Saw", "TriSaw", "1.3", 64, 7, 2),
            "flt": ("LP Fat24", 36, 10, 24, 86, 0),
            "atk_rel": (6, 46),
            "synth_lvl": 56,
        },
    },
    {
        "name": "RS505 Paraphon",
        "pans": ("-20", "20"),
        "levels": ("64", "62"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "32", "feedback": "22", "phase": "-180", "dryWet": "68"}),
        "mfx_sends": ("175", "120"),
        "rev": ("4800", "44", "6.50KHz"),
        "rev_send": "205",
        # 100% pure analoge Roland RS-505 String-Synthesizer (géén viool-sample!)
        "p1": {
            "o1": ("Saw", "Off", "1.0", 48, -12, 0),
            "o2": ("Saw", "Pulse 3", "1.4", 64, 0, -2),
            "flt": ("LP Fat12", 36, 8, 24, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Saw", "Pulse 2", "1.4", 62, 4, -4),
            "o2": ("Saw", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Fat12", 38, 8, 24, 84, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 56,
        },
    },
    {
        "name": "VP330 Ensemble",
        "pans": ("-20", "20"),
        "levels": ("64", "62"),
        "mfx1": (2049, "phaser", {"speed": "0.18Hz", "depth": "44", "feedback": "24", "phase": "-180", "dryWet": "52"}),
        "mfx_sends": ("115", "120"),
        "rev": ("5000", "46", "6.50KHz"),
        "rev_send": "210",
        # 100% pure analoge Roland VP-330 Ensemble Synth
        "p1": {
            "o1": ("TriSaw", "Off", "1.0", 50, -12, 0),
            "o2": ("Pulse 1", "Pulse 2", "1.4", 64, 0, -2),
            "flt": ("LP Fat12", 32, 10, 26, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 58,
            "pwm": ("0.28Hz", 28),
        },
        "p2": {
            "o1": ("TriSaw", "Horizon1", "1.3", 62, 4, -4),
            "o2": ("Pulse 2", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Fat12", 34, 10, 26, 86, 0),
            "atk_rel": (10, 46),
            "synth_lvl": 56,
        },
    },
    {
        "name": "SH101 Poly Maj",
        "pans": ("-16", "16"),
        "levels": ("64", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.30Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "54"}),
        "mfx_sends": ("140", "100"),
        "rev": ("3800", "36", "6.50KHz"),
        "rev_send": "175",
        # Roland SH-101 Saw + Square + Sub-Oscillator als dik polyfoon Majeur-akkoord
        "p1": {
            "o1": ("Square", "Off", "1.0", 54, -12, 0),
            "o2": ("Saw", "Square", "1.4", 64, 0, -2),
            "flt": ("LP Ladder24", 28, 14, 34, 90, 14),
            "atk_rel": (1, 34),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Saw", "Pulse 1", "1.3", 62, 4, -4),
            "o2": ("Saw", "Square", "1.3", 64, 7, 2),
            "flt": ("LP Ladder24", 30, 14, 32, 90, 14),
            "atk_rel": (1, 34),
            "synth_lvl": 56,
        },
    },
    {
        "name": "System100m Maj",
        "pans": ("-18", "18"),
        "levels": ("64", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.24Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "54"}),
        "mfx_sends": ("140", "105"),
        "rev": ("4300", "40", "6.50KHz"),
        "rev_send": "190",
        # Roland System-100M Modulaire Analoge VCO Poly-Synth
        "p1": {
            "o1": ("Saw", "Off", "1.0", 52, -12, -2),
            "o2": ("TriSaw", "Saw", "1.4", 64, 0, 2),
            "flt": ("LP Ladder24", 30, 12, 38, 90, 10),
            "atk_rel": (3, 40),
            "synth_lvl": 58,
        },
        "p2": {
            "o1": ("Saw", "Off", "1.0", 62, 4, -4),
            "o2": ("TriSaw", "Off", "1.0", 64, 7, 2),
            "flt": ("LP Ladder24", 32, 12, 36, 90, 10),
            "atk_rel": (3, 40),
            "synth_lvl": 56,
        },
    },
]


def build_roland_major_patch(spec):
    p = copy.deepcopy(template_patch)
    name = spec["name"]
    assert len(name) <= 15, f"Name too long: {name}"
    assert "akai" not in name.lower(), f"Akai found in {name}"

    p["metadata"]["name"] = name
    p["metadata"]["category"] = "Chord"
    p["metadata"]["created"] = now_iso
    p["metadata"]["modified"] = now_iso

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
        mfx2Level="920",
        reverbLevel="860",
        dryLevel="1024",
        patchLevel="790",
    )

    set_mfx(p, "masterFx1Param", *spec["mfx1"])
    set_mfx(p, "masterFx2Param", *DIMENSION_D_MFX2)
    set_reverb(p, *spec["rev"])

    for part_key, cfg, eq_cfg in [
        ("part1", spec["p1"], SYNTH_EQ_P1),
        ("part2", spec["p2"], SYNTH_EQ_P2),
    ]:
        plist = p["patch"][part_key]
        set_bypass_ifx(plist)

        # 100% PUUR SYNTH: schakel ALLE PCM-samples, ruis en ringmodulator uit!
        set_mod(plist, "sample", sampleBank="Mute", samplePc=0, level=0, samplerelease=0, semi=0)
        set_mod(plist, "osc3", level=0, semitone=0, fineTune=0)
        set_mod(plist, "noise", level=0, pan=0)
        set_mod(plist, "breathnoise", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "others", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "keyoff", sampleBank="Mute", samplePc=0, level=0)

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

        set_mod(plist, "amp", synthLevel=cfg["synth_lvl"], lfo2Amount=0, ampInitLevel=0)
        set_mod(plist, "eq", **eq_cfg)

        set_mod(plist, "mod1", source="Breath", destination="Synth Level", depth=26)
        set_mod(plist, "mod2", source="Joystick ->", destination="Filter Cutoff", depth=34)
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

# 2. Write all 18 pure 100%-synth Roland Major patches into slots 67..84 (#068..#085)
start_slot = 67
built_roland = []
bank["metadata"]["modified"] = now_iso

for i, spec in enumerate(ROLAND_MAJOR_SPECS):
    slot = start_slot + i
    p_obj = build_roland_major_patch(spec)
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
    built_roland.append((entry, p_obj))

# 3. Garbage-collect unused hashes
used_hashes = {e["hash"] for e in bank["preset_index"]}
bank["patches"] = {h: v for h, v in bank["patches"].items() if h in used_hashes}

with gzip.open(BANK_F_PATH, "wt", encoding="utf-8") as f:
    json.dump(bank, f, indent=4)

# 4. Write standalone 18-patch Roland Majeur Synths pack
pack = {
    "version": 1,
    "metadata": {
        "name": "Polyfone 80s Roland Majeur Synths",
        "isFactory": False,
        "modified": now_iso,
        "created": now_iso,
    },
    "preset_index": [],
    "patches": {init_hash: init_patch},
}
for idx, (entry, patch_obj) in enumerate(built_roland):
    e = copy.deepcopy(entry)
    e["slot"] = idx
    pack["preset_index"].append(e)
    pack["patches"][e["hash"]] = patch_obj

for idx in range(len(built_roland), 128):
    e = copy.deepcopy(init_entry)
    e["slot"] = idx
    pack["preset_index"].append(e)

with gzip.open(ROLAND_PACK_PATH, "wt", encoding="utf-8") as f:
    json.dump(pack, f, indent=4)

print(
    f"Built {len(built_roland)} 100%-Pure-Synth ROLAND Major presets into Bank F (#068-#085) "
    f"and Polyfone_80s_Roland_Majeur_Synths_18.diobank!"
)
