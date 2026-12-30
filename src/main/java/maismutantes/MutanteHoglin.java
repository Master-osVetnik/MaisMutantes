package maismutantes;

import java.util.HashSet;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Hoglin Mutante: cabeçada de perto e investida de longe, que joga para o alto. Se errar e bater na parede, fica tonto por 3 segundos e leva mais dano.
 * Não vira Zoglin fora do Nether: não é um Hoglin do jogo por dentro, por isso também não treme.
 */
public class MutanteHoglin extends Besta {
	static final float TONTO_LEVA = 1.5F;

	int proxima = 60;        // visível para as provas
	private int batidas, dura, presos, noAr;
	private Vec3 antes = Vec3.ZERO;
	private boolean acertou;
	private final Set<Integer> atingidos = new HashSet<>();

	public MutanteHoglin(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }

	@Override protected void registerGoals() {
		super.registerGoals();
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}

	@Override protected Estado escolhe(LivingEntity alvo) {
		double d = folga(alvo), dy = alvo.getY() - getY();
		if (d < 1.9 && dy < getBbHeight() + .5 && dy > -2.5) return Estado.CABECADA;
		if (tickCount < proxima || d < Investida.PERTO || d > Investida.LONGE || !onGround() || isInWater()) return Estado.NADA;
		if (caminhoReto(alvo)) return Estado.AVISO;
		proxima = tickCount + 10;        // não confere o terreno a cada tick
		return Estado.NADA;
	}

	/** Só investe com o caminho aberto: sem parede no meio, sem buraco e sem lava. Senão, chega andando. */
	private boolean caminhoReto(LivingEntity alvo) {
		Vec3 d = alvo.position().subtract(position());
		double n = d.horizontalDistance();
		var caixa = getBoundingBox().deflate(.3, 0, .3).setMinY(getY() + 1.15);
		for (double i = 1.5; i < n; i++) {
			Vec3 p = d.scale(i / n);
			if (!level().noCollision(this, caixa.move(p)) || semChao(position().add(p))) return false;
		}
		return true;
	}

	/** Nenhum chão firme até 3 blocos abaixo, ou lava. */
	private boolean semChao(Vec3 p) {
		BlockPos b = BlockPos.containing(p).above();
		for (int i = 0; i < 5; i++, b = b.below()) {
			if (level().getFluidState(b).is(FluidTags.LAVA)) return true;
			if (!level().getBlockState(b).getCollisionShape(level(), b).isEmpty()) return false;
		}
		return true;
	}

	@Override protected void passo(Estado e, int t) {
		switch (e) {
			case CABECADA -> {
				if (t == 1) playSound(SoundEvents.HOGLIN_ANGRY, 1.6F, .6F);
				if (t < 8) encara(14);
				if (t == 11 && acerta(2.6, 1, .5, .4) > 0) Poderes.som(this, SoundEvents.HOGLIN_ATTACK, 1.8F, .6F);
				if (t >= e.dura) termina();
			}
			case AVISO -> aviso(e, t);
			case CORRIDA -> corrida(t);
			case ARREMESSO -> { if (t == 14) poeira(position().add(frente().scale(1.2)), 12, .5); if (t >= e.dura) termina(); }
			case BATIDA -> { if (t >= e.dura) { comeca(Estado.TONTO); Poderes.som(this, SoundEvents.RAVAGER_STUNNED, 1.6F, .8F); } }
			case TONTO -> {
				if (t % 2 == 0) {
					double a = t * .35;
					Vec3 cabeca = position().add(frente().scale(1.6)).add(0, getBbHeight() + .5, 0);
					for (int i = 0; i < 2; i++, a += Mth.PI) Poderes.particulas(this, ParticleTypes.CRIT, cabeca.add(Math.cos(a) * .7, 0, Math.sin(a) * .7), 1, 0, 0);
				}
				if (t >= e.dura) termina();
			}
			default -> termina();
		}
	}

