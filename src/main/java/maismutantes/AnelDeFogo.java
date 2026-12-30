package maismutantes;

import java.util.HashSet;
import java.util.Set;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.registries.RegistryObject;

/**
 * Anel de fogo do Blaze Mutante: sai do tamanho da roda, de pé, e avança crescendo. Só o aro queima: dá para pular por dentro dele ou sair do caminho.
 * A posição da entidade é o ponto mais baixo do aro. Não acende blocos, some ao bater na parede e não é salvo com o mundo.
 */
public class AnelDeFogo extends Projectile {
	public static RegistryObject<EntityType<AnelDeFogo>> TIPO;
	public static final double VELOC = ContasDoFogo.VELOC, NASCE = ContasDoFogo.NASCE, MAIOR = ContasDoFogo.MAIOR;
	private static final int DURA = 45;
	private final Set<Integer> atingidos = new HashSet<>();

	public AnelDeFogo(EntityType<? extends AnelDeFogo> tipo, Level mundo) { super(tipo, mundo); noPhysics = true; }

	static void registrar() {
		TIPO = MaisMutantes.TIPOS.register("anel_de_fogo", () -> EntityType.Builder.<AnelDeFogo>of(AnelDeFogo::new, MobCategory.MISC).sized(.5F, .5F).fireImmune().noSave().noSummon().clientTrackingRange(6).updateInterval(5).build("anel_de_fogo"));
	}

	/** Nasce no centro da roda e mira de modo que a parte de baixo do aro chegue aos pés do alvo. */
	static AnelDeFogo solta(BlazeMutante dono, LivingEntity alvo) {
		AnelDeFogo a = new AnelDeFogo(TIPO.get(), dono.level());
		a.setOwner(dono);
		a.setPos(dono.getX(), dono.getY() + BlazeMutante.RODA - NASCE, dono.getZ());
		Vec3 d = alvo.position().add(0, .2, 0).subtract(a.position());
		double longe = Math.max(1.5, d.horizontalDistance());
		Vec3 plano = d.horizontalDistance() < .1 ? Vec3.directionFromRotation(0, dono.yBodyRot) : new Vec3(d.x, 0, d.z).normalize();
		a.setDeltaMovement(plano.scale(VELOC).add(0, Mth.clamp(d.y / longe, -.8, .8) * VELOC, 0));
		a.setYRot((float) (Mth.atan2(plano.x, plano.z) * Mth.RAD_TO_DEG));
		a.yRotO = a.getYRot();
		dono.level().addFreshEntity(a);
		return a;
	}

	@Override protected void defineSynchedData() { }



	@Override public void tick() {
		super.tick();
		Vec3 v = getDeltaMovement(), de = position(), ate = de.add(v);
		if (level() instanceof ServerLevel s) {
			if (!(getOwner() instanceof BlazeMutante dono) || !dono.isAlive() || tickCount > DURA) { some(s); return; }
			double r = ContasDoFogo.raio(tickCount);
			Vec3 rumo = v.multiply(1, 0, 1);
			for (LivingEntity e : dono.perto(de.add(0, r, 0), r + 1)) {
				if (atingidos.contains(e.getId()) || dono.poupa(e) || !ContasDoFogo.toca(e.getBoundingBox(), de, rumo, r)) continue;
				atingidos.add(e.getId());
				if (!e.hurt(damageSources().mobProjectile(this, dono), (float) dono.getAttributeValue(Attributes.ATTACK_DAMAGE) * .75F)) continue;
				e.setSecondsOnFire(4);
				Poderes.empurra(e, rumo.normalize().scale(.5), .2);
			}
			// Meio bloco acima do ponto de baixo, para não parar em tapetes, lajes e degraus
			if (level().clip(new ClipContext(de.add(0, .8, 0), ate.add(0, .8, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS) { some(s); return; }
		} else if (tickCount % 2 == 0) {
			double r = ContasDoFogo.raio(tickCount), a = random.nextDouble() * Mth.TWO_PI, g = getYRot() * Mth.DEG_TO_RAD;
			level().addParticle(ParticleTypes.FLAME, de.x + Math.cos(g) * Math.sin(a) * r, de.y + r - Math.cos(a) * r, de.z - Math.sin(g) * Math.sin(a) * r, 0, .02, 0);
		}
		setPos(ate);
	}

	private void some(ServerLevel s) {
		double r = ContasDoFogo.raio(tickCount), g = getYRot() * Mth.DEG_TO_RAD;
		for (int i = 0; i < 16; i++) { double a = i * Math.PI / 8; s.sendParticles(ParticleTypes.SMOKE, getX() + Math.cos(g) * Math.sin(a) * r, getY() + r - Math.cos(a) * r, getZ() - Math.sin(g) * Math.sin(a) * r, 2, .1, .1, .1, .01); }
		s.playSound(null, getX(), getY(), getZ(), SoundEvents.FIRE_EXTINGUISH, SoundSource.HOSTILE, .6F, 1.4F);
		discard();
	}

	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(MAIOR, MAIOR * 2, MAIOR); }
	@Override public boolean shouldRenderAtSqrDistance(double d) { return d < 96 * 96; }
	@Override public float getLightLevelDependentMagicValue() { return 1; }
}
