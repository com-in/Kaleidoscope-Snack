package kaleidoscopesnack.procedures;

import net.minecraft.commands.CommandSource;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.level.ServerLevel;
import kaleidoscopesnack.init.KaleidoscopeSnackModMobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;

public class SpicyPotatoMealProcedure {
	public static void execute(Entity entity) {
		if (!(entity instanceof LivingEntity living) || living.level().isClientSide())
			return;
		if (living.level() instanceof ServerLevel level) {
			CommandSourceStack source = new CommandSourceStack(CommandSource.NULL, living.position(), living.getRotationVector(),
				level, 4, living.getName().getString(), living.getDisplayName(), level.getServer(), living);
			level.getServer().getCommands().performPrefixedCommand(source, "effect give @s kaleidoscope_cookery:warmth 45 0");
		}
		living.addEffect(new MobEffectInstance(KaleidoscopeSnackModMobEffects.OILY, 400, 0));
	}
}
