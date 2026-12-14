#!/usr/bin/env python3
import os
import sys
import gzip
import json
import argparse
import subprocess
from datetime import datetime, timezone

APP_NAME = "ASM Diosynth Patch Studio"
DEFAULT_VERSION = "1.0.0"

# Human-readable labels for ASM Diosynth ROM Sample Banks + PCs
SAMPLE_LABELS = {
    ("Mute", "0"): "Geen PCM (Puur Synth)",
    ("Brass", "0"): "Trumpet",
    ("Brass", "2"): "Classical Trumpet",
    ("Chinese Winds", "0"): "BangDi (Bamboefluit)",
    ("Chinese Winds", "1"): "BangDi met Yi",
    ("Chinese Winds", "2"): "QuDi / Dizi (Membraan-bamboefluit)",
    ("Chinese Winds", "6"): "Xiao (Verticale Bamboefluit)",
    ("Chinese Winds", "7"): "Xiao Velocity (Expressief)",
    ("Chinese Winds", "8"): "Xun (Oeroude Kleifluit)",
    ("Chinese Winds", "9"): "GuanZi (Cilindrisch Dubbelriet)",
    ("Chinese Winds", "11"): "SuoNa (Schalmei / Kegeldubbelriet)",
    ("Chinese Winds", "12"): "HuLuSi (Kalebas-rietpijp)",
    ("Chinese Winds", "13"): "HuLuSi QiChan (Iers/Riet-karakter)",
    ("Chinese Winds", "14"): "LuSheng 1 (Meerstemmig Rietorgel)",
    ("Chinese Winds", "15"): "LuSheng 2 (Rietensemble)",
    ("Harmonicas", "6"): "Italian Musette",
    ("Harmonicas", "7"): "French Musette (Zwevend Riet)",
    ("Harmonicas", "8"): "Master Accordion",
    ("Harmonicas", "9"): "Solo Accordion",
    ("Harmonicas", "10"): "Tango Accordion",
    ("Saxophones", "17"): "Tenor Sax Subtone",
    ("Saxophones", "24"): "Bassoon (Fagot Dubbelriet)",
    ("Saxophones", "25"): "Bassoon Vibrato",
    ("Saxophones", "26"): "Contrabassoon (Contrafagot)",
    ("Saxophones", "27"): "Contrabassoon Vibrato",
    ("Saxophones", "28"): "Obassoon (Hout-Dubbelriet)",
    ("Saxophones", "30"): "Jazz Flute",
    ("Saxophones", "35"): "Singing Flute (Hese Ney-klank)",
    ("Saxophones", "36"): "Tull Flute",
    ("Saxophones", "40"): "Alto Flute Dark",
    ("Saxophones", "42"): "Alto Flute Dark Vibrato",
    ("Saxophones", "43"): "Bass Flute (Basfluit)",
    ("Saxophones", "45"): "Contra-Alto Flute",
    ("Saxophones", "47"): "Contrabass Flute",
    ("Saxophones", "48"): "Sub-Contrabass Flute",
    ("Saxophones", "51"): "Bamboo Flute (Bansuri)",
    ("Saxophones", "52"): "Wooden Fipple Flute (Native Cedar)",
    ("Saxophones", "53"): "Tin Whistle",
    ("Saxophones", "54"): "Irish Low Whistle",
    ("Saxophones", "55"): "Classical Flute",
    ("Saxophones", "58"): "Oboe (Hobo)",
    ("Saxophones", "59"): "English Horn (Althobo)",
    ("Saxophones", "62"): "Bass Clarinet",
    ("Saxophones", "63"): "Ocarina (Kleifluit)",
    ("Saxophones", "65"): "Alto Recorder",
    ("Saxophones", "66"): "Tenor Recorder (Tenorblokfluit)",
    ("Saxophones", "67"): "Bass Recorder (Basblokfluit)",
    ("Saxophones", "68"): "Pan Flute (Andes Zampoña)",
    ("Saxophones", "69"): "Shakuhachi (Japanse Bamboefluit)",
    ("Saxophones", "70"): "Blown Bottle",
    ("Saxophones", "71"): "Whistle",
    ("Strings", "0"): "Violin Vibrato",
    ("Strings", "2"): "Viola",
    ("Strings", "3"): "Cello",
    ("Strings", "6"): "String Ensemble",
    ("Strings", "7"): "Lush Strings Section",
    ("Strings", "10"): "Choir Oohs",
    ("Strings", "11"): "Choir Aahs",
}

