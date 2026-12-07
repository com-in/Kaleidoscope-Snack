# 食物数值与食用效果

适用于当前工程的 MCreator 2026.2 / NeoForge 1.21.1。结合原版效果、本模组的“油汪汪”和森罗物语效果，无需额外 MCreator 插件。森罗物语效果 ID 已根据开发环境中的 `kaleidoscopecookery-1.5.1-neoforge+mc1.21.1.jar` 注册类及语言表核对；森罗物语是工程已有的必需依赖。

| 食物 | 饥饿值 | 饱和度增量上限 | 食用效果 |
| --- | ---: | ---: | --- |
| 煎饼 | 8 | 11.2 | 温暖，60 秒 |
| 铁板鱿鱼 | 6 | 7.2 | 水下呼吸，45 秒 |
| 锅贴 | 8 | 11.2 | 温暖，45 秒 |
| 烤肠 | 6 | 7.2 | 活力，45 秒 |
| 狼牙土豆 | 6 | 6 | 温暖，45 秒；油汪汪 I，20 秒 |
| 脆皮五花肉 | 8 | 12.8 | 力量 I，20 秒；油汪汪 I，20 秒 |
| 烤冷面 | 7 | 8.4 | 饱腹代偿，30 秒 |
| 生鱿鱼 | 3 | 1.2 | 30% 概率饥饿 I，20 秒 |
| 肉糜 | 2 | 0.4 | 30% 概率饥饿 I，20 秒 |
| 生香肠 | 3 | 1.2 | 30% 概率饥饿 I，20 秒 |
| 土豆块 | 2 | 0.4 | 20% 概率同时获得中毒 I，4 秒和反胃，6 秒 |

饱和度增量为 `饥饿值 × MCreator 的 saturation 参数 × 2`，实际恢复受当前饱食度上限约束。2 点饥饿值对应 1 个鸡腿图标。肠衣保留为不能食用的加工材料。

所有食物均需要饥饿值未满才能食用。增益使用原版效果规则，不会因为重复吃同一种食物而叠加出更高等级，也不直接修改永久属性。碗和木签的返还规则保留。

## 效果行为

| 效果 | 注册名 | 行为 |
| --- | --- | --- |
| 油汪汪 | `kaleidoscope_snack:oily` | 移速降低 10%（等级 I），使用 `ADD_MULTIPLIED_TOTAL` 属性修饰器；到期或喝牛奶解除后自动移除，不会永久扣除移速 |
| 温暖 | `kaleidoscope_cookery:warmth` | 靠近炉灶、营火、熔岩等热源时缓慢恢复生命值 |
| 活力 | `kaleidoscope_cookery:vigor` | 奔跑不消耗饥饿值，作用不同于原版速度 |
| 饱腹代偿 | `kaleidoscope_cookery:satiated_shield` | 受到伤害时优先消耗饥饿值，作用不同于原版抗性提升 |

油汪汪沿用工程中已有的 `textures/mob_effect/oily.png` 图标，是独立的 MCreator `potioneffect` 元素，位于 `Effect/Oily`。在效果属性页可修改类别、颜色、图标、显示选项和移速修饰器。20 秒的持续时间由食物过程控制。等级 II 会按原版修饰器规则变成 -20%；食物只给予等级 I。

## 在 MCreator 中调整

重新打开工程后，在食物的属性页面修改饥饿值、饱和度参数和“始终可以食用”。在触发器页面的“玩家完成使用物品 / Player finishes using item”中打开绑定过程。该触发器可用于食用完成后的处理，见 [MCreator 官方物品文档](https://mcreator.net/wiki/how-make-item)。

新增过程位于 `Procedure` 文件夹：`PancakeMeal`、`SquidMeal`、`PotstickersMeal`、`SausageMeal`、`SpicyPotatoMeal`、`PorkBellyMeal`、`NoodlesMeal`、`RawFoodRisk`。土豆块继续使用原有的 `GetPoisonedEffect`。

过程采用原生 Blockly 积木，没有自定义代码积木，也没有锁定生成代码：

- 原版效果和油汪汪：使用“添加药水效果”，时长单位为 tick（20 tick = 1 秒），等级参数从 0 开始（0 = I、1 = II）。自定义效果选择 `CUSTOM:Oily`。
- 森罗物语效果：使用“以实体执行命令”，例如 `effect give @s kaleidoscope_cookery:warmth 60 0`。这里的时长单位是秒，等级仍从 0 开始。命令在服务端由过程执行，玩家不需要 OP 或开启作弊；`@s` 始终指向食用者。这样可以使用外部注册 ID，不依赖编辑器效果下拉菜单是否收录外部模组。
- 概率：使用条件分支、数值比较、区间随机数。`RawFoodRisk` 是三种生肉共用的过程；修改它会同时影响这三种食物。土豆块的中毒和反胃共用一次概率判定。

属性和描述已同步到 `elements/*.mod.json`、工程语言表和 `src/main/resources/assets/kaleidoscope_snack/lang`；Java 类也已更新，当前 JAR 可以直接使用。编辑数值后应同时更新物品提示，以免描述与实际效果不一致。

`tools/configure_food_effects.py` 可重建这套初始配置；它会覆盖上述食物数值、过程、油汪汪元素定义与提示。后续通过 MCreator 修改后，不要再次运行该脚本，除非要恢复此配置。

## 验证

已通过 Java 编译和 JAR 构建，复用本机已有 Minecraft 依赖：`gradlew.bat build --offline -x createMinecraftArtifacts`。已检查食物触发器、原生过程积木、原版与森罗物语效果 ID、油汪汪的效果注册和属性修饰器、服务端执行保护及中英文提示。

尚未进行游戏内验证。新效果包含 Java 逻辑，需要重新启动开发客户端或安装新 JAR 后重启游戏，F3+T 只能重载资源。建议在生存模式且饥饿值未满时分别测试单个食物、堆叠食物、碗/木签返还，以及多次食用时的效果行为。