	/** Abaixa a cabeça e raspa o casco três vezes: 2,4 segundos para sair da frente. */
	private void aviso(Estado e, int t) {
		if (t == 1) playSound(SoundEvents.HOGLIN_ANGRY, 3, .45F);
		if (vitima == null || !vitima.isAlive() || vitima.level() != level()) { proxima = tickCount + 40; termina(); return; }
		if (t < Investida.TRAVA) encara(9);
		if (t == 19 || t == 30 || t == 41) {       // quadros 16, 25 e 34 do desenho; casco direito
			double a = yBodyRot * Mth.DEG_TO_RAD;
			poeira(position().add(frente().scale(.8)).add(-Math.cos(a) * .4, 0, -Math.sin(a) * .4), 22, .35);
			Poderes.som(this, SoundEvents.RAVAGER_STEP, 2, .6F);
		}
		if (t == Investida.TRAVA) rumo = frente();
		if (t > Investida.TRAVA) poeira(position().add(rumo.scale((t - Investida.TRAVA) * 1.6)), 6, .4);     // mostra por onde vai passar
		if (t < e.dura) return;
		dura = Investida.dura(position().subtract(vitima.position()).horizontalDistance());
		antes = position();
		presos = noAr = 0;
		acertou = false;
		atingidos.clear();
		comeca(Estado.CORRIDA);
		corre();
		Poderes.som(this, SoundEvents.RAVAGER_ROAR, 1.5F, 1.2F);
	}

	private void corre() { setDeltaMovement(rumo.x * Investida.VELOCIDADE, getDeltaMovement().y, rumo.z * Investida.VELOCIDADE); }

	private void corrida(int t) {
		double avanco = position().subtract(antes).dot(rumo) / Investida.VELOCIDADE;
		antes = position();
		presos = avanco < .2 ? presos + 1 : 0;
		noAr = onGround() ? 0 : noAr + 1;
		aponta((float) (Mth.atan2(rumo.z, rumo.x) * Mth.RAD_TO_DEG) - 90);

		boolean parou = false;
		for (LivingEntity e : perto(position().add(rumo.scale(1.3)).add(0, 1, 0), 1.6)) {
			if (atingidos.contains(e.getId()) || !hasLineOfSight(e)) continue;
			atingidos.add(e.getId());
			acertou = true;
			parou |= e == vitima;             // mesmo segurada no escudo, a investida termina em quem ele mirou
			if (fere(e, 1.5)) Poderes.empurra(e, rumo.scale(.5), .9);
		}
		if (parou) {
			acaba(Estado.ARREMESSO);
			Poderes.som(this, SoundEvents.GOAT_RAM_IMPACT, 2.5F, .6F);
			return;
		}
		switch (Investida.julga(t, dura, avanco, presos, noAr, horizontalCollision, acertou, onGround() && semChao(position().add(rumo.scale(1.8))), isInWater())) {
			case BATE -> {
				acaba(Estado.BATIDA);
				setDeltaMovement(rumo.x * -.4, .2, rumo.z * -.4);       // recua, e não fica colado na parede
				poeira(position().add(rumo.scale(1.4)).add(0, 1, 0), 40, .8);
				Poderes.som(this, SoundEvents.GENERIC_EXPLODE, .9F, .7F);
				Poderes.som(this, SoundEvents.SHIELD_BLOCK, 2, .5F);
			}
			case PARA -> {
				acaba(Estado.NADA);
				termina();
				poeira(position().add(rumo), 20, .7);
			}
			default -> { corre(); if (t % 2 == 0) poeira(position(), 5, .6); if (t % 4 == 0) Poderes.som(this, SoundEvents.RAVAGER_STEP, 1.5F, .8F); }
		}
	}
	private void acaba(Estado depois) {
		setDeltaMovement(getDeltaMovement().multiply(.25, 1, .25));
		batidas = depois == Estado.BATIDA ? batidas + 1 : 0;
		// Se bateu, a espera conta depois da tontura
		proxima = tickCount + Investida.espera(furioso(), batidas) + random.nextInt(40) + (depois == Estado.BATIDA ? Estado.BATIDA.dura + Estado.TONTO.dura : 0);
		if (batidas >= 2) batidas = 0;
		comeca(depois);
	}

	/** Tonto, leva 50% mais dano. */
	@Override public boolean hurt(DamageSource fonte, float dano) {
		if ((estado() == Estado.TONTO || estado() == Estado.BATIDA) && !fonte.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) dano *= TONTO_LEVA;
		return super.hurt(fonte, dano);
	}
}