PATCH_DESCRIPTIONS = {
    "Highland BagDrn": ("doedelzak", "Schotland", "Schotse Great Highland Bagpipe: dubbelriet bas-drone + twee zwevende tenor-drones met MS-20 neusresonantie en felle GuanZi Highland chanter."),
    "Uilleann PipDrn": ("doedelzak", "Ierland", "Warme Ierse Uilleann Pipes: houtige bas- en kwint-regulator (+7) drone onder B3 met een zangerige Ierse chanter en zachte glide vanaf C4."),
    "Fifth Pipe Drn": ("doedelzak", "Keltisch", "Keltische Open-Kwint Power Drone: contrafagot-riet met grondtoon, reine kwint (+7) en sub-octaaf (-12) plus Engelse hoorn / Border chanter."),
    "Smallpipes Drn": ("doedelzak", "Northumbria", "Intieme Northumbrian / Scottish Smallpipes: fluwelen kamer-doedelzak met zachte balg-rietdrone en warme hobo/smallpipe solo."),
    "Medieval PipDrn": ("doedelzak", "Middeleeuwen", "Middeleeuwse markt-doedelzak: aardse French Musette & kwint-drone met rauwe MS-20 resonantie en vurige SuoNa schalmei-solo."),
    "Cathedral Pipes": ("doedelzak", "Cinematic", "Episch doedelzak-ensemble in een 8,2s kathedraalgalm: meerstemmig LuSheng pijpenkoor als drone met majestueuze solo-pipe."),
    "Shakuhachi Drn": ("fluit", "Japan", "Japanse Zen bamboe-luchtdrone met langzame windbeweging onder B3 en authentieke Shakuhachi met meri/kari bamboe-aanzet vanaf C4."),
    "Bansuri RagaDrn": ("fluit", "India", "Hypnotische Indiase Tanpura grondtoon+kwint (Sa-Pa) phaser-drone met Hindoestaanse bamboe Bansuri en soepele raga-glide."),
    "Andes Pan Drone": ("fluit", "Andes (Peru/Bolivia)", "Warme holle Zampoña rietpijp-kwintdrone met 8,0s berg-echo en expressieve Panfluit met karakteristieke buis-aanzet."),
    "Native CedarDrn": ("fluit", "Noord-Amerika", "Tweestemmige cederhouten canyon-drone (grondtoon + kwint in 8,4s rotsgalm) met warme houten Native American fipple-fluit."),
    "Sufi Ney Drone": ("fluit", "Midden-Oosten", "Mystieke ademende woestijndrone met hese, vocale Perzisch/Turkse Soefi Ney rietfluit en rijke ademruis."),
    "Xiao Zen Drone": ("fluit", "China (Klassiek)", "Diepe meditatieve bamboe-drone onder B3 gecombineerd met een dynamische verticale Chinese Xiao bamboefluit."),
    "Dizi Bamboo Drn": ("fluit", "China (Membraan)", "Zingende bamboe-kwintdrone met heldere dimo-membraan boventonen en levendige QuDi / Dizi solofluit."),
    "Irish Whstl Drn": ("fluit", "Ierland", "Mistige Keltische Low-Whistle grondtoon+kwint drone met brede chorus en warme Ierse TinWhistleLow solo."),
    "Fujara Ovrt Drn": ("fluit", "Slowakije", "Diepe 1,8m Slowaakse herders-boventoonfluit drone met harmonische filter-sweep en Fujara solo waarbij adem door de boventonen bladert."),
    "Clay Xun Ocarin": ("fluit", "Oud-China / Amerika", "Oeroude holle aardewerk-vatdrone (lage Ocarina + Sine) met aardse Xun kleifluit en zachte wind-aanzet."),
    "Recorder CnsDrn": ("fluit", "Europa (Renaissance)", "Meerstemmig houten basblokfluit-consort met kwint-drone in kapelgalm en zoete tenorblokfluit solo."),
    "ContraBass FlDr": ("fluit", "Orkestraal", "Sub-diepe orkestrale contrabasfluit luchtkolom-drone met fluwelen donkere altfluit (met vibrato) erboven."),
}


def get_git_hash() -> str:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=True,
        )
        return res.stdout.strip()
    except Exception:
        return "online"


def load_diobank(path):
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    except gzip.BadGzipFile:
        with open(path, "rt", encoding="utf-8") as f:
            return json.load(f)


def fmt_sample(mod_params):
    sb = mod_params.get("sampleBank", "Mute")
    spc = str(mod_params.get("samplePc", "0"))
    lvl = int(mod_params.get("level", "0"))
    semi = int(mod_params.get("semi", "0"))
    if sb == "Mute" or lvl == 0:
        return "Geen PCM (Puur Synth)"
    lbl = SAMPLE_LABELS.get((sb, spc), f"{sb} #{spc}")
    if semi != 0:
        lbl += f" ({semi:+d} st)"
    return f"{lbl} [lvl {lvl}]"


