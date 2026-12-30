package maismutantes;

import static org.junit.jupiter.api.Assertions.*;

import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

/** NETHER strider, NETHER blaze: regras do anel de fogo e da lava firme, só contas. */
class AnelLavaTest {
	private static AABB pessoa(double x, double y, double z) { return new AABB(x - .3, y, z - .3, x + .3, y + 1.8, z + .3); }

	/** O anel vem do sul para o norte de alguém em 0,0,0: pega quem está parado, passa por baixo de quem pulou e ao lado de quem saiu. */
	@Test void anel() {
		assertTrue(passa(0, 0), "parado");
		assertTrue(passa(1, 0), "um passo para o lado ainda pega");
		assertFalse(passa(0, 1), "pulando por dentro do anel");
		assertFalse(passa(4, 0), "fora do caminho");
	}
	private static boolean passa(double lado, double alto) {
		int t = 0;
		for (double z = -8; z < 4; z += ContasDoFogo.VELOC) if (ContasDoFogo.toca(pessoa(lado, alto, 0), new Vec3(0, .2, z), new Vec3(0, 0, 1), ContasDoFogo.raio(t++))) return true;
		return false;
	}

	@Test void firme() {
		assertTrue(SobreLava.firme(64.889, 64.889, false), "em cima");
		assertTrue(SobreLava.firme(64.444, 64.889, false), "a corrente um degrau acima");
		assertFalse(SobreLava.firme(64, 64.889, false), "ao lado e bem mais baixo: a lava não vira parede");
		assertFalse(SobreLava.firme(64.7, 64.889, true), "quem já está dentro não fica preso");
	}
}
