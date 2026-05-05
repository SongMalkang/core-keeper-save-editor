#!/usr/bin/env python3

import json
import logging
import os
import re
import shutil
from collections import Counter

from PIL import Image
from unityparser import UnityDocument

import util

# Category key name -> human readable prefix for labels (fallback for color categories)
CATEGORY_LABELS = {
    'bodySkins': 'Body Skin',
    'skinColors': 'Skin Color',
    'hairs': 'Hair Style',
    'hairColors': 'Hair Color',
    'hairShadeColors': 'Hair Shade',
    'eyes': 'Eye Style',
    'eyeColors': 'Eye Color',
    'shirts': 'Shirt Skin',
    'shirtColors': 'Shirt Color',
    'pants': 'Pants Skin',
    'pantsColors': 'Pants Color',
    'helms': 'Helm',
    'breastArmors': 'Breast Armor',
    'pantsArmors': 'Pants Armor',
}

# Categories with DataBlock folders that contain human-readable names.
# Values are DataBlock subfolder names under Assets/Data/.
CATEGORY_TO_DATABLOCK = {
    'bodySkins': 'BodySkinDataBlock',
    'hairs': 'HairSkinDataBlock',
    'eyes': 'EyesSkinDataBlock',
    'shirts': 'ShirtSkinDataBlock',
    'pants': 'PantsSkinDataBlock',
    'helms': 'HelmSkinDataBlock',
    'breastArmors': 'BreastArmorSkinDataBlock',
    'pantsArmors': 'PantsArmorSkinDataBlock',
}

# Player Customization sprite sheet folder (Art/Characters/Player Customization)
PLAYER_CUSTOM_ART_DIR = os.path.join(
    util.DUMP_ROOT, 'Art', 'Characters', 'Player Customization'
)

# int64 range for signed 64-bit: values from YAML are signed ints,
# but PR #2 stores them as unsigned uint64 strings in the save JSON.
# We convert signed int64 -> unsigned uint64 string here.
_INT64_MOD = 2 ** 64

logger = logging.getLogger(__name__)


def to_uint64_str(signed_val: int) -> str:
    """Convert a signed int64 value to its unsigned uint64 string representation."""
    if signed_val < 0:
        return str(signed_val + _INT64_MOD)
    return str(signed_val)


def _datablock_sort_key(filename: str):
    """Sort DataBlock asset files by numeric prefix (N_name.asset) then numeric suffix (NameN.asset)."""
    stem = filename.replace('.asset', '')
    prefix_match = re.match(r'^(\d+)_', stem)
    if prefix_match:
        return (int(prefix_match.group(1)), stem)
    suffix_match = re.search(r'(\d+)$', stem)
    if suffix_match:
        return (9000 + int(suffix_match.group(1)), stem)
    return (9999, stem)


def _get_m_name(folder_path: str, filename: str) -> str:
    """Read the m_Name field from a Unity asset YAML file."""
    doc = UnityDocument.load_yaml(os.path.join(folder_path, filename))
    mono = doc.filter(class_names=('MonoBehaviour',))[0]
    return str(mono.m_Name)


def _get_datablock_names(category: str) -> list:
    """Return sorted list of (filename, m_Name) for a DataBlock category.

    Files with a numeric prefix (N_stem) are sorted by that prefix.
    Files with only a numeric suffix (StemN) are sorted by that suffix.
    """
    folder_name = CATEGORY_TO_DATABLOCK.get(category)
    if not folder_name:
        return []
    folder_path = os.path.join(util.DUMP_ROOT, 'Data', folder_name)
    if not os.path.isdir(folder_path):
        return []

    assets = [f for f in os.listdir(folder_path)
              if f.endswith('.asset') and not f.endswith('.meta')]
    assets.sort(key=_datablock_sort_key)

    result = []
    for fname in assets:
        try:
            m_name = _get_m_name(folder_path, fname)
            result.append((fname, m_name))
        except Exception as exc:
            logger.warning('Cannot read m_Name from %s: %s', fname, exc)
            result.append((fname, fname.replace('.asset', '')))
    return result


def _dominant_color(png_path: str) -> str:
    """Return the most frequent opaque pixel colour as #RRGGBB."""
    try:
        img = Image.open(png_path).convert('RGBA')
        pixels = [img.getpixel((x, y))
                  for x in range(img.width)
                  for y in range(img.height)
                  if img.getpixel((x, y))[3] > 128]
        if not pixels:
            return None
        r, g, b, _ = Counter(pixels).most_common(1)[0][0]
        return '#%02x%02x%02x' % (r, g, b)
    except Exception as exc:
        logger.debug('Cannot extract color from %s: %s', png_path, exc)
        return None


