"""Write editable MCreator food definitions and matching NeoForge 1.21.1 code.

Run with Python from any directory. No plugins or locked-code elements needed.
After editing in MCreator, its definitions take precedence; do not rerun this
initial-configuration script unless you want to restore the configuration below.
"""
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
JAVA = ROOT / "src/main/java/kaleidoscopesnack"
LANG = ROOT / "src/main/resources/assets/kaleidoscope_snack/lang"

# name, hunger, saturation modifier, procedure, Chinese/English effect tooltip
FOODS = [
    ("Pancake", 8, .7, "PancakeMeal", "食用：温暖（60秒，靠近热源缓慢回血）", "On eaten: Warmth (60s, heal slowly near heat sources)"),
    ("GrilledSquid", 6, .6, "SquidMeal", "食用：水下呼吸（45秒）", "On eaten: Water Breathing (45s)"),
    ("Potstickers", 8, .7, "PotstickersMeal", "食用：温暖（45秒，靠近热源缓慢回血）", "On eaten: Warmth (45s, heal slowly near heat sources)"),
    ("CookedSausage", 6, .6, "SausageMeal", "食用：活力（45秒，奔跑不消耗饥饿值）", "On eaten: Vigor (45s, sprinting does not consume hunger)"),
    ("SpicyCrinkleCutFries", 6, .5, "SpicyPotatoMeal", "食用：温暖（45秒）；油汪汪 I（20秒，移速-10%）", "On eaten: Warmth (45s); Oily I (20s, -10% movement speed)"),
    ("CrispyPorkBelly", 8, .8, "PorkBellyMeal", "食用：力量 I（20秒）；油汪汪 I（20秒，移速-10%）", "On eaten: Strength I (20s); Oily I (20s, -10% movement speed)"),
    ("GrilledColdNoodles", 7, .6, "NoodlesMeal", "食用：饱腹代偿（30秒，受伤优先消耗饥饿值）", "On eaten: Satiated Shield (30s, damage consumes hunger first)"),
    ("Squid", 3, .2, "RawFoodRisk", "生食：30%概率饥饿 I（20秒）", "Raw: 30% chance of Hunger I (20s)"),
    ("GroundMeat", 2, .1, "RawFoodRisk", "生食：30%概率饥饿 I（20秒）", "Raw: 30% chance of Hunger I (20s)"),
    ("Sausage", 3, .2, "RawFoodRisk", "生食：30%概率饥饿 I（20秒）", "Raw: 30% chance of Hunger I (20s)"),
    ("PotatoChunks", 2, .1, "GetPoisonedEffect", "生食：20%概率中毒 I（4秒）和反胃（6秒）", "Raw: 20% chance of Poison I (4s) and Nausea (6s)"),
]
# Probability and (MCreator effect ID, duration in ticks, zero-based amplifier).
PROCEDURES = {
    "PancakeMeal": (1, [("kaleidoscope_cookery:warmth", 1200, 0)]),
    "SquidMeal": (1, [("WATER_BREATHING", 900, 0)]),
    "PotstickersMeal": (1, [("kaleidoscope_cookery:warmth", 900, 0)]),
    "SausageMeal": (1, [("kaleidoscope_cookery:vigor", 900, 0)]),
    "SpicyPotatoMeal": (1, [("kaleidoscope_cookery:warmth", 900, 0), ("CUSTOM:Oily", 400, 0)]),
    "PorkBellyMeal": (1, [("STRENGTH", 400, 0), ("CUSTOM:Oily", 400, 0)]),
    "NoodlesMeal": (1, [("kaleidoscope_cookery:satiated_shield", 600, 0)]),
    "RawFoodRisk": (.3, [("HUNGER", 400, 0)]),
    "GetPoisonedEffect": (.2, [("POISON", 80, 0), ("NAUSEA", 120, 0)]),
}
MAPPED = {"RESISTANCE": "DAMAGE_RESISTANCE", "SPEED": "MOVEMENT_SPEED",
          "JUMP_BOOST": "JUMP", "STRENGTH": "DAMAGE_BOOST",
          "SLOWNESS": "MOVEMENT_SLOWDOWN", "HASTE": "DIG_SPEED", "NAUSEA": "CONFUSION"}


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def block(parent, kind):
    return ET.SubElement(parent, "block", type=kind)


def number(parent, name, value):
    val = ET.SubElement(parent, "value", name=name)
    ET.SubElement(block(val, "math_number"), "field", name="NUM").text = str(value)


def effect_command(effect, ticks, amp):
    assert effect.startswith("kaleidoscope_cookery:") and ticks % 20 == 0
    return f"effect give @s {effect} {ticks // 20} {amp}"


