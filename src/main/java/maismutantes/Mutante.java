package maismutantes;

import java.util.EnumSet;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.ai.control.SmoothSwimmingMoveControl;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RandomSwimmingGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomFlyingGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.FlyingPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.ai.navigation.WallClimberNavigation;
import net.minecraft.world.entity.ai.navigation.WaterBoundPathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.phys.Vec3;

/** Todos os mutantes. São calmos até apanhar; só a aranha ataca quem chega perto. */
public class Mutante extends PathfinderMob {
	public static final int CALMO = 0, PREPARA = 1, USA = 2;
	private static final EntityDataAccessor<Integer> ACAO = SynchedEntityData.defineId(Mutante.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Boolean> ESCALA = SynchedEntityData.defineId(Mutante.class, EntityDataSerializers.BOOLEAN);

	// Sem valor inicial de propósito: é lida pelo construtor da classe mãe, e um "= null" aqui a apagaria depois.
	private Especie especie;
	private int inicioAcao;
	/** Rumo da investida em andamento. */
	Vec3 rumo = Vec3.ZERO;

	public Mutante(EntityType<? extends Mutante> tipo, Level mundo) {
		super(tipo, mundo);
		setMaxUpStep(1.1F);
		setPersistenceRequired();
		xpReward = 30;
		switch (especie().modo) {
			case AR -> { moveControl = new FlyingMoveControl(this, 20, true); setPathfindingMalus(BlockPathTypes.DANGER_FIRE, -1); }
			case AGUA -> { moveControl = new SmoothSwimmingMoveControl(this, 85, 10, .1F, .1F, true); setPathfindingMalus(BlockPathTypes.WATER, 0); }
			default -> { }
		}
	}

	public Especie especie() {
		if (especie == null) especie = Especie.doTipo(getType());
		return especie;
	}

	static AttributeSupplier.Builder atributos(Especie e) {
		return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, e.vida).add(Attributes.ATTACK_DAMAGE, e.dano).add(Attributes.MOVEMENT_SPEED, e.velocidade)
			.add(Attributes.FLYING_SPEED, e.velocidade).add(Attributes.ARMOR, e.armadura).add(Attributes.KNOCKBACK_RESISTANCE, .85)
			.add(Attributes.ATTACK_KNOCKBACK, 1).add(Attributes.FOLLOW_RANGE, 32);
	}

	@Override protected void defineSynchedData() {
		super.defineSynchedData();
		entityData.define(ACAO, CALMO);
		entityData.define(ESCALA, false);
	}

	@Override protected PathNavigation createNavigation(Level mundo) {
		return switch (especie().modo) {
			case AR -> { FlyingPathNavigation n = new FlyingPathNavigation(this, mundo); n.setCanFloat(true); yield n; }
			case AGUA -> new WaterBoundPathNavigation(this, mundo);
			default -> especie() == Especie.ARANHA ? new WallClimberNavigation(this, mundo) : super.createNavigation(mundo);
		};
	}

	@Override protected void registerGoals() {
		Especie.Modo modo = especie().modo;
		if (modo != Especie.Modo.AGUA) goalSelector.addGoal(0, new FloatGoal(this));
		goalSelector.addGoal(1, new Poder());
		goalSelector.addGoal(2, new MeleeAttackGoal(this, modo == Especie.Modo.AR ? 1.4 : 1.2, true));
		goalSelector.addGoal(5, switch (modo) {
			case AR -> new WaterAvoidingRandomFlyingGoal(this, 1);
			case AGUA -> new RandomSwimmingGoal(this, 1, 10);
			default -> new WaterAvoidingRandomStrollGoal(this, .7);
		});
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		if (especie() == Especie.ARANHA) targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}

