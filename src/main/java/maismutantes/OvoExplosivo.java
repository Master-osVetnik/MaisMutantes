package maismutantes;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Explode ao bater, sem quebrar blocos nem destruir itens. Atirado por jogador, não fere jogadores. */
public class OvoExplosivo extends ThrowableItemProjectile {
	public OvoExplosivo(EntityType<? extends OvoExplosivo> tipo, Level mundo) { super(tipo, mundo); }
	public OvoExplosivo(Level mundo, LivingEntity dono) { super(MaisMutantes.OVO.get(), dono, mundo); }

	@Override protected Item getDefaultItem() { return Especie.GALINHA.premio.get(); }

	/** A saraivada da galinha não estoura nela mesma nem em outro mutante. */
	@Override protected boolean canHitEntity(Entity e) { return super.canHitEntity(e) && !(getOwner() instanceof Mutante && (e instanceof Mutante || e instanceof OvoExplosivo)); }

	@Override protected void onHit(HitResult r) {
		super.onHit(r);
		if (!(level() instanceof ServerLevel s)) return;
		s.sendParticles(ParticleTypes.EXPLOSION, getX(), getY(), getZ(), 3, .4, .4, .4, 0);
		s.playSound(null, getX(), getY(), getZ(), SoundEvents.GENERIC_EXPLODE, SoundSource.NEUTRAL, 1, 1.4F);
		Entity dono = getOwner();
		for (LivingEntity e : s.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3))) {
			if (e == dono || dono instanceof Player && !ItemMutante.vale(e, (Player) dono) || dono instanceof Mutante && e instanceof Mutante) continue;
			double d = Math.sqrt(e.distanceToSqr(this));
			if (d > 3.5) continue;
			if (e.hurt(damageSources().explosion(this, dono), (float) (9 * (1 - d / 5)))) { Vec3 v = e.position().subtract(position()).normalize(); Poderes.empurra(e, v.scale(.5), .35); }
		}
		discard();
	}
}
