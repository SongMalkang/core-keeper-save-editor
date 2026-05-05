export interface CustomizationOption {
  m_low: string;
  m_high: string;
  label: string;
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
