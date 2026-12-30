package maismutantes;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.registries.RegistryObject;

/** Faixa da Múmia: lança as faixas, que enrolam um bicho e o deixam parado. Chefes e mutantes não. */
public class FaixaDaMumia extends Item {
	public static RegistryObject<Item> ITEM;
	private FaixaDaMumia() { super(new Properties().durability(100).rarity(Rarity.RARE)); }
	static void registrar() { ITEM = MaisMutantes.item("faixa_da_mumia", FaixaDaMumia::new); }

	@Override public InteractionResultHolder<ItemStack> use(Level mundo, Player j, InteractionHand mao) {
		ItemStack pilha = j.getItemInHand(mao);
		if (!mundo.isClientSide) {
			FaixaVoando.lanca(j, j.getEyePosition().add(0, -.4, 0).add(j.getLookAngle().scale(.5)), j.getLookAngle(), NumerosZumbi.FAIXA_TEMPO.ticks());
			if (NumerosZumbi.FAIXA_ESPERA.ticks() > 0) j.getCooldowns().addCooldown(this, NumerosZumbi.FAIXA_ESPERA.ticks());
			pilha.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
		}
		j.awardStat(Stats.ITEM_USED.get(this));
		return InteractionResultHolder.sidedSuccess(pilha, mundo.isClientSide);
	}
	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return b.is(Items.STRING); }
	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) { GosmaDeZumbi.dicas(this, linhas, NumerosZumbi.FAIXA_TEMPO); }
}
