package maismutantes;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

/** A conta do salto do Cubo de Magma, sem abrir o jogo. */
class ArcoTest {
	@Test void curva() {
		double antes = 99;
		for (double i : Arco.IMPULSOS) {
			int topo = Arco.topo(i), n = Arco.ticks(i, 0);
			double alto = Arco.altura(i, topo);
			assertTrue(alto < antes, "do mais alto ao mais baixo");
			antes = alto;
			for (int k = 1; k <= n; k++) assertTrue(Arco.altura(i, k) <= alto + 1e-9);
			assertTrue(n > topo && n < 40 && Arco.altura(i, n) <= 0 && Arco.altura(i, n - 1) > 0, "volta ao chão em " + n);
			double soma = 0;
			for (int k = 0; k < topo; k++) soma += Arco.velocidade(i, k);
			assertEquals(alto, soma, 1e-9);
			System.out.printf("impulso %.2f: sobe %.2f blocos, %d ticks no ar%n", i, alto, n);
		}
		assertTrue(Arco.altura(.95, Arco.topo(.95)) > 4 && antes < .7, "vai de mais de 4 blocos a menos de 1");
		assertEquals(-1, Arco.ticks(.28, 2), "não alcança 2 blocos acima");
		assertTrue(Arco.ticks(.95, -5) > Arco.ticks(.95, 0) && Arco.ticks(.95, 3) < Arco.ticks(.95, 0));
	}
}
