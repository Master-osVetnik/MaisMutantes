package maismutantes;

import java.util.List;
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
import net.minecraftforge.registries.RegistryObject;

/** Bucho de Afogado: um jato curto que machuca e atrasa quem estiver na frente. Não deixa poça. */
public class BuchoDeAfogado extends Item {
	public static RegistryObject<Item> ITEM;
	private BuchoDeAfogado() { super(new Properties().durability(120).rarity(Rarity.RARE)); }
	static void registrar() { ITEM = MaisMutantes.item("bucho_de_afogado", BuchoDeAfogado::new); }

	@Override public InteractionResultHolder<ItemStack> use(Level mundo, Player j, InteractionHand mao) {
		ItemStack pilha = j.getItemInHand(mao);
		if (!mundo.isClientSide) {
			Vec3 olhar = j.getLookAngle();
			Vomito.solta(j, j.getEyePosition().add(0, -.3, 0).add(olhar.scale(.4)), olhar.scale(.7).add(0, .12, 0), 9);
			Poderes.som(j, SoundEvents.BUCKET_EMPTY, 1.5F, .7F);
			Poderes.som(j, SoundEvents.SLIME_SQUISH, 1, .6F);
			if (NumerosZumbi.BUCHO_ESPERA.ticks() > 0) j.getCooldowns().addCooldown(this, NumerosZumbi.BUCHO_ESPERA.ticks());
			pilha.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
		}
		j.awardStat(Stats.ITEM_USED.get(this));
		return InteractionResultHolder.sidedSuccess(pilha, mundo.isClientSide);
	}
	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return b.is(Items.KELP); }
	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) { GosmaDeZumbi.dicas(this, linhas, null); }
}
