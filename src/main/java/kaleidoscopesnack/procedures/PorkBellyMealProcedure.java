package kaleidoscopesnack.procedures;

import net.minecraft.commands.CommandSource;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.level.ServerLevel;
import kaleidoscopesnack.init.KaleidoscopeSnackModMobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;

public class PorkBellyMealProcedure {
	public static void execute(Entity entity) {
		if (!(entity instanceof LivingEntity living) || living.level().isClientSide())
			return;
		living.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 400, 0));
		living.addEffect(new MobEffectInstance(KaleidoscopeSnackModMobEffects.OILY, 400, 0));
	}
}
