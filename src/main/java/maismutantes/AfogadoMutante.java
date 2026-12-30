package maismutantes;

import java.util.EnumSet;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.control.SmoothSwimmingMoveControl;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RandomStrollGoal;
import net.minecraft.world.entity.ai.goal.RandomSwimmingGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.AmphibiousPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Afogado Inchado: vomita água turva a até 5 blocos e, de perto, joga longe com uma barrigada. Na água é rápido. */
public class AfogadoMutante extends LutadorNether {
	public static final int VOMITO = 1, BARRIGADA = 2;
	/** Ticks: aviso do vômito, quando o jato sai, quando acaba, fim; o mesmo para a barrigada. */
	public static final int AVISO = 24, JATO = 28, SECA = 46, FIM = 72, ENCOLHE = 15, BATE = 17, BARRIGA_FIM = 32;
	/** Quantos ticks a barriga leva para encher de novo, só no desenho. */
	private static final float ENCHE = 100;

	private int t, proximoVomito = 40, proximaBarrigada;
	private Vec3 mira;
	private float nado, nadoAntes, murcha, murchaAntes;

	public AfogadoMutante(EntityType<? extends Mutante> tipo, Level mundo) {
		super(tipo, mundo);
		moveControl = new SmoothSwimmingMoveControl(this, 85, 10, .5F, 1, false);
		setPathfindingMalus(BlockPathTypes.WATER, 0);
	}
	@Override protected PathNavigation createNavigation(Level mundo) { return new AmphibiousPathNavigation(this, mundo); }
	@Override protected void registerGoals() {
		goalSelector.addGoal(1, new Luta());
		goalSelector.addGoal(5, new RandomSwimmingGoal(this, .8, 20) { @Override public boolean canUse() { return isInWater() && super.canUse(); } });
		goalSelector.addGoal(5, new RandomStrollGoal(this, .7) { @Override public boolean canUse() { return !isInWater() && super.canUse(); } });
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}
	@Override boolean parente(LivingEntity e) { return e instanceof Naco; }
	private void comeca(int g) { t = 0; golpe(g); if (g != NENHUM) getNavigation().stop(); }

	/** De onde sai o jato, com o corpo já jogado para a frente. */
	Vec3 boca() { return position().add(frente().scale(1.15)).add(0, 2.2, 0); }

	private void passo() {
		t++;
		getNavigation().stop();
		LivingEntity a = getTarget();
		if (golpe() == VOMITO) {
			if (a != null && a.isAlive() && t <= AVISO) { encara(a.position(), 9); mira = a.position(); }       // depois do aviso a mira já não muda
			if (t < AVISO && t % 6 == 0) { Poderes.som(this, SoundEvents.GENERIC_DRINK, 1.6F, .4F + t * .01F); Poderes.particulas(this, isInWater() ? ParticleTypes.BUBBLE : ParticleTypes.FALLING_WATER, boca(), 5, .3, .02); }
			if (t == JATO) vomita();
			if (t >= FIM) comeca(NENHUM);
			return;
		}
		if (a != null && t < ENCOLHE - 4) encara(a.position(), 12);
		if (t == BATE) {
			boolean pegou = false;
			for (LivingEntity e : vitimas(position().add(frente().scale(1.3)), 1.6)) {
				if (fora(e).dot(frente()) < .1 || !semParede(getBoundingBox().getCenter(), e) || !fere(e, 1)) continue;
				pegou = true;
				Poderes.empurra(e, fora(e).scale(1.05), .42);
			}
			Poderes.som(this, pegou ? SoundEvents.PLAYER_ATTACK_KNOCKBACK : SoundEvents.SLIME_BLOCK_HIT, 2, .5F);
			Poderes.particulas(this, ParticleTypes.CLOUD, position().add(frente().scale(1.6)).add(0, 1.3, 0), 8, .5, .05);
		}
		if (t >= BARRIGA_FIM) comeca(NENHUM);
	}
	private void vomita() {
		Vec3 de = boca(), d = (mira == null ? position().add(frente().scale(4)) : mira).subtract(position());
		double longe = Mth.clamp(d.horizontalDistance(), 2.2, NumerosZumbi.VOMITO_ALCANCE.v());
		Vec3 cai = position().add(frente().scale(longe)).add(0, Mth.clamp(d.y, -3, 3), 0);
		Vomito.solta(this, de, ArcoVomito.mira(de, cai), SECA - JATO);
		Poderes.som(this, SoundEvents.DROWNED_HURT_WATER, 2, .5F);
		Poderes.som(this, SoundEvents.BUCKET_EMPTY, 2, .6F);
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
			boolean ve = Math.abs(a.getY() - getY()) < 3.2 && getSensing().hasLineOfSight(a);
			if (ve && d < 2.4 + a.getBbWidth() / 2 && tickCount >= proximaBarrigada) { proximaBarrigada = tickCount + 55; comeca(BARRIGADA); Poderes.som(AfogadoMutante.this, SoundEvents.DROWNED_AMBIENT, 2, .4F); }
			else if (ve && d > 2 && d <= NumerosZumbi.VOMITO_ALCANCE.v() + .3 && tickCount >= proximoVomito) { proximoVomito = tickCount + FIM + NumerosZumbi.VOMITO_ESPERA.ticks(); comeca(VOMITO); }
			else if (--caminho <= 0) { caminho = 8; getNavigation().moveTo(a, isInWater() ? 1.2 : 1.15); }
		}
	}

	/** O que o vômito faz em quem ele acerta. */
	void suja(LivingEntity e) {
		if (!e.hurt(damageSources().mobAttack(this), (float) NumerosZumbi.VOMITO.v())) return;
		int dura = NumerosZumbi.VOMITO_EFEITO.ticks();
		if (dura == 0) return;
		e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, dura, 1), this);
		e.addEffect(new MobEffectInstance(MobEffects.CONFUSION, dura + 40), this);       // o enjoo só aparece na tela depois de alguns instantes
	}

	// ---- corpo -----------------------------------------------------------------------------------------------------
	@Override public MobType getMobType() { return MobType.UNDEAD; }
	@Override public boolean canBreatheUnderwater() { return true; }
	@Override public boolean isPushedByFluid() { return false; }
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(2, 1, 2); }
	@Override public void travel(Vec3 v) {
		if (!isControlledByLocalInstance() || !isInWater()) { super.travel(v); return; }
		moveRelative(getSpeed(), v);
		move(MoverType.SELF, getDeltaMovement());
		setDeltaMovement(getDeltaMovement().scale(.9).add(0, horizontalCollision && !getNavigation().isDone() ? .05 : getTarget() == null ? -.005 : 0, 0));
	}
	@Override public void tick() {
		super.tick();
		if (!level().isClientSide) { if (isAlive() && golpe() != NENHUM) passo(); return; }
		nadoAntes = nado; murchaAntes = murcha;
		nado += ((isInWater() && !onGround() ? 1 : 0) - nado) * .2F;
		murcha = golpe() == VOMITO && tempoGolpe(0) > SECA ? Math.min(1, murcha + .15F) : Math.max(0, murcha - 1 / ENCHE);
	}
	public float nado(float parcial) { return Mth.lerp(parcial, nadoAntes, nado); }
	/** 1 = vazia, logo depois do vômito; volta a 0 aos poucos. */
	public float murcha(float parcial) { return Mth.lerp(parcial, murchaAntes, murcha); }
}