def _find_sprite(category: str, m_name: str, idx: int) -> str | None:
    """Return the relative path (from Art dir) of the sprite PNG for an option, or None."""
    if not os.path.isdir(PLAYER_CUSTOM_ART_DIR):
        return None

    candidates = []

    if category == 'bodySkins':
        # MaleBody -> Miner_skin.png, FemaleBody -> MinerFemale_skin.png
        if m_name == 'MaleBody':
            candidates = ['Miner_skin.png']
        elif m_name == 'FemaleBody':
            candidates = ['MinerFemale_skin.png']

    elif category == 'hairs':
        # HairN -> Miner_hairN.png
        num_match = re.search(r'(\d+)$', m_name)
        if num_match:
            candidates = ['Miner_hair%s.png' % num_match.group(1)]

    elif category == 'eyes':
        if m_name == 'MaleEyes':
            candidates = ['Miner_eyes.png']
        elif m_name == 'FemaleEyes':
            candidates = ['MinerFemale_eyes.png']

    elif category == 'shirts':
        if m_name == 'FemaleShirt':
            candidates = ['MinerFemale_shirt.png']
        elif m_name == 'MaleShirt':
            candidates = ['Miner_shirt.png']

    elif category == 'pants':
        if m_name == 'FemalePantsSkin':
            candidates = ['Miner_pants.png']
        elif m_name == 'MalePantsSkin':
            candidates = ['Miner_pants.png']

    for fname in candidates:
        full = os.path.join(PLAYER_CUSTOM_ART_DIR, fname)
        if os.path.isfile(full):
            return full
    return None


def _copy_sprite(src: str, category: str, m_name: str, out_base: str) -> str | None:
    """Copy a sprite PNG to out/customization/<category>/<m_name>.png and return relative asset path."""
    cat_dir = os.path.join(out_base, category)
    os.makedirs(cat_dir, exist_ok=True)
    dst = os.path.join(cat_dir, m_name + '.png')
    try:
        shutil.copy2(src, dst)
        return 'assets/customization/%s/%s.png' % (category, m_name)
    except Exception as exc:
        logger.warning('Cannot copy sprite %s -> %s: %s', src, dst, exc)
        return None


def extract_customization_data() -> dict:
    mapping_path = os.path.join(
        util.DUMP_ROOT, 'Resources', 'PlayerCustomizationIndexToDataBlockMapping.asset'
    )
    doc = UnityDocument.load_yaml(mapping_path)
    mono = doc.filter(class_names=('MonoBehaviour',))[0]

    out_base = os.path.join('out', 'customization')

    result = {}
    for category_key, label_prefix in CATEGORY_LABELS.items():
        entries = getattr(mono, category_key, None)
        if entries is None:
            logger.warning('Category %s not found in mapping asset', category_key)
            result[category_key] = []
            continue

        # Load DataBlock names if available
        db_names = _get_datablock_names(category_key)  # list of (filename, m_name)
        n_entries = len(entries)

        options = []
        for i, entry in enumerate(entries):
            addr = entry['m_address']
            m_low_signed = addr['m_low']
            m_high_signed = addr['m_high']

            # Determine human-readable label
            if i < len(db_names):
                _, m_name = db_names[i]
            else:
                m_name = None

            if m_name:
                label = m_name
            else:
                label = '%s #%d' % (label_prefix, i)

            option = {
                'm_low': to_uint64_str(m_low_signed),
                'm_high': to_uint64_str(m_high_signed),
                'label': label,
            }

            # Attempt sprite lookup for non-color categories
            if m_name and category_key in CATEGORY_TO_DATABLOCK:
                sprite_src = _find_sprite(category_key, m_name, i)
                if sprite_src:
                    sprite_rel = _copy_sprite(sprite_src, category_key, m_name, out_base)
                    if sprite_rel:
                        option['sprite'] = sprite_rel

            options.append(option)
        result[category_key] = options

    return result


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)

    data = extract_customization_data()

    os.makedirs('out/customization', exist_ok=True)
    out_path = 'out/customization/customization-data.json'
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    logger.info('Written to %s', out_path)
    for category, options in data.items():
        sample = options[0] if options else {}
        logger.info('  %s: %d options | label=%s sprite=%s',
                    category, len(options),
                    sample.get('label'), sample.get('sprite'))
