# 🎷 ASM Diosynth — Patch Studio & Communicatie-Hub (Peter Vroon)

Centrale werkplek, patch-bibliotheek en communicatie-repository voor de **ASM Diosynth** blaassynthesizer van Peter Vroon.

🌐 **Live Patch Catalogus & Aanvraag-Studio:**  
👉 **[https://petervroon-tech.github.io/diosynth/](https://petervroon-tech.github.io/diosynth/)**

---

## 💬 Hoe communiceer je nieuwe geluiden of aanpassingen?

### 1. Hier in Antigravity (Aanbevolen)
Open in Antigravity de map **`~/diosynth`** (of **`~/dyosynth`**, of het bestand `diosynth.code-workspace` zodat óók je `Documents/ASM/Diosynth/Patch/User`-map direct in de zijbalk staat).  
Doordat `AGENTS.md` in deze map alle technische details van je Diosynth kent, hoef je in een nieuw gesprek alleen maar kort te typen wat je wilt, bijvoorbeeld:
- *"Maak 8 nieuwe koor- en kerkorgel-drones"*
- *"Maak slot 50 (Uilleann PipDrn) iets warmer met meer galm"*
- *"Voeg 6 Tibetaanse en oosterse meditatie-drones toe"*

Antigravity zet de nieuwe `.diobank`-bestanden dan automatisch klaar in **ASM Diosynth Manager** (`~/Documents/ASM/Diosynth/Patch/User/`) én werkt deze GitHub-repository + website bij.

### 2. Via GitHub of de Online Webapp
- **Via de Webapp:** Open [petervroon-tech.github.io/diosynth](https://petervroon-tech.github.io/diosynth/) en tik rechtsboven op **💬 Nieuw Geluid**. Je kunt daar met één tik een kant-en-klare Antigravity-opdracht kopiëren of direct een GitHub-verzoek (Issue) inschieten.
- **Via GitHub Issues:** Ga naar het tabblad **[Issues → New Issue](https://github.com/petervroon-tech/diosynth/issues/new/choose)** en kies **🎷 Nieuwe Diosynth Patches / Drones Aanvragen**.
- **Via `WENSENLIJST.md`:** Noteer losse ideeën in `WENSENLIJST.md` in deze map en zeg in Antigravity: *"Werk mijn wensenlijst uit"*.

---

## 📦 Meegeleverde `.diobank` Bestanden (in `banks/` én `~/Documents/ASM/Diosynth/Patch/User/`)

| Bestand | Inhoud | Slots |
| :--- | :--- | :--- |
| **`Bank F - Floyd.diobank`** | Complete verzamelbank (67 actieve patches + 61 vrije `Init`-slots) | `#001–#067` |
| **`Floyd & Brecker.diobank`** | Pink Floyd & Michael Brecker Leads, Pads, Sax & eerste 5 Dream Drones | `#001–#019` |
| **`Drones_20_Dik_En_Warm.diobank`** | 20 Dikke & Warme Drones (Hammond B3, Strings, Moog, Oberheim, Choir, Brass) | `#001–#020` |
| **`Waterval_En_Water_Drones_10.diobank`** | 10 Waterval, Beek, Oceaan & Regenwoud Drones | `#001–#010` |
| **`Doedelzak_Drones_6.diobank`** | 6 Doedelzak Drones (Highland, Uilleann, Open Fifth, Smallpipes, Medieval, Cathedral) | `#001–#006` |
| **`Wereldfluit_Drones_12.diobank`** | 12 Wereldfluit Drones (Shakuhachi, Bansuri, Panfluit, Native Cedar, Sufi Ney, Xiao, Dizi, Irish Whistle, Fujara, Xun/Ocarina, Blokfluit Consort, Contrabasfluit) | `#001–#012` |

## 🛠️ Scripts (`scripts/`)
- `build_20_drones.py` — Generator voor de 20 dikke & warme drones.
- `build_10_water_drones.py` — Generator voor de 10 waterval- & waterdrones.
- `build_bagpipe_and_flute_drones.py` — Generator voor de 6 doedelzak- en 12 wereldfluit-drones.
- `sync_to_diosynth_manager.py` — Kopieert alle `.diobank`-bestanden vanuit `banks/` naar `~/Documents/ASM/Diosynth/Patch/User/`.
