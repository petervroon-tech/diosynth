import copy
import gzip
import hashlib
import json
from datetime import datetime, timezone

BANK_PATH = "/Users/petervroon/Documents/ASM/Diosynth/Patch/User/Bank F - Floyd.diobank"
PACK_PATH = "/Users/petervroon/Documents/ASM/Diosynth/Patch/User/Drones_20_Dik_En_Warm.diobank"

with gzip.open(BANK_PATH, "rt", encoding="utf-8") as f:
    bank = json.load(f)

# Use A1 Dream Drone (slot 14) as verified structural template
template_hash = bank["preset_index"][14]["hash"]
template_patch = copy.deepcopy(bank["patches"][template_hash])

now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def set_mod(part_list, mod_name, **kwargs):
    for item in part_list:
        if item["name"] == mod_name:
            item["parameters"].update({k: str(v) for k, v in kwargs.items()})
            return

def set_global(patch_dict, mod_name, **kwargs):
    for item in patch_dict["patch"]["global"]:
        if item["name"] == mod_name:
            item["parameters"].update({k: str(v) for k, v in kwargs.items()})
            return

def set_mfx1(patch_dict, fx_type, sub_name, sub_params):
    for item in patch_dict["patch"]["global"]:
        if item["name"] == "masterFx1Param":
            item["parameters"]["type"] = str(fx_type)
            item["subModules"] = [{"name": sub_name, "parameters": {k: str(v) for k, v in sub_params.items()}}]
            return

def set_ifx(part_list, fx_type, sub_name, sub_params):
    for item in part_list:
        if item["name"] == "insertFxParam":
            item["parameters"]["type"] = str(fx_type)
            item["subModules"] = [{"name": sub_name, "parameters": {k: str(v) for k, v in sub_params.items()}}]
            return

