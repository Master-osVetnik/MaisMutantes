package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import java.nio.file.Files;
import java.nio.file.Path;
import maismutantes.GolpeGhast;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;

/** Contas do Ghast Mutante, sem abrir o Minecraft: o desenho, o caminho do jogador preso e os braços em volta dele. */
class GhastTest {
	private static final FormaGhast FORMA = new FormaGhast();
	private static final ModeloGhast<net.minecraft.world.entity.LivingEntity> MODELO = new ModeloGhast<>(FORMA);

	@Test void desenhoInteiro() {
		assertEquals(381, FORMA.caixas);
		assertEquals(381 * 6, FORMA.faces() + FORMA.facesTiradas);
		System.out.println("GHAST faces desenhadas " + FORMA.faces() + ", escondidas tiradas " + FORMA.facesTiradas);
		MODELO.pose(0, 0, GolpeGhast.NENHUM, 0, 0);
		float cima = -99, baixo = 99;
		for (int i = 1; i < FORMA.pontos().length; i += 3) { float y = (FormaGhast.BASE / 16 - FORMA.pontos()[i]) * FormaGhast.ESCALA; cima = Math.max(cima, y); baixo = Math.min(baixo, y); }
		System.out.println("GHAST do alto " + cima + " às pontas " + baixo);
		assertTrue(cima > 6.2 && cima < 7 && cima - baixo > 16.5 && cima - baixo < 19);
	}

	/** O jogador preso anda em passos curtos e chega ao mesmo caminho da animação aprovada. */
	@Test void caminhoLiso() {
		JsonArray pes = Forma.ler("animacoes/ghast").getAsJsonObject("abraco").getAsJsonObject("jogador").getAsJsonArray("pes");
		for (int q = 35; q <= 73; q++) {
			JsonArray p = pes.get(q).getAsJsonArray();
			assertEquals(p.get(1).getAsFloat() - 14 * FormaGhast.ESCALA / 16, GolpeGhast.presoCima(q * GolpeGhast.QUADRO), .02);
			assertEquals(p.get(2).getAsFloat(), GolpeGhast.presoFrente(q * GolpeGhast.QUADRO), .02);
		}
		for (Vector3f desvio : new Vector3f[] {new Vector3f(), new Vector3f(2.2F, 9, 2.2F), new Vector3f(-2, -1.5F, 2)}) {
			Vector3f antes = null;
			for (int t = GolpeGhast.PRENDE; t < GolpeGhast.SOLTA; t++) {
				Vector3f v = new Vector3f(desvio).mul(GolpeGhast.sobra(t)).add(0, GolpeGhast.presoCima(t), GolpeGhast.presoFrente(t));
				if (antes != null) assertTrue(v.distance(antes) < 1.3, "pulo de " + v.distance(antes) + " no tick " + t);
				antes = v;
			}
		}
		assertEquals(1, GolpeGhast.sobra(GolpeGhast.PRENDE));
		assertEquals(0, GolpeGhast.sobra(GolpeGhast.ERGUIDO));
	}

	/** Do "preso" ao "solto", os braços compridos passam perto do jogador, dos dois lados e por trás. */
	@Test void bracosEmVolta() {
		for (int t = GolpeGhast.PRENDE; t < GolpeGhast.SOLTA - 1; t++) {
			MODELO.pose(t, 1, GolpeGhast.ABRACO, t, 0);
			Vector3f meio = new Vector3f(0, GolpeGhast.presoCima(t) + .9F, GolpeGhast.presoFrente(t));
			float perto = 99, atras = -99;
			for (String b : new String[] {"t0", "t10"}) for (int i = 6; i < FORMA.nomes.length; i++) {
				String n = FORMA.nomes[i];
				if (!n.startsWith("c/" + b + "_0/")) continue;
				Vector3f v = FORMA.lugarNoJogo(i);
				perto = Math.min(perto, v.distance(meio));
				if (Math.abs(v.x) < 1.6) atras = Math.max(atras, v.z - meio.z);
			}
			assertTrue(perto < 2.2, "tick " + t + ": braço a " + perto);
			assertTrue(atras > .3, "tick " + t + ": nada atrás dele (" + atras + ")");
		}
	}

	/** Nenhum ponto pula entre um tick e o seguinte, nem nas emendas dos golpes; as poses vão para build/, para conferência fora do jogo. */
	@Test void semPulos() throws Exception {
		JsonObject saida = new JsonObject();
		for (GolpeGhast g : GolpeGhast.values()) {
			float[] antes = null;
			float maior = 0;
			int fim = g == GolpeGhast.NENHUM ? 64 : g.fim;
			for (int t = 0; t <= fim; t++) {
				MODELO.pose(200 + t, 1, g, t, 49);
				float[] p = FORMA.pontos();
				for (float v : p) assertTrue(Float.isFinite(v));
				if (antes != null) for (int i = 0; i < p.length; i += 3) maior = Math.max(maior, (float) Math.sqrt(q(p[i] - antes[i]) + q(p[i + 1] - antes[i + 1]) + q(p[i + 2] - antes[i + 2])) * FormaGhast.ESCALA);
				antes = p.clone();
				if (t % Math.max(1, fim / 6) == 0) { JsonArray a = new JsonArray(); for (float v : p) a.add(Math.round(v * 1000) / 1000F); saida.add(g + "-" + t, a); }
			}
			System.out.println("GHAST " + g + ": maior passo de um ponto em um tick " + maior + " blocos");
			// O arremesso aprovado tem mesmo um tranco de 8 blocos na ponta dos braços (quadro 76)
			assertTrue(maior < (g == GolpeGhast.ABRACO ? 9 : 4), g + " pula " + maior);
		}
		Files.createDirectories(Path.of("build"));
		Files.writeString(Path.of("build/ghast-poses.json"), saida.toString());
	}
	/** No leque, a brasa desenhada está onde a bola nasce no servidor. */
	@Test void brasasNoLugar() {
		for (int idade = 0; idade < 200; idade += 7) for (int t = GolpeGhast.ERGUE; t <= GolpeGhast.LANCA; t++) {
			MODELO.pose(idade, 1, GolpeGhast.LEQUE, t, 0, idade % 19);       // também com o rosto inclinado
			for (int i = 0; i < 3; i++) {
				var b = GolpeGhast.BRASAS[i];
				float longe = MODELO.brasa(i).distance((float) b.x, (float) b.y, (float) b.z);
				assertTrue(longe < 1.2, "brasa " + i + " a " + longe + " da bola: " + MODELO.brasa(i));
			}
		}
	}
	private static float q(float v) { return v * v; }

	@Test void varridaVaiDaDireitaParaAEsquerda() {
		assertEquals(0, GolpeGhast.varrida(0));
		assertEquals(GolpeGhast.ABERTURA, GolpeGhast.varrida(GolpeGhast.VARRE_DE), .01);
		assertEquals(-GolpeGhast.ABERTURA, GolpeGhast.varrida(GolpeGhast.VARRE_ATE), .01);
		assertEquals(0, GolpeGhast.varrida(GolpeGhast.VARRE.fim), .01);
		// O desenho aponta para o mesmo lado que o servidor fere: positivo = direita dele, ou seja, x negativo
		MODELO.pose(0, 1, GolpeGhast.VARRE, GolpeGhast.VARRE_DE, 0);
		int ponta = 0;
		for (int i = 0; i < FORMA.nomes.length; i++) if (FORMA.nomes[i].startsWith("c/t0_0/")) ponta = i;
		assertTrue(FORMA.lugarNoJogo(ponta).x < 0);
	}
}
