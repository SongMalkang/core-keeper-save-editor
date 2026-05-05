#!/usr/bin/env python3

import json
import os

import yaml
from PIL import Image
from unityparser import UnityDocument

import util

divide_by_ten = [
    [0, 0, 0, 0, 1, 0, 0, 1],
    [0, 0, 1, 1, 0, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0],
    [0, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 1, 0, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 1, 0, 1]
]


if __name__ == '__main__':
    from glob import iglob

    translations = util.get_translations()
    skill_talent_name_to_translation = {}

    # 1.2 change: talent_icons.png.meta no longer contains a spriteSheet sprites list.
    # Each icon is now its own Sprite asset (Assets/Sprite/talent_icons_N.asset).
    # Build a dict: sprite_asset_guid -> (x, y) from the Sprite asset's m_Rect.
    # The talent['icon'] field is {fileID: 21300000, guid: <sprite_guid>, type: 2}.
    talent_icons = {}  # {sprite_guid: {'x': int, 'y': int}}
    for meta_filepath in iglob(os.path.join(util.DUMP_ROOT, 'Sprite/talent_icons_*.asset.meta')):
        with open(meta_filepath, 'r') as mf:
            meta = yaml.safe_load(mf)
        sprite_guid = meta['guid']
        asset_filepath = meta_filepath[:-5]  # strip .meta
        sprite_doc = UnityDocument.load_yaml(asset_filepath)
        sprite_obj = sprite_doc.data[0]
        rect = sprite_obj.m_Rect
        talent_icons[sprite_guid] = {'x': rect['x'], 'y': rect['y']}

    # Find all the translations that start with SkillTalents/' After that split them:
    # 'SkillTalents/ChanceForExtraOre' is split into _ = 'SkillTalents' and condition_name = 'ChanceForExtraOre'.
    # Use the condition_name to get the id of that condition
    for translation in translations:
        term = translation['term']
        translation_value = translation['value']
        if term.startswith('SkillTalents/'):
            _, skill_talent_name = term.split('/')
            skill_talent_name_to_translation[skill_talent_name] = translation_value

    # Create out/talents folder if it does not exist
    os.makedirs('out/talents/image', exist_ok=True)
    talent_data = {}
    # Init data arrays lazily per skillID so new skills in 1.2 are handled automatically.
    # Previously hardcoded to 9 skills (range(9)), but 1.2 may add more.
    icons_image = Image.open(os.path.join(util.DUMP_ROOT, 'Texture2D/talent_icons.png'))

    # Resources/SkillTalentsTable.asset path is unchanged in 1.2
    doc = UnityDocument.load_yaml(os.path.join(util.DUMP_ROOT, 'Resources/SkillTalentsTable.asset'))
    mono_behaviour = doc.get(class_name='MonoBehaviour')
    icon_index = 0
    for skill_talent_tree in mono_behaviour.skillTalentTrees:
        skill_id = skill_talent_tree['skillID']
        if skill_id not in talent_data:
            talent_data[skill_id] = []
        for talent in skill_talent_tree['skillTalents']:
            # 1.2 may add new talent names without translations; skip them gracefully
            name = skill_talent_name_to_translation.get(talent['name'])
            if name is None:
                continue
            increment = talent['conditionValuePerPoint']
            conditoin_id = talent['givesCondition']
            # 1.2 may have more talents per skill than the divide_by_ten table covers;
            # default to False (no division) for any out-of-range entries
            talent_index = len(talent_data[skill_id])
            if skill_id < len(divide_by_ten) and talent_index < len(divide_by_ten[skill_id]):
                tenth = divide_by_ten[skill_id][talent_index] == 1
            else:
                tenth = False
            talent_data[skill_id].append({
                'name': name,
                'increment': increment,
                'conditionId': conditoin_id,
                'tenth': tenth,
                'iconIndex': icon_index
            })

            # 1.2 change: icon is now a Sprite asset GUID, not a spriteSheet internalID
            icon_guid = talent['icon']['guid']
            icon_x_y = talent_icons.get(icon_guid)
            if icon_x_y is None:
                # Fallback: use top-left corner as placeholder
                x, y = 0, 0
            else:
                x = icon_x_y['x']
                y = icon_x_y['y']

            cropped_x = x
            cropped_y = icons_image.height - y - 16
            cropped_x2 = x + 16
            cropped_y2 = icons_image.height - y

            area = (cropped_x, cropped_y, cropped_x2, cropped_y2)
            cropped_image = icons_image.crop(area)
            cropped_image.save(os.path.join('out/talents/image/', str(icon_index) + '.png'))
            icon_index += 1

    # Create json
    with open('out/talents/talent-data.json', 'w') as file:
        file.write(json.dumps(talent_data))
