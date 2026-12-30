package maismutantes;

import java.util.List;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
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
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

/** Cajado do Esqueleto Wither: botão direito atira uma caveira, em qualquer das mãos. */
public class Cajado extends Item {
	Cajado() { super(new Properties().durability(400).rarity(Rarity.RARE).fireResistant()); }

	@Override public InteractionResultHolder<ItemStack> use(Level mundo, Player j, InteractionHand mao) {
		ItemStack pilha = j.getItemInHand(mao);
		if (!mundo.isClientSide) {
			Vec3 olhar = j.getLookAngle();
			mundo.addFreshEntity(new Caveira(mundo, j, j.getEyePosition().add(olhar.scale(.4)).add(0, -.15, 0), olhar, (float) NumerosCuboWither.danoCajado()));
			Poderes.som(j, SoundEvents.WITHER_SHOOT, .7F, 1);
			j.getCooldowns().addCooldown(this, NumerosCuboWither.esperaCajado() * 20);
			pilha.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
		}
		j.awardStat(Stats.ITEM_USED.get(this));
		return InteractionResultHolder.sidedSuccess(pilha, mundo.isClientSide);
	}

	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return b.is(Items.BONE_BLOCK); }
	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica2").withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica3").withStyle(ChatFormatting.GRAY));
	}

	/** No inventário, na mão e no chão aparece o próprio modelo 3D. Só é chamado no computador de quem joga. */
	@Override public void initializeClient(Consumer<IClientItemExtensions> c) {
		c.accept(new IClientItemExtensions() {
			@Override public BlockEntityWithoutLevelRenderer getCustomRenderer() { return maismutantes.cliente.DesenhistaCajado.unico(); }
		});
	}
}
