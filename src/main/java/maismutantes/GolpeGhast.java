package maismutantes;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Os golpes do Ghast Mutante e os tempos deles, em ticks (20 = 1 segundo). O servidor fere e o desenho se move por estes mesmos números. */
public enum GolpeGhast {
	NENHUM(0), FOGO(52), VARRE(60), ABRACO(147), CHAMA(50),
	/** Os braços voltam ao repouso: abraço que não pegou ninguém ou foi interrompido. */
	ERROU(18),
	/** Várias bolas seguidas. O fim de verdade depende da configuração; ver fimDaRajada. */
	RAJADA(84),
	/** Três bolas de uma vez, uma de cada brasa. */
	LEQUE(54);

	public final int fim;
	GolpeGhast(int fim) { this.fim = fim; }

	// ---- bola de fogo: aviso até o 24; com pouca vida, solta uma segunda
	public static final int ATIRA = 24, ATIRA_DE_NOVO = 38, CHAMOU = 26;

	// ---- rajada: incha por 1,5 segundo, a boca abre e fecha cada vez mais depressa; depois fica aberta e cospe
	public static final int RAJADA_DE = 30;
	public static int fimDaRajada(int bolas, int intervalo) { return RAJADA_DE + (bolas - 1) * intervalo + 14; }
	public static boolean bocaAberta(float t) { return t >= RAJADA_DE - 3 || (t < 18 ? t % 6 : t % 4) >= (t < 18 ? 3 : 2); }

	// ---- leque: três tentáculos sobem, com uma brasa crescendo na ponta de cada um
	public static final int ERGUE = 16, LANCA = 30;
	/** Onde ficam as pontas erguidas, em blocos a partir da base da cabeça: esquerda, cima e frente. A do meio vem primeiro. */
	public static final Vec3[] BRASAS = {new Vec3(0, 1.6, 7.2), new Vec3(8.8, 7.4, 2.7), new Vec3(-8.8, 7.4, 2.7)};
	/** A que distância do jogador passam as bolas dos lados: o vão tem mais de 3 blocos livres. */
	public static final double VAO = 4.5;
	/** Para onde vai cada bola: no jogador, à esquerda e à direita do Ghast. "esquerda" é o lado esquerdo dele, na horizontal. */
	public static Vec3 pontaria(int i, Vec3 alvo, Vec3 esquerda) { return i == 0 ? alvo : alvo.add(esquerda.scale(i == 1 ? VAO : -VAO)); }

	/** O golpe de longe: sorteio que nunca dá o mesmo três vezes seguidas. "pesoDaRajada": 1 = tão comum quanto os outros. "sorte": de 0 a 1. */
	public static GolpeGhast deLonge(GolpeGhast ultimo, int seguidos, double pesoDaRajada, double sorte) {
		GolpeGhast[] g = {FOGO, LEQUE, RAJADA};
		double[] p = {1, 1, pesoDaRajada};
		double soma = 0;
		for (int i = 0; i < 3; i++) { if (g[i] == ultimo && seguidos >= 2) p[i] = 0; soma += p[i]; }
		sorte *= soma;
		for (int i = 0; i < 3; i++) if (p[i] > 0 && (sorte -= p[i]) < 0) return g[i];
		return ultimo == FOGO ? LEQUE : FOGO;
	}

	// ---- varredura: os braços vão para a direita (aviso), param, e varrem até a esquerda
	public static final int VARRE_DE = 26, VARRE_ATE = 38;
	public static final float ABERTURA = 80;
	/** Para onde os braços compridos apontam, em graus: positivo = direita do Ghast. */
	public static float varrida(float t) {
		if (t < 18) return ABERTURA * suave(t / 18);
		if (t < VARRE_DE) return ABERTURA;
		if (t < VARRE_ATE) return ABERTURA - 2 * ABERTURA * (t - VARRE_DE) / (VARRE_ATE - VARRE_DE);
		return -ABERTURA * (1 - suave((t - VARRE_ATE) / (VARRE.fim - VARRE_ATE)));
	}

	// ---- abraço: a animação aprovada tem 105 quadros de 70 ms, ou 1,4 tick
	public static final float QUADRO = 1.4F;
	/** Quadros: braços fechando (23), preso (35), erguido (49), três apertos, solto (73). */
	public static final int FECHA = tick(23), PRENDE = tick(35), ERGUIDO = tick(49), SOLTA = tick(73);
	public static final int[] APERTOS = {tick(52), tick(60), tick(68)};
	private static int tick(int quadro) { return Math.round(quadro * QUADRO); }

	/** Pés de quem está preso, quadro a quadro do 35 ao 73, em blocos a partir da base da cabeça: para cima e para a frente. */
	private static final float[] CIMA = {-11.454F, -11.082F, -10.509F, -9.775F, -8.920F, -7.982F, -7.001F, -6.018F, -5.072F, -4.204F, -3.454F, -2.863F, -2.472F, -2.323F, -2.318F, -2.327F, -2.334F, -2.328F, -2.304F, -2.267F, -2.229F, -2.204F, -2.199F, -2.208F, -2.216F, -2.211F, -2.189F, -2.154F, -2.119F, -2.097F, -2.096F, -2.108F, -2.120F, -2.119F, -2.102F, -2.072F, -2.042F, -2.026F, -0.228F},
		FRENTE = {7.393F, 7.480F, 7.603F, 7.720F, 7.769F, 7.679F, 7.397F, 6.911F, 6.264F, 5.541F, 4.845F, 4.270F, 3.889F, 3.752F, 3.725F, 3.661F, 3.597F, 3.571F, 3.597F, 3.661F, 3.725F, 3.752F, 3.725F, 3.661F, 3.597F, 3.571F, 3.597F, 3.661F, 3.725F, 3.752F, 3.725F, 3.661F, 3.597F, 3.571F, 3.597F, 3.661F, 3.725F, 3.752F, 3.891F};
	/** Onde os braços pegam: 7,4 blocos à frente e 11,5 abaixo da cabeça. */
	public static final double PEGA_FRENTE = FRENTE[0], PEGA_ABAIXO = -CIMA[0];

	private static float entre(float[] v, float t) {
		float q = Mth.clamp(t / QUADRO - 35, 0, v.length - 1);
		int i = Math.min((int) q, v.length - 2);
		return Mth.lerp(q - i, v[i], v[i + 1]);
	}
	public static float presoCima(float t) { return entre(CIMA, t); }
	public static float presoFrente(float t) { return entre(FRENTE, t); }
	/** Quanto do lugar em que o jogador estava ainda conta: 1 ao ser pego, 0 quando chega ao abraço. Assim ele nunca dá um pulo. */
	public static float sobra(float t) { return 1 - suave((t - PRENDE) / (ERGUIDO - PRENDE)); }

	public static float suave(float u) { u = Mth.clamp(u, 0, 1); return u * u * (3 - 2 * u); }
}
