package maismutantes;

import java.util.List;
import java.util.Set;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Fireball;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.entity.PartEntity;

/** A bola de fogo do Ghast Mutante e dos pequenos. Um golpe ou uma flecha a manda de volta. Não quebra blocos, não acende fogo nem TNT. */
public class BolaDeGhast extends Fireball {
	private static final EntityDataAccessor<Float> TAMANHO = SynchedEntityData.defineId(BolaDeGhast.class, EntityDataSerializers.FLOAT);
	private float dano;
	private boolean rebatida;
	private GolpeGhast golpe = GolpeGhast.FOGO;
	/** No leque, as três dividem esta lista: a mesma pessoa só é ferida por uma. */
	private Set<Entity> feridos;
	private LivingEntity origem;

	public BolaDeGhast(EntityType<? extends BolaDeGhast> t, Level m) { super(t, m); }

	/** Uma bola da rajada ou do leque: 1 bloco, sem dano em volta e sem deixar ninguém em chamas. */
	static BolaDeGhast menor(GhastMutante quem, GolpeGhast golpe, Vec3 de, Vec3 rumo, float dano, Set<Entity> feridos) {
		BolaDeGhast b = atira(quem, de, rumo, NumerosGhast.veloz(), 1, dano);
		if (b != null) { b.golpe = golpe; b.feridos = feridos; }
		return b;
	}
	static BolaDeGhast atira(LivingEntity quem, Vec3 de, Vec3 rumo, double veloz, float tamanho, float dano) {
		BolaDeGhast b = GhastMutante.BOLA.get().create(quem.level());
		if (b == null) return null;
		b.entityData.set(TAMANHO, tamanho);
		b.setPos(de.x, de.y - tamanho / 2, de.z);
		b.dano = dano;
		b.origem = quem;
		b.setOwner(quem);
		b.setDeltaMovement(rumo.normalize().scale(veloz));
		quem.level().addFreshEntity(b);
		return b;
	}

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(TAMANHO, 1F); }
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> d) { super.onSyncedDataUpdated(d); if (TAMANHO.equals(d)) refreshDimensions(); }
	public float tamanho() { return entityData.get(TAMANHO); }
	@Override public EntityDimensions getDimensions(Pose p) { return EntityDimensions.scalable(tamanho(), tamanho()); }
	public boolean rebatida() { return rebatida; }
	public GolpeGhast golpe() { return golpe; }

	// Velocidade constante: fica fácil calcular a hora de rebater
	@Override protected float getInertia() { return 1; }
	@Override public Packet<ClientGamePacketListener> getAddEntityPacket() { Entity d = getOwner(); return new ClientboundAddEntityPacket(this, d == null ? 0 : d.getId()); }
	@Override public void recreateFromPacket(ClientboundAddEntityPacket p) { super.recreateFromPacket(p); xPower = yPower = zPower = 0; setDeltaMovement(p.getXa(), p.getYa(), p.getZa()); }

	@Override public void tick() {
		super.tick();
		if (level().isClientSide) { if (tamanho() > 1) level().addParticle(ParticleTypes.LARGE_SMOKE, getX(), getY() + tamanho() / 2, getZ(), 0, 0, 0); return; }
		if (isRemoved()) return;
		if (tickCount > 140) { discard(); return; }
		// O jogo só confere a linha do meio; a bola grande acerta também com a borda
		for (Entity e : level().getEntities(this, getBoundingBox().deflate(tamanho() * .2), this::canHitEntity)) { onHit(new EntityHitResult(e)); return; }
	}

	@Override protected boolean canHitEntity(Entity e) {
		Entity alvo = e instanceof PartEntity<?> p ? p.getParent() : e;
		if (alvo == getOwner() || alvo instanceof BolaDeGhast || !super.canHitEntity(e)) return false;
		// Indo, só acerta quem não é da família; voltando, nunca acerta jogador, aldeão nem bicho com dono
		return rebatida ? !(alvo instanceof LivingEntity v) || !(getOwner() instanceof Player j) || ItemMutante.vale(v, j) : !(alvo instanceof Mutante) && !(alvo instanceof GhastPequeno);
	}

	@Override protected void onHit(HitResult r) {
		if (level().isClientSide || isRemoved()) return;
		Entity direto = r instanceof EntityHitResult x ? x.getEntity() instanceof PartEntity<?> p ? p.getParent() : x.getEntity() : null;
		LivingEntity dono = getOwner() instanceof LivingEntity v ? v : null;
		if (rebatida && direto instanceof GhastMutante g && dono != null) g.rebateram(this, dono);
		else if (direto != null) fere(direto, dano, dono);
		if (tamanho() > 1) {
			Vec3 c = position().add(0, tamanho() / 2, 0);
			List<LivingEntity> l = level().getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(3), e -> e != direto && canHitEntity(e) && e.distanceToSqr(c) < 12 && e.canBeSeenAsEnemy());
			for (LivingEntity e : l) if (!(e instanceof GhastMutante)) fere(e, dano * (float) NumerosGhast.emVolta(), dono);
		}
		if (level() instanceof ServerLevel s) {
			s.sendParticles(tamanho() > 1 ? ParticleTypes.EXPLOSION_EMITTER : ParticleTypes.EXPLOSION, getX(), getY() + tamanho() / 2, getZ(), 1, 0, 0, 0, 0);
			s.playSound(null, blockPosition(), SoundEvents.GENERIC_EXPLODE, getSoundSource(), tamanho() > 1 ? 2.5F : 1, tamanho() > 1 ? .8F : 1.4F);
		}
		discard();
	}
	/** Nunca chama o bloco atingido: no jogo, um projétil em chamas acenderia TNT, fogueiras e velas. */
	@Override protected void onHitBlock(BlockHitResult r) { }
	private void fere(Entity e, float quanto, LivingEntity dono) {
		if (!rebatida && feridos != null && !feridos.add(e)) return;
		// Depois de apanhar, o jogo protege por meio segundo, e as bolas seguintes da rajada sumiriam. Só abre mão da proteção que veio do próprio Ghast ou do fogo
		if (!rebatida && golpe == GolpeGhast.RAJADA && e instanceof LivingEntity v && v.getLastDamageSource() != null && (v.getLastDamageSource().getEntity() == dono || v.getLastDamageSource().is(DamageTypeTags.IS_FIRE))) v.invulnerableTime = 0;
		// Os Ghasts não se queimam: a bola rebatida os fere pela pancada
		if (e.hurt(rebatida && e.fireImmune() ? damageSources().indirectMagic(this, dono) : damageSources().fireball(this, dono), quanto) && golpe == GolpeGhast.FOGO) e.setSecondsOnFire(3);
	}

	@Override public boolean hurt(DamageSource f, float n) {
		if (!(f.getEntity() instanceof Player j) || isRemoved()) return false;
		if (level().isClientSide) return true;
		Vec3 rumo = j.getLookAngle();
		if (origem != null && origem.isAlive()) {         // apontou mais ou menos para o Ghast: vai certinho nele
			Vec3 ate = origem.getBoundingBox().getCenter().subtract(position().add(0, tamanho() / 2, 0)).normalize();
			if (ate.dot(rumo) > .7) rumo = ate;
		}
		rebatida = true;
		tickCount = 0;
		setOwner(j);
		setDeltaMovement(rumo.scale(1.4));
		hurtMarked = true;
		hasImpulse = true;
		level().playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, getSoundSource(), 2, .7F);
		return true;
	}
}
