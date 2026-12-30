package maismutantes;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.Saddleable;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.DismountHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.level.pathfinder.WalkNodeEvaluator;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.Tags;
import net.minecraftforge.event.entity.EntityMountEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;

/** Amigo: nunca ataca. Com sela leva dois jogadores, também sobre a lava. Tosquiado, dá couro uma vez por dia do jogo. */
public class StriderMutante extends Mutante implements Saddleable {
	private static final EntityDataAccessor<Boolean> SELA = SynchedEntityData.defineId(StriderMutante.class, EntityDataSerializers.BOOLEAN);

	static final int DIA = 24000;
	/** Vezes mais rápido sobre a lava do que em terra. */
	static final float NA_LAVA = 1.6F;
	private static final int BUSCA = 4;

	/** Do pé até o quadril de um jogador, em blocos: (24 - 12) / 16 x 0,9375. */
	private static final double QUADRIL = .704;
	/** Quadros da animação de andar que passam por tique na velocidade cheia. */
	private static final float RITMO = 2.4F;

	private long proximaTosquia;
	private int semSaidaAte = -1;
	private float fase, faseAntes, peso, pesoAntes;

	public StriderMutante(EntityType<? extends Mutante> tipo, Level mundo) {
		super(tipo, mundo);
		setPathfindingMalus(BlockPathTypes.LAVA, 0);
		setPathfindingMalus(BlockPathTypes.DANGER_FIRE, 0);
		setPathfindingMalus(BlockPathTypes.DAMAGE_FIRE, 0);
		setPathfindingMalus(BlockPathTypes.WATER, -1);
	}

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		// Montado, ninguém se queima nem sufoca nos tetos baixos do Nether. Bola de fogo, flecha e o resto ferem como sempre
		b.addListener((LivingAttackEvent ev) -> {
			var f = ev.getSource();
			if (ev.getEntity().getVehicle() instanceof StriderMutante && (f.is(DamageTypes.LAVA) || f.is(DamageTypes.IN_FIRE) || f.is(DamageTypes.ON_FIRE) || f.is(DamageTypes.IN_WALL))) ev.setCanceled(true);
		});
		b.addListener((EntityMountEvent ev) -> {
			if (ev.isDismounting() && !ev.getLevel().isClientSide && ev.getEntityBeingMounted() instanceof StriderMutante s && ev.getEntityMounting() instanceof Player j && s.segura(j)) ev.setCanceled(true);
		});
	}

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(SELA, false); }
	@Override public void addAdditionalSaveData(CompoundTag n) { super.addAdditionalSaveData(n); n.putBoolean("Sela", isSaddled()); n.putLong("ProximaTosquia", proximaTosquia); }
	@Override public void readAdditionalSaveData(CompoundTag n) { super.readAdditionalSaveData(n); entityData.set(SELA, n.getBoolean("Sela")); proximaTosquia = n.getLong("ProximaTosquia"); }
	@Override public void onAddedToWorld() { super.onAddedToWorld(); BlazeMutante.numeros(this); }

	@Override protected void registerGoals() {
		goalSelector.addGoal(1, new PanicGoal(this, 1.7));
		goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 1));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
	}
	@Override public boolean canAttack(LivingEntity e) { return false; }

	// ---- lava ----------------------------------------------------------------------------------------------------
	@Override protected PathNavigation createNavigation(Level mundo) {
		return new GroundPathNavigation(this, mundo) {
			@Override protected boolean hasValidPathType(BlockPathTypes t) { return t == BlockPathTypes.LAVA || t == BlockPathTypes.DAMAGE_FIRE || t == BlockPathTypes.DANGER_FIRE || super.hasValidPathType(t); }
			@Override public boolean isStableDestination(BlockPos p) { return level.getFluidState(p).is(FluidTags.LAVA) || super.isStableDestination(p); }
		};
	}
	@Override public boolean canStandOnFluid(FluidState f) { return f.is(FluidTags.LAVA); }
	@Override public boolean isPushedByFluid() { return false; }
	public boolean naLava() { return SobreLava.pisa(this); }

	@Override public void tick() {
		super.tick();
		SobreLava.sobe(this);
		if (level().isClientSide) {
			float v = Math.min(1, walkAnimation.speed());
			faseAntes = fase; pesoAntes = peso;
			fase += v * RITMO * (naLava() ? NA_LAVA : 1);
			peso += (Math.min(1, v * 1.6F) - peso) * .3F;
			return;
		}
		for (Entity p : getPassengers()) if (p.isOnFire()) p.clearFire();
	}

	/** Apanhou: a corrida é do PanicGoal; as brasas são só enfeite, não ferem nem acendem nada. */
	@Override public void aiStep() {
		super.aiStep();
		if (level().isClientSide || getLastHurtByMob() == null || getControllingPassenger() != null || tickCount % 3 != 0) return;
		Vec3 frente = Vec3.directionFromRotation(0, yBodyRot), boca = position().add(frente.scale(.9)).add(0, 1.7, 0);
		for (int i = 0; i < 4; i++) Poderes.particulas(this, i == 0 ? ParticleTypes.LAVA : ParticleTypes.FLAME, boca.add(frente.scale(i * .35)), 2, .15, .03);
		if (tickCount % 12 == 0) Poderes.som(this, SoundEvents.BLAZE_SHOOT, .5F, 1.5F);
	}

	// ---- sela, comida e tesoura ------------------------------------------------------------------------------------
	@Override public boolean isSaddleable() { return isAlive(); }
	@Override public boolean isSaddled() { return entityData.get(SELA); }
	@Override public void equipSaddle(SoundSource fonte) { entityData.set(SELA, true); if (fonte != null) level().playSound(null, this, SoundEvents.STRIDER_SADDLE, fonte, .8F, .8F); }

	@Override protected InteractionResult mobInteract(Player j, InteractionHand mao) {
		ItemStack p = j.getItemInHand(mao);
		boolean cliente = level().isClientSide;
		if (p.is(Tags.Items.SHEARS)) {
			if (cliente) return InteractionResult.SUCCESS;
			if (tosquia()) p.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
			else j.displayClientMessage(Component.translatable("entity.maismutantes.strider_mutante.sem_couro"), true);
			return InteractionResult.CONSUME;
		}
		if (p.is(Items.WARPED_FUNGUS) && getHealth() < getMaxHealth()) {
			if (!cliente) {
				heal(10);
				if (!j.getAbilities().instabuild) p.shrink(1);
				Poderes.som(this, SoundEvents.STRIDER_EAT, 1, .7F);
				Poderes.particulas(this, ParticleTypes.HEART, position().add(0, 2.5, 0), 5, 1, 0);
			}
			return InteractionResult.sidedSuccess(cliente);
		}
		if (p.is(Items.SADDLE) && !isSaddled()) return InteractionResult.PASS;      // quem põe a sela é o próprio item
		if (isSaddled() && !j.isSecondaryUseActive() && !j.isPassenger() && canAddPassenger(j)) {
			if (!cliente) j.startRiding(this);
			return InteractionResult.sidedSuccess(cliente);
		}
		return super.mobInteract(j, mao);
	}

	/** Um couro por dia do jogo, contado no tempo do mundo e salvo com ele: sair e voltar não zera, e dormir não adianta. */
	boolean tosquia() {
		long agora = level().getGameTime();
		if (agora < proximaTosquia || !isAlive()) return false;
		proximaTosquia = agora + DIA;
		spawnAtLocation(new ItemStack(BotasDeStrider.COURO.get()), 1.6F);
		Poderes.som(this, SoundEvents.SHEEP_SHEAR, 1, .8F);
		return true;
	}

	@Override protected void dropEquipment() { super.dropEquipment(); if (isSaddled()) { spawnAtLocation(Items.SADDLE); entityData.set(SELA, false); } }

	// ---- dois lugares ------------------------------------------------------------------------------------------------
	@Override protected boolean canAddPassenger(Entity e) { return e instanceof Player && getPassengers().size() < ContasDoFogo.ASSENTOS.length; }
	/** Quem sentou primeiro guia. Se ele descer, quem estava atrás passa para a frente. */
	@Override public LivingEntity getControllingPassenger() { return isSaddled() && getFirstPassenger() instanceof Player j ? j : null; }

	@Override protected Vec3 getRiddenInput(Player j, Vec3 v) { return new Vec3(j.xxa * .5F, 0, j.zza <= 0 ? j.zza * .25F : j.zza); }
	@Override protected float getRiddenSpeed(Player j) { return (float) getAttributeValue(Attributes.MOVEMENT_SPEED) * (naLava() ? NA_LAVA : 1); }
	@Override protected void tickRidden(Player j, Vec3 v) {
		super.tickRidden(j, v);
		setRot(j.getYRot(), j.getXRot() * .5F);
		yRotO = yBodyRot = yHeadRot = getYRot();
	}


	@Override protected void positionRider(Entity p, Entity.MoveFunction f) {
		int i = getPassengers().indexOf(p);
		if (i < 0) return;
		Vec3 v = ContasDoFogo.assento(Math.min(i, ContasDoFogo.ASSENTOS.length - 1), ContasDoFogo.balanco(fase, peso)).yRot(-yBodyRot * Mth.DEG_TO_RAD);
		f.accept(p, getX() + v.x, getY() + v.y - QUADRIL, getZ() + v.z);
	}

	public float fase(float parcial) { return Mth.lerp(parcial, faseAntes, fase); }
	public float peso(float parcial) { return Mth.lerp(parcial, pesoAntes, peso); }

	// ---- descer --------------------------------------------------------------------------------------------------------
	/** Pediu para descer no meio da lava, sem chão por perto: continua montado e lê o motivo. */
	private boolean segura(Player j) {
		if (!isAlive() || isRemoved() || !j.isAlive() || !j.isShiftKeyDown() || j.getAbilities().invulnerable || !naLava()) return false;
		if (tickCount < semSaidaAte) return true;
		if (lugarSeguro(j) != null) return false;
		semSaidaAte = tickCount + 10;
		j.displayClientMessage(Component.translatable("entity.maismutantes.strider_mutante.sem_chao"), true);
		return true;
	}

	/** O chão firme mais próximo, à vista e com espaço para a pessoa, ou null. */
	Vec3 lugarSeguro(LivingEntity e) {
		BlockPos aqui = blockPosition();
		Vec3 de = position().add(0, getBbHeight() + .3, 0), melhor = null;
		double menor = Double.MAX_VALUE;
		BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
		for (int x = -BUSCA; x <= BUSCA; x++) for (int z = -BUSCA; z <= BUSCA; z++) for (int y = 3; y >= -3; y--) {
			p.setWithOffset(aqui, x, y, z);
			double d = p.distToCenterSqr(position());
			if (d >= menor || !level().getFluidState(p).isEmpty()) continue;
			BlockPathTypes t = WalkNodeEvaluator.getBlockPathTypeStatic(level(), new BlockPos.MutableBlockPos(p.getX(), p.getY(), p.getZ()));
			if (t != BlockPathTypes.WALKABLE && t != BlockPathTypes.DANGER_FIRE) continue;       // DANGER_FIRE: a margem, ao lado da lava
			double piso = level().getBlockFloorHeight(p);
			if (!DismountHelper.isBlockFloorValid(piso)) continue;
			Vec3 em = Vec3.upFromBottomCenterOf(p, piso);
			AABB corpo = e.getLocalBoundsForPose(Pose.STANDING).move(em);
			if (!DismountHelper.canDismountTo(level(), e, corpo) || getBoundingBox().intersects(corpo)) continue;
			if (level().clip(new ClipContext(de, em.add(0, 1, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS) continue;
			menor = d;
			melhor = em;
		}
		return melhor;
	}

	@Override public Vec3 getDismountLocationForPassenger(LivingEntity e) {
		Vec3 v = lugarSeguro(e);
		return v != null ? v : new Vec3(getX(), getBoundingBox().maxY, getZ());
	}

	/** Se ele morrer no meio da lava, os dois descem na margem; sem margem por perto, ganham 20 segundos sem se queimar para chegar a ela. */
	@Override public void die(DamageSource fonte) {
		if (!level().isClientSide) for (Entity p : java.util.List.copyOf(getPassengers())) {
			boolean perigo = p instanceof LivingEntity e && naLava() && lugarSeguro(e) == null;
			p.stopRiding();
			if (perigo) ((LivingEntity) p).addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 400));
		}
		super.die(fonte);
	}

	@Override protected void playStepSound(BlockPos pos, BlockState bloco) { playSound(naLava() ? SoundEvents.STRIDER_STEP_LAVA : SoundEvents.STRIDER_STEP, 1, .7F); }
}
