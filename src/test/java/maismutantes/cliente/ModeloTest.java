package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import javax.imageio.ImageIO;
import org.junit.jupiter.api.Test;

/** Conferências que não abrem o Minecraft: cada ficha tem forma, pintura, ícone, textos e saque coerentes. */
class ModeloTest {
	private static final Path RES = Path.of("src/main/resources");
	private static final String[] ESPECIES = {"vaca", "galinha", "porco", "ovelha", "allay", "coelho", "abelha", "cabra", "lula", "tartaruga", "aldeao", "aranha", "raposa", "cavalo"};

	private static JsonObject json(String c) throws Exception { return JsonParser.parseString(Files.readString(RES.resolve(c))).getAsJsonObject(); }

	private static void percorre(JsonArray l, int w, int h, Set<String> nomes) {
		for (JsonElement x : l) {
			JsonObject o = x.getAsJsonObject();
			assertTrue(nomes.add(o.get("n").getAsString()));
			for (JsonElement c : o.getAsJsonArray("c")) {
				float[] v = new float[8];
				for (int i = 0; i < 8; i++) v[i] = c.getAsJsonArray().get(i).getAsFloat();
				assertTrue(v[0] >= 0 && v[1] >= 0 && v[0] + 2 * (v[5] + v[7]) <= w && v[1] + v[6] + v[7] <= h, "caixa fora da textura");
			}
			percorre(o.getAsJsonArray("f"), w, h, nomes);
		}
	}

	/** Monta e mexe cada modelo e grava as poses em build/poses.json; arte/poses.py as desenha. */
	@Test void animacoes() throws Exception {
		JsonObject tudo = new JsonObject();
		for (String e : ESPECIES) {
			var modo = e.equals("allay") || e.equals("abelha") ? maismutantes.Especie.Modo.AR : e.equals("lula") ? maismutantes.Especie.Modo.AGUA : maismutantes.Especie.Modo.CHAO;
			ModeloMutante m = new ModeloMutante(e, modo, ModeloMutante.camada(e).bakeRoot());
			JsonArray quadros = new JsonArray();
			float[][] casos = {{2, .8F, 5, 0, 0, 0}, {5, 0, 30, 1, 12, 0}, {5, 0, 40, 2, 3, 0}, {5, 0, 45, 2, 15, 0}, {0, 0, 50, 0, 0, .5F}};
			for (float[] c : casos) {
				m.anima(c[0], c[1], c[2], 20, 5, (int) c[3], c[4], c[5]);
				JsonObject q = new JsonObject();
				poses(json("assets/maismutantes/modelos/" + e + ".json").getAsJsonArray("pecas"), m.root(), q);
				quadros.add(q);
			}
			tudo.add(e, quadros);
		}
		Files.writeString(Path.of("build/poses.json"), tudo.toString());
	}

	private static void poses(JsonArray l, net.minecraft.client.model.geom.ModelPart pai, JsonObject q) {
		for (JsonElement x : l) {
			String n = x.getAsJsonObject().get("n").getAsString();
			var p = pai.getChild(n);
			JsonArray a = new JsonArray();
			for (float v : new float[] {p.x, p.y, p.z, p.xRot, p.yRot, p.zRot, p.xScale}) { assertTrue(Float.isFinite(v)); a.add(v); }
			q.add(n, a);
			poses(x.getAsJsonObject().getAsJsonArray("f"), p, q);
		}
	}

	@Test void arquivos() throws Exception {
		JsonObject pt = json("assets/maismutantes/lang/pt_br.json"), en = json("assets/maismutantes/lang/en_us.json");
		assertEquals(pt.keySet(), en.keySet());
		String ficha = Files.readString(Path.of("src/main/java/maismutantes/Especie.java"));
		for (String e : ESPECIES) {
			JsonObject m = json("assets/maismutantes/modelos/" + e + ".json");
			int w = m.get("largura").getAsInt(), h = m.get("altura").getAsInt();
			Set<String> nomes = new HashSet<>();
			percorre(m.getAsJsonArray("pecas"), w, h, nomes);
			assertTrue(nomes.contains("corpo"));
			for (String s : new String[] {"", "_brilho"}) {
				var img = ImageIO.read(new File(RES.toFile(), "assets/maismutantes/textures/entity/" + e + s + ".png"));
				assertEquals(w, img.getWidth()); assertEquals(h, img.getHeight());
			}
			String item = json("data/maismutantes/loot_tables/entities/" + e + "_mutante.json").getAsJsonArray("pools").get(0).getAsJsonObject().getAsJsonArray("entries").get(0).getAsJsonObject().get("name").getAsString().substring(13);
			assertTrue(ficha.contains(e.toUpperCase() + "(") && ficha.contains('"' + item + '"'), e + " " + item);
			assertTrue(Files.exists(RES.resolve("assets/maismutantes/textures/item/" + item + ".png")) && Files.exists(RES.resolve("assets/maismutantes/models/item/" + item + ".json")));
			assertTrue(pt.has("entity.maismutantes." + e + "_mutante") && pt.has("item.maismutantes." + item + ".dica") && pt.has("item.maismutantes." + e + "_mutante_spawn_egg"));
		}
	}
}
