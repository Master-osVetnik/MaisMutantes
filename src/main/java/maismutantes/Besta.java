package maismutantes;

import java.util.EnumSet;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** O que o Hoglin e o Zoglin mutantes têm em comum: persegue, avisa e golpeia. Um estado por vez, decidido no servidor e mostrado a todos. */
public abstract class Besta extends Mutante {
	/** Duração em ticks (20 = 1 segundo; 0 = até o código encerrar). "parado": não anda, não vira e não pensa. */
	public enum Estado {
		NADA(0, false),
		// Hoglin
		CABECADA(24, false), AVISO(48, false), CORRIDA(0, false), ARREMESSO(24, false), BATIDA(19, true), TONTO(60, true),
		// Zoglin
		ATAQUE(40, false), CAIDO(51, true), LEVANTA(56, true);

		public final int dura;
		public final boolean parado;
		Estado(int dura, boolean parado) { this.dura = dura; this.parado = parado; }
	}

	private static final EntityDataAccessor<Integer> ESTADO = SynchedEntityData.defineId(Besta.class, EntityDataSerializers.INT);

	private int inicio, t, espera;
	/** Em quem o golpe de agora mira. */
	protected LivingEntity vitima;

	protected Besta(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(ESTADO, 0); }
	public Estado estado() { return Estado.values()[entityData.get(ESTADO)]; }
	/** Ticks desde o começo do estado, para o desenho. */
	public float tempoEstado(float parcial) { return Math.max(0, tickCount - inicio + parcial); }
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (ESTADO.equals(dado)) inicio = tickCount;
	}

	protected void comeca(Estado e) { entityData.set(ESTADO, e.ordinal()); t = 0; getNavigation().stop(); }
	protected void termina() { comeca(Estado.NADA); vitima = null; espera = furioso() ? 8 : 18; }

	/** O golpe para a distância de agora, ou NADA se ainda precisa chegar perto. */
	protected abstract Estado escolhe(LivingEntity alvo);
	/** Um tick do estado atual; t começa em 1. */
	protected abstract void passo(Estado e, int t);
	/** Está há 6 segundos sem golpear e sem caminho até o alvo. */
	protected void naoAlcanca(LivingEntity alvo) { }

	/** Vida e dano da configuração. Mudou a configuração: a vida acompanha na mesma proporção. */
	@Override public void onAddedToWorld() {
		super.onAddedToWorld();
		if (level().isClientSide) return;
		float parte = getHealth() / getMaxHealth();
		getAttribute(Attributes.MAX_HEALTH).setBaseValue(Numeros.vida(especie()));
		getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(Numeros.dano(especie()));
		setHealth(parte * getMaxHealth());
	}

	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new FloatGoal(this));
		goalSelector.addGoal(2, new Persegue());
		goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, .7));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
	}

	@Override protected boolean isImmobile() { return super.isImmobile() || estado().parado; }

	@Override public void aiStep() {
		super.aiStep();
		if (level().isClientSide || !isAlive()) return;
		Estado e = estado();
		if (e != Estado.NADA && (e.parado || !isNoAi())) passo(e, ++t);
	}

	/** O corpo desenhado (presas, espinhos, fogo) passa bastante da caixa de colisão. */
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(1.8, 1.6, 1.8); }

	private class Persegue extends Goal {
		private int caminho, longe;

		Persegue() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
		@Override public boolean canUse() { LivingEntity a = getTarget(); return a != null && a.isAlive(); }
		@Override public boolean canContinueToUse() { return estado() != Estado.NADA || canUse(); }
		@Override public boolean isInterruptable() { return estado() == Estado.NADA; }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public void start() { caminho = longe = 0; espera = 8; }
		@Override public void stop() { getNavigation().stop(); }
		@Override public void tick() {
			LivingEntity alvo = getTarget();
			if (estado() != Estado.NADA) { longe = 0; return; }
			if (alvo == null || !alvo.isAlive()) return;
			getLookControl().setLookAt(alvo, 30, 30);
			if (caminho-- <= 0) { caminho = 6; getNavigation().moveTo(alvo, furioso() ? 1.35 : 1.15); }
			if (++longe >= 120) {
				longe = 0;
				var p = getNavigation().getPath();
				if (p == null || !p.canReach()) { naoAlcanca(alvo); return; }
			}
			if (espera-- > 0 || !getSensing().hasLineOfSight(alvo)) return;
			Estado e = escolhe(alvo);
			if (e == Estado.NADA) return;
			vitima = alvo;
			comeca(e);
		}
	}

	// ---- ferramentas dos golpes ------------------------------------------------------------------------------------
	/** Distância entre os corpos, sem contar a largura deles. */
	protected double folga(LivingEntity e) { return position().subtract(e.position()).horizontalDistance() - getBbWidth() / 2 - e.getBbWidth() / 2; }
	protected Vec3 frente() { return Vec3.directionFromRotation(0, yBodyRot); }

	/** Vira para a vítima, no máximo tantos graus por tick. */
	protected void encara(float graus) {
		if (vitima == null || !vitima.isAlive()) return;
		Vec3 d = vitima.position().subtract(position());
		aponta(Mth.approachDegrees(getYRot(), (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90, graus));
	}
	protected void aponta(float giro) { setYRot(giro); yBodyRot = giro; setYHeadRot(giro); }

	/** Fere quem está à frente, no raio, e à vista. */
	protected int acerta(double raio, double fator, double empurra, double alto) {
		int n = 0;
		Vec3 f = frente();
		for (LivingEntity e : perto(position().add(f.scale(.6)).add(0, getBbHeight() * .4, 0), raio)) {
			Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
			if (d.lengthSqr() > 1 && d.normalize().dot(f) < .25 || !hasLineOfSight(e)) continue;
			if (fere(e, fator)) { Poderes.empurra(e, f.scale(empurra), alto); n++; }
		}
		return n;
	}
	protected boolean fere(LivingEntity e, double fator) { return e.hurt(damageSources().mobAttack(this), (float) (getAttributeValue(Attributes.ATTACK_DAMAGE) * fator)); }

	/** Poeira do próprio chão. */
	protected void poeira(Vec3 onde, int n, double espalha) {
		var chao = level().getBlockState(blockPosition().below());
		ParticleOptions p = new BlockParticleOption(ParticleTypes.BLOCK, chao.isAir() ? Blocks.NETHERRACK.defaultBlockState() : chao);
		Poderes.particulas(this, p, onde.add(0, .15, 0), n, espalha, .1);
	}
}
