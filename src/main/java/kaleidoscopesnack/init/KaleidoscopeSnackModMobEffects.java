/*
 *	MCreator note: This file will be REGENERATED on each build.
 */
package kaleidoscopesnack.init;

import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.DeferredHolder;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.core.registries.Registries;

import kaleidoscopesnack.potion.OilyMobEffect;

import kaleidoscopesnack.KaleidoscopeSnackMod;

public class KaleidoscopeSnackModMobEffects {
	public static final DeferredRegister<MobEffect> REGISTRY = DeferredRegister.create(Registries.MOB_EFFECT, KaleidoscopeSnackMod.MODID);
	public static final DeferredHolder<MobEffect, MobEffect> OILY = REGISTRY.register("oily", OilyMobEffect::new);
}