# Core Keeper Save Editor

A simple browser based **Save File Editor** for **Core Keeper**.

## Features

**Core-Keeper-Save-Editor** alows you to comfortably edit various aspects of your character's **save-file** from your browser.

### Editing The Inventory

Search for items in the **item-browser** and simply drag-and-drop them into your inventory.

![Inventory](./.github/assets/inventory.gif)

### Editing Skills & Talents

Set the **level** of each of the 9 skills and **distribute points** to talents in the talent-tree.

![Inventory](./.github/assets/skills.gif)

### Editing Character Information

Edit character specific information, such as **Name**, **Hardcore-Status**, **Saveslot-Index** and **Obtained Souls**

![Inventory](./.github/assets/character.gif)

## Compatibility

This editor supports both legacy save format v12 and the new v14 introduced
in **Core Keeper 1.2 (Void & Voltage)**.

| Game version | Save version | Status |
|---|---|---|
| 1.0 / 1.1 | v12 | Fully supported |
| 1.2.x | v14 | Supported (round-trip preserved, visual customization editing UI in progress) |

### Known limitations

- **Visual customization editing**: The new `characterCustomizationNew` field
  (introduced in 1.2) stores asset references as Int64 pairs. Round-trip is
  preserved, so importing and re-exporting a v14 save is byte-safe. A
  dedicated UI for editing these fields will follow once the field semantics
  are decoded from the IL2CPP dump.
- **Item database**: Items added in 1.2.x may render as "Unknown" until the
  data extraction pipeline (`scripts/`) is rerun against the 1.2 game files.
- **Reset character**: Produces a v12 baseline. The game upgrades it to v14
  on next save in 1.2+, but the visual customization will be the game's
  default rather than your previous look.
