import copy
import gzip
import hashlib
import json
from datetime import datetime, timezone

BANK_PATH = "/Users/petervroon/Documents/ASM/Diosynth/Patch/User/Bank F - Floyd.diobank"
WATER_PACK_PATH = "/Users/petervroon/Documents/ASM/Diosynth/Patch/User/Waterval_En_Water_Drones_10.diobank"

with gzip.open(BANK_PATH, "rt", encoding="utf-8") as f:
    bank = json.load(f)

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

def set_reverb(patch_dict, rev_time="7200", pre_delay="65"):
    for item in patch_dict["patch"]["global"]:
        if item["name"] == "globalReverb":
            item["subModules"] = [{"name": "globalReverb", "parameters": {
                "reverbTime": str(rev_time),
                "preDelay": str(pre_delay),
                "hiCutoff": "70Hz",
                "loCutoff": "5.50KHz",
            }}]
            return

def make_hash(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.md5(raw).hexdigest()

WATER_SPECS = [
    {
        "name": "Waterval Drone",
        "mfx1": (1536, "chorus", {"speed": "0.18Hz", "depth": "56", "feedback": "-10", "phase": "90", "dryWet": "64"}),
        "rev": ("7500", "65"),
        "noise": (54, "0.14Hz", "SINE", 95, 110),
        "p2": {"sample": ("Strings", 7, 58, 63, 0), "o1": ("Sine", 60, 0, -5), "o2": ("Saw", 46, 0, 5), "o3": (48, -12),
               "flt": ("LP Fat12", 52, 18, 42, 32), "eq_low": 6, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("TriSaw", 62, 0, -4), "o2": ("Triangle", 52, 0, 4), "o3": (28, -12),
               "flt": ("LP Fat12", 32, 18, 40, 88), "eq_low": 4, "amp": (54, 0)},
    },
    {
        "name": "Rustig Beekje Drn",
        "mfx1": (1536, "chorus", {"speed": "0.22Hz", "depth": "52", "feedback": "-12", "phase": "90", "dryWet": "64"}),
        "rev": ("6800", "55"),
        "noise": (42, "0.35Hz", "S&H", 110, 140),
        "p2": {"sample": ("Strings", 6, 54, 63, 0), "o1": ("Triangle", 58, 0, -5), "o2": ("Sine", 52, 0, 5), "o3": (42, -12),
               "flt": ("LP Fat12", 48, 34, 30, 30), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Chinese Winds", 0, 52, 10, 0), "o1": ("Triangle", 56, 0, -4), "o2": ("Sine", 46, 0, 4), "o3": (24, -12),
               "flt": ("LP Fat12", 34, 16, 32, 86), "eq_low": 4, "amp": (50, 0)},
    },
    {
        "name": "Oceaan Golf Drone",
        "mfx1": (1536, "chorus", {"speed": "0.14Hz", "depth": "60", "feedback": "-8", "phase": "90", "dryWet": "64"}),
        "rev": ("8000", "70"),
        "noise": (56, "0.09Hz", "SINE", 140, 120),
        "p2": {"sample": ("Strings", 7, 56, 63, -12), "o1": ("Cluster1", 58, 0, -6), "o2": ("Sine", 54, 0, 6), "o3": (52, -12),
               "flt": ("LP Ladder24", 46, 20, 44, 30), "eq_low": 6, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 60, 0, -4), "o2": ("Triangle", 52, 0, 4), "o3": (30, -12),
               "flt": ("LP Fat12", 30, 20, 44, 90), "eq_low": 4, "amp": (54, 0)},
    },
    {
        "name": "Regenwoud Drone",
        "mfx1": (2049, "phaser", {"speed": "0.16Hz", "depth": "84", "feedback": "32", "phase": "-180", "dryWet": "58"}),
        "rev": ("7200", "60"),
        "noise": (46, "0.24Hz", "RAND", 100, 130),
        "p2": {"sample": ("Strings", 7, 54, 63, 0), "o1": ("Cluster2", 56, 0, -6), "o2": ("Sine", 50, 0, 6), "o3": (44, -12),
               "flt": ("LP Fat12", 50, 22, 34, 30), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Chinese Winds", 0, 50, 10, 0), "o1": ("TriSaw", 56, 0, -4), "o2": ("Sine", 48, 0, 4), "o3": (24, -12),
               "flt": ("LP Fat12", 32, 18, 36, 88), "eq_low": 4, "amp": (50, 0)},
    },
    {
        "name": "B3 Waterval Drn",
        "mfx1": (1792, "rotary", {"speed": "1.05Hz", "drive": "40", "dryWet": "62"}),
        "rev": ("7000", "55"),
        "noise": (48, "0.16Hz", "SINE", 90, 100),
        "p2": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Square", 60, 0, -6), "o2": ("Sine", 54, 0, 6), "o3": (46, -12),
               "flt": ("LP Fat12", 54, 18, 56, 32), "eq_low": 6, "amp": (42, 64), "rel": 61},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 62, 0, -5), "o2": ("TriSaw", 54, 0, 5), "o3": (32, -12),
               "flt": ("LP Fat12", 34, 22, 52, 90), "eq_low": 4, "amp": (54, 0)},
    },
    {
        "name": "Bergbeek Strings",
        "mfx1": (1536, "chorus", {"speed": "0.24Hz", "depth": "54", "feedback": "-10", "phase": "90", "dryWet": "64"}),
        "rev": ("7200", "60"),
        "noise": (44, "0.42Hz", "S&H", 105, 135),
        "p2": {"sample": ("Strings", 7, 62, 63, 0), "o1": ("Saw", 56, 0, -7), "o2": ("TriSaw", 52, 0, 7), "o3": (44, -12),
               "flt": ("LP Fat12", 50, 28, 38, 32), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Strings", 0, 56, 12, 0), "o1": ("TriSaw", 52, 0, -4), "o2": ("Triangle", 44, 0, 4), "o3": (24, -12),
               "flt": ("LP Fat12", 34, 18, 34, 88), "eq_low": 4, "amp": (48, 0)},
    },
    {
        "name": "Spa Water Drone",
        "mfx1": (1536, "chorus", {"speed": "0.15Hz", "depth": "58", "feedback": "-14", "phase": "90", "dryWet": "64"}),
        "rev": ("8200", "75"),
        "noise": (46, "0.12Hz", "SINE", 85, 110),
        "p2": {"sample": ("Strings", 6, 52, 63, 0), "o1": ("Sine", 64, 0, -5), "o2": ("Triangle", 54, 0, 5), "o3": (48, -12),
               "flt": ("LP Fat12", 46, 16, 28, 28), "eq_low": 6, "amp": (42, 64), "rel": 63},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Triangle", 62, 0, -4), "o2": ("Sine", 54, 0, 4), "o3": (26, -12),
               "flt": ("LP Fat12", 30, 16, 30, 86), "eq_low": 4, "amp": (52, 0)},
    },
    {
        "name": "Misty Falls Drn",
        "mfx1": (2049, "phaser", {"speed": "0.17Hz", "depth": "92", "feedback": "42", "phase": "-180", "dryWet": "64"}),
        "rev": ("7600", "65"),
        "noise": (52, "0.15Hz", "SINE", 100, 120),
        "p2": {"sample": ("Strings", 7, 58, 63, 0), "o1": ("Horizon1", 58, 0, -7), "o2": ("Saw", 50, 0, 7), "o3": (46, -12),
               "flt": ("LP Fat12", 48, 20, 42, 34), "eq_low": 5, "amp": (40, 64), "rel": 62},
        "p1": {"sample": ("Mute", 0, 0, 0, 0), "o1": ("Saw", 62, 0, -5), "o2": ("TriSaw", 52, 0, 5), "o3": (32, -12),
               "flt": ("LP Fat12", 32, 22, 48, 90), "eq_low": 4, "amp": (54, 0)},
    },
    {
        "name": "Nachtregen Pad",
        "mfx1": (1536, "chorus", {"speed": "0.18Hz", "depth": "50", "feedback": "-12", "phase": "90", "dryWet": "60"}),
        "rev": ("7800", "65"),
        "noise": (48, "0.20Hz", "RAND", 80, 115),
        "p2": {"sample": ("Strings", 3, 56, 63, -12), "o1": ("Saw", 56, 0, -6), "o2": ("Sine", 54, 0, 6), "o3": (50, -12),
               "flt": ("LP Ladder24", 44, 18, 46, 30), "eq_low": 6, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Brass", 2, 54, 10, 0), "o1": ("Triangle", 56, 0, -4), "o2": ("Sine", 46, 0, 4), "o3": (26, -12),
               "flt": ("LP Fat12", 30, 18, 38, 88), "eq_low": 4, "amp": (50, 0)},
    },
    {
        "name": "Zen River Drone",
        "mfx1": (1536, "chorus", {"speed": "0.16Hz", "depth": "56", "feedback": "-12", "phase": "90", "dryWet": "64"}),
        "rev": ("7500", "65"),
        "noise": (44, "0.28Hz", "S&H", 95, 130),
        "p2": {"sample": ("Strings", 6, 54, 63, 0), "o1": ("Cluster1", 56, 0, -5), "o2": ("Sine", 54, 0, 5), "o3": (46, -12),
               "flt": ("LP Fat12", 48, 24, 34, 30), "eq_low": 6, "amp": (42, 64), "rel": 62},
        "p1": {"sample": ("Chinese Winds", 0, 52, 10, 0), "o1": ("Triangle", 56, 0, -4), "o2": ("Sine", 48, 0, 4), "o3": (24, -12),
               "flt": ("LP Fat12", 32, 16, 32, 86), "eq_low": 4, "amp": (50, 0)},
    },
]

