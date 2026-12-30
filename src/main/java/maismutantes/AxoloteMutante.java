package maismutantes;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.control.SmoothSwimmingMoveControl;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RandomStrollGoal;
import net.minecraft.world.entity.ai.goal.RandomSwimmingGoal;
import net.minecraft.world.entity.ai.goal.TemptGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.navigation.AmphibiousPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.animal.axolotl.Axolotl;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;

/** Amigo: só luta com monstros, e nunca com jogador. Ajuda quem briga dentro da água. Com pouca vida finge de morto e se cura. Anda em terra sem secar. */
public class AxoloteMutante extends LutadorNether {
	private static final EntityDataAccessor<Integer> COR = SynchedEntityData.defineId(AxoloteMutante.class, EntityDataSerializers.INT);
	/** Golpes: o bote, com aviso, e o fingimento, que ocupa o mesmo lugar para nunca acontecerem juntos. */
	public static final int BOTE = 1, FINGE = 2;
	/** Ticks de aviso antes do bote e duração do salto. */
	public static final int AVISO = 12, SALTO = 9;
	private static final int DIA = 24000;

	private int fingindo, esperaFingir;
	private long proximaBranquia;
	private boolean corDefinida;
	/** Só no desenho: 0 em terra, 1 nadando; 0 vivo, 1 fingindo. */
	private float nado, nadoAntes, mole, moleAntes;

	public AxoloteMutante(EntityType<? extends Mutante> tipo, Level mundo) {
		super(tipo, mundo);
		moveControl = new SmoothSwimmingMoveControl(this, 85, 10, .3F, 1, false);
		setPathfindingMalus(BlockPathTypes.WATER, 0);
	}

	// ---- cor ----------------------------------------------------------------------------------------------------
	/** Axolotes atingidos pelo Elemento X há pouco: a troca é do outro mod, e a cor precisa atravessar. */
	private record Lembranca(Level mundo, Vec3 onde, int cor, long quando) { }
	private static final List<Lembranca> LEMBRADOS = new ArrayList<>();
	public static void lembra(Axolotl a) {
		if (a.level().isClientSide) return;
		long agora = a.level().getGameTime();
		LEMBRADOS.removeIf(l -> agora - l.quando > 1200 || agora < l.quando || l.mundo == a.level() && l.onde.distanceToSqr(a.position()) < .01);
		LEMBRADOS.add(new Lembranca(a.level(), a.position(), a.getVariant().getId(), agora));
	}

