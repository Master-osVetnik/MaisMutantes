package maismutantes;

/** A curva de um salto, com a mesma conta que o jogo faz a cada tick. Não depende do jogo aberto: é provada em ArcoTest. */
final class Arco {
	private Arco() { }

	/** Impulsos possíveis, do salto mais alto (uns 5 blocos) ao rasante (meio bloco), para caber sob qualquer teto. */
	static final double[] IMPULSOS = {.95, .75, .55, .4, .28};

	static double velocidade(double impulso, int k) { double v = impulso; for (int i = 0; i < k; i++) v = (v - .08) * .98; return v; }
	/** Quanto subiu depois de k ticks. */
	static double altura(double impulso, int k) { double y = 0, v = impulso; for (int i = 0; i < k; i++) { y += v; v = (v - .08) * .98; } return y; }
	/** Em que tick está no ponto mais alto. */
	static int topo(double impulso) { int k = 0; while (velocidade(impulso, k) > 0) k++; return k; }
	/** Em que tick chega, já descendo, à altura dy; -1 se o salto não alcança essa altura. */
	static int ticks(double impulso, double dy) {
		int k = topo(impulso);
		if (altura(impulso, k) < dy) return -1;
		while (altura(impulso, k) > dy) k++;
		return k;
	}
}
