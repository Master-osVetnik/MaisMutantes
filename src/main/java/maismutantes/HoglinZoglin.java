package maismutantes;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.registries.RegistryObject;

/** Registro, configuração e ligação do Hoglin, do Zoglin e dos itens deles, para os arquivos comuns só terem uma linha cada. */
public final class HoglinZoglin {
	private HoglinZoglin() { }

	public static RegistryObject<Item> ELMO, OSSO;
	private static ForgeConfigSpec.DoubleValue elmo, osso, rastro;

	static void registrar() {
		ELMO = MaisMutantes.item("elmo_de_presas", ElmoDePresas::new);
		OSSO = Acessorios.item("osso_furioso", Acessorios.Onde.COLAR, p -> new Acessorios.Peca(p.fireResistant()));
	}
	static void ligar() { ElmoDePresas.ligar(); OssoFurioso.ligar(); }

	public static boolean meu(Especie e) { return e == Especie.HOGLIN || e == Especie.ZOGLIN; }
	static EntityType.EntityFactory<Mutante> fabrica(Especie e) { return e == Especie.HOGLIN ? MutanteHoglin::new : MutanteZoglin::new; }

	static void monta(ForgeConfigSpec.Builder c) {
		c.comment("Hoglin e Zoglin mutantes: rastro e itens.").push("hoglin_e_zoglin");
		rastro = c.comment("Dano do rastro de fogo azul do Zoglin, no máximo uma vez por segundo (2 = um coração).").defineInRange("rastro_dano", 3D, 0D, 1000D);
		elmo = c.comment("Dano do Elmo de Presas em quem é jogado para o alto.").defineInRange("elmo_dano", 4D, 0D, 1000D);
		osso = c.comment("O máximo que o Osso Furioso soma, como parte do dano da arma (0.5 = 50%).").defineInRange("osso_maximo", .5, 0D, 10D);
		c.pop();
	}
	private static double le(ForgeConfigSpec.DoubleValue v) { return Mutagenico.CONFIG.isLoaded() ? v.get() : v.getDefault(); }
	static double rastro() { return le(rastro); }
	static double elmo() { return le(elmo); }
	static double osso() { return le(osso); }
}
