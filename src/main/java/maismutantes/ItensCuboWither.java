package maismutantes;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.RegistryObject;

/** Registros do Cubo de Magma e do Esqueleto Wither: os dois itens e a caveira. */
public final class ItensCuboWither {
	private ItensCuboWither() { }

	public static final RegistryObject<Item> NUCLEO = Acessorios.item("nucleo_de_magma", Acessorios.Onde.CINTO, NucleoDeMagma::new);
	public static final RegistryObject<Item> CAJADO = MaisMutantes.item("cajado_esqueleto_wither", Cajado::new);
	public static final RegistryObject<EntityType<Caveira>> CAVEIRA = MaisMutantes.TIPOS.register("caveira", () -> EntityType.Builder.<Caveira>of(Caveira::new, MobCategory.MISC)
		.sized(.35F, .35F).fireImmune().clientTrackingRange(5).updateInterval(10).build("caveira"));

	/** Chama a classe, para os registros acima acontecerem na hora certa. */
	static void iniciar() { }
	static void ligar() { NucleoDeMagma.ligar(); WitherDaEvolucao.ligar(); }
}
