package kaleidoscopesnack.procedures;

import net.minecraft.commands.CommandSource;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.level.ServerLevel;
import kaleidoscopesnack.init.KaleidoscopeSnackModMobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;

public class SquidMealProcedure {
	public static void execute(Entity entity) {
		if (!(entity instanceof LivingEntity living) || living.level().isClientSide())
			return;
		living.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 900, 0));
	}
}
