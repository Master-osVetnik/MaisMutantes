package maismutantes;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.registries.RegistryObject;

/**
 * Brânquia, acessório (amuleto). O golpe que mataria não fere: a vida se enche de uma vez. Depois, espera longa.
 * Age ANTES do Totem da Imortalidade: como o jogador nem chega a morrer, o Totem não é gasto. Durante a espera, o Totem funciona como sempre.
 */
public class Branquia extends Acessorios.Peca {
	public static RegistryObject<Item> ITEM;
	/** Hora do mundo em que volta a funcionar, guardada no jogador: trocar de brânquia, sair ou morrer não zera a espera. */
	private static final String PRONTA = MaisMutantes.ID + ":branquia_pronta";

	private Branquia(Properties p) { super(p); }
	static void registrar() { ITEM = Acessorios.item("branquia", Acessorios.Onde.AMULETO, Branquia::new); }

	/** Ticks até poder agir de novo. */
	static long falta(Player j) {
		long f = j.getPersistentData().getLong(PRONTA) - j.level().getGameTime();
		return f > NumerosV3.branquiaEspera() * 20L ? 0 : Math.max(0, f);      // maior que a espera: o relógio do mundo foi trocado
	}

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener(EventPriority.LOWEST, Branquia::quaseMorre);       // por último: já é o dano final, depois de armadura e absorção
		b.addListener((PlayerEvent.PlayerLoggedInEvent ev) -> mostra(ev.getEntity()));
		b.addListener((PlayerEvent.PlayerRespawnEvent ev) -> mostra(ev.getEntity()));
		b.addListener((PlayerEvent.Clone ev) -> ev.getEntity().getPersistentData().putLong(PRONTA, ev.getOriginal().getPersistentData().getLong(PRONTA)));
	}
	private static void mostra(Player j) { int f = (int) falta(j); if (f > 0) j.getCooldowns().addCooldown(ITEM.get(), f); }

	/** O vazio e o /kill matam assim mesmo, como com o Totem. */
	private static void quaseMorre(LivingDamageEvent ev) {
		if (!(ev.getEntity() instanceof Player j) || j.level().isClientSide || ev.getAmount() < j.getHealth() || ev.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return;
		if (falta(j) > 0 || !Acessorios.usa(j, ITEM.get())) return;
		ev.setCanceled(true);
		int espera = NumerosV3.branquiaEspera() * 20;
		j.setHealth((float) Math.max(1, j.getMaxHealth() * NumerosV3.branquiaCura()));
		j.clearFire();
		j.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 40, 4, false, false, true));       // 2 segundos para sair do perigo
		j.getPersistentData().putLong(PRONTA, j.level().getGameTime() + espera);
		if (espera > 0) j.getCooldowns().addCooldown(ITEM.get(), espera);
		j.displayClientMessage(Component.translatable("item.maismutantes.branquia.salvou").withStyle(ChatFormatting.LIGHT_PURPLE), true);
		Poderes.som(j, SoundEvents.AXOLOTL_SPLASH, 2, .7F);
		Poderes.som(j, SoundEvents.PLAYER_LEVELUP, 1, 1.4F);
		Poderes.particulas(j, ParticleTypes.HEART, j.position().add(0, 1.4, 0), 14, .6, .05);
		Poderes.particulas(j, ParticleTypes.SPLASH, j.position().add(0, 1, 0), 60, .5, .2);
	}

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica2", (NumerosV3.branquiaEspera() + 59) / 60).withStyle(ChatFormatting.GRAY));
		if (!Acessorios.temCurios()) linhas.add(Component.translatable("item.maismutantes.no_inventario").withStyle(ChatFormatting.DARK_GRAY));
	}
}
