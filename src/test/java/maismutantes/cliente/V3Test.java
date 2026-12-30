package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.imageio.ImageIO;
import maismutantes.AxoloteMutante;
import maismutantes.MorcegoMutante;
import net.minecraft.client.model.geom.ModelPart;
import org.junit.jupiter.api.Test;

/** Axolote e Morcego fora do jogo: mexe os modelos e grava as poses em build/v3.json; arte/ver_v3.py as desenha com o desenhista das imagens aprovadas. */
class V3Test {
	private static final Path RES = Path.of("src/main/resources");
	private static JsonObject json(String c) throws Exception { return JsonParser.parseString(Files.readString(RES.resolve(c))).getAsJsonObject(); }

	private static void poses(JsonArray l, ModelPart pai, JsonObject q) {
		for (JsonElement x : l) {
			String n = x.getAsJsonObject().get("n").getAsString();
			var p = pai.getChild(n);
			JsonArray a = new JsonArray();
			for (float v : new float[] {p.x, p.y, p.z, p.xRot, p.yRot, p.zRot}) { assertTrue(Float.isFinite(v), n); a.add(v); }
			q.add(n, a);
			poses(x.getAsJsonObject().getAsJsonArray("f"), p, q);
		}
	}
	private static JsonObject poses(String b, ModelPart raiz) throws Exception { JsonObject q = new JsonObject(); poses(json("assets/maismutantes/modelos/" + b + ".json").getAsJsonArray("pecas"), raiz, q); return q; }

	@Test void animacoes() throws Exception {
		JsonObject ax = new JsonObject(), mo = new JsonObject();
		ModeloAxolote a = new ModeloAxolote(ModeloMutante.camada("axolote").bakeRoot());
		// passo, forca, idade, giro, inclina, nado, mole, bote
		Object[][] casos = {{"parado", 0, 0, 0, 0, 0, 0, 0, -1}, {"anda", 2, .8, 5, 20, 0, 0, 0, -1}, {"nada", 2, .5, 12, 0, 10, 1, 0, -1}, {"finge", 0, 0, 10, 0, 0, 0, 1, -1}, {"finge_na_agua", 0, 0, 10, 0, 0, 1, 1, -1}, {"aviso", 0, 0, 10, 0, 0, 0, 0, 10}, {"salto", 0, 0, 20, 0, 0, 0, 0, 17}};
		for (Object[] c : casos) { float[] f = f(c); a.anima(f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7]); ax.add((String) c[0], poses("axolote", a.root())); }
		for (float t = 0; t < 60; t += .5F) { a.anima(t, 1, t, 90, -60, (t % 7) / 7, (t % 11) / 11, t); poses("axolote", a.root()); }

		ModeloMorcego m = new ModeloMorcego(ModeloMutante.camada("morcego").bakeRoot());
		// passo, forca, idade, giro, inclina, voo, pende, fecha, golpe, t
		Object[][] vezes = {{"parado", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}, {"anda", 3, .8, 5, 20, 0, 0, 0, 0, 0, 0}, {"voo", 0, 0, 0, 0, 0, 1, 0, 0, 0, 0}, {"voo_asa_alta", 0, 0, 11.2, 0, 0, 1, 0, 0, 0, 0}, {"voo_asa_baixa", 0, 0, 3.7, 0, 0, 1, 0, 0, 0, 0},
			{"pendurado", 0, 0, 0, 0, 0, 0, 1, 0, 0, 0}, {"abrindo", 0, 0, 0, 0, 0, .5, 0, 0, 0, 0}, {"soltando", 0, 0, 0, 0, 0, .5, .5, 0, 0, 0}, {"aviso", 0, 0, 14, 0, 30, 1, 0, 0, MorcegoMutante.AVISO, 14}, {"mergulho", 0, 0, 14, 0, 0, 1, 0, 1, MorcegoMutante.MERGULHO, 5},
			{"patada_ergue", 0, 0, 14, 0, 0, 0, 0, 0, MorcegoMutante.PATADA, 7}, {"patada_bate", 0, 0, 14, 0, 0, 0, 0, 0, MorcegoMutante.PATADA, 11}, {"tonto", 0, 0, 14, 0, 0, 0, 0, 0, MorcegoMutante.TONTO, 14}};
		for (Object[] c : vezes) { float[] f = f(c); m.anima(f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7], (int) f[8], f[9]); mo.add((String) c[0], poses("morcego", m.root())); }
		for (int g = 0; g < 5; g++) for (float t = 0; t < 60; t += .5F) { m.anima(t, 1, t, 90, -60, (t % 7) / 7, (t % 11) / 11, (t % 5) / 5, g, t); poses("morcego", m.root()); }

		JsonObject tudo = new JsonObject();
		tudo.add("axolote", ax); tudo.add("morcego", mo);
		Files.createDirectories(Path.of("build"));
		Files.writeString(Path.of("build/v3.json"), tudo.toString());
	}
	private static float[] f(Object[] c) { float[] r = new float[c.length - 1]; for (int i = 1; i < c.length; i++) r[i - 1] = ((Number) c[i]).floatValue(); return r; }

	/** Guardar um giro na peça e lê-lo de volta dá o mesmo giro. */
	@Test void giros() {
		var sorte = new java.util.Random(7);
		ModelPart p = new ModelPart(java.util.List.of(), java.util.Map.of());
		for (int i = 0; i < 5000; i++) {
			var q = Junta.graus(sorte.nextFloat() * 360 - 180, sorte.nextFloat() * 360 - 180, sorte.nextFloat() * 360 - 180);
			Junta.poe(p, new org.joml.Quaternionf(q));
			assertEquals(1, Math.abs(Junta.de(p).dot(q)), 1e-4);
		}
	}

	@Test void arquivos() throws Exception {
		JsonObject pt = json("assets/maismutantes/lang/pt_br.json"), en = json("assets/maismutantes/lang/en_us.json");
		assertEquals(pt.keySet(), en.keySet());
		for (String k : new String[] {"item.maismutantes.branquia.dica", "item.maismutantes.sonar.dica2", "jei.maismutantes.item.sonar", "jei.maismutantes.acessorio.branquia", "entity.maismutantes.morcego_mutante"}) assertTrue(pt.has(k), k);
		String[][] peles = {{"axolote", "axolote_rosa", "axolote_marrom", "axolote_dourado", "axolote_ciano", "axolote_azul"}, {"morcego", "morcego", "morcego_brilho"}};
		for (String[] p : peles) {
			JsonObject m = json("assets/maismutantes/modelos/" + p[0] + ".json");
			for (int i = 1; i < p.length; i++) {
				var img = ImageIO.read(new File(RES.toFile(), "assets/maismutantes/textures/entity/" + p[i] + ".png"));
				assertEquals(m.get("largura").getAsInt(), img.getWidth()); assertEquals(m.get("altura").getAsInt(), img.getHeight());
			}
		}
		assertEquals(5, AxoloteMutante.CORES);
	}
}
