package maismutantes;

import static org.junit.jupiter.api.Assertions.*;

import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

/** O puxão do Tentáculo com o atrito e a gravidade do Minecraft 1.20.1, sem abrir o jogo. */
class PuxaoTest {
	private static final double CHAO = .6, GELO = .98;

	/** Um bicho ou item andando como no jogo. O piso fica em y = 0; na água, ela cobre tudo. */
	private static class Corpo {
		final boolean item, agua;
		final double atrito;
		Vec3 p, v = Vec3.ZERO;
		boolean noChao;
		Corpo(boolean item, boolean agua, double atrito, Vec3 p) { this.item = item; this.agua = agua; this.atrito = atrito; this.p = p; noChao = p.y <= 0; }

		private void move() {
			double y = p.y + v.y;
			noChao = y <= 0 && v.y < 0;
			p = new Vec3(p.x + v.x, Math.max(0, y), p.z + v.z);
			if (noChao) v = new Vec3(v.x, 0, v.z);
		}
		void tick() {
			if (item) {           // ItemEntity.tick
				v = agua ? new Vec3(v.x * .99, v.y + (v.y < .06 ? 5e-4 : 0), v.z * .99) : v.add(0, -.04, 0);
				move();
				double f = noChao ? atrito * .98 : .98;
				v = v.multiply(f, .98, f);
			} else {              // LivingEntity.travel
				double f = agua ? .8 : noChao ? atrito * .91 : .91;
				move();
				v = agua ? new Vec3(v.x * f, v.y * .8 - .08 / 16, v.z * f) : new Vec3(v.x * f, (v.y - .08) * .98, v.z * f);
			}
		}
	}

	/** A conta antiga, de um impulso só. Devolve a que distância à frente do jogador parou; negativo = passou dele. */
	private static double antigo(boolean item, double longe, double folga, int ticks) {
		Corpo c = new Corpo(item, false, CHAO, new Vec3(0, 0, longe));
		c.v = new Vec3(0, .28, -Math.min(2.4, (longe - folga) * .11 + .06));
		for (int i = 0; i < ticks; i++) c.tick();
		return c.p.z;
	}
	/** O bicho para onde o servidor de testes o viu (5,02). O item fazia o contrário: voava por cima do jogador e saía do piso da prova, que acaba 1,5 bloco atrás dele. */
	@Test void aFisicaRepeteODefeitoVisto() {
		System.out.println("PUXAO impulso antigo: bicho para a " + antigo(false, 9, 1.6, 25) + ", item a " + antigo(true, 8, 1, 30));
		assertEquals(5.02, antigo(false, 9, 1.6, 25), .02);
		assertTrue(antigo(true, 8, 1, 30) < -1.5);
	}

	/** Puxa até acabar, deixa sobrar um segundo parado e devolve onde ficou em relação ao jogador. "perto": a menor distância no caminho. */
	private static double[] puxa(Corpo c, Vec3 jogador, double folga, double cede) {
		double perto = 99;
		int t = 0;
		for (; t <= Puxao.LIMITE; t++) {
			Vec3 v = Puxao.passo(jogador.subtract(c.p), c.v, folga, cede, c.agua, false, t);
			c.v = v == null ? new Vec3(0, Math.min(0, c.v.y), 0) : v;
			if (v == null) break;
			c.tick();
			perto = Math.min(perto, jogador.subtract(c.p).horizontalDistance());
			assertTrue((c.p.z - jogador.z) > 0, "atravessou o jogador no tick " + t);
		}
		double chegou = jogador.y - c.p.y;
		for (int i = 0; i < 20; i++) { c.tick(); perto = Math.min(perto, jogador.subtract(c.p).horizontalDistance()); }
		return new double[] {jogador.subtract(c.p).horizontalDistance(), perto, t, chegou};
	}

	private static final Object[][] MEIOS = {{"chão", false, CHAO}, {"gelo", false, GELO}, {"água", true, CHAO}};

	@Test void bichoChegaAoAlcanceDaEspada() {
		for (Object[] m : MEIOS) for (double largura : new double[] {.4, .6, 1.4, 2}) for (double longe = 2.5; longe <= 48; longe += .5) for (double alto : new double[] {0, 4}) {
			double folga = Puxao.folga(.6, largura);
			if (longe <= folga) continue;
			double[] r = puxa(new Corpo(false, (boolean) m[1], (double) m[2], new Vec3(0, alto, longe)), Vec3.ZERO, folga, 1);
			String onde = m[0] + ", largura " + largura + ", de " + longe + ", altura " + alto + ": parou a " + r[0];
			// Do olho do jogador até a frente do bicho: a espada alcança 3
			assertTrue(r[0] - largura / 2 < 1.6, onde);
			assertTrue(r[1] > (.6 + largura) / 2 + .3, onde + ", chegou a encostar: " + r[1]);
			assertTrue(r[2] < Puxao.LIMITE, onde + ", acabou o tempo");
		}
	}

	@Test void itemChegaOndeSeApanha() {
		for (Object[] m : MEIOS) for (double longe = 1; longe <= 48; longe += .5) for (double alto : new double[] {0, 4}) {
			double[] r = puxa(new Corpo(true, (boolean) m[1], (double) m[2], new Vec3(0, alto, longe)), Vec3.ZERO, Puxao.FOLGA_ITEM, 1);
			assertTrue(r[0] < .3 + 1 + .125, m[0] + ", item de " + longe + " parou a " + r[0]);
			assertTrue(r[2] < Puxao.LIMITE, m[0] + ", item de " + longe + ": acabou o tempo");
		}
	}

	/** Jogador num lugar mais alto: chega à altura dele antes de o puxão acabar. */
	@Test void sobeAteOJogador() {
		for (boolean item : new boolean[] {false, true}) for (double alto = 1; alto <= 16; alto++) for (double longe = 3; longe * longe + alto * alto <= 24 * 24; longe += 3) {
			double[] r = puxa(new Corpo(item, false, CHAO, new Vec3(0, 0, longe)), new Vec3(0, alto, 0), item ? Puxao.FOLGA_ITEM : Puxao.folga(.6, .6), 1);
			assertTrue(r[3] < .7 && r[2] < Puxao.LIMITE, (item ? "item" : "bicho") + " de " + longe + " e " + alto + " acima: faltou subir " + r[3] + ", tick " + r[2]);
		}
	}

	/** Os mutantes têm 0,85 de resistência: vêm devagar, de propósito, mas vêm. */
	@Test void pesadoVemMenos() {
		double cede = 1 - .85 * .85, folga = Puxao.folga(.6, 1.7);
		double[] longe = puxa(new Corpo(false, false, CHAO, new Vec3(0, 0, 24)), Vec3.ZERO, folga, cede), perto = puxa(new Corpo(false, false, CHAO, new Vec3(0, 0, 8)), Vec3.ZERO, folga, cede);
		System.out.println("PUXAO pesado: de 24 para a " + longe[0] + ", de 8 para a " + perto[0]);
		assertTrue(longe[0] < 16 && longe[0] > 4, "de 24 parou a " + longe[0]);
		assertTrue(perto[0] < 3.2, "de 8 parou a " + perto[0]);
	}
}
