package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import java.util.List;
import java.util.Map;
import maismutantes.Golpe;
import org.junit.jupiter.api.Test;

/** Formas e golpes do Nether, sem abrir o Minecraft. */
class NetherTest {
	private static final Map<String, List<Golpe>> GOLPES = Map.of(
		"barbaro_meia_lua", List.of(Golpe.MEIA_LUA), "barbaro_martelao", List.of(Golpe.MARTELAO), "barbaro_duplo_gancho", List.of(Golpe.GANCHO, Golpe.DUPLO),
		"piglin_facao", List.of(Golpe.FACAO, Golpe.SALTO, Golpe.POUSO), "piglin_presa", List.of(Golpe.PRESA), "piglin_zumbi", List.of(Golpe.ESPADA, Golpe.BRACAO));

	@Test void golpesContinuos() {
		GOLPES.forEach((nome, golpes) -> {
			Forma f = new Forma(nome, (t, x, y) -> x + y == 15);
			assertFalse(f.tintas.isEmpty());
			ModeloNether m = new ModeloNether(f);
			for (Golpe g : golpes) {
				float[] antes = null;
				for (float t = 0; t <= g.fim; t += .5F) {
					m.anima(0, 0, 20 + t, 0, 0, g, t, false);
					float[] p = new float[f.pecas.size() * 3];
					int i = 0;
					for (var q : f.pecas.values()) for (float v : new float[] {q.parte.xRot, q.parte.yRot, q.parte.zRot}) { assertTrue(Float.isFinite(v), nome + " " + g); p[i++] = v; }
					if (antes != null) for (i = 0; i < p.length; i++) {
						double d = Math.abs(Math.IEEEremainder(p[i] - antes[i], 2 * Math.PI));
						assertTrue(d < 1.6, nome + " " + g + " pula " + d + " no tique " + t);
					}
					antes = p;
				}
			}
			for (float t = 0; t < 40; t++) m.anima(t, 1, t, 20, 10, Golpe.NENHUM, 0, true);
		});
	}

	@Test void manopla() { Forma f = Forma.vestida("manopla_podre"); assertEquals("manopla_podre.png", f.pele); assertEquals(1, f.tintas.size()); }
}
