package maismutantes;

import net.minecraftforge.common.ForgeConfigSpec;

/** Números do Axolote e do Morcego Mutantes, da Brânquia e do Sonar na configuração. */
public final class NumerosV3 {
	private NumerosV3() { }

	private static ForgeConfigSpec.DoubleValue vidaAxolote, danoAxolote, fingeAbaixo, fingeCura, vidaMorcego, danoMorcego, mergulho, branquiaCura, sonarAlcance;
	private static ForgeConfigSpec.IntValue fingeDura, fingeEspera, branquiaDias, mergulhoEspera, branquiaEspera, sonarDura, sonarEspera;

	static void monta(ForgeConfigSpec.Builder c) {
		c.comment("Axolote Mutante. Vida e dano em pontos (2 = um coração).").push("axolote_mutante");
		vidaAxolote = c.defineInRange("vida", Especie.AXOLOTE.vida, 1D, 1024D);
		danoAxolote = c.defineInRange("dano", Especie.AXOLOTE.dano, 0D, 1000D);
		fingeAbaixo = c.comment("Abaixo de que parte da vida ele se finge de morto (0.35 = 35%).").defineInRange("finge_abaixo_de", .35, 0D, 1D);
		fingeDura = c.comment("Segundos fingindo de morto.").defineInRange("finge_segundos", 10, 1, 60);
		fingeCura = c.comment("Parte da vida que recupera enquanto finge (0.5 = metade).").defineInRange("finge_cura", .5, 0D, 1D);
		fingeEspera = c.comment("Segundos até poder fingir de novo.").defineInRange("finge_espera", 90, 0, 3600);
		branquiaDias = c.comment("Dias do jogo entre uma Brânquia dada de presente e a seguinte.").defineInRange("dias_da_branquia", 3, 0, 100);
		c.pop();
		c.comment("Morcego Mutante.").push("morcego_mutante");
		vidaMorcego = c.defineInRange("vida", Especie.MORCEGO.vida, 1D, 1024D);
		danoMorcego = c.comment("Dano da patada.").defineInRange("dano", Especie.MORCEGO.dano, 0D, 1000D);
		mergulho = c.defineInRange("dano_do_mergulho", 14D, 0D, 1000D);
		mergulhoEspera = c.comment("Segundos entre um mergulho e outro; cai pela metade com menos de meia vida.").defineInRange("mergulho_espera", 6, 1, 60);
		c.pop();
		c.push("branquia");
		branquiaCura = c.comment("Com que parte da vida o jogador fica (1.0 = cheia).").defineInRange("cura", 1D, .05, 1D);
		branquiaEspera = c.comment("Segundos até funcionar de novo.").defineInRange("espera", 600, 0, 36000);
		c.pop();
		c.push("sonar");
		sonarAlcance = c.comment("Alcance em blocos.").defineInRange("alcance", 32D, 4D, 64D);
		sonarDura = c.comment("Segundos em que os bichos ficam à mostra.").defineInRange("segundos", 8, 1, 60);
		sonarEspera = c.comment("Segundos até poder usar de novo, contados do uso.").defineInRange("espera", 30, 0, 3600);
		c.pop();
	}

	private static double le(ForgeConfigSpec.DoubleValue v) { return Mutagenico.CONFIG.isLoaded() ? v.get() : v.getDefault(); }
	private static int le(ForgeConfigSpec.IntValue v) { return Mutagenico.CONFIG.isLoaded() ? v.get() : v.getDefault(); }
	static double vida(Especie e) { return le(e == Especie.AXOLOTE ? vidaAxolote : vidaMorcego); }
	static double dano(Especie e) { return le(e == Especie.AXOLOTE ? danoAxolote : danoMorcego); }
	public static double fingeAbaixo() { return le(fingeAbaixo); }
	public static int fingeDura() { return le(fingeDura); }
	public static double fingeCura() { return le(fingeCura); }
	public static int fingeEspera() { return le(fingeEspera); }
	public static int branquiaDias() { return le(branquiaDias); }
	public static double mergulho() { return le(mergulho); }
	public static int mergulhoEspera() { return le(mergulhoEspera); }
	public static double branquiaCura() { return le(branquiaCura); }
	public static int branquiaEspera() { return le(branquiaEspera); }
	public static double sonarAlcance() { return le(sonarAlcance); }
	public static int sonarDura() { return le(sonarDura); }
	public static int sonarEspera() { return le(sonarEspera); }
}
