import { CharacterCostomization } from './character-customization';
import { CharacterCustomizationNew } from './character-customization-new';
import { Condition } from './condition';
import { InventorySlot } from './inventory-slot';
import { Server } from './server';
import { Skill } from './skill';
import { SkillTalentTree } from './skill-talent-tree';

export interface Character {
  version: number;
  characterGuid: string;
  characterCustomization: CharacterCostomization;
  characterCustomizationNew?: CharacterCustomizationNew;
  discoveredObjects: [];
  servers: Server[];
  skills: Skill[];
  activatedCrystals: [];
  inventory: InventorySlot[];
  inventoryObjectNames?: string[];
  inventoryAuxData?: { index: number; data: string }[];
  lockedObjects?: boolean[];
  conditionsList: Condition[];
  hasUnlockedSouls: boolean;
  coinAmount: number;
  collectedSouls: number[];
  maxHealth: number;
  serverConnectCount: number;
  skillTalentTreeDatas: SkillTalentTree[];
  characterType: number;
  discoveredBiomes: [];
  discoveredObjects2: InventorySlot[];
  disabledSoulPowers: [];
  hasPlayedOutro?: boolean;
  completedTutorials?: number[];
  lastActiveSession?: { Value: { x: number; y: number; z: number; w: number } };
}
