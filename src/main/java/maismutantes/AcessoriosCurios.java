package maismutantes;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.SlotResult;
import top.theillusivec4.curios.api.type.capability.ICurioItem;

/** Só é carregada quando o Curios está instalado. */
final class AcessoriosCurios {
	private AcessoriosCurios() { }

	static ItemStack usado(LivingEntity e, Item i) { return CuriosApi.getCuriosInventory(e).resolve().flatMap(h -> h.findFirstCurio(i)).map(SlotResult::stack).orElse(ItemStack.EMPTY); }

	/** Botão direito com o item na mão já o veste. */
	static void registrar() {
		ICurioItem c = new ICurioItem() { @Override public boolean canEquipFromUse(SlotContext s, ItemStack p) { return true; } };
		Acessorios.TODOS.keySet().forEach(i -> CuriosApi.registerCurio(i.get(), c));
	}
}