def fmt_oscs(mods):
    parts = []
    for k in ("osc1", "osc2"):
        m = mods.get(k, {})
        lvl = int(m.get("level", "0"))
        if lvl > 0:
            w = m.get("wav1", "Saw")
            semi = int(m.get("semitone", "0"))
            semi_txt = f" ({semi:+d}st)" if semi != 0 else ""
            parts.append(f"{w}{semi_txt} [{lvl}]")
    o3 = mods.get("osc3", {})
    if int(o3.get("level", "0")) > 0:
        parts.append(f"Sub {int(o3.get('semitone', '0')):+d}st [{o3.get('level')}]")
    return " + ".join(parts) if parts else "Uit (100% PCM Sample)"


def classify_slot(slot, name):
    if name in PATCH_DESCRIPTIONS:
        grp, origin, desc = PATCH_DESCRIPTIONS[name]
        return grp, origin, desc
    if 49 <= slot <= 54:
        return "doedelzak", "Doedelzak Collectie", "Doedelzak drone (≤ B3) met chanter solo (≥ C4)."
    if 55 <= slot <= 66:
        return "fluit", "Wereldfluit Collectie", "Wereldfluit drone (≤ B3) met bijpassende fluit-solo (≥ C4)."
    if 39 <= slot <= 48:
        return "water", "Natuur & Water", "Organische waterval-, beek- of oceaandrone met LFO-ruisbeweging onder B3 en expressieve solo vanaf C4."
    if 19 <= slot <= 38:
        return "warm", "Dik & Warm (B3/Strings/Synth)", "Rijke, warme orgel-, strijkers- of analoge synth-drone onder B3 met solo-lead vanaf C4."
    if 14 <= slot <= 18:
        return "floyd", "A1 Basis Drones", "Originele A1 Split-DroLead drone + solo template uit de Floyd & Brecker bank."
    return "floyd", "Pink Floyd & Brecker", "Expressieve Pink Floyd / Michael Brecker performance-patch voor de ASM Diosynth."


def generate_data_js(base_dir):
    banks_dir = os.path.join(base_dir, "banks")
    main_bank_path = os.path.join(banks_dir, "Bank F - Floyd.diobank")
    b = load_diobank(main_bank_path)

    patches_out = []
    for entry in b["preset_index"]:
        slot = entry["slot"]
        name = entry["name"]
        if name == "Init" or entry.get("isEmpty"):
            continue
        p = b["patches"][entry["hash"]]
        g_mods = {m["name"]: m for m in p["patch"]["global"]}
        sys_p = g_mods["systemParameters"]["parameters"]
        glob_p = g_mods["globalParameters"]["parameters"]

        mfx1_sub = g_mods.get("masterFx1Param", {}).get("subModules", [{}])[0]
        mfx1_name = mfx1_sub.get("name", "fx")
        rev_sub = g_mods.get("globalReverb", {}).get("subModules", [{}])[0].get("parameters", {})
        rev_ms = rev_sub.get("reverbTime", "6000")

        p1_mods = {m["name"]: m["parameters"] for m in p["patch"]["part1"]}
        p2_mods = {m["name"]: m["parameters"] for m in p["patch"]["part2"]}

        is_split = (sys_p.get("part2TopNote") == "59" and sys_p.get("part1LowNote") == "60")
        grp, origin, desc = classify_slot(slot, name)

        patches_out.append({
            "slot": slot,
            "num": f"#{slot + 1:03d}",
            "name": name,
            "category": entry["category"],
            "group": grp,
            "origin": origin,
            "desc": desc,
            "isSplit": is_split,
            "splitText": "Drone: C-1 t/m B3 · Solo: C4 t/m G9" if is_split else f"P1: {sys_p.get('part1LowNote')}..{sys_p.get('part1TopNote')} · P2: {sys_p.get('part2LowNote')}..{sys_p.get('part2TopNote')}",
            "glide": glob_p.get("glideTime", "0"),
            "mfx1": mfx1_name.capitalize(),
            "reverbSec": f"{int(rev_ms)/1000:.1f}s" if rev_ms.isdigit() else rev_ms,
            "p2Sample": fmt_sample(p2_mods.get("sample", {})),
            "p2Osc": fmt_oscs(p2_mods),
            "p2Filter": f"{p2_mods.get('filter', {}).get('filterType', '')} (Cut {p2_mods.get('filter', {}).get('cutoff', '')}, Res {p2_mods.get('filter', {}).get('resonance', '')})",
            "p1Sample": fmt_sample(p1_mods.get("sample", {})),
            "p1Osc": fmt_oscs(p1_mods),
            "p1Filter": f"{p1_mods.get('filter', {}).get('filterType', '')} (Cut {p1_mods.get('filter', {}).get('cutoff', '')}, Breath {p1_mods.get('filter', {}).get('breathTocutoff', '')})",
        })

    pack_meta = [
        ("Bank F - Floyd.diobank", "Complete Verzamelbank (Bank F)", "Alle 67 patches bij elkaar: Floyd/Brecker, 20 Dik & Warm, 10 Waterval, 6 Doedelzak & 12 Wereldfluiten (+ 61 vrije Init-slots).", "alles"),
        ("Doedelzak_Drones_6.diobank", "6 Doedelzak Drones", "Highland, Uilleann, Open-Kwint, Smallpipes, Middeleeuwse Schalmei & Cathedral Pipes.", "doedelzak"),
        ("Wereldfluit_Drones_12.diobank", "12 Wereldfluit Drones", "Shakuhachi, Bansuri, Andes Panfluit, Native Cedar, Soefi Ney, Xiao, Dizi, Irish Whistle, Fujara, Xun/Ocarina, Blokfluit & Contrabasfluit.", "fluit"),
        ("Waterval_En_Water_Drones_10.diobank", "10 Waterval & Water Drones", "Waterval, Rustig Beekje, Oceaangolf, Regenwoud, B3 Waterval, Bergbeek, Spa Water, Misty Falls, Nachtregen & Zen River.", "water"),
        ("Drones_20_Dik_En_Warm.diobank", "20 Dikke & Warme Drones", "5 Hammond B3/Leslie drones, 5 Strings drones en 10 Moog/Oberheim/Choir/Brass drones.", "warm"),
        ("Floyd & Brecker.diobank", "Floyd & Brecker Collectie", "Pink Floyd leads/pads, Michael Brecker EWI leads en de eerste 5 A1 Dream Drones.", "floyd"),
    ]
    banks_out = []
    for fn, title, bdesc, grp in pack_meta:
        fp = os.path.join(banks_dir, fn)
        if os.path.exists(fp):
            bk = load_diobank(fp)
            active_cnt = sum(1 for e in bk["preset_index"] if e["name"] != "Init" and not e.get("isEmpty"))
            banks_out.append({
                "file": fn,
                "url": f"./banks/{fn.replace(' ', '%20').replace('&', '%26')}",
                "title": title,
                "desc": bdesc,
                "group": grp,
                "activeCount": active_cnt,
                "sizeKb": round(os.path.getsize(fp) / 1024, 1),
            })

    payload = {
        "totalSlots": 128,
        "usedSlots": len(patches_out),
        "freeSlots": 128 - len(patches_out),
        "nextFreeSlot": f"#{len(patches_out) + 1:03d} (index {len(patches_out)})",
        "banks": banks_out,
        "patches": patches_out,
    }
    out_js = "window.DIOSYNTH_DATA = " + json.dumps(payload, indent=2, ensure_ascii=False) + ";\n"
    with open(os.path.join(base_dir, "data.js"), "w", encoding="utf-8") as f:
        f.write(out_js)
    print(f"  ✓ data.js gegenereerd ({len(patches_out)} actieve patches, {len(banks_out)} .diobank downloads)")


