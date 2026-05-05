#!/usr/bin/env python3

import json
import logging
import os

from unityparser import UnityDocument

import util

# Category key name -> human readable prefix for labels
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

# int64 range for signed 64-bit: values from YAML are signed ints,
# but PR #2 stores them as unsigned uint64 strings in the save JSON.
# We convert signed int64 -> unsigned uint64 string here.
_INT64_MOD = 2 ** 64


def to_uint64_str(signed_val: int) -> str:
    """Convert a signed int64 value to its unsigned uint64 string representation."""
    if signed_val < 0:
        return str(signed_val + _INT64_MOD)
    return str(signed_val)


def extract_customization_data() -> dict:
    mapping_path = os.path.join(
        util.DUMP_ROOT, 'Resources', 'PlayerCustomizationIndexToDataBlockMapping.asset'
    )
    doc = UnityDocument.load_yaml(mapping_path)
    mono = doc.filter(class_names=('MonoBehaviour',))[0]

    result = {}
    for category_key, label_prefix in CATEGORY_LABELS.items():
        entries = getattr(mono, category_key, None)
        if entries is None:
            logging.warning('Category %s not found in mapping asset', category_key)
            result[category_key] = []
            continue

        options = []
        for i, entry in enumerate(entries):
            addr = entry['m_address']
            m_low_signed = addr['m_low']
            m_high_signed = addr['m_high']
            options.append({
                'm_low': to_uint64_str(m_low_signed),
                'm_high': to_uint64_str(m_high_signed),
                'label': '%s #%d' % (label_prefix, i),
            })
        result[category_key] = options

    return result


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    data = extract_customization_data()

    os.makedirs('out/customization', exist_ok=True)
    out_path = 'out/customization/customization-data.json'
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)

    logger.info('Written to %s', out_path)
    for category, options in data.items():
        logger.info('  %s: %d options', category, len(options))
