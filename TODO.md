# TODO

Pending follow-up work on the `1.2.0.7` branch. Tracked in this fork until
items are resolved and verified in-game.

## Equipment loadouts (Sets 1 / 2 / 3)

In-game characters can switch between three full equipment sets. The current
editor exposes only a single set via `EquipmentComponent`, which slices
`inventory.slice(51, 59)`:

| Slot | Item type |
|---|---|
| 51 | Helm |
| 52 | Necklace |
| 53 | Breast armor |
| 54 | Pants armor |
| 55, 56 | Rings |
| 57 | Offhand |
| 58 | Bag |

Inspection of the sample v14 save (`96707154/saves/0.json`) shows additional
helms/armor/rings at scattered indices (66, 67, 70, 73, 74, 76, 79, 81, …),
which suggests sets 2 and 3 share the same 130-slot `inventory[]` array but
the exact indices are unknown — empty equipment slots make the layout hard to
infer from one sample.

### Action items
- [ ] **In-game experiment** (preferred, fast): equip a unique loadout in
      set 2 in-game, save, diff against the set-1 baseline. Record which
      slot indices flip. Repeat for set 3.
- [ ] **Or** dump an `EquipmentSlotIndex`-style enum from
      `GameAssembly.dll` via Il2CppDumper to recover the exact mapping.
- [ ] Extend `Character` typing if a separate field exists; otherwise
      document the slot ranges in `EquipmentComponent`.
- [ ] Add UI affordance for switching between sets 1 / 2 / 3 inside the
      equipment card (tabs or a small selector).

## Customization UI gaps

The customization editor landed with partial sprite coverage and no color
chips. Outstanding:

- [ ] **helms / breastArmors / pantsArmors sprites** — actual textures live
      in `.bundle` files (`cab-*`) that AssetRipper's "Export Unity Project"
      does not unpack into `Texture2D/`. Alternatives: extract individual
      bundles via UABEA, or trace `Assets/Sprite/` references back to a
      packed atlas.
- [ ] **Color chips** for `skinColors`, `hairColors`, `hairShadeColors`,
      `eyeColors`, `shirtColors`, `pantsColors`. The DataBlock asset files
      carry no RGB values; colors are composed at runtime from
      `GradientMap` + `ReplacementColor` blocks. Recovering actual hex
      values requires IL2CPP-level analysis (`Il2CppDumper` + `dnSpy` /
      Ghidra).
- [ ] **Hair24 sprite** — `Miner_hair24.png` is missing from the dump while
      `Hair24.asset` exists. Re-check AssetRipper settings or pull from a
      separate bundle.
- [ ] **Label cleanup** — strip numeric prefixes from helm/armor labels
      (`10_hunterHelm` → `hunterHelm`, eventually `Hunter Helm`). One-liner
      `re.sub(r'^\d+_', '', name)` in `customization.py`, plus an optional
      camelCase-to-spaces pass.
- [ ] **`pantsArmors` off-by-one** — mapping has 65 entries but
      `PantsArmorSkinDataBlock/` ships 66 files. The duplicate-prefix pair
      (`1_BronzePantsArmorSkin` vs `1_woodPants`) currently sorts so
      `1_BronzePantsArmorSkin` wins index 1. Confirm in-game which option
      is index 1 and adjust the sort key if needed.
- [ ] Replace `<select>` with a sprite grid for hair / helm / armor
      categories once sprites are available — drop-down + 32×32 thumb is
      okay for a few options, but 93 helms in a `<select>` is rough.

## Version bump

- [ ] Bump `package.json` from `1.4.4` to `1.5.0` once equipment loadouts
      and the major customization gaps close. Semver minor: feature additions
      with no breaking changes to save round-trip.
- [ ] Add or update `CHANGELOG.md` covering: v14 compatibility, Int64
      round-trip, customization editing, equipment loadouts (when shipped).

## Documentation (deferred PR)

- [ ] `scripts/README.adoc` — document the AssetRipper headless `--port`
      trick and the exact dump procedure used for the 1.2.0.7 branch
      (`AssetRipper_win_x64` 1.3.14 + `--headless --port 18811` +
      `POST /LoadFolder` + `POST /Export/UnityProject`).
- [ ] `scripts/customization.py` — usage block in the README, the Path-B
      matching strategy (sort DataBlock filenames by numeric prefix/suffix
      to align with `PlayerCustomizationIndexToDataBlockMapping` array
      order), and a note on which categories ship with sprites today.
- [ ] `.github/assets/customization.gif` — record once Hair24 and the
      helm/armor sprite gaps close. Link from `README.md` under the
      character editing section.

## Stretch / nice-to-have

- [ ] Recover the string preimage for `m_low`/`m_high` Hash128 values so
      labels can survive game updates that re-shuffle DataBlock files.
- [ ] Auto-detect new top-level fields in future save format versions
      (`version: 15+`) and surface them as warnings instead of silently
      dropping them.
- [ ] Localize the editor (currently English-only). The underlying game
      data already includes Korean translations in `I2Languages.asset`.
