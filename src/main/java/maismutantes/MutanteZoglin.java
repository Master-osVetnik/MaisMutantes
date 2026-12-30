package maismutantes;

import java.util.ArrayDeque;
import java.util.Deque;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ambient.AmbientCreature;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Zoglin;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Zoglin Mutante: ataca tudo que se mexe, menos os mutantes deste mod, creepers e outros Zoglins (os dois últimos, como o Zoglin do jogo).
 * Perseguindo, deixa um rastro de fogo azul que fere e some; não há bloco de fogo. Cai uma vez, e levanta com 30% da vida.
 */
public class MutanteZoglin extends Besta {
	private static final EntityDataAccessor<Boolean> LEVANTOU = SynchedEntityData.defineId(MutanteZoglin.class, EntityDataSerializers.BOOLEAN);
	static final float VOLTA_COM = .3F;
	/** Os dois golpes de presa. Mais de 10 ticks entre eles: antes disso o jogo ignora o segundo. */
	public static final int GOLPE_1 = 16, GOLPE_2 = 28;
	static final int RASTRO_DURA = 60;

	private record Chama(Vec3 onde, int ate) { }
	private final Deque<Chama> rastro = new ArrayDeque<>();
	private int ignorado, ignoraAte;

	public MutanteZoglin(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(LEVANTOU, false); }
	/** Já gastou a segunda vida. */
	public boolean levantou() { return entityData.get(LEVANTOU); }

