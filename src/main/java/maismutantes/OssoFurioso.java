package maismutantes;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;

/** Colar: quanto menos vida, mais dano, com qualquer arma. Golpe na mão entra na conta única de Bonus; flecha e tridente, aqui. */
final class OssoFurioso {
	private OssoFurioso() { }

	static boolean usando(Player j) { return Acessorios.usa(j, HoglinZoglin.OSSO.get()); }

	static void ligar() {
		Bonus.dano((j, alvo) -> { double p = parte(j); destaca(alvo, p); return p; });
		MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, OssoFurioso::atirou);
	}

	/** Cresce em linha reta: nada com a vida cheia (1), o máximo com 20% dela ou menos. */
	static double furia(double vida, double maximo) { return maximo * Math.min(1, Math.max(0, (1 - vida) / .8)); }
	private static double parte(Player j) { return usando(j) ? furia(j.getHealth() / j.getMaxHealth(), HoglinZoglin.osso()) : 0; }
	private static void destaca(LivingEntity e, double p) { if (p >= .2) Poderes.particulas(e, ParticleTypes.SOUL_FIRE_FLAME, e.getBoundingBox().getCenter(), 6, .3, .05); }

	/** Tiro: soma sobre no máximo 9 de dano, para um arco muito encantado não disparar. */
	private static void atirou(LivingHurtEvent ev) {
		var f = ev.getSource();
		if (!f.is(DamageTypeTags.IS_PROJECTILE) || !(f.getEntity() instanceof Player j) || j.level().isClientSide || ev.getEntity() == j || ev.getAmount() <= 0) return;
		double p = Math.min(parte(j), Numeros.teto());
		ev.setAmount(ev.getAmount() + (float) (Math.min(9, ev.getAmount()) * p));
		destaca(ev.getEntity(), p);
	}
}
