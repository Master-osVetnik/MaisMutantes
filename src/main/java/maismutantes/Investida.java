package maismutantes;

/** As regras da investida do Hoglin que são só conta, para poderem ser provadas sem abrir o jogo. */
final class Investida {
	private Investida() { }

	enum Fim { SEGUE, BATE, PARA }

	/** Blocos por tick. */
	static final double VELOCIDADE = .75;
	/** O rumo trava neste tick do aviso: daí em diante ele corre em linha reta, e dá para sair da frente. */
	static final int TRAVA = 42;
	/** A menor e a maior distância em que ele escolhe a investida. */
	static final double PERTO = 5, LONGE = 16;

	/** Corre até o lugar do alvo e mais 7 blocos, nunca mais que 24. */
	static int dura(double distancia) { return (int) Math.ceil(Math.min(24, Math.max(6, distancia) + 7) / VELOCIDADE); }

	/**
	 * O que acontece neste tick da corrida. avanco: quanto andou para a frente, de 0 a 1 (1 = tudo o que podia).
	 * De raspão na parede ele continua; de frente, bate. Se já acertou alguém, a parede só o para, sem deixá-lo tonto.
	 */
	static Fim julga(int t, int dura, double avanco, int presos, int noAr, boolean parede, boolean acertou, boolean beirada, boolean agua) {
		if (parede && avanco < .6) return acertou ? Fim.PARA : Fim.BATE;
		return agua || beirada || presos >= 3 || noAr > 12 || t >= dura ? Fim.PARA : Fim.SEGUE;
	}

	/** Espera até a próxima investida. Na segunda batida seguida na parede, a espera dobra: ele chega andando, e não entra em laço. */
	static int espera(boolean furioso, int batidas) { return (furioso ? 80 : 120) * (batidas >= 2 ? 2 : 1); }
}
