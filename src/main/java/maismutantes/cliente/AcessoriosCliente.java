package maismutantes.cliente;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.BiFunction;
import maismutantes.Acessorios;
import maismutantes.HoglinZoglin;
import maismutantes.ItensCuboWither;
import maismutantes.ManoplaPodre;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.RegistryObject;

/** Como cada acessório aparece no corpo. Só com o Curios: sem ele o item fica no inventário e não se vê. */
public final class AcessoriosCliente {
	private AcessoriosCliente() { }

	/** Devolve a peça a desenhar neste quadro, já na pose certa. */
	public interface Visual extends BiFunction<LivingEntity, ItemStack, Vestido> { }
	static final Map<RegistryObject<Item>, Visual> VISUAIS = new LinkedHashMap<>();

	/** Uma linha por acessório. */
	private static void lista() {
		VISUAIS.put(ManoplaPodre.ITEM, (e, p) -> PorFora.manopla(e));
		VISUAIS.put(HoglinZoglin.OSSO, (e, p) -> PorFora.colar(e));
		VISUAIS.put(ItensCuboWither.NUCLEO, (e, p) -> PorFora.cinto(e));
	}

	static void ligar() {
		if (!Acessorios.temCurios()) return;
		lista();
		DesenhoCurios.registrar();
	}
}
