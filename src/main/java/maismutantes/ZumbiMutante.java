package maismutantes;

import java.util.EnumSet;
import java.util.List;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Zumbi Meio Derretido: solta nacos que voltam para ele, desaba em cima de quem está perto e, uma vez só, vira poça em vez de morrer. */
public class ZumbiMutante extends LutadorNether {
	public static final int TAPA = 1, DESABA = 2, ESPARRAMADO = 3, LEVANTA = 4, LEVANTA_DO_CHAO = 5, POCA = 6, SAINDO = 7;
	/** Ticks: aviso antes de cair, queda até bater, tempo de se erguer em cada caso, e o tapa. */
	public static final int AVISO = 20, QUEDA = 5, ERGUE = 14, ERGUE_DO_CHAO = 18, SAI = 30, TAPA_BATE = 8, TAPA_FIM = 16;

	private int t, falta, proximoTapa, proximoDesabar = 40, proximoNaco;
	private boolean usouChance;

	public ZumbiMutante(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }

	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new FloatGoal(this));
		goalSelector.addGoal(1, new Luta());
		goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, .7));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}
	@Override boolean parente(LivingEntity e) { return e instanceof Naco; }
	@Override public boolean canAttack(LivingEntity e) { return !(e instanceof Naco) && super.canAttack(e); }

	// ---- estado -----------------------------------------------------------------------------------------------------
	/** Em poça ou saindo dela: não anda, não ataca e tem pouca vida. */
	public boolean derretido() { return golpe() == POCA || golpe() == SAINDO; }
	public boolean usouChance() { return usouChance; }
	private void comeca(int g) { t = 0; golpe(g); if (g != NENHUM) getNavigation().stop(); }

	@Override public void addAdditionalSaveData(CompoundTag n) {
		super.addAdditionalSaveData(n);
		n.putBoolean("UsouChance", usouChance);
		n.putInt("Poca", golpe() == SAINDO ? 1 : golpe() == POCA ? Math.max(1, falta) : 0);
	}
	@Override public void readAdditionalSaveData(CompoundTag n) {
		super.readAdditionalSaveData(n);
		usouChance = n.getBoolean("UsouChance");
		falta = n.getInt("Poca");
		if (falta > 0) comeca(POCA);
	}
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) { super.onSyncedDataUpdated(dado); if (getBbHeight() != getDimensions(getPose()).height) refreshDimensions(); }
	@Override public EntityDimensions getDimensions(Pose p) {
		EntityDimensions d = super.getDimensions(p);
		return switch (golpe()) { case POCA -> EntityDimensions.scalable(d.width, .6F); case ESPARRAMADO -> EntityDimensions.scalable(d.width, 1); default -> d; };
	}

	// ---- relógio dos golpes -------------------------------------------------------------------------------------------
	@Override public void tick() {
		super.tick();
		if (!level().isClientSide && isAlive() && golpe() != NENHUM) passo();
	}
	private void passo() {
		t++;
		LivingEntity alvo = getTarget();
		if (golpe() != TAPA) getNavigation().stop();
		switch (golpe()) {
			case TAPA -> {
				if (alvo != null && t < TAPA_BATE) encara(alvo.position(), 12);
				if (t == TAPA_BATE) for (LivingEntity e : vitimas(position().add(frente().scale(1.3)), 1.3)) if (semParede(getEyePosition(), e) && fere(e, 1)) Poderes.empurra(e, fora(e).scale(.4), .1);
				if (t >= TAPA_FIM) comeca(NENHUM);
			}
			case DESABA -> {
				if (alvo != null && t < AVISO - 6) encara(alvo.position(), 10);       // no fim do aviso a mira já não muda
				if (t % 4 == 0 && t < AVISO) pinga(2);
				if (t == AVISO) Poderes.som(this, SoundEvents.SLIME_JUMP, 2, .5F);
				if (t == AVISO + QUEDA) desaba();
			}
			case ESPARRAMADO -> { if (t % 10 == 0) pinga(3); if (t >= NumerosZumbi.ESPARRAMADO.ticks()) comeca(LEVANTA_DO_CHAO); }
			case LEVANTA -> { if (t >= ERGUE) comeca(NENHUM); }
			case LEVANTA_DO_CHAO -> { if (t >= ERGUE_DO_CHAO) comeca(NENHUM); }
			case POCA -> {
				if (t % 5 == 0) pinga(4);
				if (t % 20 == 0) Poderes.som(this, SoundEvents.SLIME_SQUISH, 1.2F, .5F);
				if (--falta <= 0) { comeca(SAINDO); Poderes.som(this, SoundEvents.ZOMBIE_AMBIENT, 2, .4F); }
			}
			case SAINDO -> {
				if (t % 3 == 0) pinga(4);
				if (t >= SAI) { setHealth((float) Math.max(1, getMaxHealth() * NumerosZumbi.POCA_VOLTA.v())); comeca(NENHUM); proximoDesabar = tickCount + 60; }
			}
			default -> { }
		}
	}
	private void pinga(int n) { Poderes.particulas(this, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SLIME_BLOCK.defaultBlockState()), position().add(0, getBbHeight() * .5, 0), n * 3, .7, .05); }

	/** Bate no chão à frente dele. Se não pegar ninguém, fica esparramado, à mercê de quem escapou. */
	private void desaba() {
		Vec3 c = position().add(frente().scale(2));
		boolean pegou = false;
		for (LivingEntity e : vitimas(c, 1.3)) {
			if (Math.abs(e.getY() - getY()) > 2.2 || !semParede(getBoundingBox().getCenter(), e)) continue;
			if (!e.hurt(damageSources().mobAttack(this), (float) NumerosZumbi.DESABAR.v())) continue;
			pegou = true;
			e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1), this);
		}
		Poderes.som(this, SoundEvents.SLIME_BLOCK_FALL, 2.5F, .5F);
		Poderes.som(this, SoundEvents.HONEY_BLOCK_FALL, 2, .5F);
		Poderes.particulas(this, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SLIME_BLOCK.defaultBlockState()), noChao(c), 40, 1.2, .1);
		proximoDesabar = tickCount + NumerosZumbi.DESABAR_ESPERA.ticks() + (pegou ? 0 : NumerosZumbi.ESPARRAMADO.ticks());
		comeca(pegou || NumerosZumbi.ESPARRAMADO.ticks() == 0 ? LEVANTA : ESPARRAMADO);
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
			double d = a.position().subtract(position()).horizontalDistance() - a.getBbWidth() / 2;
			boolean ve = Math.abs(a.getY() - getY()) < 2.5 && getSensing().hasLineOfSight(a);
			if (ve && d < 3 && tickCount >= proximoDesabar) { comeca(DESABA); Poderes.som(ZumbiMutante.this, SoundEvents.ZOMBIE_AMBIENT, 2.5F, .4F); }
			else if (ve && d < 2 && tickCount >= proximoTapa) { proximoTapa = tickCount + 26; comeca(TAPA); }
			else if (--caminho <= 0) { caminho = 8; getNavigation().moveTo(a, 1.15); }
		}
	}

	// ---- pedaços vivos ---------------------------------------------------------------------------------------------------
	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (!super.hurt(fonte, dano)) return false;
		if (!level().isClientSide && isAlive() && !derretido() && dano >= 1) soltaNaco();
		return true;
	}
	List<Naco> nacos() { return level().getEntitiesOfClass(Naco.class, new AABB(position(), position()).inflate(48), n -> n.isAlive() && getUUID().equals(n.dono())); }
	private void soltaNaco() {
		if (tickCount < proximoNaco || nacos().size() >= (int) NumerosZumbi.NACOS.v()) return;
		Naco n = Naco.TIPO.get().create(level());
		if (n == null) return;
		proximoNaco = tickCount + 8;
		double a = random.nextDouble() * Math.PI * 2;
		n.dono(getUUID());
		n.moveTo(getX() + Math.cos(a) * .5, getY() + 1.2, getZ() + Math.sin(a) * .5, random.nextFloat() * 360, 0);
		n.setDeltaMovement(Math.cos(a) * .38, .32, Math.sin(a) * .38);
		level().addFreshEntity(n);
		Poderes.som(this, SoundEvents.SLIME_SQUISH_SMALL, 1.5F, .7F);
		pinga(3);
	}
	/** Um naco voltou ao corpo. Em poça, ele só se mistura: não cura. */
	void recebe(Naco n) {
		n.discard();
		if (!isAlive()) return;
		Poderes.som(this, SoundEvents.SLIME_ATTACK, 1.5F, .6F);
		if (derretido()) return;
		heal((float) NumerosZumbi.NACO_CURA.v());
		Poderes.particulas(this, ParticleTypes.HEART, position().add(0, 2.6, 0), 4, .7, .02);
	}

	// ---- última chance -----------------------------------------------------------------------------------------------------
	/** Sem vida, derrete em vez de morrer. Uma vez só; o vazio e o /kill matam direto. */
	@Override public void die(DamageSource fonte) {
		if (level().isClientSide || usouChance || isRemoved() || fonte.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) { super.die(fonte); return; }
		usouChance = true;
		falta = NumerosZumbi.POCA_TEMPO.ticks();
		clearFire();
		removeAllEffects();
		setHealth((float) Math.min(getMaxHealth(), NumerosZumbi.POCA_VIDA.v()));
		comeca(POCA);
		Poderes.som(this, SoundEvents.HONEY_BLOCK_BREAK, 2.5F, .4F);
		Poderes.particulas(this, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SLIME_BLOCK.defaultBlockState()), position().add(0, 1, 0), 60, .9, .1);
	}
	@Override public void knockback(double forca, double x, double z) { if (!derretido()) super.knockback(forca, x, z); }
	@Override public boolean isPushable() { return !derretido() && super.isPushable(); }
	@Override public void travel(Vec3 v) {
		if (golpe() >= DESABA) {      // parado, mas ainda cai e boia
			super.travel(Vec3.ZERO);
			setDeltaMovement(getDeltaMovement().multiply(.4, 1, .4));
		} else super.travel(v);
	}
	@Override public MobType getMobType() { return MobType.UNDEAD; }
	@Override public boolean canBreatheUnderwater() { return true; }
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(2.5, 1.5, 2.5); }
	@Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return derretido() ? null : super.getAmbientSound(); }
}
