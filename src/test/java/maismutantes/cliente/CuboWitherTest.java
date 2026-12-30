package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.function.Consumer;
import java.util.zip.ZipFile;
import javax.imageio.ImageIO;
import maismutantes.CuboMagmaMutante;
import maismutantes.EsqueletoWitherMutante;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;

/** Confere formas, poses e o ícone do Cajado sem abrir o Minecraft. Com o jar do jogo à mão, grava também desenhos em build/desenhos. */
class CuboWitherTest {
	private static final Path RES = Path.of("src/main/resources/assets/maismutantes");
	private static JsonObject json(String c) throws Exception { return JsonParser.parseString(Files.readString(RES.resolve(c))).getAsJsonObject(); }
	private static Forma forma(String n) { return new Forma(n, (t, x, y) -> true); }

	/** Guarda os vértices em vez de desenhá-los. */
	private static class Papel implements VertexConsumer {
		final List<float[]> pontos = new ArrayList<>();
		private float[] v;
		@Override public VertexConsumer vertex(double x, double y, double z) { v = new float[] {(float) x, (float) y, (float) z, 0, 0}; return this; }
		@Override public VertexConsumer color(int r, int g, int b, int a) { return this; }
		@Override public VertexConsumer uv(float u, float w) { v[3] = u; v[4] = w; return this; }
		@Override public VertexConsumer overlayCoords(int u, int w) { return this; }
		@Override public VertexConsumer uv2(int u, int w) { return this; }
		@Override public VertexConsumer normal(float x, float y, float z) { return this; }
		@Override public void endVertex() { pontos.add(v); }
		@Override public void defaultColor(int r, int g, int b, int a) { }
		@Override public void unsetDefaultColor() { }
	}
	private static List<float[]> pontos(Forma f, Forma.Tinta t, Matrix4f m) {
		Papel p = new Papel();
		PoseStack s = new PoseStack();
		s.mulPoseMatrix(m);
		f.desenha(t, s, p, 0, 0, 1, 1, 1, 1);
		return p.pontos;
	}
	/** Menor e maior x, y, z. */
	private static float[] limites(Forma f, Matrix4f m) {
		float[] l = {99, 99, 99, -99, -99, -99};
		for (Forma.Tinta t : f.tintas) for (float[] p : pontos(f, t, m)) for (int k = 0; k < 3; k++) { assertTrue(Float.isFinite(p[k])); l[k] = Math.min(l[k], p[k]); l[k + 3] = Math.max(l[k + 3], p[k]); }
		return l;
	}

	@Test void cubo() throws Exception {
		Forma f = forma("cubo_de_magma");
		ModeloCubo m = new ModeloCubo(f);
		float escala = json("nether/modelos/cubo_de_magma.json").get("escala_no_jogo").getAsFloat();
		m.anima(0, 0, 0, 0, 0, 0, 0);
		float[] l = limites(f, new Matrix4f());
		assertEquals(1.5F, l[4], .02F, "os punhos encostam no chão");
		assertEquals(5, (l[4] - l[1]) * escala, .1F, "5 blocos de altura");
		for (int g = 0; g <= CuboMagmaMutante.NASCE; g++) for (float t = 0; t < 60; t += .5F) {
			m.anima(t, g == 0 ? 1 : 0, t, 30, g, t, 0);
			assertTrue(limites(f, new Matrix4f())[4] < 1.75F, "afunda no chão: golpe " + g + " em " + t);
		}
		for (float t = .5F; t < 40; t += .5F) { m.anima(0, 0, t, 0, 0, 0, t); limites(f, new Matrix4f()); }
		assertEquals(14, ModeloCubo.quadroDoPulo(CuboMagmaMutante.DECOLA), .01F);
		assertEquals(17, CuboMagmaMutante.BATE / 1.2F, .5F);        // o soco fere no quadro em que os punhos batem
	}

