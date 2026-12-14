import copy
import gzip
import hashlib
import json
from datetime import datetime, timezone

WORK_BANK_IN = "/tmp/diosynth_work/Bank F - Floyd.diobank"
WORK_BANK_OUT = "/tmp/diosynth_work/Bank F - Floyd.diobank"
WORK_BAGPIPE_OUT = "/tmp/diosynth_work/Doedelzak_Drones_6.diobank"
WORK_FLUTE_OUT = "/tmp/diosynth_work/Wereldfluit_Drones_12.diobank"

with gzip.open(WORK_BANK_IN, "rt", encoding="utf-8") as f:
    bank = json.load(f)

# Verified Split-DroLead template: Slot 14 (A1 Dream Drone)
template_hash = bank["preset_index"][14]["hash"]
template_patch = copy.deepcopy(bank["patches"][template_hash])

# Find clean Init entry from an empty/Init slot (slot 70)
init_entry = copy.deepcopy(bank["preset_index"][70])
assert init_entry["name"] == "Init", f"Expected Init at slot 70, got {init_entry['name']}"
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


def set_reverb(patch_dict, rev_time="7200", pre_delay="60", lo_cut="6.50KHz"):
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


# ==============================================================================
# 6 DOEDELZAK DRONE + CHANTER PATCHES (Part 2 = B3 & lower Drone, Part 1 = C4+ Solo)
# ==============================================================================
BAGPIPE_SPECS = [
    {
        "name": "Highland BagDrn",
        "glide": 8,
        "p2_lvl": 54,
        "mfx1": (1536, "chorus", {"speed": "0.26Hz", "depth": "44", "feedback": "-8", "phase": "90", "dryWet": "56"}),
        "rev": ("6600", "55", "6.50KHz"),
        "drone_air": (18, "0.18Hz", 35),
        "p2": {
            "sample": ("Saxophones", 24, 56, 63, 0),       # Bassoon double-reed bass drone
            "o1": ("Pulse 4", 62, 0, -7),                  # Tenor drone 1 (narrow reed pulse)
            "o2": ("Pulse 5", 58, 0, 7),                   # Tenor drone 2 (beating reed pulse)
            "o3": (50, -12),                               # Deep sub-bass drone octave
            "flt": ("LP MS20", 54, 26, 58, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "833Hz", "mid1Gain": "4", "mid2Freq": "1497Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (44, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Chinese Winds", 9, 64, 0, 0),      # GuanZi cylindrical double-reed chanter
            "bn": ("Breath Noise", 2, 28),
            "atk": ("Mute", 0, 0),
            "koff": ("Key Off", 1, 6),
            "o1": ("Pulse 4", 46, 0, -4),
            "o2": ("Harmon 2", 38, 0, 4),
            "o3": (18, 0),
            "flt": ("LP MS20", 38, 22, 46, 96),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "833Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (46, 0),
        },
    },
    {
        "name": "Uilleann PipDrn",
        "glide": 14,
        "p2_lvl": 54,
        "mfx1": (1536, "chorus", {"speed": "0.22Hz", "depth": "50", "feedback": "-10", "phase": "90", "dryWet": "60"}),
        "rev": ("7000", "58", "6.50KHz"),
        "drone_air": (12, "0.15Hz", 28),
        "p2": {
            "sample": ("Saxophones", 28, 58, 63, 0),       # Obassoon warm wooden double-reed drone
            "o1": ("Pulse 2", 58, 0, -5),                  # Warm tenor drone
            "o2": ("Harmon 1", 50, 7, 5),                  # Uilleann fifth regulator (+7)
            "o3": (48, -12),                               # Baritone/bass pipe (-12)
            "flt": ("LP Fat12", 48, 18, 44, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "1", "hiFreq": "6051Hz", "hiGain": "-2"},
            "amp": (42, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Chinese Winds", 13, 64, 0, 0),     # HuLuSiQiChan sweet Irish pipe reed
            "bn": ("Breath Noise", 1, 16),
            "atk": ("Mute", 0, 0),
            "koff": ("Key Off", 1, 8),
            "o1": ("Pulse 3", 44, 0, -4),
            "o2": ("Triangle", 40, 0, 4),
            "o3": (20, 0),
            "flt": ("LP Fat12", 34, 18, 36, 94),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (44, 0),
        },
    },
    {
        "name": "Fifth Pipe Drn",
        "glide": 12,
        "p2_lvl": 55,
        "mfx1": (1536, "chorus", {"speed": "0.20Hz", "depth": "52", "feedback": "-12", "phase": "90", "dryWet": "58"}),
        "rev": ("7200", "60", "6.50KHz"),
        "drone_air": (14, "0.16Hz", 32),
        "p2": {
            "sample": ("Saxophones", 26, 56, 63, 0),       # Contrabassoon deep reed drone
            "o1": ("Saw", 62, 0, -6),                      # Root pipe (0)
            "o2": ("Pulse 3", 58, 7, 6),                   # Perfect fifth pipe (+7)
            "o3": (54, -12),                               # Sub-octave bass pipe (-12)
            "flt": ("LP Ladder24", 50, 20, 68, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "6", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (44, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 59, 64, 0, 0),        # English Horn (Border/Lowland chanter)
            "bn": ("Breath Noise", 2, 16),
            "atk": ("Attack Noise", 4, 34),
            "koff": ("Key Off", 1, 8),
            "o1": ("Pulse 3", 48, 0, -5),
            "o2": ("Saw", 40, 0, 5),
            "o3": (22, -12),
            "flt": ("LP Ladder12", 34, 20, 44, 94),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "529Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (46, 0),
        },
    },
    {
        "name": "Smallpipes Drn",
        "glide": 12,
        "p2_lvl": 52,
        "mfx1": (1536, "chorus", {"speed": "0.24Hz", "depth": "42", "feedback": "-12", "phase": "90", "dryWet": "54"}),
        "rev": ("6000", "50", "5.50KHz"),
        "drone_air": (10, "0.14Hz", 24),
        "p2": {
            "sample": ("Chinese Winds", 12, 56, 63, -12),  # HuLuSi soft bellows reed (-12)
            "o1": ("Pulse 1", 56, 0, -5),
            "o2": ("Triangle", 52, 0, 5),
            "o3": (44, -12),
            "flt": ("LP Fat12", 44, 16, 32, 30),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-3"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 58, 62, 0, 0),        # Sweet parlor Oboe/Smallpipe chanter
            "bn": ("Breath Noise", 2, 14),
            "atk": ("Attack Noise", 3, 42),
            "koff": ("Key Off", 1, 6),
            "o1": ("Triangle", 46, 0, -3),
            "o2": ("Harmon 3", 36, 0, 3),
            "o3": (18, 0),
            "flt": ("LP Fat12", 30, 16, 28, 92),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-3"},
            "amp": (42, 0),
        },
    },
    {
        "name": "Medieval PipDrn",
        "glide": 10,
        "p2_lvl": 54,
        "mfx1": (2049, "phaser", {"speed": "0.18Hz", "depth": "72", "feedback": "28", "phase": "-180", "dryWet": "48"}),
        "rev": ("6800", "55", "6.50KHz"),
        "drone_air": (16, "0.20Hz", 38),
        "p2": {
            "sample": ("Harmonicas", 7, 56, 63, -12),      # FrenchMusete beating reed drone (-12)
            "o1": ("Pulse 5", 60, 0, -7),
            "o2": ("SquRoo1", 52, 7, 7),                   # Gritty fifth harmonic drone (+7)
            "o3": (48, -12),
            "flt": ("LP MS20", 56, 28, 74, 36),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "833Hz", "mid1Gain": "4", "mid2Freq": "1497Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (44, 64),
            "rel": 61,
        },
        "p1": {
            "sample": ("Chinese Winds", 11, 60, 0, 0),     # SuoNa fiery medieval shawm chanter
            "bn": ("Breath Noise", 2, 20),
            "atk": ("Attack Noise", 0, 14),
            "koff": ("Key Off", 1, 6),
            "o1": ("Pulse 4", 50, 0, -5),
            "o2": ("Saw", 42, 0, 5),
            "o3": (20, 0),
            "flt": ("LP MS20", 38, 24, 56, 96),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "833Hz", "mid1Gain": "4", "mid2Freq": "1497Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (46, 0),
        },
    },
    {
        "name": "Cathedral Pipes",
        "glide": 16,
        "p2_lvl": 55,
        "mfx1": (1536, "chorus", {"speed": "0.20Hz", "depth": "58", "feedback": "-10", "phase": "90", "dryWet": "64"}),
        "rev": ("8200", "70", "6.50KHz"),
        "drone_air": (14, "0.14Hz", 34),
        "p2": {
            "sample": ("Chinese Winds", 14, 58, 63, -12),  # LuSheng polyphonic pipe choir (-12)
            "o1": ("Harmon 2", 60, 0, -8),
            "o2": ("Pulse 3", 56, 0, 8),
            "o3": (52, -12),
            "flt": ("LP Fat12", 50, 18, 46, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "6", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (44, 64),
            "rel": 63,
        },
        "p1": {
            "sample": ("Chinese Winds", 13, 64, 0, 0),     # Soaring cinematic pipe solo
            "bn": ("Breath Noise", 1, 18),
            "atk": ("Mute", 0, 0),
            "koff": ("Key Off", 1, 8),
            "o1": ("Harmon 1", 48, 0, -5),
            "o2": ("TriSaw", 44, 0, 5),
            "o3": (24, -12),
            "flt": ("LP Fat12", 36, 18, 42, 94),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
            "amp": (46, 0),
        },
    },
]

# ==============================================================================
# 12 WERELDFLUIT DRONES VAN ALLERHANDE ORIGINE (Part 2 = Drone, Part 1 = Flute Solo)
# ==============================================================================
FLUTE_SPECS = [
    {
        # 1. Japan - Shakuhachi
        "name": "Shakuhachi Drn",
        "glide": 18,
        "p2_lvl": 53,
        "mfx1": (1536, "chorus", {"speed": "0.18Hz", "depth": "46", "feedback": "-12", "phase": "90", "dryWet": "58"}),
        "rev": ("7600", "62", "6.50KHz"),
        "drone_air": (24, "0.13Hz", 55),
        "p2": {
            "sample": ("Saxophones", 43, 58, 63, 0),       # Bass Flute warm bamboo-like air column
            "o1": ("Sine", 60, 0, -4),
            "o2": ("Triangle", 48, 0, 4),
            "o3": (44, -12),
            "flt": ("LP Fat12", 46, 18, 28, 30),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 69, 64, 0, 0),        # Authentic Shakuhachi
            "bn": ("Breath Noise", 2, 30),
            "atk": ("Attack Noise", 11, 110),              # Meri/kari bamboo chuff attack
            "koff": ("Key Off", 1, 12),
            "o1": ("Triangle", 34, 0, -3),
            "o2": ("Sine", 26, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat12", 24, 14, 20, 104),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
            "amp": (36, 0),
        },
    },
    {
        # 2. India - Bansuri + Tanpura Fifth Drone
        "name": "Bansuri RagaDrn",
        "glide": 22,
        "p2_lvl": 53,
        "mfx1": (2049, "phaser", {"speed": "0.16Hz", "depth": "76", "feedback": "30", "phase": "-180", "dryWet": "54"}),
        "rev": ("7500", "60", "6.50KHz"),
        "drone_air": (14, "0.14Hz", 45),
        "p2": {
            "sample": ("Saxophones", 51, 54, 63, -12),     # Low BambooFlute (-12)
            "o1": ("Harmon 2", 58, 0, -5),                 # Tanpura rich overtone tonic (Sa)
            "o2": ("Sine", 56, 7, 5),                      # Tanpura fifth (Pa, +7)
            "o3": (48, -12),                               # Low Sa (-12)
            "flt": ("LP Fat12", 48, 20, 34, 32),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (42, 64),
            "rel": 63,
        },
        "p1": {
            "sample": ("Saxophones", 51, 64, 0, 0),        # Hindustani BambooFlute (Bansuri)
            "bn": ("Breath Noise", 1, 20),
            "atk": ("Mute", 0, 0),
            "koff": ("Key Off", 1, 8),
            "o1": ("Sine", 38, 0, -3),
            "o2": ("Triangle", 30, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Ladder12", 22, 14, 18, 106),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (36, 0),
        },
    },
    {
        # 3. Andes (Peru/Bolivia) - Panfluit / Zampoña
        "name": "Andes Pan Drone",
        "glide": 12,
        "p2_lvl": 53,
        "mfx1": (1536, "chorus", {"speed": "0.20Hz", "depth": "52", "feedback": "-10", "phase": "90", "dryWet": "62"}),
        "rev": ("8000", "68", "6.50KHz"),
        "drone_air": (26, "0.15Hz", 60),
        "p2": {
            "sample": ("Saxophones", 68, 58, 63, -12),     # Low Zampoña/PanFlute drone (-12)
            "o1": ("Alweg 1", 56, 0, -5),                  # Hollow cane resonance
            "o2": ("Triangle", 52, 7, 5),                  # Andean fifth harmony (+7)
            "o3": (46, -12),
            "flt": ("LP Fat24", 48, 18, 30, 30),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 68, 64, 0, 0),        # PanFlute solo
            "bn": ("Breath Noise", 2, 22),
            "atk": ("Attack Noise", 10, 110),              # Cane tube chiff attack
            "koff": ("Key Off", 1, 10),
            "o1": ("Alweg 1", 32, 0, -3),
            "o2": ("Triangle", 28, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat24", 24, 14, 18, 108),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "3"},
            "amp": (36, 0),
        },
    },
    {
        # 4. Noord-Amerika - Native American Cedarwood Canyon Flute
        "name": "Native CedarDrn",
        "glide": 16,
        "p2_lvl": 53,
        "mfx1": (1536, "chorus", {"speed": "0.16Hz", "depth": "48", "feedback": "-12", "phase": "90", "dryWet": "60"}),
        "rev": ("8400", "75", "5.50KHz"),
        "drone_air": (16, "0.12Hz", 40),
        "p2": {
            "sample": ("Saxophones", 67, 58, 63, 0),       # Woody BassRecorder fipple drone
            "o1": ("Triangle", 60, 0, -4),                 # Pure cedar root
            "o2": ("Sine", 54, 7, 4),                      # Double-chamber Native drone fifth (+7)
            "o3": (46, -12),
            "flt": ("LP Fat12", 44, 16, 28, 28),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-3"},
            "amp": (40, 64),
            "rel": 63,
        },
        "p1": {
            "sample": ("Saxophones", 52, 64, 0, 0),        # Warm wooden fipple flute (LlamaWhistle)
            "bn": ("Breath Noise", 2, 18),
            "atk": ("Attack Noise", 9, 55),
            "koff": ("Key Off", 1, 8),
            "o1": ("Triangle", 42, 0, -3),
            "o2": ("Harmon 3", 22, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat12", 26, 16, 22, 102),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-2"},
            "amp": (38, 0),
        },
    },
    {
        # 5. Midden-Oosten (Perzië/Turkije) - Mystieke Soefi Ney Rietfluit
        "name": "Sufi Ney Drone",
        "glide": 18,
        "p2_lvl": 53,
        "mfx1": (1536, "chorus", {"speed": "0.17Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "58"}),
        "rev": ("7800", "65", "6.50KHz"),
        "drone_air": (30, "0.15Hz", 65),
        "p2": {
            "sample": ("Saxophones", 40, 58, 63, -12),     # Dark breathy low flute drone
            "o1": ("Sano 1", 54, 0, -5),
            "o2": ("Triangle", 52, 0, 5),
            "o3": (48, -12),
            "flt": ("LP Fat12", 46, 22, 36, 32),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "529Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 35, 64, 0, 0),        # SingingFlute vocal/breathy Ney tone
            "bn": ("Breath Noise", 3, 52),                 # Characteristic breathy Ney rim air
            "atk": ("Attack Noise", 11, 40),
            "koff": ("Key Off", 1, 10),
            "o1": ("Triangle", 36, 0, -3),
            "o2": ("Sano 1", 28, 0, 3),
            "o3": (0, 0),
            "p1_noise": 22,
            "flt": ("LP Fat12", 26, 20, 30, 106),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "833Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
            "amp": (38, 0),
        },
    },
    {
        # 6. China - Klassieke Verticale Bamboe Xiao
        "name": "Xiao Zen Drone",
        "glide": 16,
        "p2_lvl": 52,
        "mfx1": (1536, "chorus", {"speed": "0.19Hz", "depth": "46", "feedback": "-12", "phase": "90", "dryWet": "58"}),
        "rev": ("7400", "60", "6.50KHz"),
        "drone_air": (18, "0.14Hz", 42),
        "p2": {
            "sample": ("Chinese Winds", 6, 56, 63, -12),   # Low Xiao bamboo drone (-12)
            "o1": ("Alweg 2", 56, 0, -4),
            "o2": ("Sine", 52, 0, 4),
            "o3": (46, -12),
            "flt": ("LP Ladder12", 44, 16, 26, 30),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Chinese Winds", 7, 62, 0, 0),      # Expressive Xiao Vel solo
            "bn": ("Breath Noise", 1, 26),
            "atk": ("Mute", 0, 0),
            "koff": ("Key Off", 1, 8),
            "o1": ("Sine", 34, 0, -3),
            "o2": ("Triangle", 26, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat12", 24, 14, 20, 108),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (36, 0),
        },
    },
    {
        # 7. China - Dizi / QuDi Membraan-Bamboefluit
        "name": "Dizi Bamboo Drn",
        "glide": 14,
        "p2_lvl": 52,
        "mfx1": (1536, "chorus", {"speed": "0.24Hz", "depth": "48", "feedback": "-10", "phase": "90", "dryWet": "60"}),
        "rev": ("7000", "56", "6.60KHz"),
        "drone_air": (14, "0.16Hz", 36),
        "p2": {
            "sample": ("Chinese Winds", 2, 54, 63, -12),   # Low QuDi bamboo drone (-12)
            "o1": ("Harmon 3", 54, 0, -5),                 # Shimmering dimo membrane harmonics
            "o2": ("Sine", 52, 7, 5),                      # Chinese fifth (+7)
            "o3": (44, -12),
            "flt": ("LP Fat12", 48, 16, 30, 32),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Chinese Winds", 2, 62, 0, 0),      # Vibrant QuDi / Dizi solo
            "bn": ("Breath Noise", 1, 16),
            "atk": ("Mute", 0, 0),
            "koff": ("Key Off", 1, 8),
            "o1": ("Harmon 3", 32, 0, -3),
            "o2": ("Triangle", 28, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat12", 28, 16, 24, 106),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "529Hz", "mid1Gain": "2", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "3"},
            "amp": (36, 0),
        },
    },
    {
        # 8. Ierland / Keltisch - Irish Low Whistle & Tin Whistle
        "name": "Irish Whstl Drn",
        "glide": 12,
        "p2_lvl": 53,
        "mfx1": (1536, "chorus", {"speed": "0.24Hz", "depth": "54", "feedback": "-10", "phase": "90", "dryWet": "62"}),
        "rev": ("7600", "64", "6.50KHz"),
        "drone_air": (18, "0.15Hz", 42),
        "p2": {
            "sample": ("Saxophones", 54, 56, 63, -12),     # Low Whistle drone (-12)
            "o1": ("Triangle", 58, 0, -5),
            "o2": ("Sine", 52, 7, 5),                      # Open Celtic fifth (+7)
            "o3": (48, -12),
            "flt": ("LP Fat12", 46, 16, 30, 30),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 54, 64, 0, 0),        # TinWhistleLow solo
            "bn": ("Breath Noise", 2, 20),
            "atk": ("Attack Noise", 9, 40),
            "koff": ("Key Off", 1, 8),
            "o1": ("Sine", 36, 0, -3),
            "o2": ("Triangle", 26, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat12", 26, 14, 22, 100),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (36, 0),
        },
    },
    {
        # 9. Slowakije / Karpaten - Fujara (1.8m Herders-Boventoonfluit)
        "name": "Fujara Ovrt Drn",
        "glide": 14,
        "p2_lvl": 54,
        "mfx1": (1536, "chorus", {"speed": "0.18Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "60"}),
        "rev": ("7800", "66", "6.50KHz"),
        "drone_air": (22, "0.12Hz", 85),                   # Slow overtone harmonic sweep on drone!
        "p2": {
            "sample": ("Saxophones", 47, 58, 63, 0),       # ConBassFlute deep wooden tube
            "o1": ("Harmon 1", 60, 0, -5),                 # Fujara overtone series wavetable
            "o2": ("Sine", 52, 0, 5),
            "o3": (52, -12),
            "flt": ("LP Fat24", 50, 42, 36, 34),
            "eq": {"lowFreq": "102Hz", "lowGain": "6", "mid1Freq": "529Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (42, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 45, 62, 0, 0),        # ContraAltoFlute + Harmon 1 overtone resonance
            "bn": ("Breath Noise", 2, 28),
            "atk": ("Attack Noise", 10, 65),
            "koff": ("Key Off", 1, 10),
            "o1": ("Harmon 1", 54, 0, -3),
            "o2": ("Sine", 40, 0, 3),
            "o3": (20, -12),
            "flt": ("LP Fat24", 42, 48, 32, 104),          # Breath sweeps resonant overtones!
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "529Hz", "mid1Gain": "3", "mid2Freq": "1556Hz", "mid2Gain": "3", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (44, 0),
        },
    },
    {
        # 10. Oud-China & Meso-Amerika - Xun & Ocarina Kleifluit
        "name": "Clay Xun Ocarin",
        "glide": 16,
        "p2_lvl": 52,
        "mfx1": (1536, "chorus", {"speed": "0.17Hz", "depth": "48", "feedback": "-12", "phase": "90", "dryWet": "60"}),
        "rev": ("7400", "62", "5.50KHz"),
        "drone_air": (20, "0.14Hz", 44),
        "p2": {
            "sample": ("Saxophones", 63, 56, 63, -12),     # Low Ocarina hollow clay vessel (-12)
            "o1": ("Sine", 62, 0, -4),
            "o2": ("Alweg 1", 48, 0, 4),
            "o3": (46, -12),
            "flt": ("LP Fat24", 42, 18, 24, 28),
            "eq": {"lowFreq": "102Hz", "lowGain": "5", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-3"},
            "amp": (40, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Chinese Winds", 8, 62, 0, 0),      # Ancient Xun clay vessel flute
            "bn": ("Breath Noise", 2, 42),
            "atk": ("Attack Noise", 5, 70),
            "koff": ("Key Off", 1, 8),
            "o1": ("Sine", 40, 0, -3),
            "o2": ("Triangle", 28, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat12", 24, 16, 20, 104),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-2"},
            "amp": (36, 0),
        },
    },
    {
        # 11. Europa (Renaissance / Barok) - Consort Bas- & Tenorblokfluit
        "name": "Recorder CnsDrn",
        "glide": 10,
        "p2_lvl": 52,
        "mfx1": (1536, "chorus", {"speed": "0.20Hz", "depth": "42", "feedback": "-12", "phase": "90", "dryWet": "54"}),
        "rev": ("6400", "54", "5.50KHz"),
        "drone_air": (12, "0.15Hz", 30),
        "p2": {
            "sample": ("Saxophones", 67, 60, 63, 0),       # BassRecorder wooden consort drone
            "o1": ("Triangle", 56, 0, -4),
            "o2": ("Sine", 50, 7, 4),                      # Renaissance consort fifth (+7)
            "o3": (44, -12),
            "flt": ("LP Ladder12", 44, 14, 24, 30),
            "eq": {"lowFreq": "102Hz", "lowGain": "4", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-3"},
            "amp": (38, 64),
            "rel": 62,
        },
        "p1": {
            "sample": ("Saxophones", 66, 64, 0, 0),        # TenorRecorder solo
            "bn": ("Breath Noise", 2, 14),
            "atk": ("Attack Noise", 9, 80),
            "koff": ("Key Off", 1, 10),
            "o1": ("Triangle", 34, 0, -3),
            "o2": ("Sine", 26, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Ladder12", 24, 12, 18, 104),
            "eq": {"lowFreq": "102Hz", "lowGain": "2", "mid1Freq": "496Hz", "mid1Gain": "2", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "-2"},
            "amp": (34, 0),
        },
    },
    {
        # 12. Modern / Orkestraal - Sub-Contrabasfluit & Donkere Altfluit
        "name": "ContraBass FlDr",
        "glide": 14,
        "p2_lvl": 54,
        "mfx1": (1536, "chorus", {"speed": "0.18Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "60"}),
        "rev": ("7800", "65", "6.50KHz"),
        "drone_air": (22, "0.13Hz", 48),
        "p2": {
            "sample": ("Saxophones", 48, 60, 63, 0),       # ContraBasFlut ~ subterranean air column
            "o1": ("Sine", 62, 0, -4),
            "o2": ("Spect A1", 48, 0, 4),
            "o3": (54, -12),
            "flt": ("LP Ladder24", 44, 18, 36, 30),
            "eq": {"lowFreq": "102Hz", "lowGain": "6", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "0", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (42, 64),
            "rel": 63,
        },
        "p1": {
            "sample": ("Saxophones", 42, 64, 0, 0),        # AltoFltDarkVib velvet solo
            "bn": ("Breath Noise", 2, 22),
            "atk": ("Attack Noise", 11, 35),
            "koff": ("Key Off", 1, 14),
            "o1": ("Triangle", 36, 0, -3),
            "o2": ("Sine", 28, 0, 3),
            "o3": (0, 0),
            "flt": ("LP Fat12", 26, 14, 22, 104),
            "eq": {"lowFreq": "102Hz", "lowGain": "3", "mid1Freq": "496Hz", "mid1Gain": "3", "mid2Freq": "1497Hz", "mid2Gain": "2", "hiFreq": "6051Hz", "hiGain": "0"},
            "amp": (36, 0),
        },
    },
]


def build_diosynth_patch(spec):
    p = copy.deepcopy(template_patch)
    name = spec["name"]
    assert len(name) <= 15, f"Patch name too long ({len(name)} > 15): {name}"

    p["metadata"]["name"] = name
    p["metadata"]["category"] = "Split-DroLead"
    p["metadata"]["created"] = now_iso
    p["metadata"]["modified"] = now_iso

    set_global(
        p,
        "systemParameters",
        englishName=name,
        chineseName=name,
        patchCategory="Split-DroLead",
        part1LowNote="60",
        part1TopNote="127",
        part2LowNote="0",
        part2TopNote="59",
    )
    set_global(
        p,
        "globalParameters",
        part1Level="64",
        part2Level=str(spec["p2_lvl"]),
        glide="Glide",
        glideTime=str(spec["glide"]),
        mfx1SendLevel="105",
        mfx2SendLevel="95",
        reverbSendLevel="225",
        reverbLevel="830",
        patchLevel="780",
    )

    fx_type, fx_sub, fx_params = spec["mfx1"]
    set_mfx1(p, fx_type, fx_sub, fx_params)
    set_reverb(p, *spec["rev"])

    for part_key, cfg, is_drone in [("part2", spec["p2"], True), ("part1", spec["p1"], False)]:
        plist = p["patch"][part_key]
        sb, pc, slev, srel, ssemi = cfg["sample"]
        set_mod(plist, "sample", sampleBank=sb, samplePc=pc, level=slev, samplerelease=srel, semi=ssemi)

        w1, l1, s1, f1 = cfg["o1"]
        set_mod(plist, "osc1", wav1=w1, wav2="Off", wavescan="1.0", level=l1, semitone=s1, fineTune=f1)

        w2, l2, s2, f2 = cfg["o2"]
        set_mod(plist, "osc2", wav1=w2, wav2="Off", wavescan="1.0", level=l2, semitone=s2, fineTune=f2)

        l3, s3 = cfg["o3"]
        set_mod(plist, "osc3", level=l3, semitone=s3)

        ftype, cut, res, drv, bcut = cfg["flt"]
        set_mod(plist, "filter", filterType=ftype, cutoff=cut, resonance=res, drive=drv, breathTocutoff=bcut)

        set_mod(plist, "eq", **cfg["eq"])

        slev_amp, init_amp = cfg["amp"]
        set_mod(plist, "amp", synthLevel=slev_amp, ampInitLevel=init_amp)

        if is_drone:
            set_mod(plist, "env2", attack=46, sustain=64, release=cfg["rel"])
            n_lvl, lfo_spd, flt_depth = spec["drone_air"]
            set_mod(plist, "noise", level=n_lvl, pan=0)
            set_mod(plist, "lfo1", type="SINE", speed=lfo_spd, trigsync="Free", mode="LFO", smooth=40)
            set_mod(plist, "mod4", source="LFO1", destination="Filter Cutoff", depth=flt_depth)
        else:
            bn_bank, bn_pc, bn_lvl = cfg["bn"]
            set_mod(plist, "breathnoise", sampleBank=bn_bank, samplePc=bn_pc, level=bn_lvl)
            atk_bank, atk_pc, atk_lvl = cfg["atk"]
            set_mod(plist, "others", sampleBank=atk_bank, samplePc=atk_pc, level=atk_lvl)
            ko_bank, ko_pc, ko_lvl = cfg["koff"]
            set_mod(plist, "keyoff", sampleBank=ko_bank, samplePc=ko_pc, level=ko_lvl)
            set_mod(plist, "noise", level=cfg.get("p1_noise", 0), pan=0)

    return p


def write_standalone_pack(out_path, pack_name, entries_and_patches):
    pack = {
        "version": 1,
        "metadata": {
            "name": pack_name,
            "isFactory": False,
            "modified": now_iso,
            "created": now_iso,
        },
        "preset_index": [],
        "patches": {init_hash: init_patch},
    }
    for idx, (entry, patch_obj) in enumerate(entries_and_patches):
        e = copy.deepcopy(entry)
        e["slot"] = idx
        pack["preset_index"].append(e)
        pack["patches"][e["hash"]] = patch_obj

    for idx in range(len(entries_and_patches), 128):
        e = copy.deepcopy(init_entry)
        e["slot"] = idx
        pack["preset_index"].append(e)

    with gzip.open(out_path, "wt", encoding="utf-8") as f:
        json.dump(pack, f, indent=4)


# 1. Build all 6 Bagpipe + 12 World Flute patches and place into Bank F slots 49..66
bank["metadata"]["modified"] = now_iso
bagpipe_built = []
flute_built = []

start_slot = 49
for i, spec in enumerate(BAGPIPE_SPECS):
    slot = start_slot + i
    assert bank["preset_index"][slot]["name"] == "Init", f"Slot {slot} is not Init!"
    p_obj = build_diosynth_patch(spec)
    h = make_hash(p_obj)
    bank["patches"][h] = p_obj
    entry = {
        "slot": slot,
        "hash": h,
        "name": spec["name"],
        "category": "Split-DroLead",
        "isEmpty": False,
    }
    bank["preset_index"][slot] = entry
    bagpipe_built.append((entry, p_obj))

flute_start_slot = start_slot + len(BAGPIPE_SPECS)  # Slot 55
for i, spec in enumerate(FLUTE_SPECS):
    slot = flute_start_slot + i
    assert bank["preset_index"][slot]["name"] == "Init", f"Slot {slot} is not Init!"
    p_obj = build_diosynth_patch(spec)
    h = make_hash(p_obj)
    bank["patches"][h] = p_obj
    entry = {
        "slot": slot,
        "hash": h,
        "name": spec["name"],
        "category": "Split-DroLead",
        "isEmpty": False,
    }
    bank["preset_index"][slot] = entry
    flute_built.append((entry, p_obj))

with gzip.open(WORK_BANK_OUT, "wt", encoding="utf-8") as f:
    json.dump(bank, f, indent=4)

# 2. Write standalone .diobank packs
write_standalone_pack(WORK_BAGPIPE_OUT, "Doedelzak Drones 6", bagpipe_built)
write_standalone_pack(WORK_FLUTE_OUT, "Wereldfluit Drones 12", flute_built)

print(f"Built {len(bagpipe_built)} Bagpipe Drones (Bank F slots 49-54) and {len(flute_built)} World Flute Drones (Bank F slots 55-66)!")