def make_hash(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.md5(raw).hexdigest()

# 20 rich, fat, non-sax Drone + Solo patches
# Part 2 = Drone (0..59, B3 en lager), Part 1 = Solo (60..127, C4 en hoger)
SPECS = [
    # 1-5: Hammond / B3 Organ Drones & Solos
    {
        "name": "B3 Warm Drone",
        "mfx1": (1792, "rotary", {"speed": "1.15Hz", "drive": "44", "dryWet": "64"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Square", 64, 0, -6), "o2": ("Sine", 54, 0, 6), "o3": (44, -12),
               "flt": ("LP Fat12", 52, 18, 68, 36), "eq_low": 5, "amp": (42, 64), "rel": 61},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -5), "o2": ("TriSaw", 56, 0, 5), "o3": (34, -12),
               "flt": ("LP Fat12", 34, 22, 54, 88), "eq_low": 4, "amp": (54, 0)},
    },
    {
        "name": "B3 Gospel Drone",
        "mfx1": (1792, "rotary", {"speed": "1.65Hz", "drive": "62", "dryWet": "64"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Pulse 1", 62, 0, -7), "o2": ("Sine", 58, 7, 4), "o3": (48, -12),
               "flt": ("LP Fat12", 56, 20, 82, 34), "eq_low": 6, "amp": (44, 64), "rel": 61},
        "p1": {"sample": ("Brass", 0, 52, 0, 0), "o1": ("Saw", 60, 0, -4), "o2": ("Pulse 2", 48, 0, 4), "o3": (28, -12),
               "flt": ("LP Ladder24", 32, 20, 48, 92), "eq_low": 3, "amp": (50, 0)},
    },
    {
        "name": "Leslie Floyd Drn",
        "mfx1": (1792, "rotary", {"speed": "0.85Hz", "drive": "38", "dryWet": "64"}),
        "p2": {"sample": ("Strings", 7, 54, 63, 0), "o1": ("Square", 58, 0, -6), "o2": ("Sine", 52, 0, 6), "o3": (40, -12),
               "flt": ("LP Fat12", 48, 18, 52, 38), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Triangle", 64, 0, -4), "o2": ("Saw", 52, 0, 4), "o3": (32, -12),
               "flt": ("LP Fat12", 30, 22, 46, 90), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Cathedral B3 Drn",
        "mfx1": (1792, "rotary", {"speed": "0.65Hz", "drive": "30", "dryWet": "58"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Sine", 64, 0, -5), "o2": ("Square", 50, 7, 5), "o3": (52, -12),
               "flt": ("LP Ladder24", 54, 16, 44, 32), "eq_low": 6, "amp": (46, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("TriSaw", 64, 0, -5), "o2": ("Pulse 2", 50, 0, 5), "o3": (30, 0),
               "flt": ("LP Fat12", 32, 20, 40, 88), "eq_low": 4, "amp": (54, 0)},
    },
    {
        "name": "Rock Organ Drone",
        "mfx1": (1792, "rotary", {"speed": "2.10Hz", "drive": "84", "dryWet": "64"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Square", 64, 0, -8), "o2": ("Saw", 54, 0, 8), "o3": (48, -12),
               "flt": ("LP Fat12", 58, 22, 96, 36), "eq_low": 5, "amp": (44, 64), "rel": 60},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -6), "o2": ("Square", 54, 0, 6), "o3": (38, -12),
               "flt": ("LP Ladder24", 36, 26, 78, 90), "eq_low": 5, "amp": (56, 0)},
    },
    # 6-10: Strings Drones & Solos
    {
        "name": "Lush Strings Drn",
        "mfx1": (1536, "chorus", {"speed": "0.24Hz", "depth": "56", "feedback": "-10", "phase": "90", "dryWet": "64"}),
        "p2": {"sample": ("Strings", 7, 64, 63, 0), "o1": ("Saw", 60, 0, -8), "o2": ("TriSaw", 56, 0, 8), "o3": (42, -12),
               "flt": ("LP Fat12", 50, 16, 48, 36), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("TriSaw", 64, 0, -5), "o2": ("Saw", 54, 0, 5), "o3": (32, -12),
               "flt": ("LP Fat12", 32, 20, 44, 90), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Cello Deep Drone",
        "mfx1": (1536, "chorus", {"speed": "0.20Hz", "depth": "48", "feedback": "-12", "phase": "90", "dryWet": "58"}),
        "p2": {"sample": ("Strings", 3, 64, 63, -12), "o1": ("Saw", 58, 0, -6), "o2": ("Sine", 54, 0, 6), "o3": (48, -12),
               "flt": ("LP Ladder24", 46, 18, 56, 36), "eq_low": 6, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Strings", 0, 56, 12, 0), "o1": ("TriSaw", 54, 0, -4), "o2": ("Triangle", 44, 0, 4), "o3": (24, -12),
               "flt": ("LP Fat12", 34, 18, 36, 88), "eq_low": 4, "amp": (48, 0)},
    },
    {
        "name": "Analog Strg Drn",
        "mfx1": (2049, "phaser", {"speed": "0.22Hz", "depth": "88", "feedback": "38", "phase": "-180", "dryWet": "62"}),
        "p2": {"sample": ("Strings", 6, 58, 63, 0), "o1": ("Saw", 64, 0, -9), "o2": ("Pulse 2", 56, 0, 9), "o3": (40, -12),
               "flt": ("LP Fat12", 52, 20, 52, 38), "eq_low": 5, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -5), "o2": ("Triangle", 52, 0, 5), "o3": (34, -12),
               "flt": ("LP Fat12", 30, 22, 50, 92), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Cinema Strg Drn",
        "mfx1": (1536, "chorus", {"speed": "0.18Hz", "depth": "54", "feedback": "-10", "phase": "90", "dryWet": "64"}),
        "p2": {"sample": ("Strings", 7, 64, 63, 0), "o1": ("Cluster1", 56, 0, -7), "o2": ("Saw", 54, 0, 7), "o3": (46, -12),
               "flt": ("LP Fat12", 48, 16, 42, 34), "eq_low": 6, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Brass", 2, 58, 10, 0), "o1": ("Saw", 56, 0, -4), "o2": ("Triangle", 46, 0, 4), "o3": (26, -12),
               "flt": ("LP Ladder24", 30, 18, 44, 90), "eq_low": 4, "amp": (50, 0)},
    },
    {
        "name": "Velvet Strg Drn",
        "mfx1": (1536, "chorus", {"speed": "0.26Hz", "depth": "52", "feedback": "-14", "phase": "90", "dryWet": "60"}),
        "p2": {"sample": ("Strings", 2, 62, 63, 0), "o1": ("TriSaw", 60, 0, -6), "o2": ("Sine", 52, 0, 6), "o3": (44, -12),
               "flt": ("LP Fat12", 46, 16, 40, 32), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Chinese Winds", 0, 50, 8, 0), "o1": ("Triangle", 58, 0, -4), "o2": ("Sine", 48, 0, 4), "o3": (24, -12),
               "flt": ("LP Fat12", 32, 18, 34, 88), "eq_low": 4, "amp": (50, 0)},
    },
    # 11-20: Synth, Choir, Brass & Ambient Drones
    {
        "name": "Moog Bass Drone",
        "mfx1": (1536, "chorus", {"speed": "0.22Hz", "depth": "44", "feedback": "-12", "phase": "90", "dryWet": "52"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -7), "o2": ("Square", 58, 0, 7), "o3": (56, -12),
               "flt": ("LP Ladder24", 44, 24, 86, 38), "eq_low": 6, "amp": (44, 64), "rel": 60},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -5), "o2": ("TriSaw", 56, 0, 5), "o3": (36, -12),
               "flt": ("LP Ladder24", 32, 26, 70, 92), "eq_low": 5, "amp": (56, 0)},
    },
    {
        "name": "Oberheim Pad Drn",
        "mfx1": (1536, "chorus", {"speed": "0.28Hz", "depth": "60", "feedback": "-8", "phase": "90", "dryWet": "64"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -10), "o2": ("Saw", 64, 0, 10), "o3": (44, -12),
               "flt": ("LP Fat12", 52, 20, 62, 38), "eq_low": 5, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Brass", 0, 48, 0, 0), "o1": ("Saw", 62, 0, -5), "o2": ("Pulse 2", 52, 0, 5), "o3": (30, -12),
               "flt": ("LP Fat12", 34, 22, 54, 90), "eq_low": 4, "amp": (52, 0)},
    },
    {
        "name": "Choir Pad Drone",
        "mfx1": (1536, "chorus", {"speed": "0.22Hz", "depth": "54", "feedback": "-12", "phase": "90", "dryWet": "64"}),
        "p2": {"sample": ("Strings", 7, 50, 63, 0), "o1": ("Cluster2", 62, 0, -6), "o2": ("Saw", 52, 0, 6), "o3": (44, -12),
               "flt": ("LP Fat12", 48, 18, 44, 34), "eq_low": 5, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("TriSaw", 64, 0, -4), "o2": ("Sine", 52, 0, 4), "o3": (28, -12),
               "flt": ("LP Fat12", 32, 20, 40, 88), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Space Echo Drone",
        "mfx1": (2049, "phaser", {"speed": "0.18Hz", "depth": "92", "feedback": "42", "phase": "-180", "dryWet": "64"}),
        "p2": {"sample": ("Strings", 7, 56, 63, 0), "o1": ("Horizon1", 60, 0, -7), "o2": ("Saw", 54, 0, 7), "o3": (44, -12),
               "flt": ("LP Fat12", 48, 20, 50, 36), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -5), "o2": ("Triangle", 54, 0, 5), "o3": (34, -12),
               "flt": ("LP Fat12", 30, 24, 52, 92), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Warm Brass Drone",
        "mfx1": (1536, "chorus", {"speed": "0.24Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "58"}),
        "p2": {"sample": ("Brass", 0, 56, 60, -12), "o1": ("Saw", 62, 0, -7), "o2": ("Pulse 1", 52, 0, 7), "o3": (46, -12),
               "flt": ("LP Ladder24", 48, 18, 66, 36), "eq_low": 6, "amp": (42, 64), "rel": 61},
        "p1": {"sample": ("Brass", 0, 60, 8, 0), "o1": ("Saw", 58, 0, -4), "o2": ("TriSaw", 48, 0, 4), "o3": (26, -12),
               "flt": ("LP Fat12", 34, 20, 48, 90), "eq_low": 4, "amp": (52, 0)},
    },
    {
        "name": "Solina Choir Drn",
        "mfx1": (2049, "phaser", {"speed": "0.25Hz", "depth": "94", "feedback": "40", "phase": "-180", "dryWet": "64"}),
        "p2": {"sample": ("Strings", 6, 56, 63, 0), "o1": ("Cluster1", 60, 0, -8), "o2": ("Saw", 56, 0, 8), "o3": (42, -12),
               "flt": ("LP Fat12", 52, 18, 48, 34), "eq_low": 5, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("TriSaw", 64, 0, -5), "o2": ("Square", 46, 0, 5), "o3": (32, -12),
               "flt": ("LP Fat12", 32, 22, 54, 90), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Sub Fifth Drone",
        "mfx1": (1536, "chorus", {"speed": "0.20Hz", "depth": "52", "feedback": "-10", "phase": "90", "dryWet": "60"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -6), "o2": ("Triangle", 56, 7, 6), "o3": (54, -12),
               "flt": ("LP Ladder24", 46, 20, 74, 36), "eq_low": 6, "amp": (44, 64), "rel": 61},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -5), "o2": ("Pulse 2", 54, 0, 5), "o3": (34, -12),
               "flt": ("LP Fat12", 32, 24, 60, 92), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Juno Chorus Drn",
        "mfx1": (1536, "chorus", {"speed": "0.35Hz", "depth": "64", "feedback": "-6", "phase": "90", "dryWet": "64"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Pulse 1", 64, 0, -8), "o2": ("Saw", 58, 0, 8), "o3": (48, -12),
               "flt": ("LP Fat12", 50, 18, 56, 36), "eq_low": 5, "amp": (42, 64), "rel": 61},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("TriSaw", 64, 0, -4), "o2": ("Pulse 2", 52, 0, 4), "o3": (30, -12),
               "flt": ("LP Fat12", 34, 20, 48, 90), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Tangerine Drone",
        "mfx1": (2049, "phaser", {"speed": "0.19Hz", "depth": "86", "feedback": "36", "phase": "-180", "dryWet": "60"}),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -7), "o2": ("Pulse 2", 56, 0, 7), "o3": (50, -12),
               "flt": ("LP Ladder24", 46, 22, 68, 38), "eq_low": 6, "amp": (44, 64), "rel": 61},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 64, 0, -5), "o2": ("TriSaw", 54, 0, 5), "o3": (32, -12),
               "flt": ("LP Fat12", 34, 22, 56, 90), "eq_low": 4, "amp": (56, 0)},
    },
    {
        "name": "Deep Earth Drone",
        "mfx1": (1536, "chorus", {"speed": "0.18Hz", "depth": "54", "feedback": "-12", "phase": "90", "dryWet": "62"}),
        "p2": {"sample": ("Strings", 3, 60, 63, -12), "o1": ("Sine", 62, 0, -5), "o2": ("Saw", 56, 0, 5), "o3": (56, -12),
               "flt": ("LP Ladder24", 44, 18, 64, 34), "eq_low": 6, "amp": (44, 64), "rel": 62},
        "p1": {"sample": ("Chinese Winds", 0, 48, 10, 0), "o1": ("TriSaw", 60, 0, -4), "o2": ("Triangle", 50, 0, 4), "o3": (28, -12),
               "flt": ("LP Fat12", 32, 18, 42, 88), "eq_low": 4, "amp": (52, 0)},
    },
]

def build_patch(spec):
    p = copy.deepcopy(template_patch)
    name = spec["name"]
    p["metadata"]["name"] = name
    p["metadata"]["category"] = "Split-DroLead"
    p["metadata"]["created"] = now_iso
    p["metadata"]["modified"] = now_iso

    set_global(p, "systemParameters",
               englishName=name,
               chineseName=name,
               patchCategory="Split-DroLead",
               part1LowNote="60",
               part1TopNote="127",
               part2LowNote="0",
               part2TopNote="59")
    set_global(p, "globalParameters",
               part1Level="64",
               part2Level="54",
               mfx1SendLevel="110",
               mfx2SendLevel="95",
               reverbSendLevel="220",
               reverbLevel="840",
               patchLevel="780")

    fx_type, fx_sub, fx_params = spec["mfx1"]
    set_mfx1(p, fx_type, fx_sub, fx_params)

    # Configure Part 2 (Drone) and Part 1 (Solo)
    for part_key, cfg, is_drone in [("part2", spec["p2"], True), ("part1", spec["p1"], False)]:
        plist = p["patch"][part_key]
        sb, pc, slev, srel, ssemi = cfg["sample"]
        set_mod(plist, "sample", sampleBank=sb, samplePc=pc, level=slev, samplerelease=srel, semi=ssemi)

        w1, l1, s1, f1 = cfg["o1"]
        set_mod(plist, "osc1", wav1=w1, level=l1, semitone=s1, fineTune=f1)

        w2, l2, s2, f2 = cfg["o2"]
        set_mod(plist, "osc2", wav1=w2, level=l2, semitone=s2, fineTune=f2)

        l3, s3 = cfg["o3"]
        set_mod(plist, "osc3", level=l3, semitone=s3)

        ftype, cut, res, drv, bcut = cfg["flt"]
        set_mod(plist, "filter", filterType=ftype, cutoff=cut, resonance=res, drive=drv, breathTocutoff=bcut)

        set_mod(plist, "eq", lowFreq="100Hz", lowGain=cfg["eq_low"], mid1Freq="420Hz", mid1Gain=2)

        slev_amp, init_amp = cfg["amp"]
        set_mod(plist, "amp", synthLevel=slev_amp, ampInitLevel=init_amp)

        if is_drone:
            set_mod(plist, "env2", attack=44, sustain=64, release=cfg["rel"])

    return p

# Update Bank F - Floyd.diobank (slots 20..39)
bank["metadata"]["modified"] = now_iso
for i, spec in enumerate(SPECS):
    slot = 20 + i
    patch_obj = build_patch(spec)
    h = make_hash(patch_obj)
    bank["patches"][h] = patch_obj
    bank["preset_index"][slot] = {
        "slot": slot,
        "hash": h,
        "name": spec["name"],
        "category": "Split-DroLead",
        "isEmpty": False,
    }

with gzip.open(BANK_PATH, "wt", encoding="utf-8") as f:
    json.dump(bank, f, indent=4)

# Also write standalone 20-patch pack (slots 0..19, rest Init from bank slot 40)
pack = {
    "version": 1,
    "metadata": {
        "name": "Drones 20 Dik En Warm",
        "isFactory": False,
        "modified": now_iso,
        "created": now_iso,
    },
    "preset_index": [],
    "patches": {},
}
init_entry = bank["preset_index"][40]
init_hash = init_entry["hash"]
pack["patches"][init_hash] = bank["patches"][init_hash]

for i, spec in enumerate(SPECS):
    slot_entry = copy.deepcopy(bank["preset_index"][20 + i])
    slot_entry["slot"] = i
    pack["preset_index"].append(slot_entry)
    pack["patches"][slot_entry["hash"]] = bank["patches"][slot_entry["hash"]]

for i in range(20, 128):
    e = copy.deepcopy(init_entry)
    e["slot"] = i
    pack["preset_index"].append(e)

with gzip.open(PACK_PATH, "wt", encoding="utf-8") as f:
    json.dump(pack, f, indent=4)

print("Successfully built 20 patches into Bank F - Floyd.diobank (slots 20-39) and Drones_20_Dik_En_Warm.diobank (slots 0-19)!")