	static void ligar() {
		MinecraftForge.EVENT_BUS.addListener((EntityJoinLevelEvent ev) -> {
			if (ev.getLevel().isClientSide || LEMBRADOS.isEmpty() || !(ev.getEntity() instanceof AxoloteMutante a) || a.corDefinida) return;
			LEMBRADOS.stream().filter(l -> l.mundo == ev.getLevel() && ev.getLevel().getGameTime() - l.quando < 1200 && l.onde.distanceToSqr(a.position()) < 25)
				.min(Comparator.comparingDouble(l -> l.onde.distanceToSqr(a.position()))).ifPresent(l -> { a.cor(l.cor); LEMBRADOS.remove(l); });
		});
		MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent ev) -> LEMBRADOS.clear());
	}

	public static final int CORES = 5;
	/** O número do jogo: 0 rosa, 1 marrom, 2 dourado, 3 ciano, 4 azul. */
	public int cor() { return Mth.clamp(entityData.get(COR), 0, 4); }
	void cor(int c) { entityData.set(COR, c); corDefinida = true; }
	@Override void herda(Mob antigo) { if (antigo instanceof Axolotl a) cor(a.getVariant().getId()); }
	@Override public SpawnGroupData finalizeSpawn(ServerLevelAccessor m, DifficultyInstance d, MobSpawnType t, SpawnGroupData g, CompoundTag n) {
		if (!corDefinida) cor(random.nextInt(CORES));
		return super.finalizeSpawn(m, d, t, g, n);
	}

	// ---- dados --------------------------------------------------------------------------------------------------
	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(COR, 0); }
	@Override public void addAdditionalSaveData(CompoundTag n) {
		super.addAdditionalSaveData(n);
		n.putInt("Cor", cor());
		n.putInt("Fingindo", fingindo);
		n.putInt("EsperaFingir", esperaFingir);
		n.putLong("ProximaBranquia", proximaBranquia);
	}
	@Override public void readAdditionalSaveData(CompoundTag n) {
		super.readAdditionalSaveData(n);
		if (n.contains("Cor")) cor(n.getInt("Cor"));
		fingindo = n.getInt("Fingindo");
		esperaFingir = n.getInt("EsperaFingir");
		proximaBranquia = n.getLong("ProximaBranquia");
		golpe(fingindo > 0 ? FINGE : NENHUM);
	}
	public boolean finge() { return golpe() == FINGE; }
	int esperaFingir() { return esperaFingir; }

	// ---- amigo ou inimigo -----------------------------------------------------------------------------------------
	/** Só monstros: nunca jogador, mutante nosso, bicho com dono ou bicho comum. */
	static boolean inimigo(LivingEntity e) { return e instanceof Enemy && !(e instanceof Player) && !(e instanceof Mutante) && !(e instanceof OwnableEntity o && o.getOwnerUUID() != null); }
	@Override boolean parente(LivingEntity e) { return !inimigo(e); }
	@Override public boolean canAttack(LivingEntity e) { return inimigo(e) && super.canAttack(e); }
	@Override public void setTarget(LivingEntity e) { super.setTarget(e == null || inimigo(e) && !finge() ? e : null); }

	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new Fingir());
		goalSelector.addGoal(1, new Bote());
		goalSelector.addGoal(3, new TemptGoal(this, 1.1, Ingredient.of(Items.TROPICAL_FISH_BUCKET, Items.TROPICAL_FISH), false));
		goalSelector.addGoal(5, new RandomSwimmingGoal(this, .8, 20) { @Override public boolean canUse() { return isInWater() && super.canUse(); } });
		goalSelector.addGoal(5, new RandomStrollGoal(this, .7) { @Override public boolean canUse() { return !isInWater() && super.canUse(); } });
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
	}
	@Override protected PathNavigation createNavigation(Level mundo) { return new AmphibiousPathNavigation(this, mundo); }

	/** Com quem o jogador está brigando, dentro da água, ou null. */
	private LivingEntity quemAmeaca() {
		for (Player j : level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(16), j -> j.isAlive() && !j.isSpectator() && j.isInWaterOrBubble())) {
			LivingEntity m = level().getEntitiesOfClass(LivingEntity.class, j.getBoundingBox().inflate(12), e -> e.isAlive() && inimigo(e) && (e instanceof Mob b && b.getTarget() == j
				|| e == j.getLastHurtByMob() && j.tickCount - j.getLastHurtByMobTimestamp() < 100 || e == j.getLastHurtMob() && j.tickCount - j.getLastHurtMobTimestamp() < 100))
				.stream().min(Comparator.comparingDouble(j::distanceToSqr)).orElse(null);
			if (m != null) return m;
		}
		return null;
	}

	@Override protected void customServerAiStep() {
		super.customServerAiStep();
		if (esperaFingir > 0) esperaFingir--;
		if (finge()) { fingimento(); return; }
		if (tickCount % 10 == 0) {
			LivingEntity a = getTarget();
			if (a != null && (!a.isAlive() || a.distanceToSqr(this) > 28 * 28)) setTarget(null);
			if (getTarget() == null) { LivingEntity m = quemAmeaca(); if (m != null) setTarget(m); }
		}
		if (tickCount % 40 == 0 && isInWaterOrRain()) heal(1);
	}

	// ---- fingir de morto -------------------------------------------------------------------------------------------
	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (finge() && !fonte.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) dano *= .5F;
		if (!super.hurt(fonte, dano)) return false;
		if (!level().isClientSide && isAlive() && !finge() && esperaFingir == 0 && getHealth() < getMaxHealth() * NumerosV3.fingeAbaixo()) comecaAFingir();
		return true;
	}
	/** Enquanto finge, os monstros não o escolhem como alvo. */
	@Override public boolean canBeSeenAsEnemy() { return !finge() && super.canBeSeenAsEnemy(); }

	private void comecaAFingir() {
		fingindo = NumerosV3.fingeDura() * 20;
		golpe(FINGE);
		setTarget(null);
		getNavigation().stop();
		for (Mob m : level().getEntitiesOfClass(Mob.class, getBoundingBox().inflate(24), m -> m.getTarget() == this)) m.setTarget(null);
		Poderes.som(this, SoundEvents.AXOLOTL_DEATH, 1.8F, .55F);
		Poderes.particulas(this, ParticleTypes.POOF, position().add(0, .8, 0), 20, 1.2, .03);
	}
	/** Corações sobem dele enquanto a vida volta: dá para ver que não morreu. */
	private void fingimento() {
		getNavigation().stop();
		if (fingindo % 10 == 0) {
			heal((float) (getMaxHealth() * NumerosV3.fingeCura() / (NumerosV3.fingeDura() * 2)));
			Poderes.particulas(this, ParticleTypes.HEART, position().add(0, 1.7, 0), 3, .9, .02);
			if (isInWater()) Poderes.particulas(this, ParticleTypes.BUBBLE_COLUMN_UP, position().add(0, 1, 0), 8, .9, .05);
		}
		if (--fingindo > 0) return;
		golpe(NENHUM);
		esperaFingir = NumerosV3.fingeEspera() * 20;
		Poderes.som(this, SoundEvents.AXOLOTL_IDLE_AIR, 1.8F, .6F);
		Poderes.particulas(this, ParticleTypes.SPLASH, position().add(0, 1, 0), 40, 1.2, .1);
	}
	private class Fingir extends Goal {
		Fingir() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean canUse() { return finge(); }
	}

	// ---- bote -----------------------------------------------------------------------------------------------------
	/** Recua e abre a juba por pouco mais de meio segundo, depois salta e morde. Só fere quem ele escolheu: nunca quem está ao lado. */
	private class Bote extends Goal {
		private LivingEntity alvo;
		private int t, caminho, proximo;

		Bote() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean canUse() { alvo = getTarget(); return alvo != null && alvo.isAlive() && !finge(); }
		@Override public boolean canContinueToUse() { return !finge() && alvo.isAlive() && alvo.level() == level() && (golpe() == BOTE || getTarget() == alvo); }
		@Override public void start() { t = caminho = 0; }
		@Override public void stop() {
			if (golpe() == BOTE) golpe(NENHUM);
			getNavigation().stop();
			if (alvo != null && alvo.isDeadOrDying()) premia();
			alvo = null;
		}
		@Override public void tick() {
			if (!alvo.isAlive()) return;
			getLookControl().setLookAt(alvo, 30, 30);
			if (golpe() != BOTE) {
				if (tickCount >= proximo && distanceTo(alvo) - alvo.getBbWidth() / 2 < 4 && hasLineOfSight(alvo)) {
					golpe(BOTE);
					t = 0;
					getNavigation().stop();
					Poderes.som(AxoloteMutante.this, SoundEvents.AXOLOTL_ATTACK, 2, .55F);
				} else if (--caminho <= 0) { caminho = 8; getNavigation().moveTo(alvo, 1.3); }
				return;
			}
			Vec3 meio = getBoundingBox().getCenter();
			if (t < AVISO) {
				encara(alvo.position(), 14);
				if (t % 3 == 0) Poderes.particulas(AxoloteMutante.this, isInWater() ? ParticleTypes.BUBBLE : ParticleTypes.SPLASH, meio.add(frente()), 6, .8, .1);
			}
			if (t == AVISO) {
				Vec3 d = alvo.getBoundingBox().getCenter().subtract(meio).normalize();
				setDeltaMovement(isInWater() ? d.scale(.95) : new Vec3(d.x * .85, Math.max(.28, d.y * .6), d.z * .85));
				hasImpulse = true;
			}
			boolean pegou = false;
			if (t > AVISO && getBoundingBox().inflate(.7).intersects(alvo.getBoundingBox())) {
				pegou = true;
				if (fere(alvo, 1)) Poderes.empurra(alvo, fora(alvo).scale(.7), .25);
				Poderes.som(AxoloteMutante.this, SoundEvents.AXOLOTL_SPLASH, 1.5F, .7F);
			}
			if (pegou || ++t > AVISO + SALTO) { golpe(NENHUM); proximo = tickCount + 20; }
		}
	}
	/** Vencida a briga, como o axolote comum: quem está na água por perto se recupera e perde a fadiga dos monumentos. */
	private void premia() {
		for (Player j : level().getEntitiesOfClass(Player.class, getBoundingBox().inflate(16), j -> j.isAlive() && j.isInWaterOrBubble())) {
			j.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 200, 0), this);
			j.removeEffect(MobEffects.DIG_SLOWDOWN);
			Poderes.particulas(j, ParticleTypes.HEART, j.position().add(0, 2, 0), 4, .4, .02);
		}
	}

	// ---- comida e presente -----------------------------------------------------------------------------------------
	@Override protected InteractionResult mobInteract(Player j, InteractionHand mao) {
		ItemStack p = j.getItemInHand(mao);
		boolean balde = p.is(Items.TROPICAL_FISH_BUCKET);
		if (!balde && !p.is(Items.TROPICAL_FISH) || finge()) return super.mobInteract(j, mao);
		if (level().isClientSide) return InteractionResult.SUCCESS;
		boolean ferido = getHealth() < getMaxHealth();
		if (!ferido && (!balde || !presente())) {
			j.displayClientMessage(Component.translatable("entity.maismutantes.axolote_mutante." + (balde ? "sem_branquia" : "sem_fome")), true);
			return InteractionResult.CONSUME;
		}
		if (ferido) heal(20);
		if (!j.getAbilities().instabuild) {
			if (balde) j.setItemInHand(mao, new ItemStack(Items.WATER_BUCKET));
			else p.shrink(1);
		}
		Poderes.som(this, SoundEvents.GENERIC_EAT, 1, .8F);
		Poderes.particulas(this, ParticleTypes.HEART, position().add(0, 1.8, 0), 6, .8, .02);
		return InteractionResult.CONSUME;
	}
	/** Uma brânquia se solta e cresce de novo, como nos axolotes de verdade. O tempo é o do mundo e é salvo com ele. */
	boolean presente() {
		long agora = level().getGameTime();
		if (agora < proximaBranquia || !isAlive()) return false;
		proximaBranquia = agora + (long) NumerosV3.branquiaDias() * DIA;
		spawnAtLocation(new ItemStack(Branquia.ITEM.get()), 1);
		return true;
	}

	// ---- corpo ----------------------------------------------------------------------------------------------------
	@Override public boolean canBreatheUnderwater() { return true; }
	@Override public boolean isPushedByFluid() { return false; }
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(2, 1.2, 2); }
	@Override public net.minecraft.world.entity.MobType getMobType() { return net.minecraft.world.entity.MobType.WATER; }
	@Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return finge() ? null : isInWater() ? SoundEvents.AXOLOTL_IDLE_WATER : super.getAmbientSound(); }

	@Override public void travel(Vec3 v) {
		if (!isControlledByLocalInstance() || !isInWater()) { super.travel(v); return; }
		moveRelative(getSpeed(), v);
		move(MoverType.SELF, getDeltaMovement());
		setDeltaMovement(getDeltaMovement().scale(.9).add(0, finge() ? -.01 : horizontalCollision && !getNavigation().isDone() ? .05 : 0, 0));
	}

	@Override public void tick() {
		super.tick();
		if (!level().isClientSide) return;
		nadoAntes = nado; moleAntes = mole;
		nado += ((isInWater() && !onGround() ? 1 : 0) - nado) * .2F;
		mole += ((finge() ? 1 : 0) - mole) * .25F;
	}
	public float nado(float parcial) { return Mth.lerp(parcial, nadoAntes, nado); }
	public float mole(float parcial) { return Mth.lerp(parcial, moleAntes, mole); }
}
