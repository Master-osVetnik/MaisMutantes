package maismutantes;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.registries.RegistryObject;

/**
 * Entrada única dos acessórios: "o jogador está usando este item?". Com o Curios, vale o que está no espaço de acessório;
 * sem ele, vale o que está no inventário. Vestir dois iguais não soma.
 */
public final class Acessorios {
	private Acessorios() { }

	public enum Onde { MAOS, COLAR, COSTAS, CINTO, AMULETO }

	/** Todos os acessórios, na ordem de registro. O espaço de cada um no Curios vem da etiqueta curios:hands, necklace, back, belt ou charm (arte/dados.py e arte/v3.py). */
	public static final Map<RegistryObject<Item>, Onde> TODOS = new LinkedHashMap<>();

	public static RegistryObject<Item> item(String id, Onde onde, Function<Item.Properties, Item> novo) {
		RegistryObject<Item> r = MaisMutantes.item(id, () -> novo.apply(new Item.Properties().stacksTo(1).rarity(Rarity.RARE)));
		TODOS.put(r, onde);
		return r;
	}

	private static Boolean curios;
	public static boolean temCurios() { return curios == null ? curios = ModList.get().isLoaded("curios") : curios; }

	/** A pilha em uso, para ler ou gravar dados nela, ou ItemStack.EMPTY. */
	public static ItemStack usado(LivingEntity e, Item i) {
		if (temCurios()) return AcessoriosCurios.usado(e, i);
		if (e instanceof Player j) for (int n = 0; n < j.getInventory().getContainerSize(); n++) if (j.getInventory().getItem(n).is(i)) return j.getInventory().getItem(n);
		return ItemStack.EMPTY;
	}
	public static boolean usa(LivingEntity e, Item i) { return e.isAlive() && !e.isSpectator() && !usado(e, i).isEmpty(); }

	/** Item comum com a descrição em duas linhas e o lembrete de onde se usa. */
	public static class Peca extends Item {
		public Peca(Properties p) { super(p); }
		@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
			for (String s : new String[] {".dica", ".dica2"}) linhas.add(Component.translatable(getDescriptionId() + s).withStyle(ChatFormatting.GRAY));
			if (!temCurios()) linhas.add(Component.translatable("item.maismutantes.no_inventario").withStyle(ChatFormatting.DARK_GRAY));
		}
	}
}
