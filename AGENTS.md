# 🎷 ASM Diosynth ("dyosynth" / "diosynth") — Projectcontext & AI-Werkafspraken
# ==============================================================================
# Dit bestand wordt automatisch gelezen door Antigravity zodra deze workspace actief is.

## 0. Projectidentiteit & Directe Context voor Antigravity
Wanneer Peter Vroon spreekt over **"Diosynth"**, **"dyosynth"**, **"patches"**, **"drones"**, **"banken"** of **".diobank"**, gaat het **altijd** over zijn **ASM Diosynth** blaassynthesizer (Ashun Sound Machines).

### Strikt Beleid: Lokaal Alleen voor de Diosynth, Verder Alleen via GitHub
- **Lokaal op de Mac (uitsluitend voor ASM Diosynth Manager / hardware):**
  Alleen `.diobank`-patchbestanden in `/Users/petervroon/Documents/ASM/Diosynth/Patch/User/` (met Factory-referenties in `/Users/petervroon/Documents/ASM/Diosynth/Patch/Packs/`). Maak **nooit** thuismap-symlinks (`~/diosynth` / `~/dyosynth`) of losse lokale bestanden aan.
- **Alles daarbuiten 100% Online via GitHub:**
  - GitHub Repository: `https://github.com/petervroon-tech/diosynth`
  - Live Webapp & Communicatie-Studio: `https://petervroon-tech.github.io/diosynth/`
  - GitHub Issues (Aanvragen): `https://github.com/petervroon-tech/diosynth/issues`

### Huidige Indeling van `Bank F - Floyd.diobank` (Hoofdbank, 128 slots `0..127`)
- **Slot 0–13 (`#001–#014`):** Pink Floyd & Michael Brecker Leads / Pads / Sax
- **Slot 14–18 (`#015–#019`):** `A1 Dream Drone` t/m `A1 Choir Drone` (`Split-DroLead` basis-templates)
- **Slot 19–38 (`#020–#039`):** 20 Dikke & Warme Drones (Hammond B3, Strings, Moog, Oberheim, Choir, Brass) -> ook los in `Drones_20_Dik_En_Warm.diobank`
- **Slot 39–48 (`#040–#049`):** 10 Waterval & Water Drones -> ook los in `Waterval_En_Water_Drones_10.diobank`
- **Slot 49–54 (`#050–#055`):** 6 Doedelzak Drones (Highland, Uilleann, Open Fifth, Smallpipes, Medieval, Cathedral) -> ook los in `Doedelzak_Drones_6.diobank`
- **Slot 55–66 (`#056–#067`):** 12 Wereldfluit Drones (Shakuhachi, Bansuri, Andes Pan, Native Cedar, Sufi Ney, Xiao, Dizi, Irish Whistle, Fujara, Xun/Ocarina, Recorder Consort, Contrabass Flute) -> ook los in `Wereldfluit_Drones_12.diobank`
- **Slot 67–82 (`#068–#083`):** 16 Polyfone Piano- & DAW-Akkoord Presets (0% mondstuk-valsheid `biteFunc="Off"`, `glide="Off"`, `osc3="0"`, hamer-envelope: 6 Maj/Min Splits op `57/58`, 5 Universele Open Akkoorden `Sus2/1-5-8/Sus4/Add9/Quartal`, 5 Studio Akkoorden met `Joystick <-` Terts-Mute) -> ook los in `Polyfone_Piano_En_DAW_Akkoorden_16.diobank`
- **Slot 83–127 (`#084–#128`):** Vrije `Init` slots voor nieuwe aanvragen!

