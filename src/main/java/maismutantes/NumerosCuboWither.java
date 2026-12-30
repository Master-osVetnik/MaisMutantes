package maismutantes;

import net.minecraftforge.common.ForgeConfigSpec;

/** Configuração do Cubo de Magma, do Esqueleto Wither e dos itens deles. A vida e o dano dos dois estão em Numeros, com os outros do Nether. */
public final class NumerosCuboWither {
	private NumerosCuboWither() { }

	private static ForgeConfigSpec.DoubleValue vidaMenor, danoMenor, danoCajado, cajadoNoEscudo;
	private static ForgeConfigSpec.IntValue esperaCajado, duraNucleo, esperaNucleo;
	static ForgeConfigSpec.BooleanValue evolui, quebra;

	static void monta(ForgeConfigSpec.Builder c) {
		c.comment("Cubo de Magma Mutante e Esqueleto Wither Mutante.").push("cubo_e_esqueleto_wither");
		vidaMenor = c.comment("Vida e dano de cada um dos 4 cubos menores.").defineInRange("cubo_menor_vida", 25D, 1D, 1024D);
		danoMenor = c.defineInRange("cubo_menor_dano", 5D, 0D, 1000D);
		evolui = c.comment("Com pouca vida, o Esqueleto Wither Mutante evolui para o Wither.").define("esqueleto_wither_evolui", true);
		quebra = c.comment("O Wither que nasce dessa evolução quebra blocos? Não muda os Withers invocados pelos jogadores.").define("wither_da_evolucao_quebra_blocos", false);
		c.pop();
		c.comment("Cajado do Esqueleto Wither e Núcleo de Magma. Esperas e duração em segundos.").push("cajado_e_nucleo");
		danoCajado = c.defineInRange("cajado_dano", 7D, 0D, 1000D);
		cajadoNoEscudo = c.comment("Quantas vezes mais dano a caveira do Cajado causa, no acerto direto, ao Wither com metade da vida ou menos (com o escudo que barra flechas). 1 desliga.").defineInRange("cajado_multiplicador_no_escudo_do_wither", 3D, 1D, 100D);
		esperaCajado = c.defineInRange("cajado_espera", 2, 0, 3600);
		duraNucleo = c.defineInRange("nucleo_duracao", 30, 1, 3600);
		esperaNucleo = c.comment("Contada a partir do momento em que o núcleo liga.").defineInRange("nucleo_espera", 120, 0, 36000);
		c.pop();
	}

	private static <T> T le(ForgeConfigSpec.ConfigValue<T> v) { return Mutagenico.CONFIG.isLoaded() ? v.get() : v.getDefault(); }
	static double vidaMenor() { return le(vidaMenor); }
	static double danoMenor() { return le(danoMenor); }
	static boolean evolui() { return le(evolui); }
	static boolean quebraBlocos() { return le(quebra); }
	public static double danoCajado() { return le(danoCajado); }
	public static double cajadoNoEscudo() { return le(cajadoNoEscudo); }
	public static int esperaCajado() { return le(esperaCajado); }
	public static int duraNucleo() { return le(duraNucleo); }
	public static int esperaNucleo() { return le(esperaNucleo); }
}
