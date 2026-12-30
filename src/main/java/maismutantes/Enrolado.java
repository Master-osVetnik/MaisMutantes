package maismutantes;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.RelativeMovement;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityTeleportEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;

/**
 * Quem está preso nas faixas: fica no lugar, sem ser puxado. Tudo no servidor, e nada é salvo: sair do mundo solta.
 * O jogador se solta antes pulando; o computador dele conta os pulos pelo comando de pular, venha do teclado ou do controle (cliente/EstadosCliente).
 */
public final class Enrolado {
	/** Chefes e afins. Os nossos mutantes também não são presos. */
	static final TagKey<EntityType<?>> CHEFES = TagKey.create(Registries.ENTITY_TYPE, new ResourceLocation(MaisMutantes.ID, "nao_enrola"));
	private static final UUID PARADO = UUID.fromString("7c0d5a2e-6f0b-4c57-9a43-2f1b8e6d9a01");
	private static final String FOLGA = MaisMutantes.ID + ":faixa_folga";
	private static final Map<LivingEntity, Enrolado> EM_CURSO = new HashMap<>();

	private final Level mundo;
	private Vec3 onde;
	private int falta, pulos;
	private long ultimoPulo;
	private Enrolado(LivingEntity e, int ticks) { mundo = e.level(); onde = e.position(); falta = ticks; }

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener((TickEvent.ServerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && !EM_CURSO.isEmpty()) for (LivingEntity e : List.copyOf(EM_CURSO.keySet())) EM_CURSO.get(e).segura(e); });
		b.addListener((LivingAttackEvent ev) -> { if (!EM_CURSO.isEmpty() && ev.getSource().getDirectEntity() instanceof Mob m && preso(m) && !ev.getSource().is(net.minecraft.tags.DamageTypeTags.IS_EXPLOSION)) ev.setCanceled(true); });       // de braços presos, o bicho não bate
		b.addListener((LivingKnockBackEvent ev) -> { if (!EM_CURSO.isEmpty() && preso(ev.getEntity())) ev.setCanceled(true); });
		b.addListener((EntityTeleportEvent.EnderEntity ev) -> { if (!EM_CURSO.isEmpty() && preso(ev.getEntityLiving())) ev.setCanceled(true); });
		b.addListener((PlayerEvent.PlayerLoggedOutEvent ev) -> solta(ev.getEntity()));
		b.addListener((PlayerEvent.StartTracking ev) -> { if (ev.getEntity() instanceof ServerPlayer j && ev.getTarget() instanceof LivingEntity e && EM_CURSO.containsKey(e)) RedeZumbi.conta(j, RedeZumbi.ENROLADO, e, EM_CURSO.get(e).falta); });
		b.addListener((ServerStoppedEvent ev) -> EM_CURSO.clear());
	}

	static boolean preso(LivingEntity e) { return !e.level().isClientSide && EM_CURSO.containsKey(e); }
	static boolean chefe(LivingEntity e) { return e instanceof Mutante || e.getType().is(CHEFES); }
	static boolean pode(LivingEntity e) {
		if (e.level().isClientSide || !e.isAlive() || preso(e) || chefe(e)) return false;
		if (e instanceof Player j && (j.isCreative() || j.isSpectator() || GosmaDeZumbi.poca(j))) return false;
		long f = e.getPersistentData().getLong(FOLGA) - e.level().getGameTime();
		return f <= 0 || f > NumerosZumbi.FOLGA.ticks();
	}

	static boolean prende(LivingEntity e, int ticks) {
		if (!pode(e)) return false;
		if (e.isPassenger()) e.stopRiding();
		if (e.isSleeping()) e.stopSleeping();
		if (e instanceof Player j && j.isFallFlying()) j.stopFallFlying();
		EM_CURSO.put(e, new Enrolado(e, ticks));
		var v = e.getAttribute(Attributes.MOVEMENT_SPEED);
		if (v != null) { v.removeModifier(PARADO); v.addTransientModifier(new AttributeModifier(PARADO, "Mais Mutantes: faixas", -1, AttributeModifier.Operation.MULTIPLY_TOTAL)); }
		e.setDeltaMovement(0, Math.min(0, e.getDeltaMovement().y), 0);
		e.hurtMarked = true;
		RedeZumbi.avisa(RedeZumbi.ENROLADO, e, ticks);
		if (e instanceof Player j) j.displayClientMessage(Component.translatable("maismutantes.enrolado"), true);
		Poderes.som(e, SoundEvents.WOOL_PLACE, 2, .7F);
		Poderes.som(e, SoundEvents.LEASH_KNOT_PLACE, 1.5F, .6F);
		return true;
	}

	/** Um tick preso. */
	private void segura(LivingEntity e) {
		if (e.isRemoved() || !e.isAlive() || e.level() != mundo || --falta <= 0) { solta(e); return; }
		Vec3 d = e.position().subtract(onde).multiply(1, 0, 1);
		if (d.lengthSqr() > 36) { solta(e); return; }        // foi teleportado: as faixas ficam para trás
		if (e instanceof ServerPlayer j) {
			// Só corrige quem saiu mesmo do lugar, sem mexer na câmera
			if (d.lengthSqr() > .2 && j.connection != null) j.connection.teleport(onde.x, j.getY(), onde.z, j.getYRot(), j.getXRot(), EnumSet.of(RelativeMovement.X_ROT, RelativeMovement.Y_ROT));
			return;
		}
		if (e instanceof Mob m) m.getNavigation().stop();
		e.setDeltaMovement(0, Math.min(0, e.getDeltaMovement().y), 0);
		if (d.lengthSqr() > 1e-3) e.setPos(onde.x, e.getY(), onde.z);
	}

	/** O jogador pulou. Vale um pulo a cada 3 ticks, para um botão preso ou repetido não soltar na hora. */
	static void pulo(Player j) {
		Enrolado p = EM_CURSO.get(j);
		long agora = j.level().getGameTime();
		if (p == null || agora - p.ultimoPulo < 3) return;
		p.ultimoPulo = agora;
		farrapos(j, 6);
		Poderes.som(j, SoundEvents.WOOL_HIT, 1.5F, .8F + p.pulos * .1F);
		if (++p.pulos >= NumerosZumbi.PULOS.v()) solta(j);
	}
	static void solta(LivingEntity e) {
		if (EM_CURSO.remove(e) == null) return;
		var v = e.getAttribute(Attributes.MOVEMENT_SPEED);
		if (v != null) v.removeModifier(PARADO);
		e.getPersistentData().putLong(FOLGA, e.level().getGameTime() + NumerosZumbi.FOLGA.ticks());
		if (e.isRemoved()) return;
		RedeZumbi.avisa(RedeZumbi.ENROLADO, e, 0);
		farrapos(e, 25);
		Poderes.som(e, SoundEvents.WOOL_BREAK, 2, .8F);
	}
	private static void farrapos(LivingEntity e, int n) { Poderes.particulas(e, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SANDSTONE.defaultBlockState()), e.getBoundingBox().getCenter(), n, e.getBbWidth() * .5, .05); }
}
