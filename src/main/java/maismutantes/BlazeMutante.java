package maismutantes;

import java.util.EnumSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomFlyingGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.FlyingPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Snowball;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Flutua, soca e solta anéis de fogo (AnelDeFogo). Cada bola de neve apaga uma das 8 chamas da roda; sem nenhuma, ele cai e fica fraco. */
public class BlazeMutante extends Mutante {
	public static final int NADA = 0, SOCO = 1, ANEL = 2, LEVANTA = 3;
	/** Um quadro das animações aprovadas dura 60 ms, ou 1,2 tique. */
	public static final float QUADRO = 1.2F;
	/** Em tiques. Soco: quadros 15 e 23 de 33. Anel: sai no 18 de 32. Queda: toca o chão no 18 de 27; levantar é a queda ao contrário. */
	public static final int SOCO_1 = 18, SOCO_2 = 28, SOCO_FIM = 40, ANEL_SAI = 22, ANEL_INTERVALO = 9, ANEL_FIM = 39, QUEDA = 31;
	static final int TODAS = 255, FRAQUEZA = 160;
	/** Altura do centro da roda, em blocos, com o corpo desenhado 9 pontos mais alto. */
	static final double RODA = 2.25;

	private static final EntityDataAccessor<Integer> CHAMAS = SynchedEntityData.defineId(BlazeMutante.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Integer> GOLPE = SynchedEntityData.defineId(BlazeMutante.class, EntityDataSerializers.INT);

	private int fraco, proximoAnel, inicioGolpe, inicioQueda;
	private float giro, giroAntes, velocGiro = 6;

	public BlazeMutante(EntityType<? extends Mutante> tipo, Level mundo) {
		super(tipo, mundo);
		moveControl = new FlyingMoveControl(this, 20, true);
	}

	/** Vida e dano da configuração. Mudou a configuração: a vida acompanha na mesma proporção. Também serve ao Strider. */
	static void numeros(Mutante m) {
		if (m.level().isClientSide) return;
		float parte = m.getHealth() / m.getMaxHealth();
		m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(Numeros.vida(m.especie()));
		m.getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(Numeros.dano(m.especie()));
		m.setHealth(parte * m.getMaxHealth());
	}
	@Override public void onAddedToWorld() { super.onAddedToWorld(); numeros(this); }

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(CHAMAS, TODAS); entityData.define(GOLPE, NADA); }
	@Override public void addAdditionalSaveData(CompoundTag n) { super.addAdditionalSaveData(n); n.putInt("Chamas", chamas()); n.putInt("Fraco", fraco); }
	@Override public void readAdditionalSaveData(CompoundTag n) {
		super.readAdditionalSaveData(n);
		if (!n.contains("Chamas")) return;
		entityData.set(CHAMAS, n.getInt("Chamas") & TODAS);
		fraco = n.getInt("Fraco");
	}
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (GOLPE.equals(dado)) inicioGolpe = tickCount;
		if (CHAMAS.equals(dado) && caido()) inicioQueda = tickCount;
	}

	/** Um bit por chama da roda, na ordem do desenho (c/sol/fs0 a fs7). */
	public int chamas() { return entityData.get(CHAMAS); }
	public boolean acesa(int i) { return (chamas() >> i & 1) != 0; }
	public boolean caido() { return chamas() == 0; }
	public int golpe() { return entityData.get(GOLPE); }
	private void golpe(int g) { entityData.set(GOLPE, g); }
	public float tempoGolpe(float parcial) { return Math.max(0, tickCount - inicioGolpe + parcial); }
	public float tempoQueda(float parcial) { return Math.max(0, tickCount - inicioQueda + parcial); }
	/** Ângulo da roda, em graus. */
	public float giro(float parcial) { return Mth.lerp(parcial, giroAntes, giro); }

	// ---- chamas --------------------------------------------------------------------------------------------------
	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (!level().isClientSide && isAlive() && fonte.getDirectEntity() instanceof Snowball) {
			apaga();              // antes de o jogo conferir a pausa entre dois danos: cada bola conta, mesmo duas seguidas
			dano = Math.max(dano, 3);        // como no Blaze do jogo
		}
		return super.hurt(fonte, caido() ? dano * 1.5F : dano);
	}

	void apaga() {
		if (caido()) return;
		int m = chamas(), i = Integer.numberOfTrailingZeros(m);
		entityData.set(CHAMAS, m & m - 1);
		Vec3 roda = position().add(0, RODA, 0);
		Poderes.particulas(this, ParticleTypes.LARGE_SMOKE, roda, 8, .8, .02);
		Poderes.particulas(this, ParticleTypes.SNOWFLAKE, roda, 10, .8, .05);
		Poderes.som(this, SoundEvents.FIRE_EXTINGUISH, 1.5F, .8F + i * .1F);
		if (!caido()) return;
		fraco = FRAQUEZA;
		golpe(NADA);
		getNavigation().stop();
		Poderes.som(this, SoundEvents.BLAZE_DEATH, 2, .5F);
	}

	@Override public void aiStep() {
		super.aiStep();
		if (level().isClientSide || !caido()) return;
		setNoGravity(false);
		if (tickCount % 5 == 0) Poderes.particulas(this, ParticleTypes.SMOKE, position().add(0, 1, 0), 4, .7, .02);
		fraco--;
		if (fraco <= QUEDA && golpe() != LEVANTA) { golpe(LEVANTA); Poderes.som(this, SoundEvents.BLAZE_AMBIENT, 2, .4F); }
		if (fraco > 0) return;
		golpe(NADA);
		entityData.set(CHAMAS, TODAS);
		proximoAnel = tickCount + 40;
		Poderes.particulas(this, ParticleTypes.FLAME, position().add(0, getBbHeight() / 2, 0), 28, 1, .06);
		Poderes.som(this, SoundEvents.FIRECHARGE_USE, 2, .6F);
	}

	/** O giro da roda é só desenho. Acelerar é o aviso dos golpes. */
	@Override public void tick() {
		super.tick();
		if (!level().isClientSide) return;
		float t = tempoGolpe(0), quer = caido() ? 0 : switch (golpe()) { case ANEL -> t < ANEL_SAI ? 34 : 18; case SOCO -> t < SOCO_1 - 3 ? 20 : 12; default -> furioso() ? 10 : 6.25F; };
		velocGiro += (quer - velocGiro) * .15F;
		giroAntes = giro;
		giro += velocGiro;
	}

	// ---- voo -------------------------------------------------------------------------------------------------------
	@Override protected PathNavigation createNavigation(Level mundo) { FlyingPathNavigation n = new FlyingPathNavigation(this, mundo); n.setCanFloat(true); return n; }
	@Override public void travel(Vec3 v) {
		if (caido() || !isControlledByLocalInstance()) { super.travel(v); return; }
		moveRelative(getSpeed(), v);
		move(MoverType.SELF, getDeltaMovement());
		setDeltaMovement(getDeltaMovement().scale(.9));
		calculateEntityAnimation(true);
	}
	@Override protected void checkFallDamage(double y, boolean chao, BlockState bloco, BlockPos pos) { }
	@Override protected void playStepSound(BlockPos pos, BlockState bloco) { }
	@Override public boolean isPushedByFluid() { return false; }
	@Override public float getLightLevelDependentMagicValue() { return 1; }

	// ---- luta -------------------------------------------------------------------------------------------------------
	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new Fraco());
		goalSelector.addGoal(1, new Luta());
		goalSelector.addGoal(5, new WaterAvoidingRandomFlyingGoal(this, 1));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}

	/** Os bichos que não se queimam só apanham se forem o alvo. */
	boolean poupa(LivingEntity e) { return e != getTarget() && e.fireImmune(); }

	private void soca(boolean esquerda) {
		Vec3 frente = Vec3.directionFromRotation(0, yBodyRot), meio = position().add(0, getBbHeight() * .4, 0);
		for (LivingEntity e : perto(meio, 3.4)) {
			Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
			if (poupa(e) || d.lengthSqr() > 1 && d.normalize().dot(frente) < .2 || !hasLineOfSight(e)) continue;
			if (!e.hurt(damageSources().mobAttack(this), (float) getAttributeValue(Attributes.ATTACK_DAMAGE))) continue;
			e.setSecondsOnFire(3);
			Poderes.empurra(e, frente.scale(esquerda ? .9 : .4), esquerda ? .3 : .1);
		}
		Poderes.particulas(this, ParticleTypes.FLAME, meio.add(frente.scale(2)), 14, .5, .05);
		Poderes.som(this, SoundEvents.PLAYER_ATTACK_STRONG, 2, .5F);
	}

	private class Fraco extends Goal {
		Fraco() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean canUse() { return caido(); }
		@Override public void start() { getNavigation().stop(); }
	}

	private class Luta extends Goal {
		private int g, t, espera, caminho, aneis;
		private LivingEntity alvo;

		Luta() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
		@Override public boolean canUse() { alvo = getTarget(); return !caido() && alvo != null && alvo.isAlive(); }
		@Override public boolean canContinueToUse() { return !caido() && (g != NADA || canUse()); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public void start() { espera = 12; caminho = 0; }
		@Override public void stop() { g = NADA; if (!caido()) golpe(g); getNavigation().stop(); }

		@Override public void tick() {
			if (caido()) return;
			if (g == NADA) {
				if (!canUse()) return;
				getLookControl().setLookAt(alvo, 30, 30);
				double d = Math.sqrt(distanceToSqr(alvo)) - getBbWidth() / 2 - alvo.getBbWidth() / 2, dy = alvo.getY() - getY();
				if (d < 1.2) getNavigation().stop();
				else if (caminho-- <= 0) { caminho = 6; getNavigation().moveTo(alvo, furioso() ? 1.7 : 1.4); }
				if (espera-- > 0 || !getSensing().hasLineOfSight(alvo) || dy > getBbHeight() || dy < -8) return;
				// O anel não exige distância: quem luta colado nele também o enfrenta. Entre um anel e outro, de perto, vêm os socos
				if (d < 14 && tickCount >= proximoAnel) g = ANEL;
				else if (d < 1.9 && dy > -2) g = SOCO;
				else return;
				t = 0;
				aneis = furioso() ? 3 : 1;
				golpe(g);
				if (g == ANEL) proximoAnel = tickCount + (furioso() ? 100 : 130);
				Poderes.som(BlazeMutante.this, g == ANEL ? SoundEvents.FIRECHARGE_USE : SoundEvents.BLAZE_AMBIENT, 2.5F, .5F);
				return;
			}
			t++;
			getNavigation().stop();
			if (alvo.isAlive() && (g == ANEL || t < SOCO_1 - 4 || t > SOCO_1 && t < SOCO_2 - 3)) {
				getLookControl().setLookAt(alvo, 30, 30);
				Vec3 d = alvo.position().subtract(position());
				setYRot(Mth.approachDegrees(getYRot(), (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90, 14));
				yBodyRot = getYRot();
			}
			if (t < (g == ANEL ? ANEL_SAI : SOCO_1) && t % 3 == 0) {
				Poderes.particulas(BlazeMutante.this, ParticleTypes.CRIT, position().add(0, getBbHeight() + .4, 0), 5, .5, .1);
				if (g == ANEL) for (int i = 0; i < 4; i++) {       // das pontas da roda, que fica atrás do corpo, e girando com o aviso
					double a = i * Math.PI / 2 + t * .35;
					Vec3 lado = Vec3.directionFromRotation(0, yBodyRot - 90), tras = Vec3.directionFromRotation(0, yBodyRot).scale(-.56);
					Poderes.particulas(BlazeMutante.this, ParticleTypes.FLAME, position().add(tras).add(lado.scale(Math.sin(a) * 1.7)).add(0, RODA + Math.cos(a) * 1.7, 0), 1, .05, .01);
				}
			}
			if (g == SOCO && (t == SOCO_1 || t == SOCO_2)) soca(t == SOCO_2);
			if (g == ANEL && aneis > 0 && t >= ANEL_SAI && (t - ANEL_SAI) % ANEL_INTERVALO == 0) {
				aneis--;
				AnelDeFogo.solta(BlazeMutante.this, alvo);
				Poderes.som(BlazeMutante.this, SoundEvents.BLAZE_SHOOT, 2.5F, .5F);
			}
			if (t >= (g == ANEL ? ANEL_FIM : SOCO_FIM) && (g == SOCO || aneis == 0)) { g = NADA; golpe(g); caminho = 0; espera = furioso() ? 10 : 20; }
		}
	}
}
