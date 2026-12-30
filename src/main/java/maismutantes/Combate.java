package maismutantes;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.ZombifiedPiglin;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingChangeTargetEvent;
import net.minecraftforge.event.entity.living.LivingEquipmentChangeEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;

/**
 * Efeitos das armas do Nether, só no servidor. Regra contra exageros: todo dano a mais passa por Bonus, que soma as partes e tem teto.
 * O efeito das armas só vale em golpe com a barra cheia.
 */
public final class Combate {
	private Combate() { }

	private static final UUID PAR = UUID.fromString("5c0b2f4e-7a0d-4b5e-9d2a-1f1d6a3c7e01"), SEQUENCIA = UUID.fromString("5c0b2f4e-7a0d-4b5e-9d2a-1f1d6a3c7e02"), DUAS_MAOS = UUID.fromString("5c0b2f4e-7a0d-4b5e-9d2a-1f1d6a3c7e03");
	/** Até quando o bicho está preso pelo Gancho (tempo do mundo). */
	private static final String PRESO = MaisMutantes.ID + ":preso";
	static final int JANELA = 50, MAXIMO = 5;

	private static class Estado { Arma.Tipo arma; int alvo, conta; float carga; long golpe = -1, ultimo, gancho; }
	private static final Map<UUID, Estado> ESTADOS = new HashMap<>();
	private static final Map<ZombifiedPiglin, UUID> ALIADOS = new WeakHashMap<>();
	private static final Map<ZombifiedPiglin, Long> TRAIDOS = new WeakHashMap<>();

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener(EventPriority.LOWEST, Combate::vaiBater);
		b.addListener(EventPriority.LOWEST, Combate::bateu);
		b.addListener(Combate::trocaDeMao);
		b.addListener(Combate::escolheAlvo);
		b.addListener(Combate::ataca);
		b.addListener((TickEvent.PlayerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && !ev.player.level().isClientSide) tique(ev.player); });
		b.addListener((TickEvent.ServerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && ev.getServer().getTickCount() % 20 == 0) dispensa(); });
		b.addListener((PlayerEvent.PlayerLoggedOutEvent ev) -> ESTADOS.remove(ev.getEntity().getUUID()));
		b.addListener((ServerStoppedEvent ev) -> { ESTADOS.clear(); ALIADOS.clear(); TRAIDOS.clear(); });
	}

	// ---- golpes do jogador ---------------------------------------------------------------------------------------
	/** Antes do golpe: guarda se a barra de ataque estava cheia, porque o jogo a zera em seguida. */
	private static void vaiBater(AttackEntityEvent ev) {
		Player j = ev.getEntity();
		Arma.Tipo a = Arma.de(j.getMainHandItem());
		if (j.level().isClientSide) return;
		Estado s = ESTADOS.computeIfAbsent(j.getUUID(), u -> new Estado());
		if (s.arma != a) { s.conta = 0; s.arma = a; }
		s.golpe = j.level().getGameTime();
		s.alvo = (ev.getTarget() instanceof net.minecraftforge.entity.PartEntity<?> p ? p.getParent() : ev.getTarget()).getId();       // NETHER ghast: bater no tentáculo vale como bater nele
		s.carga = j.getAttackStrengthScale(.5F);
	}

	private static void bateu(LivingHurtEvent ev) {
		if (!(ev.getSource().getDirectEntity() instanceof Player j) || j.level().isClientSide || !ev.getSource().is(DamageTypes.PLAYER_ATTACK) || ev.getAmount() <= 0) return;
		Estado s = ESTADOS.get(j.getUUID());
		Arma.Tipo a = Arma.de(j.getMainHandItem());
		LivingEntity alvo = ev.getEntity();
		long agora = j.level().getGameTime();
		// Só o alvo do clique, uma vez: dano em volta e outros itens não contam como acerto
		if (s == null || s.arma != a || s.golpe != agora || s.alvo != alvo.getId()) return;
		s.golpe = -1;
		Bonus.aplica(ev, j, a == null || s.carga < .9F ? 0 : daArma(j, alvo, s, a), s.carga);
	}

	/** Golpe de barra cheia com uma arma nossa: faz o efeito dela e devolve a parte do dano a somar. */
	private static double daArma(Player j, LivingEntity alvo, Estado s, Arma.Tipo a) {
		long agora = j.level().getGameTime();
		double mais = 0;
		s.conta = agora - s.ultimo <= JANELA ? s.conta + 1 : 1;
		s.ultimo = agora;
		double dano = Numeros.dano(a);
		switch (a) {
			case FACAO -> { if (s.conta % 3 == 0) { mais = .5; destaca(alvo); Poderes.som(j, SoundEvents.PLAYER_ATTACK_CRIT, 1.2F, .6F); } }
			case PRESA -> poe(j, Attributes.ATTACK_SPEED, SEQUENCIA, .12 * Math.min(s.conta, MAXIMO), AttributeModifier.Operation.MULTIPLY_BASE);
			case DUPLO -> {
				if (preso(alvo)) { mais = .3; destaca(alvo); }
				if (Arma.de(j.getOffhandItem()) == Arma.Tipo.GANCHO && agora >= s.gancho) { s.gancho = agora + 100; prende(j, alvo); }
			}
			case GANCHO -> prende(j, alvo);
			case MEIA_LUA -> {
				Vec3 olhar = j.getLookAngle().multiply(1, 0, 1).normalize();
				for (LivingEntity e : emVolta(j, j.position(), 3.2)) {
					Vec3 d = e.position().subtract(j.position()).multiply(1, 0, 1);
					if (e == alvo || d.lengthSqr() > .5 && d.normalize().dot(olhar) < .2 || !j.hasLineOfSight(e)) continue;
					if (e.hurt(j.damageSources().playerAttack(j), (float) dano)) Poderes.empurra(e, d.normalize().scale(.3), .1);
				}
				j.sweepAttack();
			}
			case MARTELAO -> {
				if (!j.getOffhandItem().isEmpty()) break;
				for (LivingEntity e : emVolta(j, alvo.position(), 3.5)) {
					Vec3 d = e.position().subtract(j.position()).multiply(1, 0, 1);
					Poderes.empurra(e, (d.lengthSqr() < 1e-4 ? j.getLookAngle() : d.normalize()).scale(e == alvo ? .9 : .7), .35);
				}
				Poderes.particulas(j, ParticleTypes.CLOUD, alvo.position().add(0, .2, 0), 20, 1.5, .05);
				Poderes.som(j, SoundEvents.ANVIL_LAND, .5F, .6F);
			}
		}
		return mais;
	}

	private static java.util.List<LivingEntity> emVolta(Player j, Vec3 c, double raio) {
		return j.level().getEntitiesOfClass(LivingEntity.class, new AABB(c, c).inflate(raio), e -> ItemMutante.vale(e, j) && !ALIADOS.containsKey(e) && e.distanceToSqr(c) < raio * raio);
	}
	private static void destaca(LivingEntity e) { Poderes.particulas(e, ParticleTypes.CRIT, e.getBoundingBox().getCenter(), 14, .4, .3); }
	static boolean preso(LivingEntity e) { return e.getPersistentData().getLong(PRESO) > e.level().getGameTime(); }
	private static void prende(Player j, LivingEntity e) {
		e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 1), j);
		e.getPersistentData().putLong(PRESO, e.level().getGameTime() + 60);
		Poderes.som(j, SoundEvents.CHAIN_PLACE, 1.2F, .7F);
	}

	// ---- bônus do que está nas mãos --------------------------------------------------------------------------------
	private static void poe(LivingEntity e, Attribute qual, UUID id, double valor, AttributeModifier.Operation como) {
		var a = e.getAttribute(qual);
		if (a == null) return;
		AttributeModifier antes = a.getModifier(id);
		if (antes == null ? valor == 0 : antes.getAmount() == valor) return;
		a.removeModifier(id);
		if (valor != 0) a.addTransientModifier(new AttributeModifier(id, "Mais Mutantes", valor, como));
	}

	/** O servidor confere as duas mãos a cada troca. O jogador recebe só o resultado. */
	private static void trocaDeMao(LivingEquipmentChangeEvent ev) { if (ev.getEntity() instanceof Player j && !j.level().isClientSide) maos(j); }
	static void maos(Player j) {
		Arma.Tipo a = Arma.de(j.getMainHandItem()), b = Arma.de(j.getOffhandItem());
		poe(j, Attributes.ATTACK_SPEED, PAR, a == Arma.Tipo.MEIA_LUA && b == Arma.Tipo.MEIA_LUA ? .4 : 0, AttributeModifier.Operation.MULTIPLY_BASE);
		poe(j, Attributes.ATTACK_DAMAGE, DUAS_MAOS, a == Arma.Tipo.MARTELAO && !j.getOffhandItem().isEmpty() ? -.5 : 0, AttributeModifier.Operation.MULTIPLY_TOTAL);
	}

	private static void tique(Player j) {
		Estado s = ESTADOS.get(j.getUUID());
		if (s != null && s.conta > 0 && (j.level().getGameTime() - s.ultimo > JANELA || Arma.de(j.getMainHandItem()) != s.arma)) s.conta = 0;
		if (s == null || s.conta == 0 || s.arma != Arma.Tipo.PRESA) poe(j, Attributes.ATTACK_SPEED, SEQUENCIA, 0, AttributeModifier.Operation.MULTIPLY_BASE);
		if (j.tickCount % 10 == 0 && segura(j)) convoca(j);
	}

	// ---- Manopla Podre: os Piglins Zumbis do lado de quem a veste -----------------------------------------------------
	static boolean segura(Player j) { return ManoplaPodre.usa(j); }
	private static boolean traido(ZombifiedPiglin z) { return TRAIDOS.getOrDefault(z, 0L) > z.level().getGameTime(); }
	static boolean aliado(ZombifiedPiglin z) { return ALIADOS.containsKey(z); }

	private static LivingEntity inimigo(Player j) {
		LivingEntity bateu = j.getLastHurtMob(), apanhou = j.getLastHurtByMob();
		if (bateu != null && j.tickCount - j.getLastHurtMobTimestamp() < 200 && serve(j, bateu)) return bateu;
		return apanhou != null && serve(j, apanhou) ? apanhou : null;
	}
	/** Nunca jogador, bicho com dono, aldeão, golem nem outro Piglin Zumbi. */
	private static boolean serve(Player j, LivingEntity e) { return ItemMutante.vale(e, j) && !(e instanceof ZombifiedPiglin) && e.level() == j.level() && e.distanceToSqr(j) < 24 * 24; }

	static void convoca(Player j) {
		LivingEntity alvo = inimigo(j);
		for (ZombifiedPiglin z : j.level().getEntitiesOfClass(ZombifiedPiglin.class, j.getBoundingBox().inflate(16, 8, 16))) {
			if (traido(z) || !ALIADOS.getOrDefault(z, j.getUUID()).equals(j.getUUID())) continue;
			boolean novo = ALIADOS.put(z, j.getUUID()) == null;
			if (novo || z.getTarget() instanceof Player) acalma(z);
			if (alvo != null && z.getTarget() != alvo) z.setTarget(alvo);
		}
	}
	private static void acalma(ZombifiedPiglin z) { z.setLastHurtByMob(null); z.setTarget(null); z.setPersistentAngerTarget(null); z.setRemainingPersistentAngerTime(0); }

	/** Guardou o item, saiu ou se afastou: eles largam a briga e voltam ao normal. */
	static void dispensa() {
		for (Iterator<Map.Entry<ZombifiedPiglin, UUID>> i = ALIADOS.entrySet().iterator(); i.hasNext(); ) {
			var x = i.next();
			ZombifiedPiglin z = x.getKey();
			if (z.isRemoved() || !(z.level() instanceof ServerLevel s)) { i.remove(); continue; }
			Player j = s.getPlayerByUUID(x.getValue());
			if (j != null && segura(j) && j.distanceToSqr(z) < 32 * 32 && !traido(z)) continue;
			i.remove();
			if (!traido(z)) acalma(z);
		}
	}

	/** Aliado não ataca jogador nenhum, e nenhum deles ataca quem segura o item, a não ser que essa pessoa bata nele. */
	private static void escolheAlvo(LivingChangeTargetEvent ev) {
		if (ev.getEntity() instanceof ZombifiedPiglin z && !z.level().isClientSide && ev.getNewTarget() instanceof Player j && !traido(z) && (ALIADOS.containsKey(z) || segura(j))) ev.setCanceled(true);
	}
	private static void ataca(LivingAttackEvent ev) {
		if (ev.getEntity() instanceof ZombifiedPiglin z && !z.level().isClientSide && ev.getSource().getEntity() instanceof Player j && segura(j)) { TRAIDOS.put(z, z.level().getGameTime() + 400); ALIADOS.remove(z); }
	}
}
