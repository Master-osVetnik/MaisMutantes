package maismutantes;

/**
 * Os golpes dos mutantes do Nether, em ticks (20 = 1 segundo). Do 0 até o primeiro acerto é o aviso: a arma sobe e fica no alto.
 * O desenho (cliente) usa os mesmos números, por isso a arma desce exatamente no momento em que o golpe acerta.
 */
public enum Golpe {
	NENHUM(0),
	MEIA_LUA(46, 14, 25, 36),       // três cortes em sequência
	MARTELAO(52, 26),               // pancada lenta que joga longe
	GANCHO(48, 16, 32),             // puxa, e depois o Duplo desce
	DUPLO(32, 15),
	FACAO(30, 15),
	SALTO(70, 14),                  // no 14 ele pula; o golpe acerta na queda, e começa o POUSO
	POUSO(14),
	PRESA(42, 10, 21, 32),          // três cortes rápidos
	ESPADA(28, 12),
	BRACAO(44, 22);

	/** Duração total e o momento de cada acerto. */
	public final int fim;
	public final int[] acertos;
	Golpe(int fim, int... acertos) { this.fim = fim; this.acertos = acertos; }
	/** Golpe forte: avisa também com partículas no chão. */
	public boolean forte() { return this == MARTELAO || this == BRACAO || this == SALTO || this == GANCHO; }
}
