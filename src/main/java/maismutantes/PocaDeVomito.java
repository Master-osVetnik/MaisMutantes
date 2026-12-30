package maismutantes;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.registries.RegistryObject;

/** Poça de vômito: não é bloco, some sozinha e não é salva com o mundo. Quem pisa anda devagar. */
public class PocaDeVomito extends Entity {
	public static RegistryObject<EntityType<PocaDeVomito>> TIPO;
	private static final EntityDataAccessor<Integer> DURA = SynchedEntityData.defineId(PocaDeVomito.class, EntityDataSerializers.INT);
	private static final int CRESCE = 14, SOME = 24;
	private int t;

	public PocaDeVomito(EntityType<? extends PocaDeVomito> tipo, Level m) { super(tipo, m); noPhysics = true; setNoGravity(true); }
	static void registrar() { TIPO = MaisMutantes.TIPOS.register("poca_de_vomito", () -> EntityType.Builder.<PocaDeVomito>of(PocaDeVomito::new, MobCategory.MISC).sized(2.6F, .3F).noSave().noSummon().fireImmune().clientTrackingRange(5).updateInterval(20).build("poca_de_vomito")); }

	static void poe(ServerLevel s, Vec3 p, int dura) {
		PocaDeVomito q = TIPO.get().create(s);
		if (q == null) return;
		q.moveTo(p.x, p.y, p.z, q.random.nextFloat() * 360, 0);
		q.entityData.set(DURA, dura);
		s.addFreshEntity(q);
	}
	/** De 0 a 1: abre ao cair e encolhe no fim. */
	public float tamanho(float parcial) { return tamanho(tickCount + parcial, entityData.get(DURA)); }
	static float tamanho(float t, int dura) { return Math.max(0, Math.min(1, Math.min(.12F + t / CRESCE, (dura - t) / SOME))); }

	@Override public void tick() {
		super.tick();
		if (!(level() instanceof ServerLevel s)) return;
		if (++t > entityData.get(DURA)) { discard(); return; }
		if (t % 5 != 0) return;
		double r = 1.3 * tamanho(t, entityData.get(DURA));
		for (LivingEntity e : s.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(.4), e -> !(e instanceof Mutante) && !(e instanceof Naco) && e.isAlive() && e.canBeSeenAsEnemy() && e.onGround()))
			if (e.position().subtract(position()).horizontalDistance() < r + e.getBbWidth() / 2) e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 25, 1, false, false, true));
		if (t % 15 == 0) s.sendParticles(ParticleTypes.BUBBLE_POP, getX(), getY() + .15, getZ(), 2, r * .5, 0, r * .5, 0);
	}
	@Override protected void defineSynchedData() { entityData.define(DURA, 0); }
	@Override protected void readAdditionalSaveData(CompoundTag n) { }
	@Override protected void addAdditionalSaveData(CompoundTag n) { }
	@Override public boolean isAttackable() { return false; }
}
