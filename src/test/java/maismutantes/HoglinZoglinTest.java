package maismutantes;

import static org.junit.jupiter.api.Assertions.*;

import maismutantes.Investida.Fim;
import org.junit.jupiter.api.Test;

/** Contas da investida e dos bônus, sem abrir o jogo. */
class HoglinZoglinTest {
	@Test void investida() {
		assertEquals(Fim.SEGUE, Investida.julga(5, 20, 1, 0, 0, false, false, false, false));
		assertEquals(Fim.BATE, Investida.julga(5, 20, 0, 1, 0, true, false, false, false));
		assertEquals(Fim.PARA, Investida.julga(5, 20, 0, 1, 0, true, true, false, false), "quem já acertou não fica tonto");
		assertEquals(Fim.SEGUE, Investida.julga(5, 20, .8, 0, 0, true, false, false, false), "raspão");
		assertEquals(Fim.PARA, Investida.julga(5, 20, .1, 3, 0, false, false, false, false), "teia");
		assertEquals(Fim.PARA, Investida.julga(5, 20, 1, 0, 0, false, false, true, false), "beirada");
		for (double d = 0; d < 40; d++) {
			int n = Investida.dura(d);
			assertTrue(n * Investida.VELOCIDADE <= 25 && n > 10);
			assertNotEquals(Fim.SEGUE, Investida.julga(n, n, 1, 0, 0, false, false, false, false), "tem de acabar");
		}
		assertTrue(Investida.espera(false, 2) > Investida.espera(false, 1) && Investida.TRAVA < Besta.Estado.AVISO.dura);
	}

	@Test void bonus() {
		assertEquals(0, OssoFurioso.furia(1, .5), 1e-9);
		assertEquals(.25, OssoFurioso.furia(.6, .5), 1e-9);
		assertEquals(.5, OssoFurioso.furia(.2, .5), 1e-9);
		assertEquals(.5, OssoFurioso.furia(.01, .5), 1e-9);
	}
}