def procedure_xml(chance, effects):
    root = ET.Element("xml", xmlns="https://developers.google.com/blockly/xml")
    event = ET.SubElement(root, "block", type="event_trigger", deletable="false", x="40", y="40")
    ET.SubElement(event, "field", name="trigger").text = "no_ext_trigger"
    target = ET.SubElement(event, "next")
    if chance < 1:
        cond = block(target, "controls_if")
        compare = block(ET.SubElement(cond, "value", name="IF0"), "logic_compare")
        ET.SubElement(compare, "field", name="OP").text = "LT"
        random = block(ET.SubElement(compare, "value", name="A"), "math_random_number_between")
        number(random, "min", 0)
        number(random, "max", 1)
        number(compare, "B", chance)
        target = ET.SubElement(cond, "statement", name="DO0")
    for index, (effect, ticks, amp) in enumerate(effects):
        external = effect.startswith("kaleidoscope_cookery:")
        potion = block(target, "entity_execute_command" if external else "entity_add_potion")
        if external:
            text = block(ET.SubElement(potion, "value", name="command"), "text")
            ET.SubElement(text, "field", name="TEXT").text = effect_command(effect, ticks, amp)
        else:
            ET.SubElement(potion, "field", name="potion").text = effect
            number(potion, "duration", ticks)
            number(potion, "level", amp)
        block(ET.SubElement(potion, "value", name="entity"), "entity_from_deps")
        if index < len(effects) - 1:
            target = ET.SubElement(potion, "next")
    return ET.tostring(root, encoding="unicode")


def procedure_java(name, chance, effects):
    lines = ["package kaleidoscopesnack.procedures;", "",
             "import net.minecraft.commands.CommandSource;",
             "import net.minecraft.commands.CommandSourceStack;",
             "import net.minecraft.server.level.ServerLevel;",
             "import kaleidoscopesnack.init.KaleidoscopeSnackModMobEffects;",
             "import net.minecraft.world.entity.Entity;",
             "import net.minecraft.world.entity.LivingEntity;",
             "import net.minecraft.world.effect.MobEffects;",
             "import net.minecraft.world.effect.MobEffectInstance;", "",
             f"public class {name}Procedure {{", "\tpublic static void execute(Entity entity) {",
             "\t\tif (!(entity instanceof LivingEntity living) || living.level().isClientSide())",
             "\t\t\treturn;"]
    if chance < 1:
        lines += [f"\t\tif (Math.random() >= {chance})", "\t\t\treturn;"]
    for effect, ticks, amp in effects:
        if effect.startswith("kaleidoscope_cookery:"):
            lines += ["\t\tif (living.level() instanceof ServerLevel level) {",
                      "\t\t\tCommandSourceStack source = new CommandSourceStack(CommandSource.NULL, living.position(), living.getRotationVector(),",
                      "\t\t\t\tlevel, 4, living.getName().getString(), living.getDisplayName(), level.getServer(), living);",
                      f'\t\t\tlevel.getServer().getCommands().performPrefixedCommand(source, "{effect_command(effect, ticks, amp)}");',
                      "\t\t}"]
        else:
            mapped = "KaleidoscopeSnackModMobEffects.OILY" if effect == "CUSTOM:Oily" else f"MobEffects.{MAPPED.get(effect, effect)}"
            lines.append(f"\t\tliving.addEffect(new MobEffectInstance({mapped}, {ticks}, {amp}));")
    return "\n".join(lines + ["\t}", "}", ""])


def item_java(name, definition, registry):
    proc = definition["onFinishUsingItem"]
    remainder = definition["eatResultItem"]
    n, sat = definition["nutritionalValue"], definition["saturation"]
    imports = ["java.util.List", "net.minecraft.network.chat.Component",
               "net.minecraft.world.item.Item", "net.minecraft.world.item.ItemStack",
               "net.minecraft.world.item.TooltipFlag", "net.minecraft.world.food.FoodProperties",
               "net.minecraft.world.level.Level", "net.minecraft.world.entity.LivingEntity",
               f"kaleidoscopesnack.procedures.{proc}Procedure"]
    if remainder:
        imports += ["net.minecraft.world.item.Items", "net.minecraft.world.entity.player.Player"]
    lines = ["package kaleidoscopesnack.item;", ""] + [f"import {i};" for i in imports]
    lines += ["", f"public class {name}Item extends Item {{", f"\tpublic {name}Item() {{",
              f"\t\tsuper(new Item.Properties().food(new FoodProperties.Builder().nutrition({n}).saturationModifier({sat}f).build()));",
              "\t}", "", "\t@Override",
              "\tpublic void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {",
              "\t\tsuper.appendHoverText(stack, context, tooltip, flag);"]
    for i in range(2):
        lines.append(f'\t\ttooltip.add(Component.translatable("item.kaleidoscope_snack.{registry}.description_{i}"));')
    lines += ["\t}", "", "\t@Override",
              "\tpublic ItemStack finishUsingItem(ItemStack itemstack, Level world, LivingEntity entity) {"]
    if remainder:
        # Match MCreator's generated remainder handling for bowls and sticks.
        lines += [f"\t\tItemStack retval = new ItemStack({remainder});",
                  "\t\tsuper.finishUsingItem(itemstack, world, entity);"]
    else:
        lines += ["\t\tItemStack retval = super.finishUsingItem(itemstack, world, entity);"]
    lines += [f"\t\t{proc}Procedure.execute(entity);"]
    if remainder:
        lines += ["\t\tif (itemstack.isEmpty()) return retval;",
                  "\t\tif (entity instanceof Player player && !player.getAbilities().instabuild) {",
                  "\t\t\tif (!player.getInventory().add(retval)) player.drop(retval, false);",
                  "\t\t}", "\t\treturn itemstack;"]
    else:
        lines += ["\t\treturn retval;"]
    return "\n".join(lines + ["\t}", "}", ""])


