package maismutantes;

import net.minecraftforge.common.ForgeConfigSpec;

/** Números do Ghast Mutante e do Tentáculo na configuração. A vida (150) e o dano do bicho ficam com os dos outros mutantes. */
public final class NumerosGhast {
	private NumerosGhast() { }

	/** Os valores de fábrica, em pontos de vida (2 = um coração), na dificuldade normal e antes da armadura. */
	public static final double GRANDE = 18, VOLTA = .5, VARREDURA = 16, APERTO = 6, RAJADA = 6, LEQUE = 12, PEQUENO = 5;

	private static ForgeConfigSpec.DoubleValue rebatida, rebateRajada, rebateLeque, solta, queda, bate, puxa, alcance,
		volta, varredura, empurrao, aperto, rajada, leque, danoPequeno, enfurece, pressa, pesoRajada, veloz;
	private static ForgeConfigSpec.IntValue pequenos, bolas, intervalo;

	static void monta(ForgeConfigSpec.Builder c) {
		c.comment("O dano da bola grande é o ghast_mutante_dano, junto com os dos outros mutantes. Os daqui são em pontos de vida (2 = um coração), antes da armadura.").push("ghast_mutante");
		rebatida = c.comment("Quanto da vida máxima do Ghast a bola de fogo grande rebatida tira (0.1 = 10%).").defineInRange("rebatida", .1, 0, 1);
		rebateRajada = c.comment("O mesmo, para cada bola da rajada e do leque.").defineInRange("rebatida_da_rajada", .03, 0, 1);
		rebateLeque = c.defineInRange("rebatida_do_leque", .05, 0, 1);
		volta = c.comment("Quanto do dano da bola grande leva quem está em volta dela.").defineInRange("dano_em_volta", VOLTA, 0D, 1D);
		varredura = c.defineInRange("dano_da_varredura", VARREDURA, 0D, 1000D);
		empurrao = c.comment("Força do empurrão da varredura.").defineInRange("empurrao_da_varredura", 1.8, 0D, 4D);
		aperto = c.comment("Dano de cada um dos três apertos do abraço.").defineInRange("dano_do_aperto", APERTO, 0D, 1000D);
		solta = c.comment("Dano no Ghast durante o abraço que o obriga a soltar o jogador.").defineInRange("dano_que_solta", 25D, 1D, 1000D);
		queda = c.comment("Maior dano que a queda logo depois do abraço pode causar. Ela nunca mata.").defineInRange("queda_maxima", 6D, 0D, 100D);
		rajada = c.comment("Rajada: dano de cada bola, quantas são e quantos ticks entre elas (20 = 1 segundo).").defineInRange("rajada_dano", RAJADA, 0D, 1000D);
		bolas = c.defineInRange("rajada_bolas", 6, 1, 12);
		intervalo = c.defineInRange("rajada_intervalo", 8, 3, 20);
		pesoRajada = c.comment("Quanto a rajada fica mais comum quando ele está furioso (1 = igual aos outros golpes de longe).").defineInRange("rajada_furioso", 2.5, 0D, 20D);
		leque = c.comment("Leque: dano de cada uma das três bolas. O mesmo jogador só é ferido por uma.").defineInRange("leque_dano", LEQUE, 0D, 1000D);
		veloz = c.comment("Velocidade das bolas da rajada e do leque, em blocos por tick (a grande anda 0.6).").defineInRange("velocidade_das_menores", .75, .2, 2);
		enfurece = c.comment("Abaixo de que parte da vida ele fica furioso, e quanto a espera entre os golpes encolhe (0.75 = 25% mais curta). Os avisos não mudam.").defineInRange("furioso_abaixo_de", .4, 0D, 1D);
		pressa = c.defineInRange("furioso_espera", .75, .1, 1);
		danoPequeno = c.comment("Dano da bola dos Ghasts pequenos.").defineInRange("dano_dos_pequenos", PEQUENO, 0D, 1000D);
		pequenos = c.comment("Quantos Ghasts pequenos podem estar vivos ao mesmo tempo. Ele chama só duas vezes na vida, até 3 de cada vez.").defineInRange("pequenos", 4, 0, 16);
		c.pop();
		c.push("tentaculo_de_ghast");
		bate = c.defineInRange("dano_batendo", 7D, 1D, 1000D);
		puxa = c.defineInRange("dano_puxando", 5D, 0D, 1000D);
		alcance = c.defineInRange("alcance", 24D, 4D, 48D);
		c.pop();
	}

	private static double le(ForgeConfigSpec.DoubleValue v) { return Mutagenico.CONFIG.isLoaded() ? v.get() : v.getDefault(); }
	private static int le(ForgeConfigSpec.IntValue v) { return Mutagenico.CONFIG.isLoaded() ? v.get() : v.getDefault(); }
	/** Parte da vida máxima que a bola deste golpe tira ao voltar. */
	public static double rebatida(GolpeGhast g) { return le(g == GolpeGhast.RAJADA ? rebateRajada : g == GolpeGhast.LEQUE ? rebateLeque : rebatida); }
	public static double emVolta() { return le(volta); }
	public static double varredura() { return le(varredura); }
	public static double empurrao() { return le(empurrao); }
	public static double aperto() { return le(aperto); }
	public static double rajada() { return le(rajada); }
	public static int bolas() { return le(bolas); }
	public static int intervalo() { return le(intervalo); }
	public static double pesoRajada() { return le(pesoRajada); }
	public static double leque() { return le(leque); }
	public static double veloz() { return le(veloz); }
	public static double enfurece() { return le(enfurece); }
	public static double pressa() { return le(pressa); }
	public static double danoPequeno() { return le(danoPequeno); }
	public static double solta() { return le(solta); }
	public static double queda() { return le(queda); }
	public static int pequenos() { return le(pequenos); }
	public static double bate() { return le(bate); }
	public static double puxa() { return le(puxa); }
	public static double alcance() { return le(alcance); }
}
