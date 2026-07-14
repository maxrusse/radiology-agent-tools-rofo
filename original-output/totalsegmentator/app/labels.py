from __future__ import annotations


GERMAN_LABELS = {
    "spleen": "Milz",
    "kidney_right": "Niere rechts",
    "kidney_left": "Niere links",
    "gallbladder": "Gallenblase",
    "liver": "Leber",
    "stomach": "Magen",
    "pancreas": "Pankreas",
    "adrenal_gland_right": "Nebenniere rechts",
    "adrenal_gland_left": "Nebenniere links",
    "lung_upper_lobe_left": "Lungenoberlappen links",
    "lung_lower_lobe_left": "Lungenunterlappen links",
    "lung_upper_lobe_right": "Lungenoberlappen rechts",
    "lung_middle_lobe_right": "Lungenmittellappen rechts",
    "lung_lower_lobe_right": "Lungenunterlappen rechts",
    "lung_left": "Lunge links",
    "lung_right": "Lunge rechts",
    "esophagus": "Ösophagus",
    "trachea": "Trachea",
    "thyroid_gland": "Schilddrüse",
    "small_bowel": "Dünndarm",
    "duodenum": "Duodenum",
    "colon": "Kolon",
    "urinary_bladder": "Harnblase",
    "prostate": "Prostata",
    "kidney_cyst_left": "Nierenzyste links",
    "kidney_cyst_right": "Nierenzyste rechts",
    "sacrum": "Sakrum",
    "heart": "Herz",
    "aorta": "Aorta",
    "pulmonary_vein": "Pulmonalvene",
    "superior_vena_cava": "Vena cava superior",
    "inferior_vena_cava": "Vena cava inferior",
    "portal_vein_and_splenic_vein": "Portal- und Milzvene",
    "spinal_cord": "Rückenmark",
    "brain": "Gehirn",
    "skull": "Schädel",
    "sternum": "Sternum",
    "costal_cartilages": "Rippenknorpel",
    "vertebrae": "Wirbelsäule",
    "intervertebral_discs": "Bandscheiben",
    "body": "Körper",
    "body_trunc": "Körperstamm",
    "body_extremities": "Extremitäten",
    "skin": "Haut",
}


def german_label(name: str) -> str:
    if name in GERMAN_LABELS:
        return GERMAN_LABELS[name]
    if name.startswith("vertebrae_"):
        return f"Wirbel {name.removeprefix('vertebrae_')}"
    if name.startswith("rib_left_"):
        return f"Rippe links {name.removeprefix('rib_left_')}"
    if name.startswith("rib_right_"):
        return f"Rippe rechts {name.removeprefix('rib_right_')}"
    replacements = {"left": "links", "right": "rechts", "artery": "Arterie", "vein": "Vene"}
    words = [replacements.get(word, word) for word in name.split("_")]
    return " ".join(words).capitalize()

