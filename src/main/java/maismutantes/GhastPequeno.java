package maismutantes;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.FlyingMob;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Ghast pequeno, chamado pelo Mutante. Não é o do Minecraft, porque a bola de fogo daquele quebra blocos. Some com o dono, em um minuto, ou ao sair do mundo. */
public class GhastPequeno extends FlyingMob implements Enemy {
	private static final int VIDA_CURTA = 1200, ENTRE_TIROS = 80, AVISO = 20;
	private GhastMutante dono;
	private LivingEntity alvo;

	public GhastPequeno(EntityType<? extends GhastPequeno> t, Level m) { super(t, m); xpReward = 2; }
	static AttributeSupplier.Builder atributos() { return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 10).add(Attributes.FOLLOW_RANGE, 40).add(Attributes.ATTACK_DAMAGE, NumerosGhast.PEQUENO); }

	void dono(GhastMutante g, LivingEntity a) { dono = g; alvo = a; getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(NumerosGhast.danoPequeno()); }
	public GhastMutante dono() { return dono; }

	@Override protected void customServerAiStep() {
		super.customServerAiStep();
		if (dono == null || !dono.isAlive() || tickCount > VIDA_CURTA) {
			Poderes.particulas(this, ParticleTypes.POOF, position().add(0, 1, 0), 15, .7, .03);
			discard();
			return;
		}
		if (tickCount % 20 == 0) { if (dono.getTarget() != null) alvo = dono.getTarget(); if (alvo != null && (!alvo.isAlive() || !alvo.canBeSeenAsEnemy() || alvo.level() != level())) alvo = null; }
		double a = tickCount * .015 + getId() * 2.1;
		boolean calmo = alvo == null || alvo instanceof Player j && (j.isCreative() || j.isSpectator());
		Vec3 perto = calmo ? dono.position() : alvo.position(), d = perto.add(Math.cos(a) * 9, calmo ? 3 : 5 + Math.sin(a * 3), Math.sin(a) * 9).subtract(position());
		setDeltaMovement(getDeltaMovement().lerp(d.length() < .1 ? Vec3.ZERO : d.normalize().scale(Math.min(.32, d.length() * .1)), .12));
		Vec3 olha = calmo ? d : alvo.position().subtract(position());
		setYRot(Mth.approachDegrees(getYRot(), (float) (Mth.atan2(olha.z, olha.x) * Mth.RAD_TO_DEG) - 90, 12));
		yBodyRot = yHeadRot = getYRot();
		if (calmo) return;
		int t = (tickCount + getId() * 13) % ENTRE_TIROS;
		if (t < ENTRE_TIROS - AVISO) return;
		Vec3 boca = position().add(Vec3.directionFromRotation(0, getYRot()).scale(1.6)).add(0, .7, 0);
		if (t == ENTRE_TIROS - AVISO) Poderes.som(this, SoundEvents.FIRECHARGE_USE, 1, 1.3F);
		if (t % 3 == 0) Poderes.particulas(this, ParticleTypes.FLAME, boca, 2, .15, .01);
		if (t == ENTRE_TIROS - 1 && hasLineOfSight(alvo) && distanceToSqr(alvo) < 30 * 30) {
			BolaDeGhast.atira(this, boca, alvo.getBoundingBox().getCenter().subtract(boca), .55, .7F, (float) getAttributeValue(Attributes.ATTACK_DAMAGE));
			Poderes.som(this, SoundEvents.GHAST_SHOOT, 1, 1.4F);
		}
	}

	@Override public boolean hurt(DamageSource f, float n) { return !(f.getEntity() instanceof Mutante) && !(f.getEntity() instanceof GhastPequeno) && !f.is(DamageTypes.IN_WALL) && super.hurt(f, n); }
	@Override public boolean canAttack(LivingEntity e) { return !(e instanceof Mutante) && super.canAttack(e); }
	@Override protected net.minecraft.resources.ResourceLocation getDefaultLootTable() { return net.minecraft.world.level.storage.loot.BuiltInLootTables.EMPTY; }
	@Override protected SoundEvent getAmbientSound() { return null; }      // o do Ghast comum parece choro
	@Override protected SoundEvent getHurtSound(DamageSource f) { return SoundEvents.SQUID_HURT; }
	@Override protected SoundEvent getDeathSound() { return SoundEvents.SQUID_DEATH; }
}
