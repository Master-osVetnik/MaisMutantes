package maismutantes;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrownPotion;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potion;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** O poder de cada mutante. Nenhum quebra ou muda blocos. Só roda no servidor. */
final class Poderes {
	private Poderes() { }

	/** Boca de cada cabeça do Allay, em blocos: para a esquerda, para cima, para a frente (arte/modelos.py). */
	private static final double[][] CABECAS_ALLAY = {{0, 2, .45}, {.73, 1.95, .4}, {-.73, 1.95, .4}, {0, 2.65, .35}};

	/** Chamado a cada tick; devolve falso quando acabou. */
	static boolean usar(Mutante m, LivingEntity alvo, int t) {
		return switch (m.especie()) {
			case VACA -> investida(m, alvo, t, 26, .85, 1.6, .5);
			case CABRA -> investida(m, alvo, t, 18, 1.05, 1.2, 1.1);
			case GALINHA -> {
				if (t % 4 == 0) {
					OvoExplosivo ovo = new OvoExplosivo(m.level(), m);
					ovo.setPos(m.getX(), m.getY() + m.getBbHeight() * .85, m.getZ());
					Vec3 d = alvo.position().subtract(ovo.position());
					ovo.shoot(d.x, d.y + d.horizontalDistance() * .2, d.z, 1.1F, 7);
					m.level().addFreshEntity(ovo);
					som(m, SoundEvents.CHICKEN_EGG, 1.5F, .6F);
				}
				yield t < 20;
			}
			case PORCO -> {           // fenda de lama que corre pelo chão
				if (t == 0) { m.rumo = plano(m, alvo); som(m, SoundEvents.MUD_BREAK, 2.5F, .5F); som(m, SoundEvents.GENERIC_EXPLODE, .8F, .6F); }
				Vec3 p = m.position().add(m.rumo.scale(1.5 + t * .9));
				particulas(m, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MUD.defaultBlockState()), p.add(0, .4, 0), 40, .7, .4);
				for (LivingEntity e : m.perto(p, 1.6)) if (fere(m, e, .9)) { empurra(e, m.rumo.scale(.3), .65); e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 1), m); }
				yield t < 14;
			}
			case OVELHA -> {          // descarga: raio só de enfeite, não queima nada
				if (t == 0) m.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 200, 2));
				particulas(m, ParticleTypes.ELECTRIC_SPARK, m.position().add(0, 1.3, 0), 25, 1.6, .5);
				if (t % 10 == 5) for (LivingEntity e : m.perto(m.position(), 7)) if (fere(m, e, .7)) { raio(m.level(), e.position()); empurra(e, e.position().subtract(m.position()).normalize().scale(.5), .3); }
				yield t < 30;
			}
			case ALLAY -> {           // três notas seguidas, que também curam o Allay
				if (t % 10 == 0) {
					Vec3 ate = alvo.getEyePosition();
					double a = m.yBodyRot * Mth.DEG_TO_RAD;
					for (double[] c : CABECAS_ALLAY) {       // um fio de notas de cada cabeça
						Vec3 de = m.position().add(Math.cos(a) * c[0] - Math.sin(a) * c[2], c[1], Math.sin(a) * c[0] + Math.cos(a) * c[2]);
						linha(m, ParticleTypes.NOTE, de, ate, 7);
						linha(m, ParticleTypes.END_ROD, de, ate, 9);
					}
					som(m, SoundEvents.AMETHYST_BLOCK_RESONATE, 3, .8F + t * .02F);
					if (m.getSensing().hasLineOfSight(alvo)) { alvo.hurt(m.damageSources().indirectMagic(m, m), 5); m.heal(6); }
				}
				yield t < 25;
			}
			case COELHO -> {          // salto e pancada na queda
				if (t == 0) { Vec3 d = alvo.position().subtract(m.position()); m.setDeltaMovement(d.x * .09, 1.05, d.z * .09); m.hasImpulse = true; som(m, SoundEvents.RABBIT_JUMP, 2.5F, .5F); }
				if (t > 6 && (m.onGround() || m.isInWater())) { som(m, SoundEvents.GENERIC_EXPLODE, .9F, .7F); onda(m, 5, 1.1, .75); yield false; }
				yield t < 60;
			}
			case ABELHA -> {          // mergulho com ferroada
				if (t == 0) som(m, SoundEvents.BEE_LOOP_AGGRESSIVE, 2.5F, .7F);
				m.setDeltaMovement(alvo.getEyePosition().subtract(m.position().add(0, .8, 0)).normalize().scale(.95));
				vira(m, alvo.position().subtract(m.position()));
				if (m.getBoundingBox().inflate(.5).intersects(alvo.getBoundingBox())) {
					if (fere(m, alvo, 1.2)) alvo.addEffect(new MobEffectInstance(MobEffects.POISON, 160, 1), m);
					som(m, SoundEvents.BEE_STING, 2, .6F);
					m.setDeltaMovement(m.getDeltaMovement().scale(-.6).add(0, .5, 0));
					yield false;
				}
				yield t < 25;
			}
			case LULA -> {            // puxa a vítima e solta tinta
				if (t == 0) som(m, SoundEvents.SQUID_SQUIRT, 2.5F, .5F);
				linha(m, ParticleTypes.SQUID_INK, m.position().add(0, 1, 0), alvo.position().add(0, .8, 0), 8);
				if (m.distanceToSqr(alvo) > 6) empurraPara(alvo, m.position().add(0, 1, 0), .4);
				if (t == 10) for (LivingEntity e : m.perto(m.position(), 6)) if (fere(m, e, .6)) e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 80), m);
				yield t < 24;
			}
			case TARTARUGA -> {       // pião dentro do casco
				Vec3 d = plano(m, alvo);
				m.setDeltaMovement(m.getDeltaMovement().multiply(.7, 1, .7).add(d.scale(.16)));
				particulas(m, ParticleTypes.CLOUD, m.position().add(0, .2, 0), 2, 1, .02);
				if (t % 8 == 0) som(m, SoundEvents.SHIELD_BLOCK, 1.2F, .6F);
				if (t % 5 == 0) for (LivingEntity e : m.perto(m.position().add(0, .6, 0), 2)) if (fere(m, e, .8)) empurra(e, e.position().subtract(m.position()).normalize().scale(1.1), .35);
				yield t < 60;
			}
			case ALDEAO -> {          // quatro braços, quatro poções
				if (t % 7 == 0) {
					Potion[] tipos = {Potions.HARMING, Potions.SLOWNESS, Potions.POISON, Potions.WEAKNESS};
					ThrownPotion p = new ThrownPotion(m.level(), m);
					p.setItem(PotionUtils.setPotion(new ItemStack(Items.SPLASH_POTION), tipos[t / 7 % 4]));
					Vec3 d = alvo.getEyePosition().subtract(p.position());
					p.shoot(d.x, d.y - .6 + d.horizontalDistance() * .2, d.z, .8F, 9);
					m.level().addFreshEntity(p);
					som(m, SoundEvents.WITCH_THROW, 1.5F, .6F);
				}
				yield t < 25;
			}
			case ARANHA -> {          // prende na teia e pula em cima
				if (t == 0) {
					linha(m, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.COBWEB.defaultBlockState()), m.position().add(0, 1, 0), alvo.position().add(0, .8, 0), 30);
					alvo.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 70, 4), m);
					som(m, SoundEvents.SPIDER_AMBIENT, 2.5F, .4F);
				}
				if (t == 12) { Vec3 d = alvo.position().subtract(m.position()); m.setDeltaMovement(d.x * .13, .55, d.z * .13); }
				if (t > 12 && m.getBoundingBox().inflate(.4).intersects(alvo.getBoundingBox())) { m.doHurtTarget(alvo); yield false; }
				yield t < 40;
			}
			case RAPOSA -> {          // some e aparece ao lado, três vezes
				if (t % 9 == 0) {
					particulas(m, ParticleTypes.SOUL_FIRE_FLAME, m.position().add(0, 1, 0), 40, .7, .05);
					if (apareceAoLado(m, alvo)) som(m, SoundEvents.FOX_TELEPORT, 2, .6F);
					vira(m, alvo.position().subtract(m.position()));
					if (m.distanceToSqr(alvo) < 12) { m.swing(net.minecraft.world.InteractionHand.MAIN_HAND); if (fere(m, alvo, .7)) alvo.setSecondsOnFire(3); }
				}
				yield t < 25;
			}
			case CAVALO -> {          // empina e bate as patas: anel que se abre
				if (t < 6) yield true;
				if (t == 6) som(m, SoundEvents.GENERIC_EXPLODE, .9F, .7F);
				onda(m, 3 + (t - 6) * .5, .55, .55);
				yield t < 18;
			}
			default -> false;        // os do Nether lutam por MutanteNether
		};
	}

	private static boolean investida(Mutante m, LivingEntity alvo, int t, int dura, double veloc, double dano, double alto) {
		if (t == 0) { m.rumo = plano(m, alvo); som(m, SoundEvents.RAVAGER_ROAR, 1.5F, 1.2F); }
		m.setDeltaMovement(m.rumo.x * veloc, m.getDeltaMovement().y, m.rumo.z * veloc);
		vira(m, m.rumo);
		particulas(m, ParticleTypes.CLOUD, m.position().add(0, .2, 0), 4, .6, .02);
		boolean bateu = false;
		for (LivingEntity e : m.perto(m.position().add(m.rumo).add(0, 1, 0), 1.7)) if (fere(m, e, dano)) { empurra(e, m.rumo.scale(1.1), alto); bateu |= e == alvo; }
		if (bateu) som(m, SoundEvents.GOAT_RAM_IMPACT, 2.5F, .6F);
		return !bateu && t < dura && !(t > 4 && m.horizontalCollision);
	}

	/** Pancada no chão em volta: só pega quem está perto do chão. */
	private static void onda(Mutante m, double raio, double dano, double alto) {
		var chao = m.level().getBlockState(m.blockPosition().below());
		if (chao.isAir()) chao = Blocks.DIRT.defaultBlockState();
		for (int i = 0; i < 24; i++) { double a = i * Mth.TWO_PI / 24; particulas(m, new BlockParticleOption(ParticleTypes.BLOCK, chao), m.position().add(Math.sin(a) * raio, .2, Math.cos(a) * raio), 4, .3, .2); }
		for (LivingEntity e : m.perto(m.position(), raio)) if (Math.abs(e.getY() - m.getY()) < 2 && fere(m, e, dano)) empurra(e, e.position().subtract(m.position()).normalize().scale(.6), alto);
	}

	private static boolean fere(Mutante m, LivingEntity e, double fator) { return e.hurt(m.damageSources().mobAttack(m), (float) (m.especie().dano * fator)); }

	static void empurra(LivingEntity e, Vec3 d, double alto) {
		double r = 1 - e.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE);
		e.setDeltaMovement(e.getDeltaMovement().add(d.x * r, alto * r, d.z * r));
		e.hurtMarked = true;       // manda o empurrão também para o jogador
	}

	static void empurraPara(LivingEntity e, Vec3 destino, double forca) {
		e.setDeltaMovement(destino.subtract(e.position()).normalize().scale(forca));
		e.fallDistance = 0;
		e.hurtMarked = true;
	}

	private static Vec3 plano(Mutante m, LivingEntity alvo) {
		Vec3 d = alvo.position().subtract(m.position()).multiply(1, 0, 1);
		return d.lengthSqr() < 1e-4 ? Vec3.directionFromRotation(0, m.getYRot()) : d.normalize();
	}

	private static void vira(Mutante m, Vec3 d) {
		float y = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90;
		m.setYRot(y); m.yBodyRot = y; m.setYHeadRot(y);
	}

	/** Raio só na tela de quem está perto. No mundo de verdade, até o raio de enfeite limparia o cobre oxidado e acionaria para-raios. */
	static void raio(Level mundo, Vec3 p) {
		LightningBolt r = EntityType.LIGHTNING_BOLT.create(mundo);
		if (r == null || !(mundo instanceof ServerLevel s)) return;
		r.moveTo(p);
		r.setVisualOnly(true);
		for (ServerPlayer j : s.players()) if (j.distanceToSqr(p) < 96 * 96) j.connection.send(new ClientboundAddEntityPacket(r));
	}

	/** Leva o mutante para junto do alvo, sempre num chão à vista dele e quase na mesma altura: nunca do outro lado da parede nem no fundo do buraco. */
	private static boolean apareceAoLado(Mutante m, LivingEntity alvo) {
		for (int i = 0; i < 8; i++) {
			double a = m.getRandom().nextDouble() * Mth.TWO_PI, x = alvo.getX() + Math.sin(a) * 2.2, z = alvo.getZ() + Math.cos(a) * 2.2;
			BlockPos pe = BlockPos.containing(x, alvo.getY(), z);
			int desce = 0;
			while (desce < 4 && !m.level().getBlockState(pe.below(desce + 1)).blocksMotion()) desce++;
			if (desce == 4) continue;
			Vec3 fim = new Vec3(x, pe.getY() - desce + 1, z);
			if (m.level().clip(new ClipContext(alvo.getEyePosition(), fim, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, m)).getType() != HitResult.Type.MISS) continue;
			if (m.randomTeleport(x, alvo.getY(), z, false)) return true;
		}
		return false;
	}

	static void som(LivingEntity e, SoundEvent s, float volume, float tom) { e.level().playSound(null, e.getX(), e.getY(), e.getZ(), s, e.getSoundSource(), volume, tom); }

	static void particulas(LivingEntity e, ParticleOptions p, Vec3 c, int n, double espalha, double veloc) {
		if (e.level() instanceof ServerLevel s) s.sendParticles(p, c.x, c.y, c.z, n, espalha, espalha / 2, espalha, veloc);
	}

	static void linha(LivingEntity e, ParticleOptions p, Vec3 de, Vec3 ate, int n) { for (int i = 0; i <= n; i++) particulas(e, p, de.lerp(ate, i / (double) n), 1, .05, 0); }
}
