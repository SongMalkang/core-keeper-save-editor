import { Component, OnInit } from '@angular/core';
import { UntilDestroy, untilDestroyed } from '@ngneat/until-destroy';

import { CustomizationData as CustomizationDataType, CustomizationOption } from '~models';
import { CharacterService } from '~services';
import { CharacterCustomizationNew } from '~models';

// eslint-disable-next-line no-restricted-imports
import CustomizationDataJson from '../../../../data/customization-data.json';

/** Maps customization-data.json category keys to CharacterCustomizationNew field names. */
const CATEGORY_TO_FIELD: Record<string, keyof CharacterCustomizationNew> = {
  bodySkins: 'body',
  skinColors: 'skinColor',
  hairs: 'hair',
  hairColors: 'hairColor',
  hairShadeColors: 'hairShadeColor',
  eyes: 'eyes',
  eyeColors: 'eyesColor',
  shirts: 'shirtSkin',
  shirtColors: 'shirtColor',
  pants: 'pantsSkin',
  pantsColors: 'pantsColor',
  helms: 'helm',
  breastArmors: 'breastArmor',
  pantsArmors: 'pantsArmor',
};

export interface CategoryEntry {
  category: string;
  field: keyof CharacterCustomizationNew;
  displayLabel: string;
}

@UntilDestroy()
@Component({
  selector: 'app-character-customization',
  templateUrl: './customization.component.html',
  styleUrls: ['./customization.component.scss']
})
export class CharacterCustomizationComponent implements OnInit {
  customization: CharacterCustomizationNew | undefined;
  options = CustomizationDataJson as unknown as CustomizationDataType;

  readonly categoryEntries: CategoryEntry[] = [
    { category: 'bodySkins',       field: 'body',          displayLabel: 'Body Skin' },
    { category: 'skinColors',      field: 'skinColor',     displayLabel: 'Skin Color' },
    { category: 'hairs',           field: 'hair',          displayLabel: 'Hair Style' },
    { category: 'hairColors',      field: 'hairColor',     displayLabel: 'Hair Color' },
    { category: 'hairShadeColors', field: 'hairShadeColor', displayLabel: 'Hair Shade' },
    { category: 'eyes',            field: 'eyes',          displayLabel: 'Eye Style' },
    { category: 'eyeColors',       field: 'eyesColor',     displayLabel: 'Eye Color' },
    { category: 'shirts',          field: 'shirtSkin',     displayLabel: 'Shirt Skin' },
    { category: 'shirtColors',     field: 'shirtColor',    displayLabel: 'Shirt Color' },
    { category: 'pants',           field: 'pantsSkin',     displayLabel: 'Pants Skin' },
    { category: 'pantsColors',     field: 'pantsColor',    displayLabel: 'Pants Color' },
    { category: 'helms',           field: 'helm',          displayLabel: 'Helm' },
    { category: 'breastArmors',    field: 'breastArmor',   displayLabel: 'Breast Armor' },
    { category: 'pantsArmors',     field: 'pantsArmor',    displayLabel: 'Pants Armor' },
  ];

  /** Index of the currently selected option per category. */
  selectedIndex: Record<string, number> = {};

  constructor(public characterService: CharacterService) {}

  ngOnInit(): void {
    this.characterService.$character.pipe(untilDestroyed(this)).subscribe(character => {
      this.customization = character.characterCustomizationNew;
      if (this.customization) {
        this.refreshSelectedIndexes();
      }
    });
  }

  /** Rebuild selectedIndex from current customization m_low values. */
  private refreshSelectedIndexes(): void {
    if (!this.customization) {
      return;
    }
    for (const entry of this.categoryEntries) {
      const pair = this.customization[entry.field] as { m_low: string; m_high: string } | undefined;
      if (!pair) {
        this.selectedIndex[entry.category] = 0;
        continue;
      }
      const opts: CustomizationOption[] = this.options[entry.category] ?? [];
      const idx = opts.findIndex(o => o.m_low === pair.m_low && o.m_high === pair.m_high);
      this.selectedIndex[entry.category] = idx >= 0 ? idx : 0;
    }
  }

  getCurrentIndex(category: string): number {
    return this.selectedIndex[category] ?? 0;
  }

  getCurrentOption(category: string): CustomizationOption | undefined {
    const opts: CustomizationOption[] = this.options[category] ?? [];
    return opts[this.getCurrentIndex(category)];
  }

  onChange(category: string, optionIndex: number): void {
    if (!this.customization) {
      return;
    }
    const opts: CustomizationOption[] = this.options[category] ?? [];
    const opt = opts[optionIndex];
    if (!opt) {
      return;
    }
    const field = CATEGORY_TO_FIELD[category];
    if (!field) {
      return;
    }
    (this.customization[field] as { m_low: string; m_high: string }) = {
      m_low: opt.m_low,
      m_high: opt.m_high,
    };
    this.selectedIndex[category] = optionIndex;
    this.characterService.store();
  }

  onRoleChange(): void {
    this.characterService.store();
  }
}