	// ---- poder -------------------------------------------------------------------------------------------
	public int acao() { return entityData.get(ACAO); }
	private void acao(int a) { entityData.set(ACAO, a); }

	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (ACAO.equals(dado)) inicioAcao = tickCount;
	}

	/** Ticks desde o começo da ação atual, para a animação. */
	public float tempoAcao(float parcial) { return Math.max(0, tickCount - inicioAcao + parcial); }

	/** Chamado quando este mutante nasce de um bicho comum: guarda o que for dele, como a cor. */
	void herda(net.minecraft.world.entity.Mob antigo) { }

	public boolean furioso() { return getHealth() < getMaxHealth() / 2; }

	/** Avisa por 1 segundo (a criatura para e se encolhe) e então usa o poder da espécie. */
	private class Poder extends Goal {
		private int proximo = 60, t;
		private boolean acabou;
		private LivingEntity alvo;

		Poder() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }

		@Override public boolean canUse() {
			alvo = getTarget();
			return tickCount >= proximo && alvo != null && alvo.isAlive() && distanceToSqr(alvo) < 18 * 18 && getSensing().hasLineOfSight(alvo);
		}
		@Override public boolean canContinueToUse() { return !acabou && alvo.isAlive() && alvo.level() == level(); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean isInterruptable() { return false; }
		@Override public void start() {
			t = 0;
			acabou = false;
			getNavigation().stop();
			acao(PREPARA);
			playSound(especie().voz, 2.5F, .45F);
		}
		@Override public void tick() {
			if (acabou) return;        // o jogo só confere canContinueToUse tique sim, tique não: ainda pode chamar tick depois do fim
			if (t < 20) getLookControl().setLookAt(alvo, 30, 30);
			if (t == 20) acao(USA);
			if (t >= 20 && !Poderes.usar(Mutante.this, alvo, t - 20) || t > 140) { acabou = true; return; }
			t++;
		}
		@Override public void stop() {
			acao(CALMO);
			rumo = Vec3.ZERO;
			proximo = tickCount + especie().espera / (furioso() ? 2 : 1) + random.nextInt(40);
		}
	}

	/** Quem o poder pode atingir: nunca outro mutante nosso nem jogador no criativo. */
	List<LivingEntity> perto(Vec3 centro, double raio) {
		return level().getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(centro, centro).inflate(raio),
			e -> e != this && !(e instanceof Mutante) && e.isAlive() && e.canBeSeenAsEnemy() && e.distanceToSqr(centro) < (raio + e.getBbWidth() / 2) * (raio + e.getBbWidth() / 2) + 1);
	}

	@Override public boolean canAttack(LivingEntity e) { return !(e instanceof Mutante) && super.canAttack(e); }

	@Override public boolean doHurtTarget(Entity alvo) {
		swing(InteractionHand.MAIN_HAND);
		boolean acertou = super.doHurtTarget(alvo);
		if (acertou && alvo instanceof LivingEntity v && (especie() == Especie.ABELHA || especie() == Especie.ARANHA)) v.addEffect(new MobEffectInstance(MobEffects.POISON, 100), this);
		return acertou;
	}

	@Override public boolean canBeAffected(MobEffectInstance e) {      // não sofre com as próprias poções
		return !(especie() == Especie.ALDEAO && e.getEffect().getCategory() == net.minecraft.world.effect.MobEffectCategory.HARMFUL) && super.canBeAffected(e);
	}

	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (fonte.getEntity() == this) return false;
		if (acao() == USA && especie() == Especie.TARTARUGA && !fonte.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) dano *= .2F;       // dentro do casco
		if (especie() == Especie.OVELHA && fonte.is(DamageTypeTags.IS_PROJECTILE)) dano *= .4F;                                          // a lã segura flechas
		return super.hurt(fonte, dano);
	}

	// ---- movimento ---------------------------------------------------------------------------------------
	@Override public void aiStep() {
		updateSwingTime();
		super.aiStep();
		if (!level().isClientSide && especie() == Especie.ARANHA) entityData.set(ESCALA, horizontalCollision);
		if (!level().isClientSide && furioso() && tickCount % 20 == 0 && getTarget() != null) addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 40, 0, false, false));
	}

	/** No Allay, quem olha é a cabeça grande do meio, não a de cima. */
	@Override protected float getStandingEyeHeight(net.minecraft.world.entity.Pose pose, net.minecraft.world.entity.EntityDimensions d) { return especie() == Especie.ALLAY ? 2 : super.getStandingEyeHeight(pose, d); }

	@Override public boolean onClimbable() { return entityData.get(ESCALA); }

	@Override public void travel(Vec3 v) {
		Especie.Modo modo = especie().modo;
		boolean solto = modo == Especie.Modo.AR || modo == Especie.Modo.AGUA && isInWater();
		if (!solto || !isControlledByLocalInstance()) { super.travel(v); return; }
		moveRelative(modo == Especie.Modo.AR ? getSpeed() : getSpeed() * .22F, v);
		move(MoverType.SELF, getDeltaMovement());
		setDeltaMovement(getDeltaMovement().scale(.9));
		calculateEntityAnimation(true);
	}

	@Override public boolean causeFallDamage(float altura, float fator, DamageSource fonte) { return false; }
	@Override protected void checkFallDamage(double y, boolean chao, BlockState bloco, BlockPos pos) { if (especie().modo != Especie.Modo.AR) super.checkFallDamage(y, chao, bloco, pos); }
	@Override public boolean canBreatheUnderwater() { return especie() == Especie.LULA || especie() == Especie.TARTARUGA; }
	@Override public boolean isPushedByFluid() { return especie().modo != Especie.Modo.AGUA; }
	@Override public MobType getMobType() { return switch (especie()) { case ARANHA, ABELHA -> MobType.ARTHROPOD; case LULA -> MobType.WATER; default -> MobType.UNDEFINED; }; }
	@Override public boolean removeWhenFarAway(double d) { return false; }

	// ---- vozes: as do bicho comum, bem mais graves ---------------------------------------------------------
	@Override protected SoundEvent getAmbientSound() { return especie().voz; }
	@Override protected SoundEvent getHurtSound(DamageSource f) { return especie().dor; }
	@Override protected SoundEvent getDeathSound() { return especie().morte; }
	@Override public float getVoicePitch() { return .55F + random.nextFloat() * .12F; }
	@Override protected float getSoundVolume() { return 1.6F; }
	@Override public int getAmbientSoundInterval() { return 160; }
	@Override protected void playStepSound(BlockPos pos, BlockState bloco) { if (especie().modo == Especie.Modo.CHAO) playSound(SoundEvents.RAVAGER_STEP, .5F, 1); }
}