def build_water_patch(spec):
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
               mfx2SendLevel="110",
               reverbSendLevel="240",
               reverbLevel="860",
               patchLevel="780")

    fx_type, fx_sub, fx_params = spec["mfx1"]
    set_mfx1(p, fx_type, fx_sub, fx_params)
    set_reverb(p, *spec["rev"])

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
            set_mod(plist, "env2", attack=48, sustain=64, release=cfg["rel"])
            n_lvl, lfo_spd, lfo_type, flt_depth, pan_depth = spec["noise"]
            set_mod(plist, "noise", level=n_lvl, pan=0)
            set_mod(plist, "lfo1", type=lfo_type, speed=lfo_spd, trigsync="Free", mode="LFO", smooth=40)
            set_mod(plist, "lfo2", type="SINE", speed="0.11Hz", trigsync="Free", mode="LFO")
            set_mod(plist, "mod4", source="LFO1", destination="Filter Cutoff", depth=flt_depth)
            set_mod(plist, "mod5", source="LFO2", destination="NOISE Pan", depth=pan_depth)

    return p

bank["metadata"]["modified"] = now_iso
for i, spec in enumerate(WATER_SPECS):
    slot = 40 + i
    patch_obj = build_water_patch(spec)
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

# Standalone 10-patch water bank
pack = {
    "version": 1,
    "metadata": {
        "name": "Waterval En Water Drones",
        "isFactory": False,
        "modified": now_iso,
        "created": now_iso,
    },
    "preset_index": [],
    "patches": {},
}
init_entry = bank["preset_index"][50]
init_hash = init_entry["hash"]
pack["patches"][init_hash] = bank["patches"][init_hash]

for i in range(10):
    slot_entry = copy.deepcopy(bank["preset_index"][40 + i])
    slot_entry["slot"] = i
    pack["preset_index"].append(slot_entry)
    pack["patches"][slot_entry["hash"]] = bank["patches"][slot_entry["hash"]]

for i in range(10, 128):
    e = copy.deepcopy(init_entry)
    e["slot"] = i
    pack["preset_index"].append(e)

with gzip.open(WATER_PACK_PATH, "wt", encoding="utf-8") as f:
    json.dump(pack, f, indent=4)

print("Successfully built 10 waterfall & water drone patches into Bank F (slots 40-49) and Waterval_En_Water_Drones_10.diobank!")
