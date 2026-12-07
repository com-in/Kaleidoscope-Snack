package kaleidoscopesnack.potion;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;

import kaleidoscopesnack.KaleidoscopeSnackMod;

public class OilyMobEffect extends MobEffect {
    public OilyMobEffect() {
        super(MobEffectCategory.HARMFUL, 0xCBA13D);
        addAttributeModifier(Attributes.MOVEMENT_SPEED,
                ResourceLocation.fromNamespaceAndPath(KaleidoscopeSnackMod.MODID, "effect.oily_0"),
                -0.1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }
}
