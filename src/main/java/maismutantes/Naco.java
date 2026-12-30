package maismutantes;

import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.BuiltInLootTables;
import net.minecraftforge.registries.RegistryObject;

/** Pedaço do Zumbi Mutante que rasteja de volta para ele. Sem saque, sem experiência, e some se o Zumbi sumir. */
public class Naco extends PathfinderMob {
	public static RegistryObject<EntityType<Naco>> TIPO;
	/** Ticks caído antes de rastejar, sem achar o dono antes de sumir, e o máximo de vida. */
	private static final int ZONZO = 25, ORFAO = 40, LIMITE = 1200;
	private UUID dono;
	private int sozinho, idade;

	public Naco(EntityType<? extends Naco> t, Level m) { super(t, m); xpReward = 0; setPersistenceRequired(); }
	static void registrar() { TIPO = MaisMutantes.TIPOS.register("naco_de_zumbi", () -> EntityType.Builder.<Naco>of(Naco::new, MobCategory.MISC).sized(.5F, .4F).clientTrackingRange(6).build("naco_de_zumbi")); }
	static AttributeSupplier.Builder atributos() { return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 5).add(Attributes.MOVEMENT_SPEED, .17).add(Attributes.FOLLOW_RANGE, 48); }

	UUID dono() { return dono; }
	void dono(UUID u) { dono = u; }

	@Override public void onAddedToWorld() {
		super.onAddedToWorld();
		if (level().isClientSide) return;
		float parte = getHealth() / getMaxHealth();
		getAttribute(Attributes.MAX_HEALTH).setBaseValue(NumerosZumbi.NACO_VIDA.v());
		setHealth(parte * getMaxHealth());
	}
	@Override protected void customServerAiStep() {
		super.customServerAiStep();
		ZumbiMutante z = dono != null && level() instanceof ServerLevel s && s.getEntity(dono) instanceof ZumbiMutante q && q.isAlive() ? q : null;
		if (z == null ? ++sozinho > ORFAO : ++idade > LIMITE) { some(); return; }
		if (z == null) { getNavigation().stop(); return; }
		sozinho = 0;
		if (idade < ZONZO) return;
		if (getBoundingBox().inflate(.35).intersects(z.getBoundingBox())) { z.recebe(this); return; }
		getLookControl().setLookAt(z);
		// O caminho do jogo acaba no bloco ao lado do Zumbi, e com ele parado o naco ficava ali: no fim, vai direto
		if (distanceToSqr(z) < 9 && Math.abs(z.getY() - getY()) < 1 && getSensing().hasLineOfSight(z)) { getNavigation().stop(); getMoveControl().setWantedPosition(z.getX(), z.getY(), z.getZ(), 1); }
		else if (idade % 10 == 0) getNavigation().moveTo(z, 1);
		if (idade % 14 == 0) Poderes.particulas(this, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SLIME_BLOCK.defaultBlockState()), position(), 2, .1, 0);
	}
	private void some() {
		Poderes.particulas(this, ParticleTypes.POOF, position().add(0, .2, 0), 6, .2, .02);
		discard();
	}

	@Override public void addAdditionalSaveData(CompoundTag n) { super.addAdditionalSaveData(n); if (dono != null) n.putUUID("Dono", dono); n.putInt("Idade", idade); }
	@Override public void readAdditionalSaveData(CompoundTag n) { super.readAdditionalSaveData(n); if (n.hasUUID("Dono")) dono = n.getUUID("Dono"); idade = n.getInt("Idade"); }

	@Override public boolean shouldDropExperience() { return false; }
	@Override protected boolean shouldDropLoot() { return false; }
	@Override protected ResourceLocation getDefaultLootTable() { return BuiltInLootTables.EMPTY; }
	@Override public boolean removeWhenFarAway(double d) { return false; }
	@Override public boolean canBeLeashed(Player j) { return false; }
	@Override public boolean causeFallDamage(float a, float f, DamageSource d) { return false; }
	@Override public boolean canBreatheUnderwater() { return true; }
	@Override public MobType getMobType() { return MobType.UNDEAD; }
	@Override protected SoundEvent getHurtSound(DamageSource d) { return SoundEvents.SLIME_HURT_SMALL; }
	@Override protected SoundEvent getDeathSound() { return SoundEvents.SLIME_DEATH_SMALL; }
	@Override protected void playStepSound(BlockPos p, BlockState b) { }
}