	@Test void esqueleto() {
		Forma f = forma("esqueleto_wither");
		ModeloEsqueletoWither m = new ModeloEsqueletoWither(f);
		for (int g = 0; g <= EsqueletoWitherMutante.BATIDA; g++) for (float t = 0; t < 60; t += .5F) {
			m.anima(t, g == 0 ? 1 : 0, t, 30, 10, g, t, -1);
			assertTrue(limites(f, new Matrix4f())[4] < 1.6F, "afunda no chão: golpe " + g + " em " + t);
			assertFalse(m.p("c/c3").visible, "a terceira cabeça só aparece na evolução");
		}
		float antes = 0;
		for (float t = 0; t <= EsqueletoWitherMutante.EVOLUI; t++) { float q = ModeloEsqueletoWither.quadroDaEvolucao(t); assertTrue(q >= antes && q - antes < 1); antes = q; }
		assertEquals(54, antes, .01F);
		assertEquals(31, ModeloEsqueletoWither.quadroDaEvolucao(EsqueletoWitherMutante.NASCE_CABECA), 1);
		assertEquals(15, EsqueletoWitherMutante.ACERTA / 1.2F, .5F);
		m.anima(0, 0, 160, 0, 0, 0, 0, EsqueletoWitherMutante.EVOLUI);
		assertTrue(m.p("c/c3").visible && m.p("c/c3").xScale > 1);
	}

	// ---- cajado ------------------------------------------------------------------------------------------------------
	private static float[] tres(JsonObject o, String n) { return Forma.numeros(o.get(n)); }
	/** O que o jogo faz com um lugar do "display", e depois o nosso desenhista. */
	private static Matrix4f lugar(String qual) throws Exception {
		JsonObject d = json("models/item/cajado_esqueleto_wither.json").getAsJsonObject("display").getAsJsonObject(qual);
		float[] r = tres(d, "rotation"), t = tres(d, "translation"), s = tres(d, "scale");
		float g = (float) Math.PI / 180;
		return new Matrix4f().translate(t[0] / 16, t[1] / 16, t[2] / 16).rotate(new Quaternionf().rotationXYZ(r[0] * g, r[1] * g, r[2] * g)).scale(s[0], s[1], s[2]).scale(1, -1, -1);
	}

	@Test void cajadoNoInventarioENaMao() throws Exception {
		float[] l = limites(forma("cajado"), lugar("gui"));
		System.out.println("cajado no inventário: " + Arrays.toString(l));
		for (int k : new int[] {0, 1}) { assertTrue(l[k] > -.501F && l[k + 3] < .501F, "sai do quadrado"); assertEquals(0, l[k] + l[k + 3], .08F, "fora do centro"); }
		// Na mão: igual ao desenho aprovado, que é (-1, 9, 0) do braço, 28 graus para a frente, tamanho 1,05
		float g = (float) Math.PI / 180;
		Matrix4f jogo = new Matrix4f().rotateX(-90 * g).rotateY(180 * g).translate(1 / 16F, .125F, -.625F).mul(lugar("thirdperson_righthand"));
		Matrix4f arte = new Matrix4f().translate(-1 / 16F, 9 / 16F, 0).rotateX(28 * g).scale(1.05F);
		assertTrue(jogo.equals(arte, .002F), jogo + "\n" + arte);
	}

