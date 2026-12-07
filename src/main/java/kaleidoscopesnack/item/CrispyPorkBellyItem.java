package kaleidoscopesnack.item;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.level.Level;
import net.minecraft.world.entity.LivingEntity;
import kaleidoscopesnack.procedures.PorkBellyMealProcedure;

public class CrispyPorkBellyItem extends Item {
	public CrispyPorkBellyItem() {
		super(new Item.Properties().food(new FoodProperties.Builder().nutrition(8).saturationModifier(0.8f).build()));
	}

	@Override
	public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
		super.appendHoverText(stack, context, tooltip, flag);
		tooltip.add(Component.translatable("item.kaleidoscope_snack.crispy_pork_belly.description_0"));
		tooltip.add(Component.translatable("item.kaleidoscope_snack.crispy_pork_belly.description_1"));
	}

	@Override
	public ItemStack finishUsingItem(ItemStack itemstack, Level world, LivingEntity entity) {
		ItemStack retval = super.finishUsingItem(itemstack, world, entity);
		PorkBellyMealProcedure.execute(entity);
		return retval;
	}
}