### Technische `.diobank` Specificaties (Verplicht bij Patch-generatie)
1. **Bestandsformaat:** Gzip-gecomprimeerde UTF-8 JSON voor User-banken (`Factory A/B/C` zijn ongecomprimeerde JSON). Altijd exact **128 entries** (`slot` `0..127`) in `preset_index`, waarbij elke `hash` overeenkomt met `md5(json.dumps(patch_obj, sort_keys=True, separators=(",", ":")))` in `patches`.
2. **Maximale Patchnaam:** Maximaal **15 tekens** voor `metadata.name`, `englishName` en `chineseName` (harde OLED-scherm & Factory-limiet).
3. **`Split-DroLead` Architectuur (Standaard voor Drones):**
   - **Part 2 = Drone (`part2LowNote="0"`, `part2TopNote="59"`, t/m `B3`):** `ampInitLevel="64"`, `samplerelease="63"`, lange `env2` release (`60..63`), gelaagd uit PCM-sample + `osc1` + `osc2` (eventueel `+7` kwint) + `osc3` (`-12` sub-octaaf) + subtiele LFO-filter/luchtbeweging.
   - **Part 1 = Solo (`part1LowNote="60"`, `part1TopNote="127"`, vanaf `C4`):** `ampInitLevel="0"`, dynamische ademcontrole (`breathTocutoff`, `Breath -> Synth Level`, `Bite -> Filter Cutoff`) met bijpassende `breathnoise`, `others` (`Attack Noise`) en `keyoff`.
4. **Gekwantiseerde EQ-tabel:** Gebruik uitsluitend geldige Diosynth EQ-strings uit de Factory-banken (zoals `lowFreq`: `102Hz`/`199Hz`/`279Hz`, `mid1Freq`: `496Hz`/`529Hz`/`833Hz`, `mid2Freq`: `1497Hz`/`1556Hz`/`3919Hz`, `hiFreq`: `5209Hz`/`5762Hz`/`6051Hz`/`6650Hz`). Valideer elke `(sampleBank, samplePc)`, `wav1` en `filterType` altijd tegen `Factory A/B/C Bank.diobank`.

### Vaste Workflow bij Elk Nieuw Verzoek van Peter
1. Genereer de nieuwe patches in de eerstvolgende vrije `Init`-slots van `Bank F - Floyd.diobank` én als los `.diobank`-pakket.
2. Kopieer de bijgewerkte `.diobank`-bestanden **altijd naar beide locaties**:
   - `/Users/petervroon/Documents/ASM/Diosynth/Patch/User/` (direct beschikbaar in ASM Diosynth Manager)
   - `/Users/petervroon/.gemini/antigravity/scratch/diosynth/banks/` (voor GitHub backup & download)
3. Bewaar het Python-generatiescript in `scripts/` en draai `python3 build.py` zodat `data.js` en `version.json` automatisch alle nieuwe patches in de online webapp tonen.
4. Commit en push direct naar `origin main` op GitHub en controleer dat de 2-stage GitHub Actions workflow slaagt.

---

## 1. GitHub Pages CI/CD Standaard: 2-Stage Deployment Workflow
Elke applicatie die voor Peter Vroon wordt gebouwd, MOET ALTIJD direct worden uitgerust met een werkende GitHub Actions deployment workflow in `.github/workflows/deploy.yml` met gesplitste `build` en `deploy` jobs.

## 2. Release & Integriteit Standaard (`build.py` & `version.json`)
- `build.py` leest automatisch alle `.diobank`-banken in `banks/` uit, genereert `data.js`, valideert `index.html`, `app.js`, `style.css` en werkt `version.json` bij.
- De Info-modal in de webapp toont altijd de actuele versie, build, bijwerkdatum en changelog (`features`) met een `✓ Altijd Actueel` badge.

## 3. Alleen Online via GitHub Standaard
- Alle wijzigingen worden direct vastgelegd in Git en gepusht naar `https://github.com/petervroon-tech/diosynth`.
- GitHub Actions publiceert automatisch naar `https://petervroon-tech.github.io/diosynth/`.

## 4. UI & Design Standaard: "Smooth, Donker & Nooit Lomp of Wit Vierkant"
- Afgeronde pil-vormen (`border-radius: 999px`) en kaarten (`16px`).
- Donkere glas-esthetiek (`#090e1a`, `backdrop-filter: blur(16px)`, neon randen `rgba(0, 242, 254, 0.35)`).

## 5. Mobile-First & Tablet Randvoorwaarden (KISS: Single-Focus Intent)
- Direct het patch- en bankenoverzicht bij openen, tactiele tap-respons (`scale(0.96)`), safe-area insets en vloeiende touch-scroll.