def main():
    workspace_path = ROOT / "kaleidoscope_snack.mcreator"
    workspace = json.loads(workspace_path.read_text(encoding="utf-8"))
    elements = {e["name"]: e for e in workspace["mod_elements"]}
    # Native MCreator potioneffect, using the user's existing 18x18 icon.
    write_json(ROOT / "elements/Oily.mod.json", {
        "_fv": 89, "_type": "potioneffect", "definition": {
            "effectName": "Oily", "icon": "oily", "color": {"value": -3432131, "falpha": 0.0},
            "isInstant": False, "mobEffectCategory": "HARMFUL",
            "renderStatusInInventory": True, "renderStatusInHUD": True,
            "isCuredbyHoney": False, "modifiers": [{
                "attribute": "MOVEMENT_SPEED", "amount": -.1, "operation": "ADD_MULTIPLIED_TOTAL"}]}})
    if "Oily" not in elements:
        workspace["mod_elements"].append({
            "name": "Oily", "type": "potioneffect", "compiles": True, "locked_code": False,
            "registry_name": "oily", "metadata": {"files": [
                "src/main/java/kaleidoscopesnack/potion/OilyMobEffect.java"]}, "path": "~/Effect"})
    for name, (chance, effects) in PROCEDURES.items():
        write_json(ROOT / "elements" / f"{name}.mod.json", {
            "_fv": 89, "_type": "procedure", "definition": {
                "procedurexml": procedure_xml(chance, effects), "skipDependencyNullCheck": False}})
        java = f"src/main/java/kaleidoscopesnack/procedures/{name}Procedure.java"
        (ROOT / java).write_text(procedure_java(name, chance, effects), encoding="utf-8")
        if name not in elements:
            entry = {"name": name, "type": "procedure", "compiles": True, "locked_code": False,
                     "registry_name": re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower(),
                     "metadata": {"dependencies": [{"name": "entity", "type": "entity"}], "files": [java]},
                     "path": "~/Procedure"}
            workspace["mod_elements"].append(entry)
    languages = {code: json.loads((LANG / f"{code}.json").read_text(encoding="utf-8"))
                 for code in ("zh_cn", "en_us")}
    for code, name in {"zh_cn": "油汪汪", "en_us": "Oily"}.items():
        languages[code]["effect.kaleidoscope_snack.oily"] = name
        workspace["language_map"][code]["effect.kaleidoscope_snack.oily"] = name
    for name, nutrition, saturation, procedure, zh, en in FOODS:
        path = ROOT / "elements" / f"{name}.mod.json"
        element = json.loads(path.read_text(encoding="utf-8"))
        definition = element["definition"]
        definition.update(nutritionalValue=nutrition, saturation=saturation, isAlwaysEdible=False,
                          onFinishUsingItem=procedure)
        definition["isMeat"] = name in {"Squid", "GrilledSquid", "GroundMeat", "Sausage", "CookedSausage", "CrispyPorkBelly"}
        zh_stats = f"饥饿值 +{nutrition} | 饱和度 +{nutrition * saturation * 2:g}"
        en_stats = f"Hunger +{nutrition} | Saturation +{nutrition * saturation * 2:g}"
        # MCreator uses English fixed values as the default localization source.
        definition["specialInformation"] = {"fixedValue": [en_stats, en]}
        write_json(path, element)
        registry = elements[name]["registry_name"]
        for code, descriptions in {"zh_cn": [zh_stats, zh], "en_us": [en_stats, en]}.items():
            for i, line in enumerate(descriptions):
                key = f"item.kaleidoscope_snack.{registry}.description_{i}"
                languages[code][key] = line
                workspace["language_map"][code][key] = line
        (JAVA / "item" / f"{name}Item.java").write_text(item_java(name, definition, registry), encoding="utf-8")
    for code, language in languages.items():
        write_json(LANG / f"{code}.json", language)
    write_json(workspace_path, workspace)
    print("Configured 11 foods, 9 editable procedures, and bilingual tooltips.")


if __name__ == "__main__":
    main()
