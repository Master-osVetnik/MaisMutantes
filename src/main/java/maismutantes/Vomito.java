package maismutantes;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.registries.RegistryObject;
import org.joml.Vector3f;

/**
 * Um jato inteiro, do Afogado ou do Bucho. O servidor calcula o arco, onde ele bate e quem ele molha; cada computador desenha as gotas pela mesma conta.
 * Fica parado na boca de quem soltou: as gotas é que andam. Não é salvo com o mundo.
 */
public class Vomito extends Entity {
	public static RegistryObject<EntityType<Vomito>> TIPO;
	private static final EntityDataAccessor<Vector3f> RUMO = SynchedEntityData.defineId(Vomito.class, EntityDataSerializers.VECTOR3);
	/** Ticks em que a boca solta gotas, e ticks que uma gota voa até bater. */
	private static final EntityDataAccessor<Integer> SOLTA = SynchedEntityData.defineId(Vomito.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Float> VOO = SynchedEntityData.defineId(Vomito.class, EntityDataSerializers.FLOAT);
	private static final int MAXIMO = 30;
	/** Raio do jato em volta do arco. */
	private static final double GROSSURA = .55;

	private LivingEntity dono;
	private final Set<Integer> molhados = new HashSet<>();
	private Vec3 poca;
	private int t;

	public Vomito(EntityType<? extends Vomito> tipo, Level m) { super(tipo, m); noPhysics = true; setNoGravity(true); }
	static void registrar() { TIPO = MaisMutantes.TIPOS.register("vomito", () -> EntityType.Builder.<Vomito>of(Vomito::new, MobCategory.MISC).sized(.5F, .5F).noSave().noSummon().fireImmune().clientTrackingRange(5).updateInterval(20).build("vomito")); }

	static Vomito solta(LivingEntity dono, Vec3 de, Vec3 rumo, int dura) {
		Vomito v = TIPO.get().create(dono.level());
		if (v == null) return null;
		v.dono = dono;
		v.setPos(de);
		v.entityData.set(RUMO, rumo.toVector3f());
		v.entityData.set(SOLTA, dura);
		v.entityData.set(VOO, v.bate(rumo));
		dono.level().addFreshEntity(v);
		return v;
	}
	/** Segue o arco até o primeiro bloco. Só vira poça o que cai em cima de um, no seco. */
	private float bate(Vec3 rumo) {
		for (int i = 0; i < MAXIMO; i++) {
			Vec3 a = position().add(ArcoVomito.onde(rumo, i)), b = position().add(ArcoVomito.onde(rumo, i + 1));
			BlockHitResult r = level().clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
			if (r.getType() == HitResult.Type.MISS) continue;
			if (r.getDirection() == Direction.UP && level().getFluidState(BlockPos.containing(r.getLocation().add(0, .1, 0))).isEmpty()) poca = r.getLocation();
			double l = a.distanceTo(b);
			return i + (float) (l < 1e-6 ? 0 : a.distanceTo(r.getLocation()) / l);
		}
		return MAXIMO;
	}
	public Vec3 rumo() { return new Vec3(entityData.get(RUMO)); }
	public int dura() { return entityData.get(SOLTA); }
	public float voo() { return entityData.get(VOO); }

	private List<LivingEntity> alvos(Vec3 c) {
		return level().getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(GROSSURA), e -> dono instanceof Player j ? ItemMutante.vale(e, j) : !(e instanceof Mutante) && !(e instanceof Naco) && e.isAlive() && e.canBeSeenAsEnemy());
	}
	private void molha(LivingEntity e) {
		if (!molhados.add(e.getId())) return;
		if (dono instanceof AfogadoMutante a) a.suja(e);
		else if (e.hurt(damageSources().thrown(this, dono), (float) NumerosZumbi.BUCHO_DANO.v()) && NumerosZumbi.BUCHO_ATRASO.ticks() > 0) e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, NumerosZumbi.BUCHO_ATRASO.ticks(), 2), dono);
	}

	@Override public void tick() {
		super.tick();
		if (!(level() instanceof ServerLevel s)) return;
		t++;
		if (dono == null || dono.isRemoved() || dono.level() != s) { discard(); return; }
		Vec3 r = rumo();
		float voo = voo();
		for (double q = Math.max(0, t - dura()); q <= Math.min(t, voo); q += .5) {
			Vec3 c = position().add(ArcoVomito.onde(r, q));
			for (LivingEntity e : alvos(c)) if (s.clip(new ClipContext(c, e.getBoundingBox().getCenter(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() == HitResult.Type.MISS) molha(e);
			if (t % 2 == 0 && random.nextInt(4) == 0) s.sendParticles(ParticleTypes.FALLING_WATER, c.x, c.y, c.z, 1, .2, .2, .2, 0);
		}
		if (t >= voo) {
			Vec3 c = position().add(ArcoVomito.onde(r, voo));
			if (t < voo + dura()) s.sendParticles(ParticleTypes.SPLASH, c.x, c.y + .1, c.z, 10, .5, .1, .5, .1);
			if (t < voo + 1) {
				s.playSound(null, c.x, c.y, c.z, SoundEvents.PLAYER_SPLASH, getSoundSource(), 1, .6F);
				if (dono instanceof AfogadoMutante && poca != null && NumerosZumbi.VOMITO_POCA.ticks() > 0) PocaDeVomito.poe(s, poca, dura() + NumerosZumbi.VOMITO_POCA.ticks());
			}
		}
		if (t > voo + dura() + 1) discard();
	}

	@Override protected void defineSynchedData() { entityData.define(RUMO, new Vector3f()); entityData.define(SOLTA, 0); entityData.define(VOO, 0F); }
	@Override protected void readAdditionalSaveData(CompoundTag n) { }
	@Override protected void addAdditionalSaveData(CompoundTag n) { }
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(9); }
	@Override public boolean isAttackable() { return false; }
}
