package maismutantes;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;

/**
 * Núcleo de Magma, acessório do cinto. Ao primeiro dano de fogo ou lava ele liga sozinho, sem deixar passar nem esse dano:
 * 30 segundos de Resistência ao Fogo (a do jogo: aparece no canto da tela e deixa ver dentro da lava). Volta a valer 2 minutos depois de ligar.
 */
public class NucleoDeMagma extends Acessorios.Peca {
	/** Hora do mundo em que volta a funcionar, guardada no jogador: trocar de núcleo ou sair do mundo não zera a espera. */
	private static final String PRONTO = MaisMutantes.ID + ":nucleo_pronto";

	NucleoDeMagma(Properties p) { super(p.fireResistant()); }

	static boolean usando(Player j) { return Acessorios.usa(j, ItensCuboWither.NUCLEO.get()); }

	/** Ticks até poder ligar de novo. */
	static long falta(Player j) {
		long f = j.getPersistentData().getLong(PRONTO) - j.level().getGameTime();
		return f > NumerosCuboWither.esperaNucleo() * 20L ? 0 : Math.max(0, f);      // maior que a espera: o relógio do mundo foi trocado
	}

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener(NucleoDeMagma::queima);
		b.addListener((PlayerEvent.PlayerLoggedInEvent ev) -> mostra(ev.getEntity()));
		b.addListener((PlayerEvent.Clone ev) -> {        // voltar do End não é morrer
			if (!ev.isWasDeath()) ev.getEntity().getPersistentData().putLong(PRONTO, ev.getOriginal().getPersistentData().getLong(PRONTO));
		});
	}
	/** O jogo esquece as esperas de quem sai do mundo; a nossa volta a aparecer no ícone. */
	private static void mostra(Player j) { int f = (int) falta(j); if (f > 0) j.getCooldowns().addCooldown(ItensCuboWither.NUCLEO.get(), f); }

	private static void queima(LivingAttackEvent ev) {
		if (!(ev.getEntity() instanceof Player j) || j.level().isClientSide || !ev.getSource().is(DamageTypeTags.IS_FIRE)) return;
		// Pisar no bloco de magma dói pouco e se resolve agachando: não vale gastar o núcleo
		if (ev.getSource().is(DamageTypes.HOT_FLOOR) || !j.isAlive() || j.isCreative() || j.isSpectator() || j.hasEffect(MobEffects.FIRE_RESISTANCE) || falta(j) > 0 || !usando(j)) return;
		ev.setCanceled(true);
		liga(j);
	}

	private static void liga(Player j) {
		int espera = NumerosCuboWither.esperaNucleo() * 20;
		j.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, NumerosCuboWither.duraNucleo() * 20, 0, false, false, true));
		j.clearFire();
		j.getPersistentData().putLong(PRONTO, j.level().getGameTime() + espera);
		if (espera > 0) j.getCooldowns().addCooldown(ItensCuboWither.NUCLEO.get(), espera);
		j.displayClientMessage(Component.translatable("item.maismutantes.nucleo_de_magma.ligou", NumerosCuboWither.duraNucleo()).withStyle(ChatFormatting.GOLD), true);
		Poderes.som(j, SoundEvents.FIRE_EXTINGUISH, 1, .7F);
		Poderes.som(j, SoundEvents.MAGMA_CUBE_SQUISH, 1.2F, .7F);
		Poderes.particulas(j, ParticleTypes.LAVA, j.position().add(0, 1, 0), 10, .4, 0);
	}

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica", NumerosCuboWither.duraNucleo()).withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica2", NumerosCuboWither.esperaNucleo()).withStyle(ChatFormatting.GRAY));
		if (!Acessorios.temCurios()) linhas.add(Component.translatable("item.maismutantes.no_inventario").withStyle(ChatFormatting.DARK_GRAY));
	}
}
