#!/usr/bin/env python3
"""
Bouwt 16 zuiver gestemde polyfone Piano- & DAW-akkoordpresets voor de ASM Diosynth:
- 0% valse mondstuk-pitchbend (biteFunc="Off")
- 0% glijdende trombone-overgangen (glide="Off", strakke toetsaanslag)
- 0% osc3 ringmodulatie-growl (osc3.level="0")
- Echte Piano / Rhodes / DAW hamer-envelope (env1 -> filter + env2 sustain/uitklank)
- Zuivere concertstemming (440 Hz, fineTune binnen -2..+2 cents)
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
CHORD_PACK_PATH = os.path.join(BANKS_DIR, "Polyfone_Piano_En_DAW_Akkoorden_16.diobank")

with gzip.open(BANK_F_PATH, "rt", encoding="utf-8") as f:
    bank = json.load(f)

# Use Slot 13 (Brecker Xpander4, Chord category) as clean base structure
template_hash = bank["preset_index"][13]["hash"]
template_patch = copy.deepcopy(bank["patches"][template_hash])

init_entry = copy.deepcopy(bank["preset_index"][90])
assert init_entry["name"] == "Init", f"Expected Init at slot 90, got {init_entry['name']}"
init_hash = init_entry["hash"]
init_patch = copy.deepcopy(bank["patches"][init_hash])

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


def set_mfx1(patch_dict, fx_type, sub_name, sub_params):
    for item in patch_dict["patch"]["global"]:
        if item["name"] == "masterFx1Param":
            item["parameters"]["type"] = str(fx_type)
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


def set_reverb(patch_dict, rev_time="3800", pre_delay="36", lo_cut="6.50KHz"):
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


CHORD_SPECS = [
    # ==========================================================================
    # GROEP A (1-6): SLIMME MAJEUR / MINEUR SPLIT PIANO & DAW AKKOORDEN
    # Standaard grepen (Bb3 en hoger, 58..127) = MAJEUR Akkoord
    # -1 Octaaf duimknop (A3 en lager, 0..57)  = MINEUR Akkoord (op dezelfde hoogte!)
    # ==========================================================================
    {
        "name": "Piano MajMin C",
        "split": ("0", "57", "58", "127"),
        "pans": ("-10", "10"),
        "levels": ("62", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.25Hz", "depth": "18", "feedback": "0", "phase": "0", "dryWet": "52"}),
        "rev": ("3600", "32", "6.50KHz"),
        "rev_send": "165",
        # Part 1 (0..57): Mineur Drieklank (+12, +15, +19) in middenregister
        "p1": {
            "sample": ("Strings", 9, 58, 22, 12),   # Pizzicato snaar-hamer grondtoon (+12)
            "o1": ("Sano 2", 62, 15, 0),            # Kleine terts (+15)
            "o2": ("Alweg 1", 60, 19, 2),           # Reine kwint (+19)
            "flt": ("LP Fat24", 26, 8, 18, 76, 56),
            "e1": (0, 42, 22, 36),
            "e2": (0, 58, 42, 42),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        # Part 2 (58..127): Majeur Drieklank (0, +4, +7) in middenregister
        "p2": {
            "sample": ("Strings", 9, 58, 22, 0),    # Pizzicato snaar-hamer grondtoon (0)
            "o1": ("Sano 2", 62, 4, -2),            # Zuivere grote terts (+4)
            "o2": ("Alweg 1", 60, 7, 2),            # Zuivere reine kwint (+7)
            "flt": ("LP Fat24", 26, 8, 18, 76, 56),
            "e1": (0, 42, 22, 36),
            "e2": (0, 58, 42, 42),
            "amp": (46, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },
    {
        "name": "Rhodes MajMin C",
        "split": ("0", "57", "58", "127"),
        "pans": ("-14", "14"),
        "levels": ("62", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.30Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "60"}),
        "rev": ("3800", "35", "6.50KHz"),
        "rev_send": "175",
        "p1": {
            "sample": ("Saxophones", 63, 52, 18, 12),  # Zuivere sinus/hout grondtoon (+12)
            "o1": ("Sano 1", 62, 15, 0),               # Kleine terts (+15)
            "o2": ("Klangor 1", 44, 19, 2),            # Rhodes tine-bell kwint (+19)
            "flt": ("LP Fat12", 22, 6, 16, 74, 48),
            "e1": (0, 38, 18, 34),
            "e2": (0, 56, 44, 44),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
        },
        "p2": {
            "sample": ("Saxophones", 63, 52, 18, 0),
            "o1": ("Sano 1", 62, 4, -2),
            "o2": ("Klangor 1", 44, 7, 2),
            "flt": ("LP Fat12", 22, 6, 16, 74, 48),
            "e1": (0, 38, 18, 34),
            "e2": (0, 56, 44, 44),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
        },
    },
    {
        "name": "PnoStr MajMin C",
        "split": ("0", "57", "58", "127"),
        "pans": ("-12", "12"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.35Hz", "depth": "22", "feedback": "20", "phase": "-180", "dryWet": "58"}),
        "rev": ("4600", "42", "6.50KHz"),
        "rev_send": "195",
        "p1": {
            "sample": ("Strings", 6, 56, 26, 12),      # Symfonische strijkers grondtoon (+12)
            "o1": ("Sano 2", 60, 15, 0),               # Piano kleine terts (+15)
            "o2": ("TriSaw", 56, 19, 2),               # Warme kwint (+19)
            "flt": ("LP Fat24", 28, 10, 18, 78, 48),
            "e1": (0, 46, 28, 40),
            "e2": (2, 60, 48, 46),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Strings", 6, 56, 26, 0),
            "o1": ("Sano 2", 60, 4, -2),
            "o2": ("TriSaw", 56, 7, 2),
            "flt": ("LP Fat24", 28, 10, 18, 78, 48),
            "e1": (0, 46, 28, 40),
            "e2": (2, 60, 48, 46),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },
    {
        "name": "DAWPad MajMin C",
        "split": ("0", "57", "58", "127"),
        "pans": ("-16", "16"),
        "levels": ("60", "60"),
        "mfx1": (1568, "chorus", {"speed": "0.40Hz", "depth": "24", "feedback": "24", "phase": "-180", "dryWet": "62"}),
        "rev": ("4500", "40", "6.50KHz"),
        "rev_send": "190",
        "p1": {
            "sample": ("Strings", 7, 54, 24, 12),      # Classic Strings grondtoon (+12)
            "o1": ("Horizon1", 60, 15, 0),             # Studio poly kleine terts (+15)
            "o2": ("TriSaw", 58, 19, 2),               # Studio poly kwint (+19)
            "flt": ("LP Ladder24", 26, 12, 22, 80, 44),
            "e1": (2, 48, 30, 42),
            "e2": (3, 62, 50, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Strings", 7, 54, 24, 0),
            "o1": ("Horizon1", 60, 4, -2),
            "o2": ("TriSaw", 58, 7, 2),
            "flt": ("LP Ladder24", 26, 12, 22, 80, 44),
            "e1": (2, 48, 30, 42),
            "e2": (3, 62, 50, 46),
            "amp": (44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },
    {
        "name": "Jazz ii-V7 Pno",
        "split": ("0", "57", "58", "127"),
        "pans": ("-12", "12"),
        "levels": ("62", "62"),
        "mfx1": (1546, "chorus", {"speed": "0.28Hz", "depth": "20", "feedback": "0", "phase": "0", "dryWet": "56"}),
        "rev": ("3600", "32", "6.50KHz"),
        "rev_send": "170",
        # Part 1 (0..57): Jazz Mineur 7 (Grondtoon +12, b3 +15, b7 +22)
        "p1": {
            "sample": ("Strings", 9, 56, 20, 12),
            "o1": ("Sano 1", 62, 15, 0),
            "o2": ("Triangle", 58, 22, 0),
            "flt": ("LP Fat12", 24, 8, 16, 74, 48),
            "e1": (0, 40, 20, 36),
            "e2": (0, 56, 42, 42),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "0"},
        },
        # Part 2 (58..127): Jazz Majeur 7 (Grondtoon 0, 3 +4, Maj7 +11)
        "p2": {
            "sample": ("Strings", 9, 56, 20, 0),
            "o1": ("Sano 1", 62, 4, -2),
            "o2": ("Triangle", 58, 11, 0),
            "flt": ("LP Fat12", 24, 8, 16, 74, 48),
            "e1": (0, 40, 20, 36),
            "e2": (0, 56, 42, 42),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "0"},
        },
    },
    {
        "name": "ChoirPno MajMin",
        "split": ("0", "57", "58", "127"),
        "pans": ("-14", "14"),
        "levels": ("60", "60"),
        "mfx1": (1546, "chorus", {"speed": "0.24Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "58"}),
        "rev": ("5000", "46", "6.50KHz"),
        "rev_send": "210",
        "p1": {
            "sample": ("Strings", 10, 54, 28, 12),     # Choir Oohs grondtoon (+12)
            "o1": ("Sano 2", 60, 15, 0),               # Piano kleine terts (+15)
            "o2": ("Alweg 2", 58, 19, 2),              # Piano kwint (+19)
            "flt": ("LP Fat24", 26, 8, 16, 76, 46),
            "e1": (0, 44, 26, 40),
            "e2": (2, 60, 48, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "0"},
        },
        "p2": {
            "sample": ("Strings", 10, 54, 28, 0),
            "o1": ("Sano 2", 60, 4, -2),
            "o2": ("Alweg 2", 58, 7, 2),
            "flt": ("LP Fat24", 26, 8, 16, 76, 46),
            "e1": (0, 44, 26, 40),
            "e2": (2, 60, 48, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "0"},
        },
    },

    # ==========================================================================
    # GROEP B (7-11): UNIVERSELE OPEN "NOOIT-VALS" TWEEHANDIGE PIANO/DAW AKKOORDEN
    # Volledig bereik (0..127), stereo (Part 1 = Linkerhand, Part 2 = Rechterhand),
    # zonder botsende terts zodat ELKE noot in de toonladder harmonisch klinkt!
    # ==========================================================================
    {
        "name": "Grand Sus2 Chrd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-22", "22"),
        "levels": ("62", "58"),
        "mfx1": (1546, "chorus", {"speed": "0.24Hz", "depth": "18", "feedback": "0", "phase": "0", "dryWet": "50"}),
        "rev": ("4000", "36", "6.50KHz"),
        "rev_send": "180",
        # Tweehandig Sus2/Add9: Bas -12, Grondtoon 0, Secunde +2, Kwint +7
        "p1": {
            "sample": ("Strings", 9, 56, 22, 0),       # Akoestische snaar-aanslag (0)
            "o1": ("Alweg 1", 56, -12, 0),             # Linkerhand octaaf-bas (-12)
            "o2": ("Sano 2", 64, 0, 0),                # Grondtoon (0)
            "flt": ("LP Fat24", 26, 8, 18, 76, 56),
            "e1": (0, 42, 22, 38),
            "e2": (0, 58, 42, 44),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 2", 56, 2, 0),                # Open secunde / Add9 (+2)
            "o2": ("Alweg 1", 62, 7, 2),               # Reine kwint (+7)
            "flt": ("LP Fat24", 28, 8, 16, 76, 54),
            "e1": (0, 42, 22, 38),
            "e2": (0, 58, 40, 44),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "Piano Open 1-5",
        "split": ("0", "127", "0", "127"),
        "pans": ("-20", "20"),
        "levels": ("62", "58"),
        "mfx1": (1546, "chorus", {"speed": "0.22Hz", "depth": "16", "feedback": "0", "phase": "0", "dryWet": "48"}),
        "rev": ("3800", "34", "6.50KHz"),
        "rev_send": "175",
        # 100% Universeel Open Piano Akkoord: Bas -12, Grondtoon 0, Kwint +7, Octaaf +12
        "p1": {
            "sample": ("Strings", 9, 58, 22, 0),
            "o1": ("SyncLav1", 56, -12, 0),
            "o2": ("Sano 2", 64, 0, 0),
            "flt": ("LP Fat24", 26, 8, 20, 78, 58),
            "e1": (0, 42, 22, 36),
            "e2": (0, 58, 42, 42),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 2", 62, 7, 2),                # Reine kwint (+7)
            "o2": ("Triangle", 52, 12, 0),             # Kristalhelder octaaf (+12)
            "flt": ("LP Fat24", 28, 8, 16, 78, 56),
            "e1": (0, 40, 20, 36),
            "e2": (0, 56, 40, 42),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "Rhodes Sus4 Chd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("62", "58"),
        "mfx1": (1546, "chorus", {"speed": "0.28Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "60"}),
        "rev": ("4000", "36", "6.50KHz"),
        "rev_send": "180",
        # Open Neo-Soul Rhodes Sus4: Bas -12, Grondtoon 0, Kwart +5, Kwint +7
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sine", 58, -12, 0),
            "o2": ("Sano 1", 64, 0, 0),
            "flt": ("LP Fat12", 22, 6, 16, 74, 48),
            "e1": (0, 38, 18, 34),
            "e2": (0, 56, 44, 44),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 1", 58, 5, 0),                # Reine kwart (+5)
            "o2": ("Klangor 1", 46, 7, 2),             # Rhodes bell kwint (+7)
            "flt": ("LP Fat12", 24, 6, 14, 74, 50),
            "e1": (0, 36, 18, 34),
            "e2": (0, 54, 42, 44),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },
    {
        "name": "DAW Cinema Add9",
        "split": ("0", "127", "0", "127"),
        "pans": ("-22", "22"),
        "levels": ("62", "58"),
        "mfx1": (1568, "chorus", {"speed": "0.32Hz", "depth": "22", "feedback": "18", "phase": "-180", "dryWet": "58"}),
        "rev": ("5200", "48", "6.50KHz"),
        "rev_send": "215",
        # Filmische Piano + Strings Add9: Bas -12, Piano+Strings 0, Kwint +7, Hoge None +14
        "p1": {
            "sample": ("Strings", 9, 54, 24, 0),
            "o1": ("Triangle", 56, -12, 0),
            "o2": ("Sano 2", 64, 0, 0),
            "flt": ("LP Fat24", 26, 8, 18, 76, 54),
            "e1": (0, 44, 24, 40),
            "e2": (0, 60, 46, 48),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Strings", 6, 54, 28, 0),       # Symfonische Strings grondlaag
            "o1": ("Horizon1", 58, 7, 2),              # Reine kwint (+7)
            "o2": ("Sano 1", 52, 14, 0),               # Glinsterende hoge Add9 (+14)
            "flt": ("LP Fat24", 28, 10, 16, 78, 48),
            "e1": (2, 46, 28, 42),
            "e2": (3, 62, 48, 48),
            "amp": (42, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "Jazz Quartal EP",
        "split": ("0", "127", "0", "127"),
        "pans": ("-20", "20"),
        "levels": ("62", "58"),
        "mfx1": (1546, "chorus", {"speed": "0.26Hz", "depth": "20", "feedback": "0", "phase": "0", "dryWet": "56"}),
        "rev": ("3800", "34", "6.50KHz"),
        "rev_send": "175",
        # Modale Jazz Piano in Kwarten: Bas -12, Grondtoon 0, Kwart +5, Septiem +10
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Triangle", 56, -12, 0),
            "o2": ("Sano 1", 64, 0, 0),
            "flt": ("LP Fat12", 22, 8, 16, 74, 48),
            "e1": (0, 38, 20, 34),
            "e2": (0, 56, 42, 42),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "0"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 1", 60, 5, 0),                # Reine kwart (+5)
            "o2": ("Cluster1", 48, 10, 0),             # Kleine septiem / tweede kwart (+10)
            "flt": ("LP Fat12", 22, 8, 16, 74, 46),
            "e1": (0, 36, 18, 34),
            "e2": (0, 54, 40, 42),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },

    # ==========================================================================
    # GROEP C (12-16): VOLWAARDIGE TWEEHANDIGE DAW & PIANO AKKOORDEN (0..127)
    # Met Joystick <- om de terts direct te dempen naar een open 1-5 akkoord!
    # ==========================================================================
    {
        "name": "Grand Major Chd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-22", "22"),
        "levels": ("62", "58"),
        "mute_third_jleft": True,
        "mfx1": (1546, "chorus", {"speed": "0.24Hz", "depth": "18", "feedback": "0", "phase": "0", "dryWet": "50"}),
        "rev": ("3800", "34", "6.50KHz"),
        "rev_send": "175",
        "p1": {
            "sample": ("Strings", 9, 58, 22, 0),
            "o1": ("Alweg 1", 56, -12, 0),
            "o2": ("Sano 2", 64, 0, 0),
            "flt": ("LP Fat24", 26, 8, 18, 76, 56),
            "e1": (0, 42, 22, 36),
            "e2": (0, 58, 42, 42),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 2", 60, 4, -2),               # Grote terts (+4; Joystick <- dempt terts)
            "o2": ("Alweg 1", 62, 7, 2),               # Reine kwint (+7)
            "flt": ("LP Fat24", 28, 8, 16, 76, 54),
            "e1": (0, 42, 22, 36),
            "e2": (0, 58, 40, 42),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "Grand Minor Chd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-22", "22"),
        "levels": ("62", "58"),
        "mute_third_jleft": True,
        "mfx1": (1546, "chorus", {"speed": "0.24Hz", "depth": "18", "feedback": "0", "phase": "0", "dryWet": "50"}),
        "rev": ("4000", "36", "6.50KHz"),
        "rev_send": "180",
        "p1": {
            "sample": ("Strings", 9, 58, 22, 0),
            "o1": ("Alweg 1", 56, -12, 0),
            "o2": ("Sano 2", 64, 0, 0),
            "flt": ("LP Fat24", 26, 8, 18, 76, 56),
            "e1": (0, 42, 22, 36),
            "e2": (0, 58, 42, 44),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 2", 60, 3, 0),                # Kleine terts (+3; Joystick <- dempt terts)
            "o2": ("Alweg 1", 62, 7, 2),               # Reine kwint (+7)
            "flt": ("LP Fat24", 28, 8, 16, 76, 54),
            "e1": (0, 42, 22, 36),
            "e2": (0, 58, 40, 44),
            "amp": (44, 38),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
    {
        "name": "Rhodes Maj7 Chd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("62", "58"),
        "mute_third_jleft": True,
        "mfx1": (1546, "chorus", {"speed": "0.28Hz", "depth": "22", "feedback": "0", "phase": "0", "dryWet": "62"}),
        "rev": ("4200", "38", "6.50KHz"),
        "rev_send": "185",
        # Dromerig DAW Rhodes Maj7 Akkoord: Grondtoon 0, Grote Terts +4, Kwint +7, Maj7 +11
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sine", 64, 0, 0),
            "o2": ("Sano 1", 60, 7, 2),
            "flt": ("LP Fat12", 22, 6, 16, 74, 48),
            "e1": (0, 38, 18, 36),
            "e2": (0, 56, 44, 44),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 1", 58, 4, -2),               # Grote terts (+4)
            "o2": ("Klangor 1", 46, 11, 0),            # Glanzende Maj7 (+11)
            "flt": ("LP Fat12", 24, 6, 14, 74, 50),
            "e1": (0, 36, 18, 36),
            "e2": (0, 54, 42, 44),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },
    {
        "name": "Soul Min9 Keys",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("62", "58"),
        "mute_third_jleft": True,
        "mfx1": (1568, "chorus", {"speed": "0.32Hz", "depth": "22", "feedback": "18", "phase": "-180", "dryWet": "60"}),
        "rev": ("4500", "40", "6.50KHz"),
        "rev_send": "195",
        # R&B / Neo-Soul Min9: Sub -12, Grondtoon 0, Kleine Terts +3, Kwint +7, None +14
        "p1": {
            "sample": ("Strings", 10, 40, 26, 7),      # Zachte Choir Oohs op de kwint (+7)
            "o1": ("Sine", 56, -12, 0),                # Diepe sub-bas (-12)
            "o2": ("Sano 1", 64, 0, 0),                # Grondtoon (0)
            "flt": ("LP Fat12", 22, 8, 16, 76, 48),
            "e1": (0, 40, 22, 38),
            "e2": (0, 58, 46, 46),
            "amp": (46, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "0"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("Sano 1", 60, 3, 0),                # Kleine terts (+3)
            "o2": ("Triangle", 56, 14, 0),             # Zijdezachte hoge none (+14)
            "flt": ("LP Fat12", 24, 8, 14, 76, 48),
            "e1": (0, 40, 20, 38),
            "e2": (0, 58, 44, 46),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "2"},
        },
    },
    {
        "name": "80s DAW PolyChd",
        "split": ("0", "127", "0", "127"),
        "pans": ("-24", "24"),
        "levels": ("60", "58"),
        "mute_third_jleft": True,
        "mfx1": (1568, "chorus", {"speed": "0.42Hz", "depth": "24", "feedback": "22", "phase": "-180", "dryWet": "64"}),
        "rev": ("4200", "38", "6.50KHz"),
        "rev_send": "185",
        # Strakke Juno / DX7 Studio Poly-Keys: Bas -12, Grondtoon 0, Grote Terts +4, FM-Bell Kwint +7
        "p1": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("SyncLav2", 56, -12, 0),
            "o2": ("TriSaw", 64, 0, -2),
            "flt": ("LP Ladder24", 26, 12, 22, 80, 52),
            "e1": (0, 40, 24, 36),
            "e2": (0, 56, 44, 42),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
        "p2": {
            "sample": ("Mute", 0, 0, 0, 0),
            "o1": ("TriSaw", 60, 4, 0),                # Grote terts (+4)
            "o2": ("Cluster1", 56, 7, 2),              # DX7-bell kwint (+7)
            "flt": ("LP Ladder24", 28, 12, 20, 80, 50),
            "e1": (0, 40, 22, 36),
            "e2": (0, 56, 42, 42),
            "amp": (44, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
        },
    },
]


def build_chord_patch(spec):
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
        biteFunc="Off",               # 0% onbedoelde mondstuk-pitchbend -> zuivere pianostemming!
        joystickLeftFunc=jleft_func,
        joystickRightFunc="ModMatrix",
    )

    pan1, pan2 = spec["pans"]
    lvl1, lvl2 = spec["levels"]
    set_global(
        p,
        "globalParameters",
        part1Level=lvl1,
        part2Level=lvl2,
        part1Pan=pan1,
        part2Pan=pan2,
        glide="Off",                  # Geen glijdende trombone-overgangen tussen akkoorden!
        glideTime="0",
        mfx1SendLevel="130",
        mfx2SendLevel="30",           # Subtiele stereo-ruimte zonder botsende echo's
        reverbSendLevel=spec["rev_send"],
        reverbLevel="880",
        dryLevel="1024",
        patchLevel="790",
    )

    fx_type, fx_sub, fx_params = spec["mfx1"]
    set_mfx1(p, fx_type, fx_sub, fx_params)
    set_reverb(p, *spec["rev"])

    for part_key, cfg in [("part1", spec["p1"]), ("part2", spec["p2"])]:
        plist = p["patch"][part_key]
        set_bypass_ifx(plist)

        # Schakel alle blaas-/klep-bijgeluiden en osc3 ringmodulatie-growl 100% uit
        set_mod(plist, "osc3", level=0, semitone=0, fineTune=0)
        set_mod(plist, "noise", level=0, pan=0)
        set_mod(plist, "breathnoise", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "others", sampleBank="Mute", samplePc=0, level=0)
        set_mod(plist, "keyoff", sampleBank="Mute", samplePc=0, level=0)

        sb, pc, slev, srel, ssemi = cfg["sample"]
        set_mod(plist, "sample", sampleBank=sb, samplePc=pc, level=slev, samplerelease=srel, semi=ssemi)
        set_mod(plist, "sampleEnv", legatoMode=0, ampenvAtk=0, ampenvHold=127)

        w1, l1, s1, f1 = cfg["o1"]
        set_mod(plist, "osc1", wav1=w1, wav2="Off", wavescan="1.0", level=l1, semitone=s1, fineTune=f1)

        w2, l2, s2, f2 = cfg["o2"]
        set_mod(plist, "osc2", wav1=w2, wav2="Off", wavescan="1.0", level=l2, semitone=s2, fineTune=f2)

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

        # Expressieve dynamiek zonder valse pitch-modulatie
        set_mod(plist, "mod1", source="Breath", destination="Synth Level", depth=24)
        set_mod(plist, "mod2", source="Joystick Up/Down", destination="ALL OSC Pitch", depth=0)
        set_mod(plist, "mod3", source="Joystick ->", destination="Filter Cutoff", depth=36)
        if part_key == "part2" and spec.get("mute_third_jleft"):
            # Joystick <- dempt de terts (osc1) naar een open 1-5 akkoord!
            set_mod(plist, "mod4", source="Joystick <-", destination="OSC1 Level", depth=-256)

    return p


start_slot = 67
built_chords = []
bank["metadata"]["modified"] = now_iso

for i, spec in enumerate(CHORD_SPECS):
    slot = start_slot + i
    assert bank["preset_index"][slot]["name"] == "Init", f"Slot {slot} is not Init!"
    p_obj = build_chord_patch(spec)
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
    built_chords.append((entry, p_obj))

with gzip.open(BANK_F_PATH, "wt", encoding="utf-8") as f:
    json.dump(bank, f, indent=4)

# Standalone 16-patch pack
pack = {
    "version": 1,
    "metadata": {
        "name": "Polyfone Piano En DAW Akkoorden",
        "isFactory": False,
        "modified": now_iso,
        "created": now_iso,
    },
    "preset_index": [],
    "patches": {init_hash: init_patch},
}
for idx, (entry, patch_obj) in enumerate(built_chords):
    e = copy.deepcopy(entry)
    e["slot"] = idx
    pack["preset_index"].append(e)
    pack["patches"][e["hash"]] = patch_obj

for idx in range(len(built_chords), 128):
    e = copy.deepcopy(init_entry)
    e["slot"] = idx
    pack["preset_index"].append(e)

with gzip.open(CHORD_PACK_PATH, "wt", encoding="utf-8") as f:
    json.dump(pack, f, indent=4)

print(f"Successfully built {len(built_chords)} Polyphonic Piano & DAW Chord patches into Bank F (slots 67-82 / #068-#083) and Polyfone_Piano_En_DAW_Akkoorden_16.diobank!")
