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
    ("Strings", "9"): "Pizzicato / Acoustic String Strike",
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
    "Juno106 Maj Pad": ("synth80", "Roland Juno-106 (1984)", "100% pure analoge Roland Juno-106 Majeur-pad (-12, 0, +4, +7) met TriSaw + Pulse DCO's en dubbele BBD Stereo Chorus."),
    "Juno60 PWM Maj": ("synth80", "Roland Juno-60 (1982)", "Romige Roland Juno-60 Majeur-synth (-12, 0, +4, +7) met klassieke Square-sub, levendige PWM-puls en brede Dimension-D stereo chorus."),
    "Jupiter8 MajPad": ("synth80", "Roland Jupiter-8 (1981)", "Zijdezachte 4-VCO Roland Jupiter-8 analoge Majeur-pad (-12, 0, +4, +7) door een fluwelen 24dB low-pass filter."),
    "Jupiter8 SynBrs": ("synth80", "Roland Jupiter-8 Brass", "100% echte analoge Roland Jupiter-8 Saw Synth-Brass (-12, 0, +4, +7, zonder trompet-sample!) met warme filter-envelope sweep."),
    "Jupiter6 MajSyn": ("synth80", "Roland Jupiter-6 (1983)", "Krachtige analoge Roland Jupiter-6 CEM-VCO Majeur-polysynth (-12, 0, +4, +7) met rijke Saw/Pulse boventonen."),
    "Jupiter4 WarmMj": ("synth80", "Roland Jupiter-4 (1978)", "Dikke, vroege Roland Jupiter-4 Compuphonic VCO Majeur-synth (-12, 0, +4, +7) met diepe analoge ensemble-chorus."),
    "JX3P Chorus Maj": ("synth80", "Roland JX-3P (1983)", "Heldere dubbele-DCO Roland JX-3P Majeur-polysynth (-12, 0, +4, +7) met de klassieke warme Roland-chorus."),
    "JX8P Analog Maj": ("synth80", "Roland JX-8P (1985)", "100% pure dubbele-DCO Roland JX-8P analoge Majeur synth-pad (-12, 0, +4, +7) met vloeiende filter-opening."),
    "SuperJX10 Maj": ("synth80", "Roland Super JX-10", "Brede 12-stemmige Roland Super JX-10 analoge Majeur soundtrack-synth (0, +4, +7, +12) met heldere top-octaaf glans."),
    "MKS80 SuperMaj": ("synth80", "Roland MKS-80", "Rijke Roland MKS-80 'Super Jupiter' studio-rack VCO Majeur-synth (-12, 0, +4, +7) met breed analoog stereobeeld."),
    "MKS70 Dual Maj": ("synth80", "Roland MKS-70", "Zijdezachte gelaagde Roland MKS-70 Super JX Majeur-pad (-12, 0, +4, +7) met extra brede Dimension-D chorus."),
    "AlphaJuno2 Maj": ("synth80", "Roland Alpha Juno-2", "Karakteristieke warme 1985 Roland Alpha Juno-2 PWM/Saw DCO Majeur-synth (-12, 0, +4, +7) met stevige sub-oscillator."),
    "RolandD50 SynMj": ("synth80", "Roland D-50 LA Synth", "Glanzende, 100% pure Roland D-50 synthesizer-pad (0, +4, +7, +12) in een grote, warme jaren-'80 zaalgalm."),
    "JD800 Lush Maj": ("synth80", "Roland JD-800 Synth", "Rijke, gelaagde 4-oscillator Roland JD-800 Majeur synth-pad (-12, 0, +4, +7) met zijdezacht open hoog."),
    "RS505 Paraphon": ("synth80", "Roland RS-505 Synth", "100% pure analoge Roland RS-505 Paraphonic String-Synthesizer (-12, 0, +4, +7, zonder viool-sample!) door diepe ensemble-chorus."),
    "VP330 Ensemble": ("synth80", "Roland VP-330 Synth", "Warme analoge Roland VP-330 Ensemble-Synthesizer (-12, 0, +4, +7) met langzame stereo phaser en BBD chorus."),
    "SH101 Poly Maj": ("synth80", "Roland SH-101 Poly", "Het iconische vette Roland SH-101 Saw + Square + Sub geluid, opgebouwd als vol polyfoon Majeur-akkoord (-12, 0, +4, +7)!"),
    "System100m Maj": ("synth80", "Roland System-100M", "Dikke, modulaire analoge Roland System-100M VCO Majeur-synth (-12, 0, +4, +7) met rijke ladder-filter drive."),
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
            w2 = m.get("wav2", "Off")
            if w2 and w2 != "Off":
                w = f"{w}→{w2}"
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

        is_drone_split = (sys_p.get("part2TopNote") == "59" and sys_p.get("part1LowNote") == "60")
        is_majmin_split = (sys_p.get("part1TopNote") == "57" and sys_p.get("part2LowNote") == "58")
        grp, origin, desc = classify_slot(slot, name)
        if is_drone_split:
            split_txt = "Drone: C-1 t/m B3 · Solo: C4 t/m G9"
        elif is_majmin_split:
            split_txt = "Standaard (≥ Bb3): Majeur · -1 Octaaf (≤ A3): Mineur (zelfde hoogte!)"
        else:
            split_txt = "Volledig bereik (0..127): Tweehandig Stereo Akkoord (P1 Links + P2 Rechts)"

        patches_out.append({
            "slot": slot,
            "num": f"#{slot + 1:03d}",
            "name": name,
            "category": entry["category"],
            "group": grp,
            "origin": origin,
            "desc": desc,
            "isSplit": is_drone_split or is_majmin_split,
            "splitText": split_txt,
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
        ("Bank F - Floyd.diobank", "Complete Verzamelbank (Bank F)", "Alle 85 patches bij elkaar in Bank F: 18 Pure Roland Majeur Synths (#068–#085, 100% echte synth sounds), 6 Doedelzak, 12 Wereldfluiten, 10 Waterval, 20 Dik & Warm en Floyd/Brecker (+ 43 vrije Init-slots).", "alles"),
        ("Polyfone_80s_Roland_Majeur_Synths_18.diobank", "18 Pure 80s Roland Majeur Synths", "100% echte elektronische Roland Majeur-synthesizers (0% akoestische samples, 0% Akai): Juno-60/106, Jupiter-4/6/8, JX-3P/8P/10, MKS-70/80, Alpha Juno-2, D-50, JD-800, RS-505, VP-330, SH-101 & System-100M.", "synth80"),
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


def update_cache_bust(base_dir, build_num):
    idx_path = os.path.join(base_dir, "index.html")
    if not os.path.exists(idx_path):
        return
    import re
    with open(idx_path, "r", encoding="utf-8") as f:
        html = f.read()
    html_new = re.sub(r'(\./(?:style\.css|data\.js|app\.js))\?v=\d+', rf'\1?v={build_num}', html)
    if html_new != html:
        with open(idx_path, "w", encoding="utf-8") as f:
            f.write(html_new)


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
    update_cache_bust(base, v["build"])
    print(f"✅ version.json bijgewerkt: v{v['version']} Build {v['build']} ({v['git_hash']})")
    verify_assets(base)
