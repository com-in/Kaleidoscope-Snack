"""
Build MCreator-compatible custom models inheriting vanilla item/generated.
Minecraft generates pixel-aligned edges directly from each sprite.

What this script writes (all 12 items):
  1. <workspace>/models/<registry>.json            custom model (MCreator model
                                                   resource, self-contained)
  2. <workspace>/models/<registry>.json.textures   MCreator texture mapping
                                                   sidecar (layer0 -> texture)
  3. assets/<modid>/models/custom/<registry>.json  copy WITHOUT "textures"
                                                   section (exactly what
                                                   MCreator's copy_models task
                                                   produces at generation)
  4. assets/<modid>/models/item/<registry>.json    item model referencing the
                                                   custom model (MCreator's
                                                   item_cmodel.json.ftl form).
                                                   NOTE: MCreator resolves
                                                   mapped textures as
                                                   "%s:block/%s", so layer0
                                                   points to block/<tex>.
  5. assets/<modid>/textures/block/<tex>.png       texture copy for the model
                                                   texture mapping (the item/
                                                   copy stays for particles
                                                   and the editor icon)
  6. elements/<Element>.mod.json                   renderType 0 -> 1,
                                                   customModelName -> registry

Usage:
  python make_3d_models.py --dry-run   # report only
  python make_3d_models.py             # write everything
"""

import argparse
import json
import shutil
from pathlib import Path
from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
ASSETS = PROJECT_ROOT / "src" / "main" / "resources" / "assets" / "kaleidoscope_snack"
ELEMENTS_DIR = PROJECT_ROOT / "elements"
MODID = "kaleidoscope_snack"

# Balance visual weight in inventory slots; other views inherit vanilla poses.
GUI_SCALE = {
    "pancake": 0.9375,
    "grilled_squid": 1.0,
    "potstickers": 0.875,
    "ground_meat": 1.0,
    "sausage": 1.0,
    "sausage_casing": 1.1875,
    "cooked_sausage": 1.0,
    "potato_chunks": 1.0,
    "spicy_crinkle_cut_fries": 0.875,
    "crispy_pork_belly": 0.9375,
    "grilled_cold_noodles": 0.875,
    "raw_squid": 1.0,
}


def gui_display(registry: str, texture: str) -> dict:
    with Image.open(ASSETS / "textures" / "item" / f"{texture}.png") as image:
        bounds = image.convert("RGBA").getchannel("A").getbbox()
        if bounds is None:
            raise ValueError(f"Empty sprite: {texture}")
        left, top, right, bottom = bounds
        # Model coordinates cover 16 units, regardless of texture resolution.
        dx = 8 - (left + right) * 8 / image.width
        dy = (top + bottom) * 8 / image.height - 8
    scale = GUI_SCALE[registry]
    return {
        "rotation": [0, 0, 0],
        "translation": [round(dx * scale, 4), round(dy * scale, 4), 0],
        "scale": [scale, scale, scale],
    }

# element file stem -> (registry name, texture name)
ITEMS = {
    "Pancake": ("pancake", "pancake"),
    "Squid": ("raw_squid", "squid"),
    "GrilledSquid": ("grilled_squid", "grilled_squid"),
    "Potstickers": ("potstickers", "potstickers"),
    "GroundMeat": ("ground_meat", "ground_meat"),
    "Sausage": ("sausage", "sausage"),
    "SausageCasing": ("sausage_casing", "sausage_casing"),
    "CookedSausage": ("cooked_sausage", "cooked_sausage"),
    "PotatoChunks": ("potato_chunks", "potato_chunks"),
    "SpicyCrinkleCutFries": ("spicy_crinkle_cut_fries", "spicy_crinkle_cut_fries"),
    "CrispyPorkBelly": ("crispy_pork_belly", "crispy_pork_belly"),
    "GrilledColdNoodles": ("grilled_cold_noodles", "grilled_cold_noodles"),
}

def build_model(registry: str, texture: str) -> dict:
    """Use Minecraft's pixel-aligned item extrusion and standard thickness."""
    return {
        "parent": "minecraft:item/generated",
        "gui_light": "front",
        "display": {"gui": gui_display(registry, texture)},
        "textures": {
            "layer0": f"{MODID}:item/{texture}",
            "particle": f"{MODID}:item/{texture}",
        },
    }


def build_sidecar(texture: str) -> dict:
    """MCreator texture mapping sidecar (.json.textures)."""
    return {"mappings": {"default": {"name": "default", "map": {"layer0": texture}}}}


def build_item_model(registry: str, texture: str) -> dict:
    """Item model in the exact form of MCreator's item_cmodel.json.ftl output."""
    return {
        "parent": f"{MODID}:custom/{registry}",
        "textures": {
            "layer0": f"{MODID}:block/{texture}",
            "particle": f"{MODID}:item/{texture}",
        },
    }


def write_json(path: Path, data, dry: bool, counter: list):
    counter[0] += 1
    if dry:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    dry = args.dry_run

    written = [0]
    print(f"{'item':24s} {'model':34s} notes")
    for stem, (registry, texture) in sorted(ITEMS.items()):
        # 1-2: workspace model + sidecar
        model = build_model(registry, texture)
        write_json(MODELS_DIR / f"{registry}.json", model, dry, written)
        write_json(MODELS_DIR / f"{registry}.json.textures", build_sidecar(texture), dry, written)

        # 3: resource copy without textures section (mimics MCreator's copy_models)
        stripped = {k: v for k, v in model.items() if k != "textures"}
        write_json(ASSETS / "models" / "custom" / f"{registry}.json", stripped, dry, written)

        # 4: item model referencing the custom model
        write_json(ASSETS / "models" / "item" / f"{registry}.json",
                   build_item_model(registry, texture), dry, written)

        # 5: block texture copy for the texture mapping
        src_tex = ASSETS / "textures" / "item" / f"{texture}.png"
        dst_tex = ASSETS / "textures" / "block" / f"{texture}.png"
        if not dry:
            dst_tex.parent.mkdir(parents=True, exist_ok=True)
            if not dst_tex.exists() or src_tex.read_bytes() != dst_tex.read_bytes():
                shutil.copy2(src_tex, dst_tex)
        written[0] += 1

        # 6: element patch
        elem_path = ELEMENTS_DIR / f"{stem}.mod.json"
        data = json.loads(elem_path.read_text(encoding="utf-8"))
        defn = data["definition"]
        old = (defn.get("renderType"), defn.get("customModelName"))
        defn["renderType"] = 1          # Model.Type.JSON
        # keep the model name as-is when it already references this model
        # (e.g. "potstickers:default" written by MCreator's editor);
        # otherwise point it at the registry name.
        cur = str(defn.get("customModelName", ""))
        if not (cur == registry or cur.startswith(registry + ":")):
            defn["customModelName"] = registry
        if not dry:
            elem_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written[0] += 1
        print(f"{stem:24s} models/{registry}.json  elements={len(model.get('elements', [])):3d}"
              f"  renderType {old[0]}->1, model {old[1]}->{registry}")

    print(f"\ntotal files {'to write' if dry else 'written'}: {written[0]}")
    if dry:
        print("(dry run, nothing written)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
