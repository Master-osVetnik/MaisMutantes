package maismutantes;

import static org.junit.jupiter.api.Assertions.*;

import java.util.Random;
import net.minecraft.world.damagesource.CombatRules;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

/** Contas da rajada, do leque e do dano, sem abrir o jogo. */
class GolpesDoGhastTest {
	private static final int BOLAS = 6, INTERVALO = 8;
	private static final double VELOZ = .75;

	@Test void nuncaTresVezesSeguidas() {
		Random r = new Random(4);
		for (double peso : new double[] {1, 2.5}) {
			GolpeGhast ultimo = GolpeGhast.NENHUM;
			int seguidos = 0, total = 60000;
			int[] n = new int[GolpeGhast.values().length];
			for (int i = 0; i < total; i++) {
				GolpeGhast g = GolpeGhast.deLonge(ultimo, seguidos, peso, r.nextDouble());
				seguidos = g == ultimo ? seguidos + 1 : 1;
				ultimo = g;
				assertTrue(seguidos <= 2);
				n[g.ordinal()]++;
			}
			double fogo = n[GolpeGhast.FOGO.ordinal()] / (double) total, leque = n[GolpeGhast.LEQUE.ordinal()] / (double) total, rajada = n[GolpeGhast.RAJADA.ordinal()] / (double) total;
			System.out.printf("GOLPES peso %.1f: grande %.0f%%, leque %.0f%%, rajada %.0f%%%n", peso, fogo * 100, leque * 100, rajada * 100);
			assertEquals(1, fogo + leque + rajada, 1e-9);
			if (peso == 1) assertEquals(1 / 3., rajada, .02); else assertTrue(rajada > .42);
		}
	}

	/** Quantas bolas da rajada acertam quem anda de lado a esta velocidade, com o Ghast no posto dele (16 acima). */
	private static int acertos(double longe, double anda) {
		Vec3 boca = new Vec3(0, 17.7, 4.4);
		int n = 0;
		for (int i = 0; i < BOLAS; i++) {
			int sai = i * INTERVALO;
			Vec3 mira = new Vec3(sai * anda, .9, longe), passo = mira.subtract(boca).normalize().scale(VELOZ);
			for (int t = 1; t < 80; t++) {
				Vec3 b = boca.add(passo.scale(t)), j = new Vec3((sai + t) * anda, .9, longe);
				if (b.y < 0) break;
				if (Math.abs(b.x - j.x) < .8 && Math.abs(b.y - j.y) < 1.4 && Math.abs(b.z - j.z) < .8) { n++; break; }
			}
		}
		return n;
	}
	@Test void quemCorreDeLadoEscapa() {
		for (double longe : new double[] {8, 12, 19, 30, 45}) {
			assertEquals(BOLAS, acertos(longe, 0), "parado, a " + longe);
			assertTrue(acertos(longe, .216) <= 2, "andando, a " + longe + ": " + acertos(longe, .216));
			assertEquals(0, acertos(longe, .28), "correndo, a " + longe);
		}
	}

	/** Em todo o alcance, as bolas dos lados passam longe do jogador e de quem está no meio do vão. */
	@Test void lequeTemVao() {
		for (double longe = 7; longe <= 46; longe += 1.5) for (double alto : new double[] {4, 11.5, 16}) {
			Vec3 alvo = new Vec3(0, .9 - alto, longe), esquerda = new Vec3(1, 0, 0);
			for (int i = 1; i < 3; i++) {
				Vec3 de = GolpeGhast.BRASAS[i], rumo = GolpeGhast.pontaria(i, alvo, esquerda).subtract(de).normalize();
				double perto = 99;
				for (double s = 0; s < 80; s += .1) { Vec3 b = de.add(rumo.scale(s)); if (Math.abs(b.y - alvo.y) < 1.4) perto = Math.min(perto, Math.abs(b.x)); }
				assertTrue(perto - .5 - .3 > 3, "de " + longe + ", " + alto + " acima: passa a " + perto);
			}
		}
	}

	/** A tabela do CONSERTO.md, pela conta de armadura do próprio Minecraft. */
	@Test void tabelaDeDano() {
		Object[][] golpes = {{"Bola grande, em cheio", NumerosGhast.GRANDE, 1}, {"Bola grande, em volta", NumerosGhast.GRANDE * NumerosGhast.VOLTA, 1}, {"Varredura", NumerosGhast.VARREDURA, 1},
			{"Abraço, os três apertos", NumerosGhast.APERTO, 3}, {"Rajada, uma bola", NumerosGhast.RAJADA, 1}, {"Rajada, as seis", NumerosGhast.RAJADA, BOLAS}, {"Leque (só uma conta)", NumerosGhast.LEQUE, 1}, {"Bola dos pequenos", NumerosGhast.PEQUENO, 1}};
		float[][] armaduras = {{0, 0}, {15, 0}, {20, 8}, {20, 12}};       // nada, ferro, diamante, netherite
		for (double dificuldade : new double[] {1, 1.5}) for (Object[] g : golpes) {
			StringBuilder s = new StringBuilder("TABELA " + (dificuldade == 1 ? "normal" : "difícil") + " | " + g[0]);
			for (float[] a : armaduras) s.append(String.format(java.util.Locale.ROOT, " | %.1f", CombatRules.getDamageAfterAbsorb((float) ((double) g[1] * dificuldade), a[0], a[1]) * (int) g[2]));
			System.out.println(s);
		}
		assertEquals(18, CombatRules.getDamageAfterAbsorb(18, 0, 0), .01);
		// Os três apertos vêm com mais de meio segundo entre um e outro: a proteção do jogo não engole nenhum
		for (int i = 1; i < 3; i++) assertTrue(GolpeGhast.APERTOS[i] - GolpeGhast.APERTOS[i - 1] > 10);
	}
}
