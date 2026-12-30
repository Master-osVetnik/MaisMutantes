package maismutantes;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractHurtingProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.entity.PartEntity;

/** Caveira do Esqueleto Wither Mutante e do Cajado. O estouro é só efeito: não quebra blocos, não apaga itens do chão e nunca fere o dono. */
public class Caveira extends AbstractHurtingProjectile {
	private float dano = 7;

	public Caveira(EntityType<? extends Caveira> tipo, Level mundo) { super(tipo, mundo); }
	Caveira(Level mundo, LivingEntity dono, Vec3 de, Vec3 rumo, float dano) {
		super(ItensCuboWither.CAVEIRA.get(), de.x, de.y, de.z, rumo.x, rumo.y, rumo.z, mundo);
		setOwner(dono);
		this.dano = dano;
	}

	/** Do bicho: poupa outros mutantes e esqueletos. Do jogador: atravessa jogadores, bichos com dono, aldeões e golens. */
	private boolean atinge(Entity e) {
		Entity dono = getOwner();
		if (e == dono || e instanceof ArmorStand) return false;
		if (e instanceof PartEntity<?> p) return p.getParent() != dono;
		if (!(e instanceof LivingEntity v)) return false;
		if (dono instanceof Player j) return ItemMutante.vale(v, j);
		return !(v instanceof Mutante) && !(dono instanceof LutadorNether l && l.parente(v) && l.getTarget() != v);
	}
	@Override protected boolean canHitEntity(Entity e) { return super.canHitEntity(e) && atinge(e); }

	private boolean fere(Entity e, float quanto) {
		DamageSource f = damageSources().mobProjectile(this, getOwner() instanceof LivingEntity d ? d : null);
		if (!e.hurt(f, quanto)) return false;
		if (e instanceof LivingEntity v && !(v instanceof WitherBoss)) v.addEffect(new MobEffectInstance(MobEffects.WITHER, 100, 1), getEffectSource());
		return true;
	}

	@Override protected void onHitEntity(EntityHitResult r) {
		super.onHitEntity(r);
		if (!(level() instanceof ServerLevel s)) return;
		// O escudo do Wither ferido só barra flechas; a caveira do jogador passa e ainda fere mais. Enquanto ele nasce, nada o fere
		boolean escudo = r.getEntity() instanceof WitherBoss w && w.isPowered() && getOwner() instanceof Player;
		if (fere(r.getEntity(), escudo ? (float) (dano * NumerosCuboWither.cajadoNoEscudo()) : dano) && escudo) racha(s);
	}

	/** O escudo racha: cacos azulados e som, vistos por todos mesmo de longe, porque o Wither luta a distância. */
	private void racha(ServerLevel s) {
		Vec3 p = getBoundingBox().getCenter();
		var cacos = new BlockParticleOption(ParticleTypes.BLOCK, Blocks.LIGHT_BLUE_STAINED_GLASS.defaultBlockState());
		for (ServerPlayer j : s.players()) {
			s.sendParticles(j, cacos, true, p.x, p.y, p.z, 40, .5, .5, .5, .2);
			s.sendParticles(j, ParticleTypes.ENCHANTED_HIT, true, p.x, p.y, p.z, 20, .4, .4, .4, .5);
		}
		s.playSound(null, p.x, p.y, p.z, SoundEvents.GLASS_BREAK, SoundSource.HOSTILE, 3, .7F);
		s.playSound(null, p.x, p.y, p.z, SoundEvents.SHIELD_BREAK, SoundSource.HOSTILE, 3, .8F);
	}

	@Override protected void onHit(HitResult r) {
		super.onHit(r);
		if (!(level() instanceof ServerLevel s) || isRemoved()) return;
		Entity direto = r instanceof EntityHitResult e ? e.getEntity() : null;
		Vec3 p = r.getLocation();
		for (LivingEntity e : s.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(1.8), e -> e != direto && e.isAlive() && e.canBeSeenAsEnemy() && atinge(e))) if (e.hasLineOfSight(this)) fere(e, dano * .5F);
		s.sendParticles(ParticleTypes.EXPLOSION, p.x, p.y, p.z, 1, 0, 0, 0, 0);
		s.sendParticles(ParticleTypes.SMOKE, p.x, p.y, p.z, 14, .4, .4, .4, .03);
		s.playSound(null, p.x, p.y, p.z, SoundEvents.GENERIC_EXPLODE, SoundSource.HOSTILE, .7F, 1.4F);
		discard();
	}

	@Override public void tick() { super.tick(); if (!level().isClientSide && tickCount > 100) discard(); }
	@Override protected boolean shouldBurn() { return false; }
	@Override protected ParticleOptions getTrailParticle() { return ParticleTypes.SMOKE; }
	@Override public boolean isPickable() { return false; }
	@Override public boolean hurt(DamageSource f, float d) { return false; }
	@Override public void addAdditionalSaveData(CompoundTag n) { super.addAdditionalSaveData(n); n.putFloat("Dano", dano); }
	@Override public void readAdditionalSaveData(CompoundTag n) { super.readAdditionalSaveData(n); if (n.contains("Dano")) dano = n.getFloat("Dano"); }
}