def update_version(base_dir, ci_mode=False, sha="", build_num=""):
    version_path = os.path.join(base_dir, "version.json")
    data = {}
    if os.path.exists(version_path):
        try:
            with open(version_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass

    data["app_name"] = APP_NAME
    data["version"] = data.get("version", DEFAULT_VERSION)
    cur = int(data.get("build", 1))
    if build_num:
        try:
            data["build"] = int(build_num)
        except ValueError:
            data["build"] = cur + 1
    elif ci_mode:
        data["build"] = cur + 1
    else:
        data["build"] = cur

    data["git_hash"] = sha[:7] if sha else get_git_hash()
    data["timestamp"] = datetime.now(timezone.utc).isoformat()
    if "features" not in data:
        data["features"] = [
            "Complete ASM Diosynth Patch Catalogus & Communicatie-Hub",
            "6 Doedelzak Drones & 12 Wereldfluit Drones toegevoegd aan Bank F",
        ]

    with open(version_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return data


def verify_assets(base_dir):
    required = ["index.html", "app.js", "style.css", "data.js", "version.json", "AGENTS.md"]
    missing = []
    for req in required:
        p = os.path.join(base_dir, req)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            print(f"❌ Bestand ontbreekt of is leeg: {req}")
            missing.append(req)
        else:
            print(f"  ✓ {req:<14} ({os.path.getsize(p)/1024:.1f} KB)")
    if missing:
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ci", action="store_true")
    parser.add_argument("--sha", default="")
    parser.add_argument("--build", dest="build_num", default="")
    args = parser.parse_args()

    base = os.path.dirname(os.path.abspath(__file__))
    generate_data_js(base)
    v = update_version(base, ci_mode=args.ci, sha=args.sha, build_num=args.build_num)
    print(f"✅ version.json bijgewerkt: v{v['version']} Build {v['build']} ({v['git_hash']})")
    verify_assets(base)
