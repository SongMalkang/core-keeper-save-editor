import { CharacterName } from './character-name';
import { Int64Pair } from './int64-pair';

export interface CharacterCustomizationNew {
  name: CharacterName;
  body: Int64Pair;
  skinColor: Int64Pair;
  hair: Int64Pair;
  hairColor: Int64Pair;
  hairShadeColor: Int64Pair;
  eyes: Int64Pair;
  eyesColor: Int64Pair;
  shirtColor: Int64Pair;
  shirtSkin: Int64Pair;
  pantsColor: Int64Pair;
  pantsSkin: Int64Pair;
  helm: Int64Pair;
  breastArmor: Int64Pair;
  pantsArmor: Int64Pair;
  role: number;
}