	// ---- desenhos para conferir a olho --------------------------------------------------------------------------------
	private static BufferedImage doJogo(ZipFile z, String t) throws Exception { try (var i = z.getInputStream(z.getEntry("assets/minecraft/" + t.substring(t.indexOf(':') + 1)))) { return ImageIO.read(i); } }
	private static BufferedImage textura(ZipFile z, Forma f, String t) throws Exception {
		if (!t.equals("pele")) return doJogo(z, t);
		JsonObject o = json("nether/peles/" + f.pele);
		var cores = o.getAsJsonArray("cores");
		var linhas = o.getAsJsonArray("pixels");
		BufferedImage fonte = doJogo(z, o.getAsJsonArray("fontes").get(0).getAsString()), r = new BufferedImage(128, 128, BufferedImage.TYPE_INT_ARGB);
		for (int y = 0; y < 128; y++) for (int x = 0; x < 128; x++) {
			int i = linhas.get(y).getAsJsonArray().get(x).getAsInt();
			if (i == 0) continue;
			if (cores.get(i).isJsonPrimitive()) { r.setRGB(x, y, 0xFF000000 | Integer.parseInt(cores.get(i).getAsString().substring(1), 16)); continue; }
			float[] a = Forma.numeros(cores.get(i));
			int c = fonte.getRGB((int) a[1], (int) a[2]), s = 0;
			for (int b = 0; b < 24; b += 8) s |= Math.min(255, Math.round((c >> b & 255) * (a.length > 3 ? a[3] : 1))) << b;
			r.setRGB(x, y, 0xFF000000 | s);
		}
		return r;
	}