	@Override protected void registerGoals() {
		super.registerGoals();
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, LivingEntity.class, 10, true, false, MutanteZoglin::presa));
	}
	private static boolean presa(LivingEntity e) { return e.attackable() && !(e instanceof Creeper) && !(e instanceof Zoglin) && !(e instanceof WaterAnimal) && !(e instanceof AmbientCreature); }

	@Override public boolean canAttack(LivingEntity e) { return !(e.getId() == ignorado && tickCount < ignoraAte) && super.canAttack(e); }
	/** Alvo voando ou em lugar sem caminho: esquece dele por 10 segundos e procura outro. */
	@Override protected void naoAlcanca(LivingEntity alvo) { ignorado = alvo.getId(); ignoraAte = tickCount + 200; setTarget(null); }

	// ---- golpe -----------------------------------------------------------------------------------------------------
	@Override protected Estado escolhe(LivingEntity alvo) {
		double dy = alvo.getY() - getY();
		return folga(alvo) < 1.7 && dy < getBbHeight() + .5 && dy > -2.5 ? Estado.ATAQUE : Estado.NADA;
	}

	@Override protected void passo(Estado e, int t) {
		switch (e) {
			case ATAQUE -> {
				if (t == 1) playSound(SoundEvents.ZOGLIN_ANGRY, 2, .55F);
				if (t < GOLPE_1 - 4 || t > GOLPE_1 && t < GOLPE_2 - 4) encara(14);
				if (t < GOLPE_1 && t % 4 == 0) Poderes.particulas(this, ParticleTypes.SOUL_FIRE_FLAME, fogueira(), 4, .4, .02);
				if (t == GOLPE_1 || t == GOLPE_2) {
					setDeltaMovement(getDeltaMovement().add(frente().scale(.35)));
					acerta(2.7, t == GOLPE_1 ? .8 : 1, .3, t == GOLPE_1 ? .1 : .3);
					Poderes.som(this, SoundEvents.ZOGLIN_ATTACK, 1.8F, .6F);
					Poderes.particulas(this, ParticleTypes.SWEEP_ATTACK, position().add(frente().scale(1.8)).add(0, 1, 0), 1, 0, 0);
				}
				if (t >= e.dura) termina();
			}
			case CAIDO -> {
				if (t == 23) { poeira(position(), 40, 1.2); Poderes.som(this, SoundEvents.RAVAGER_STEP, 2.5F, .4F); }       // quadro 19: toca o chão
				if (t >= e.dura) { comeca(Estado.LEVANTA); Poderes.som(this, SoundEvents.FIRECHARGE_USE, 1.5F, .5F); }
			}
			case LEVANTA -> {
				if (t < 34 && t % 2 == 0) Poderes.particulas(this, ParticleTypes.SOUL_FIRE_FLAME, fogueira(), 2 + t / 6, .5, .02);
				if (t == 34) {       // quadro 28: o rugido afasta quem está em volta, sem ferir
					Poderes.som(this, SoundEvents.RAVAGER_ROAR, 2.5F, .7F);
					playSound(SoundEvents.ZOGLIN_ANGRY, 3, .4F);
					Poderes.particulas(this, ParticleTypes.SOUL_FIRE_FLAME, fogueira(), 30, .8, .08);
					for (LivingEntity v : perto(position(), 4.5)) {
						Vec3 d = v.position().subtract(position()).multiply(1, 0, 1);
						Poderes.empurra(v, (d.lengthSqr() < 1e-4 ? frente() : d.normalize()).scale(.8), .35);
					}
				}
				if (t >= e.dura) termina();
			}
			default -> termina();
		}
	}

	// ---- segunda vida ----------------------------------------------------------------------------------------------
	/**
	 * Na primeira vez, a morte não chega a acontecer: nada de saque, experiência ou contagem. A marca de que já levantou é salva com ele,
	 * e a vida já fica em 30% desde a queda; se o mundo fechar no meio, ele volta terminando de levantar. /kill e o vazio matam de verdade.
	 */
	@Override public void die(DamageSource fonte) {
		if (level().isClientSide || levantou() || isRemoved() || fonte.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) { super.die(fonte); return; }
		entityData.set(LEVANTOU, true);
		setHealth(Math.max(1, getMaxHealth() * VOLTA_COM));
		removeAllEffects();
		rastro.clear();
		vitima = null;
		comeca(Estado.CAIDO);
	}

	private boolean noChao() { return estado() == Estado.CAIDO || estado() == Estado.LEVANTA; }

	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (noChao() && !fonte.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
		if (fonte.getEntity() != null && fonte.getEntity().getId() == ignorado && distanceToSqr(fonte.getEntity()) < 25) ignoraAte = 0;      // chegou perto: vale de novo
		return super.hurt(fonte, dano);
	}

	@Override public void addAdditionalSaveData(CompoundTag n) {
		super.addAdditionalSaveData(n);
		n.putBoolean("Levantou", levantou());
		n.putBoolean("NoChao", noChao());
	}
	@Override public void readAdditionalSaveData(CompoundTag n) {
		super.readAdditionalSaveData(n);
		entityData.set(LEVANTOU, n.getBoolean("Levantou"));
		if (levantou() && n.getBoolean("NoChao")) comeca(Estado.LEVANTA);
	}

	/** Entre as costelas, onde o fogo do corpo está: as faíscas saem dele, e não do ar em volta. Caído, fica mais baixo. */
	private Vec3 fogueira() { return position().add(frente().scale(-.3)).add(0, getBbHeight() * (noChao() ? .6 : .95), 0); }

	// ---- rastro ----------------------------------------------------------------------------------------------------
	@Override public void aiStep() {
		super.aiStep();
		if (level().isClientSide || !isAlive()) return;
		if (tickCount % 4 == 0 && getTarget() != null && !noChao() && onGround() && !isInWater() && (rastro.isEmpty() || rastro.peekLast().onde.distanceToSqr(position()) > .8)) rastro.add(new Chama(position(), tickCount + RASTRO_DURA));
		while (!rastro.isEmpty() && rastro.peekFirst().ate <= tickCount) rastro.removeFirst();
		if (rastro.isEmpty()) return;
		if (tickCount % 5 == 0) for (Chama c : rastro) Poderes.particulas(this, ParticleTypes.SOUL_FIRE_FLAME, c.onde.add(0, .1, 0), 2, .2, .003);
		if (tickCount % 10 == 0) queima();
	}

	int chamas() { return rastro.size(); }

	/** Dano de fogo comum: poção e encantamento contra fogo protegem. Cada um é ferido no máximo uma vez por segundo, e não fica em chamas. */
	private void queima() {
		DamageSource fogo = new DamageSource(level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DamageTypes.IN_FIRE), this);
		for (Chama c : java.util.List.copyOf(rastro)) {
			if (tickCount <= c.ate - RASTRO_DURA + 8) continue;           // a chama recém-posta ainda está debaixo dele: um instante para sair
			for (LivingEntity e : perto(c.onde, .5)) {
				Vec3 d = e.position().subtract(c.onde);
				if (d.horizontalDistance() < .6 + e.getBbWidth() / 2 && Math.abs(d.y) < .8 && e.invulnerableTime <= 0) e.hurt(fogo, (float) HoglinZoglin.rastro());
			}
		}
	}

	@Override public MobType getMobType() { return MobType.UNDEAD; }
}
