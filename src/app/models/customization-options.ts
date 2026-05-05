export interface CustomizationOption {
  m_low: string;
  m_high: string;
  label: string;
  /** Relative path to a sprite PNG, e.g. "assets/customization/hairs/Hair1.png". Optional. */
  sprite?: string;
  /** Representative colour as #RRGGBB for colour categories. Optional. */
  color?: string;
}

export interface CustomizationData {
  bodySkins: CustomizationOption[];
  skinColors: CustomizationOption[];
  hairs: CustomizationOption[];
  hairColors: CustomizationOption[];
  hairShadeColors: CustomizationOption[];
  eyes: CustomizationOption[];
  eyeColors: CustomizationOption[];
  shirts: CustomizationOption[];
  shirtColors: CustomizationOption[];
  pants: CustomizationOption[];
  pantsColors: CustomizationOption[];
  helms: CustomizationOption[];
  breastArmors: CustomizationOption[];
  pantsArmors: CustomizationOption[];
  [category: string]: CustomizationOption[];
}