	private static void pinta(ZipFile z, Forma f, Matrix4f m, boolean perspectiva, BufferedImage img, int x0, int w, int h, float pixels) throws Exception {
		float[] fundo = new float[w * h];
		Arrays.fill(fundo, -1e9F);
		for (Forma.Tinta t : f.tintas) {
			BufferedImage tex = textura(z, f, t.textura());
			List<float[]> l = pontos(f, t, m);
			for (int q = 0; q < l.size(); q += 4) {
				float[][] v = new float[4][];
				for (int i = 0; i < 4; i++) { float[] p = l.get(q + i); float d = perspectiva ? 1 / Math.max(.05F, -p[2]) : 1; v[i] = new float[] {w / 2F + p[0] * d * pixels, h / 2F - p[1] * d * pixels, p[2], p[3], p[4]}; }
				Vector3f a = new Vector3f(l.get(q + 1)[0] - l.get(q)[0], l.get(q + 1)[1] - l.get(q)[1], l.get(q + 1)[2] - l.get(q)[2]), b = new Vector3f(l.get(q + 3)[0] - l.get(q)[0], l.get(q + 3)[1] - l.get(q)[1], l.get(q + 3)[2] - l.get(q)[2]);
				Vector3f n = a.cross(b).normalize();
				float claro = t.brilha() ? 1 : .55F + .3F * Math.abs(n.y) + .15F * Math.abs(n.z);
				for (int[] tri : new int[][] {{0, 1, 2}, {0, 2, 3}}) {
					float[] A = v[tri[0]], B = v[tri[1]], C = v[tri[2]];
					float area = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]);
					if (Math.abs(area) < 1e-6) continue;
					for (int y = (int) Math.max(0, Math.min(A[1], Math.min(B[1], C[1]))); y <= Math.min(h - 1, Math.max(A[1], Math.max(B[1], C[1]))); y++) for (int x = (int) Math.max(0, Math.min(A[0], Math.min(B[0], C[0]))); x <= Math.min(w - 1, Math.max(A[0], Math.max(B[0], C[0]))); x++) {
						float px = x + .5F, py = y + .5F, wb = ((px - A[0]) * (C[1] - A[1]) - (py - A[1]) * (C[0] - A[0])) / area, wc = ((B[0] - A[0]) * (py - A[1]) - (B[1] - A[1]) * (px - A[0])) / area, wa = 1 - wb - wc;
						if (wa < 0 || wb < 0 || wc < 0) continue;
						float zz = wa * A[2] + wb * B[2] + wc * C[2];
						if (zz <= fundo[y * w + x]) continue;
						int tx = Math.min(tex.getWidth() - 1, Math.max(0, (int) ((wa * A[3] + wb * B[3] + wc * C[3]) * tex.getWidth()))), ty = Math.min(tex.getHeight() - 1, Math.max(0, (int) ((wa * A[4] + wb * B[4] + wc * C[4]) * tex.getHeight()))), c = tex.getRGB(tx, ty);
						if (c >>> 24 < 26) continue;
						fundo[y * w + x] = zz;
						int s = 0xFF000000;
						for (int k = 0; k < 24; k += 8) s |= (int) ((c >> k & 255) * claro) << k;
						img.setRGB(x0 + x, y, s);
					}
				}
			}
		}
	}

	private static void prancha(ZipFile z, String nome, Forma f, float pixels, int w, int h, List<Consumer<Void>> poses) throws Exception {
		BufferedImage img = new BufferedImage(w * poses.size(), h, BufferedImage.TYPE_INT_RGB);
		for (int y = 0; y < h; y++) for (int x = 0; x < img.getWidth(); x++) img.setRGB(x, y, 0x5a6472);
		for (int i = 0; i < poses.size(); i++) {
			poses.get(i).accept(null);
			// Como no jogo, visto de três quartos, com o pé perto da borda de baixo
			pinta(z, f, new Matrix4f().translate(0, -h * .42F / pixels, 0).rotateX(.2F).rotateY((float) Math.PI + .6F).scale(-1, -1, 1).translate(0, -1.5F, 0), false, img, i * w, w, h, pixels);
		}
		new File("build/desenhos").mkdirs();
		ImageIO.write(img, "png", new File("build/desenhos/" + nome + ".png"));
	}

	@Test void desenhos() throws Exception {
		File jar = new File(System.getProperty("user.home"), ".gradle/caches/forge_gradle/minecraft_repo/versions/1.20.1/client.jar");
		org.junit.jupiter.api.Assumptions.assumeTrue(jar.exists(), "sem o jar do Minecraft");
		try (ZipFile z = new ZipFile(jar)) {
			Forma c = forma("cubo_de_magma"), e = forma("esqueleto_wither"), k = forma("cajado");
			ModeloCubo mc = new ModeloCubo(c);
			ModeloEsqueletoWither me = new ModeloEsqueletoWither(e);
			prancha(z, "cubo", c, 62, 300, 260, List.of(q -> mc.anima(0, 0, 0, 0, 0, 0, 0), q -> mc.anima(2.6F, 1, 9, 20, 0, 0, 0), q -> mc.anima(0, 0, 0, 0, 1, 14, 0), q -> mc.anima(0, 0, 0, 0, 1, 27, 0), q -> mc.anima(0, 0, 0, 0, 2, 1, 0), q -> mc.anima(0, 0, 0, 0, 3, 15, 0), q -> mc.anima(0, 0, 0, 0, 3, 20, 0), q -> mc.anima(0, 0, 0, 0, 0, 0, 28)));
			prancha(z, "esqueleto", e, 90, 240, 280, List.of(q -> me.anima(0, 0, 0, 0, 0, 0, 0, -1), q -> me.anima(1.3F, 1, 9, 20, 0, 0, 0, -1), q -> me.anima(0, 0, 0, 0, 0, 1, 17, -1), q -> me.anima(0, 0, 0, 0, 0, 3, 14, -1), q -> me.anima(0, 0, 0, 0, 0, 3, 18, -1), q -> me.anima(0, 0, 60, 0, 0, 0, 0, 60), q -> me.anima(0, 0, 130, 0, 0, 0, 0, 130), q -> me.anima(0, 0, 160, 0, 0, 0, 0, 160)));
			BufferedImage img = new BufferedImage(1000, 320, BufferedImage.TYPE_INT_RGB);
			for (int y = 0; y < 320; y++) for (int x = 0; x < 1000; x++) img.setRGB(x, y, x < 320 ? 0x8b8b8b : 0x5a6472);
			pinta(z, k, lugar("gui"), false, img, 0, 320, 320, 320);
			// Primeira pessoa, mão direita, visão de 70 graus: metade da tela é tan(35) = 0,70
			pinta(z, k, new Matrix4f().translate(.56F, -.52F, -.72F).mul(lugar("firstperson_righthand")), true, img, 340, 640, 320, 160 / .7F);
			ImageIO.write(img, "png", new File("build/desenhos/cajado.png"));
		}
	}
}
