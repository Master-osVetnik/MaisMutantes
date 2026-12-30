package maismutantes;

import java.util.Comparator;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.animal.AbstractGolem;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

/** O item que cada mutante solta: um pedaço do poder dele. Nunca atinge jogadores, bichos com dono, aldeões ou golens. */
public class ItemMutante extends Item {
	private final Especie especie;

	private ItemMutante(Especie e, Properties p) { super(p); especie = e; }

	static Item criar(Especie e) {
		Properties p = new Properties().rarity(Rarity.UNCOMMON);
		return switch (e) {
			case GALINHA -> new ItemMutante(e, p.stacksTo(16));
			case PORCO -> new ItemMutante(e, p.durability(24).food(new FoodProperties.Builder().nutrition(10).saturationMod(.9F).meat().build()));
			case ABELHA -> new Ferrao(p);
			case ALDEAO -> new ItemMutante(e, p.durability(8));
			default -> new ItemMutante(e, p.durability(160));
		};
	}

	static boolean vale(LivingEntity e, Player j) {
		return e != j && e.isAlive() && !(e instanceof Player) && !(e instanceof AbstractVillager) && !(e instanceof AbstractGolem) && !(e instanceof OwnableEntity o && o.getOwnerUUID() != null);
	}

	private static List<LivingEntity> emVolta(Player j, Vec3 centro, double raio) {
		return j.level().getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(centro, centro).inflate(raio), e -> vale(e, j) && e.distanceToSqr(centro) < raio * raio + 2);
	}

	/** A criatura mais perto da mira, à vista. */
	private static LivingEntity naMira(Player j, double alcance) {
		Vec3 olho = j.getEyePosition(), dir = j.getLookAngle();
		return emVolta(j, olho, alcance).stream().filter(e -> {
			Vec3 d = e.getBoundingBox().getCenter().subtract(olho);
			return d.normalize().dot(dir) > 1 - .06 / Math.max(1, d.length() / 6) && j.hasLineOfSight(e);
		}).min(Comparator.comparingDouble(j::distanceToSqr)).orElse(null);
	}

	private static void efeito(Player j, MobEffect e, int segundos, int nivel) { j.addEffect(new MobEffectInstance(e, segundos * 20, nivel)); }

	@Override public InteractionResultHolder<ItemStack> use(Level mundo, Player j, InteractionHand mao) {
		ItemStack pilha = j.getItemInHand(mao);
		if (especie == Especie.PORCO) return super.use(mundo, j, mao);
		Vec3 olhar = j.getLookAngle(), frente = olhar.multiply(1, 0, 1).normalize();
		// O impulso do próprio jogador precisa acontecer no computador dele
		if (especie == Especie.VACA) j.setDeltaMovement(frente.scale(1.7).add(0, .25, 0));
		if (especie == Especie.COELHO && !j.onGround() && !j.isInWater()) return InteractionResultHolder.fail(pilha);
		if (especie == Especie.COELHO) j.setDeltaMovement(j.getDeltaMovement().x + frente.x * .6, 1.25, j.getDeltaMovement().z + frente.z * .6);
		if (mundo.isClientSide) return InteractionResultHolder.success(pilha);

		int espera = 60;
		switch (especie) {
			case VACA -> {
				for (int i = 1; i <= 5; i++) for (LivingEntity e : emVolta(j, j.position().add(frente.scale(i * 1.4)), 1.7)) if (e.hurt(j.damageSources().playerAttack(j), 9)) Poderes.empurra(e, frente, .5);
				Poderes.som(j, SoundEvents.RAVAGER_ROAR, 1, 1.3F);
			}
			case GALINHA -> {
				OvoExplosivo ovo = new OvoExplosivo(mundo, j);
				ovo.setItem(pilha);
				ovo.shootFromRotation(j, j.getXRot(), j.getYRot(), 0, 1.5F, 1);
				mundo.addFreshEntity(ovo);
				Poderes.som(j, SoundEvents.EGG_THROW, 1, .7F);
				espera = 10;
			}
			case OVELHA -> {
				Poderes.particulas(j, ParticleTypes.ELECTRIC_SPARK, j.position().add(0, 1, 0), 80, 2.5, .5);
				List<LivingEntity> perto = emVolta(j, j.position(), 6);
				perto.stream().limit(8).forEach(e -> { if (e.hurt(j.damageSources().playerAttack(j), 8)) { Poderes.raio(mundo, e.position()); Poderes.empurra(e, e.position().subtract(j.position()).normalize().scale(.8), .35); } });
				espera = 120;
			}
			case ALLAY -> {          // duas funções com esperas separadas, por isso guardadas no jogador e não na espera comum do item
				boolean puxa = j.isSecondaryUseActive();
				String chave = MaisMutantes.ID + (puxa ? ":sino_puxa" : ":sino_cura");
				long agora = mundo.getGameTime(), falta = j.getPersistentData().getLong(chave) - agora;
				if (falta > 0 && falta <= 900) { j.displayClientMessage(Component.translatable("item.maismutantes.sino_allay.espera", (falta + 19) / 20), true); return InteractionResultHolder.fail(pilha); }
				if (!puxa) {
					for (LivingEntity e : mundo.getEntitiesOfClass(LivingEntity.class, j.getBoundingBox().inflate(8), e -> e.isAlive() && e.distanceToSqr(j) <= 64 && (e instanceof Player || e instanceof OwnableEntity o && o.getOwnerUUID() != null))) {
						e.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 300, 1), j);
						Poderes.particulas(e, ParticleTypes.HEART, e.position().add(0, e.getBbHeight() + .7, 0), 8, .5, .02);
						Poderes.particulas(e, ParticleTypes.NOTE, e.position().add(0, e.getBbHeight() + .9, 0), 4, .5, 1);
					}
					Poderes.som(j, SoundEvents.BELL_BLOCK, 2, 1.5F);
					Poderes.som(j, SoundEvents.AMETHYST_BLOCK_CHIME, 2, 1);
					j.getPersistentData().putLong(chave, agora + 900);
					espera = 0;
					break;
				}
				int n = 0;
				for (ItemEntity i : mundo.getEntitiesOfClass(ItemEntity.class, j.getBoundingBox().inflate(24))) { i.setNoPickUpDelay(); i.teleportTo(j.getX(), j.getY() + .2, j.getZ()); n++; }
				Poderes.som(j, SoundEvents.AMETHYST_BLOCK_RESONATE, 2, 1.2F);
				j.getPersistentData().putLong(chave, agora + (n == 0 ? 20 : 60));
				if (n == 0) return InteractionResultHolder.success(pilha);
				espera = 0;
			}
			case COELHO -> { Poderes.som(j, SoundEvents.RABBIT_JUMP, 1.5F, .7F); espera = 30; }
			case CABRA -> {
				for (LivingEntity e : emVolta(j, j.position().add(frente.scale(5)), 5)) if (e.hurt(j.damageSources().playerAttack(j), 5)) Poderes.empurra(e, frente.scale(1.4), .8);
				efeito(j, MobEffects.DAMAGE_BOOST, 12, 0);
				mundo.playSound(null, j, SoundEvents.GOAT_HORN_SOUND_VARIANTS.get(1).value(), j.getSoundSource(), 3, .8F);
				espera = 200;
			}
			case LULA -> {
				LivingEntity e = naMira(j, 22);
				if (e == null) return InteractionResultHolder.fail(pilha);
				Poderes.linha(j, ParticleTypes.SQUID_INK, j.getEyePosition(), e.getBoundingBox().getCenter(), 12);
				Poderes.empurraPara(e, j.position().add(0, 1.5, 0), Math.min(2.4, .5 + e.distanceTo(j) * .13));
				Poderes.som(j, SoundEvents.SQUID_SQUIRT, 1.5F, .7F);
				espera = 30;
			}
			case TARTARUGA -> { efeito(j, MobEffects.DAMAGE_RESISTANCE, 7, 3); efeito(j, MobEffects.MOVEMENT_SLOWDOWN, 7, 1); Poderes.som(j, SoundEvents.ARMOR_EQUIP_TURTLE, 2, .6F); espera = 400; }
			case ALDEAO -> { efeito(j, MobEffects.HERO_OF_THE_VILLAGE, 600, 1); Poderes.som(j, SoundEvents.VILLAGER_CELEBRATE, 1.5F, .7F); espera = 200; }
			case ARANHA -> {
				LivingEntity e = naMira(j, 20);
				if (e == null) return InteractionResultHolder.fail(pilha);
				Poderes.linha(j, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.COBWEB.defaultBlockState()), j.getEyePosition(), e.getBoundingBox().getCenter(), 20);
				e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 140, 6), j);
				e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 140), j);
				Poderes.som(j, SoundEvents.WOOL_PLACE, 1.5F, .6F);
			}
			case RAPOSA -> { efeito(j, MobEffects.INVISIBILITY, 12, 0); efeito(j, MobEffects.MOVEMENT_SPEED, 12, 1); Poderes.particulas(j, ParticleTypes.SOUL_FIRE_FLAME, j.position().add(0, 1, 0), 40, .6, .04); Poderes.som(j, SoundEvents.FOX_TELEPORT, 1.5F, .8F); espera = 500; }
			case CAVALO -> {
				efeito(j, MobEffects.MOVEMENT_SPEED, 30, 2);
				if (j.getVehicle() instanceof LivingEntity v) { v.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 600, 2)); v.addEffect(new MobEffectInstance(MobEffects.JUMP, 600, 1)); }
				Poderes.som(j, SoundEvents.HORSE_GALLOP, 1.5F, .7F);
				espera = 700;
			}
			default -> { }
		}
		if (espera > 0) j.getCooldowns().addCooldown(this, espera);
		j.awardStat(Stats.ITEM_USED.get(this));
		if (especie == Especie.GALINHA) { if (!j.getAbilities().instabuild) pilha.shrink(1); }
		else pilha.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
		return InteractionResultHolder.consume(pilha);
	}

	/** O pernil mata a fome e volta para a mão, só um pouco mais roído. */
	@Override public ItemStack finishUsingItem(ItemStack pilha, Level mundo, LivingEntity quem) {
		if (especie != Especie.PORCO) return super.finishUsingItem(pilha, mundo, quem);
		quem.eat(mundo, pilha.copy());
		pilha.hurtAndBreak(1, quem, q -> q.broadcastBreakEvent(q.getUsedItemHand()));
		return pilha;
	}

	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return false; }

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY));
		if (especie == Especie.ALLAY) linhas.add(Component.translatable(getDescriptionId() + ".dica2").withStyle(ChatFormatting.GRAY));
	}

	/** Espada que envenena. */
	private static class Ferrao extends SwordItem {
		Ferrao(Properties p) { super(Tiers.DIAMOND, 3, -2.2F, p); }
		@Override public boolean hurtEnemy(ItemStack pilha, LivingEntity alvo, LivingEntity quem) {
			alvo.addEffect(new MobEffectInstance(MobEffects.POISON, 120, 1), quem);
			return super.hurtEnemy(pilha, alvo, quem);
		}
		@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) { linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY)); }
	}
}
