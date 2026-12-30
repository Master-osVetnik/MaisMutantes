package maismutantes;

import java.util.EnumSet;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Múmia: lança as faixas, que prendem a vítima no lugar sem puxar, e vem andando. O soco dá fome; o fogo a machuca mais. */
public class MumiaMutante extends LutadorNether {
	private static final EntityDataAccessor<Boolean> SEM_FAIXAS = SynchedEntityData.defineId(MumiaMutante.class, EntityDataSerializers.BOOLEAN);
	public static final int LANCA = 1, SOCO = 2;
	/** Ticks: quando as faixas saem das mãos, fim do lançamento, quando o soco bate, fim do soco, e quanto as faixas demoram a voltar para as mãos. */
	public static final int SOLTA = 18, LANCA_FIM = 30, BATE = 10, SOCO_FIM = 20, VOLTA = 60;

	private int t, proximoLance = 30, proximoSoco, volta;
	private Vec3 mira;

	public MumiaMutante(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }
	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new FloatGoal(this));
		goalSelector.addGoal(1, new Luta());
		goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, .7));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}
	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(SEM_FAIXAS, false); }
	/** As pontas soltas das mãos foram lançadas e ainda não voltaram. */
	public boolean semFaixas() { return entityData.get(SEM_FAIXAS); }
	@Override boolean parente(LivingEntity e) { return e instanceof Naco; }
	private void comeca(int g) { t = 0; golpe(g); if (g != NENHUM) getNavigation().stop(); }

	@Override public void tick() {
		super.tick();
		if (level().isClientSide || !isAlive()) return;
		if (volta > 0 && --volta == 0) entityData.set(SEM_FAIXAS, false);
		if (golpe() != NENHUM) passo();
	}
	private void passo() {
		t++;
		getNavigation().stop();
		LivingEntity a = getTarget();
		if (golpe() == LANCA) {
			if (a != null && a.isAlive() && t <= SOLTA - 4) { encara(a.position(), 12); mira = a.getBoundingBox().getCenter(); }       // no fim do aviso a mira já não muda
			if (t == SOLTA) {
				Vec3 de = position().add(frente().scale(1.3)).add(0, 2.3, 0), d = (mira == null ? de.add(frente()) : mira).subtract(de);
				FaixaVoando.lanca(this, de, d, NumerosZumbi.PRENDE.ticks());
				entityData.set(SEM_FAIXAS, true);
				volta = VOLTA;
			}
			if (t >= LANCA_FIM) comeca(NENHUM);
			return;
		}
		if (a != null && t < BATE - 2) encara(a.position(), 12);
		if (t == BATE) for (LivingEntity e : vitimas(position().add(frente().scale(1.3)), 1.4)) {
			if (fora(e).dot(frente()) < .1 || !semParede(getEyePosition(), e) || !fere(e, 1)) continue;
			Poderes.empurra(e, fora(e).scale(.35), .1);
			if (NumerosZumbi.MUMIA_FOME.ticks() > 0) e.addEffect(new MobEffectInstance(MobEffects.HUNGER, NumerosZumbi.MUMIA_FOME.ticks(), 1), this);
		}
		if (t >= SOCO_FIM) comeca(NENHUM);
	}

	private class Luta extends Goal {
		private int caminho;
		Luta() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean canUse() { return golpe() != NENHUM || getTarget() != null && getTarget().isAlive(); }
		@Override public void start() { caminho = 0; }
		@Override public void stop() { getNavigation().stop(); }
		@Override public void tick() {
			LivingEntity a = getTarget();
			if (golpe() != NENHUM || a == null) return;
			getLookControl().setLookAt(a, 30, 30);
			double d = a.position().subtract(position()).horizontalDistance();
			boolean ve = getSensing().hasLineOfSight(a);
			if (ve && d > 3 && d < 13 && !semFaixas() && tickCount >= proximoLance && Enrolado.pode(a)) {
				proximoLance = tickCount + NumerosZumbi.PRENDE_ESPERA.ticks();
				comeca(LANCA);
				Poderes.som(MumiaMutante.this, SoundEvents.HUSK_AMBIENT, 2.5F, .4F);
			} else if (ve && d < 2.2 + a.getBbWidth() / 2 && Math.abs(a.getY() - getY()) < 2.6 && tickCount >= proximoSoco) { proximoSoco = tickCount + 30; comeca(SOCO); }
			else if (--caminho <= 0) { caminho = 8; getNavigation().moveTo(a, 1.1); }
		}
	}

	@Override public boolean hurt(DamageSource fonte, float dano) {
		boolean fogo = fonte.is(DamageTypeTags.IS_FIRE);
		if (fogo) dano *= (float) NumerosZumbi.MUMIA_FOGO.v();
		if (!super.hurt(fonte, dano)) return false;
		if (fogo) Poderes.particulas(this, ParticleTypes.FLAME, position().add(0, 1.8, 0), 12, .5, .03);
		return true;
	}
	@Override public MobType getMobType() { return MobType.UNDEAD; }
	@Override public boolean canBreatheUnderwater() { return true; }
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(1.5, .5, 1.5); }
}
