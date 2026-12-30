package maismutantes;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** O que os mutantes de classe própria têm em comum: um golpe por vez, avisado a todos os computadores, e números da configuração. */
public abstract class LutadorNether extends Mutante {
	/** Cada bicho dá nome aos seus golpes; 0 é nenhum. */
	private static final EntityDataAccessor<Integer> GOLPE = SynchedEntityData.defineId(LutadorNether.class, EntityDataSerializers.INT);
	public static final int NENHUM = 0;
	private int inicioGolpe;

	LutadorNether(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(GOLPE, NENHUM); }
	public int golpe() { return entityData.get(GOLPE); }
	void golpe(int g) { entityData.set(GOLPE, g); }
	/** Ticks desde o começo do golpe, para o desenho. */
	public float tempoGolpe(float parcial) { return Math.max(0, tickCount - inicioGolpe + parcial); }
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (GOLPE.equals(dado)) inicioGolpe = tickCount;
	}

	double vidaCheia() { return Numeros.vida(especie()); }
	double danoNormal() { return Numeros.dano(especie()); }
	/** Vida e dano da configuração. Mudou a configuração: a vida acompanha na mesma proporção. */
	@Override public void onAddedToWorld() {
		super.onAddedToWorld();
		if (level().isClientSide) return;
		float parte = getHealth() / getMaxHealth();
		getAttribute(Attributes.MAX_HEALTH).setBaseValue(vidaCheia());
		getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(danoNormal());
		setHealth(parte * getMaxHealth());
	}

	/** Bichos da mesma família, que os golpes poupam. */
	abstract boolean parente(LivingEntity e);
	List<LivingEntity> vitimas(Vec3 centro, double raio) { return perto(centro, raio).stream().filter(e -> !parente(e) || e == getTarget()).toList(); }

	boolean fere(LivingEntity e, double fator) { return e.hurt(damageSources().mobAttack(this), (float) (getAttributeValue(Attributes.ATTACK_DAMAGE) * fator)); }

	/** Sem parede entre o ponto e o meio do corpo dele. */
	boolean semParede(Vec3 de, LivingEntity e) { return semParede(de, e.getBoundingBox().getCenter()); }
	boolean semParede(Vec3 de, Vec3 ate) { return level().clip(new ClipContext(de, ate, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() == HitResult.Type.MISS; }

	/** O ponto logo acima do chão ali perto, para as partículas seguirem o terreno. */
	Vec3 noChao(Vec3 p) {
		BlockPos b = BlockPos.containing(p.x, p.y + 1.5, p.z);
		for (int i = 0; i < 4; i++) if (!level().getBlockState(b.below(i)).blocksMotion() && level().getBlockState(b.below(i + 1)).blocksMotion()) return new Vec3(p.x, b.getY() - i + .15, p.z);
		return p.add(0, .15, 0);
	}

	Vec3 frente() { return Vec3.directionFromRotation(0, yBodyRot); }
	/** Para longe deste bicho, na horizontal. */
	Vec3 fora(LivingEntity e) { Vec3 d = e.position().subtract(position()).multiply(1, 0, 1); return d.lengthSqr() < 1e-4 ? frente() : d.normalize(); }
	/** Vira aos poucos para o ponto: dá para sair da frente. */
	void encara(Vec3 p, float passo) {
		Vec3 d = p.subtract(position());
		if (d.horizontalDistanceSqr() < 1e-3) return;
		setYRot(Mth.approachDegrees(getYRot(), (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90, passo));
		yBodyRot = getYRot();
	}
}
