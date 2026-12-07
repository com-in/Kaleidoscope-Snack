package kaleidoscopesnack.item;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.level.Level;
import net.minecraft.world.entity.LivingEntity;
import kaleidoscopesnack.procedures.SausageMealProcedure;
import net.minecraft.world.item.Items;
import net.minecraft.world.entity.player.Player;

public class CookedSausageItem extends Item {
	public CookedSausageItem() {
		super(new Item.Properties().food(new FoodProperties.Builder().nutrition(6).saturationModifier(0.6f).build()));
	}

	@Override
	public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
		super.appendHoverText(stack, context, tooltip, flag);
		tooltip.add(Component.translatable("item.kaleidoscope_snack.cooked_sausage.description_0"));
		tooltip.add(Component.translatable("item.kaleidoscope_snack.cooked_sausage.description_1"));
	}

	@Override
	public ItemStack finishUsingItem(ItemStack itemstack, Level world, LivingEntity entity) {
		ItemStack retval = new ItemStack(Items.STICK);
		super.finishUsingItem(itemstack, world, entity);
		SausageMealProcedure.execute(entity);
		if (itemstack.isEmpty()) return retval;
		if (entity instanceof Player player && !player.getAbilities().instabuild) {
			if (!player.getInventory().add(retval)) player.drop(retval, false);
		}
		return itemstack;
	}
}
