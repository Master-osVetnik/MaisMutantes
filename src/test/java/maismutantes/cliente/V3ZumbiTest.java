package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.imageio.ImageIO;
import maismutantes.AfogadoMutante;
import maismutantes.ArcoVomito;
import maismutantes.MumiaMutante;
import maismutantes.ZumbiMutante;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;

/** Zumbi, Afogado e Múmia fora do jogo: mexe os modelos e grava as poses em build/v3_zumbi.json; arte/ver_v3_zumbi.py as desenha ao lado do aprovado. */
class V3ZumbiTest {
	private static final Path RES = Path.of("src/main/resources/assets/maismutantes");
	private static JsonObject json(Path c) throws Exception { return JsonParser.parseString(Files.readString(c)).getAsJsonObject(); }

	private static JsonObject poses(ModeloDePoses m) {
		JsonObject q = new JsonObject();
		m.pecas.forEach((n, p) -> {
			JsonArray a = new JsonArray();
			for (float v : new float[] {p.x, p.y, p.z, p.xRot, p.yRot, p.zRot, p.xScale, p.yScale, p.zScale}) { assertTrue(Float.isFinite(v), n); a.add(v); }
			assertTrue(p.xScale > 0 && p.yScale > 0 && p.zScale > 0, n + " virou do avesso");
			a.add(p.visible);
			q.add(n, a);
		});
		return q;
	}
	private final JsonObject tudo = new JsonObject();
	private void grava(String bicho, String nome, ModeloDePoses m) { if (!tudo.has(bicho)) tudo.add(bicho, new JsonObject()); tudo.getAsJsonObject(bicho).add(nome, poses(m)); }

	@Test void animacoes() throws Exception {
		ModeloZumbi z = new ModeloZumbi(ModeloMutante.camada("zumbi").bakeRoot());
		ModeloDePoses poca = new ModeloDePoses("poca_zumbi", false);
		Object[][] zs = {{"parado", 0, 0, 0, 0}, {"anda_1", 0, 1, 0, 0}, {"anda_2", 6.28, 1, 0, 0}, {"tapa_ergue", 0, 0, 1, 5}, {"tapa_bate", 0, 0, 1, 8}, {"aviso", 0, 0, 2, 14}, {"cai", 0, 0, 2, 25}, {"esparramado", 0, 0, 3, 20}, {"levanta_chao", 0, 0, 5, 9}, {"derrete", 0, 0, 6, 7}, {"poca", 0, 0, 6, 40}, {"sai", 0, 0, 7, 9}, {"sai_fim", 0, 0, 7, 20}, {"volta", 0, 0, 7, 30}};
		for (Object[] c : zs) {
			float[] f = f(c);
			z.anima(f[0], f[1], 0, 0, 0, (int) f[2], f[3], 0);
			grava("zumbi", (String) c[0], z.m);
			float[] q = ModeloZumbi.poca((int) f[2], f[3]);
			if (q[0] > .02F) { DesenhistaZumbis.borbulha(poca, q[0], q[1], 7, f[2] == ZumbiMutante.POCA); grava("poca_zumbi", (String) c[0], poca); }
		}
		ModeloAfogado a = new ModeloAfogado(ModeloMutante.camada("afogado").bakeRoot());
		Object[][] as = {{"parado", 0, 0, 0, 0, 0, 0}, {"anda", 0, .8, 0, 0, 0, 0}, {"nada", 0, .5, 1, 0, 0, 0}, {"vazio", 0, 0, 0, 1, 0, 0}, {"v_estufa", 0, 0, 0, 0, 1, 20}, {"v_bote", 0, 0, 0, 0, 1, 27.9}, {"v_jato", 0, 0, 0, 0, 1, 32}, {"v_murcho", 0, 0, 0, 1, 1, 56}, {"b_encolhe", 0, 0, 0, 0, 2, 13}, {"b_bate", 0, 0, 0, 0, 2, 17}, {"b_volta", 0, 0, 0, 0, 2, 25}};
		for (Object[] c : as) { float[] f = f(c); a.anima(f[0], f[1], 0, 0, 0, f[2], f[3], (int) f[4], f[5]); grava("afogado", (String) c[0], a.m); }
		ModeloMumia u = new ModeloMumia(ModeloMutante.camada("mumia").bakeRoot());
		Object[][] us = {{"parado", 0, 0, 0, 0, 0}, {"anda", 0, .9, 0, 0, 0}, {"aviso", 0, 0, 1, 13, 0}, {"lanca", 0, 0, 1, 19, 1}, {"segura", 0, .6, 0, 0, 1}, {"soco_ergue", 0, 0, 2, 6, 0}, {"soco_bate", 0, 0, 2, 10, 0}};
		for (Object[] c : us) { float[] f = f(c); u.anima(f[0], f[1], 0, 0, 0, (int) f[2], f[3], f[4] > 0); grava("mumia", (String) c[0], u.m); }

		ModeloDePoses naco = new ModeloDePoses("naco", true), gosma = new ModeloDePoses("poca_jogador", true), faixas = new ModeloDePoses("faixas_voando", false), voltas = new ModeloDePoses("voltas", false);
		DesenhistaZumbis.rasteja(naco, 0, 0); grava("naco", "parado", naco);
		DesenhistaZumbis.rasteja(naco, .714F, 1); grava("naco", "esticado", naco);
		DesenhistaZumbis.rasteja(naco, 2.142F, 1); grava("naco", "encolhido", naco);
		EstadosCliente.desliza(gosma, 0, 1, 0); grava("poca_jogador", "parada", gosma);
		EstadosCliente.desliza(gosma, 1, 1, 0); grava("poca_jogador", "desliza", gosma);
		DesenhistaZumbis.ondula(faixas, 3); grava("faixas_voando", "voo", faixas);
		grava("voltas", "voltas", voltas);

		// em qualquer instante de qualquer golpe, nada fica infinito, do avesso ou sem peça
		for (int g = 0; g < 8; g++) for (float t = 0; t < 110; t += .5F) {
			z.anima(t, (t % 9) / 9, t, 90, -60, g, t, (t % 10) / 10); poses(z.m);
			if (g < 3) { a.anima(t, 1, t, -90, 60, (t % 7) / 7, (t % 11) / 11, g, t); poses(a.m); u.anima(t, 1, t, 90, 60, g, t, t % 2 == 0); poses(u.m); }
		}
		Files.createDirectories(Path.of("build"));
		Files.writeString(Path.of("build/v3_zumbi.json"), tudo.toString());
	}
	private static float[] f(Object[] c) { float[] r = new float[c.length - 1]; for (int i = 1; i < c.length; i++) r[i - 1] = ((Number) c[i]).floatValue(); return r; }

	/** De um golpe para o seguinte, e dentro de cada um, o corpo não dá saltos: nenhuma peça anda mais que o esperado em um décimo de tick. */
	@Test void semSaltos() {
		ModeloZumbi z = new ModeloZumbi(ModeloMutante.camada("zumbi").bakeRoot());
		int[][] ligados = {{ZumbiMutante.NENHUM, 0, ZumbiMutante.DESABA}, {ZumbiMutante.DESABA, ZumbiMutante.AVISO + ZumbiMutante.QUEDA, ZumbiMutante.ESPARRAMADO}, {ZumbiMutante.DESABA, ZumbiMutante.AVISO + ZumbiMutante.QUEDA, ZumbiMutante.LEVANTA}, {ZumbiMutante.LEVANTA, ZumbiMutante.ERGUE, ZumbiMutante.NENHUM},
			{ZumbiMutante.ESPARRAMADO, 60, ZumbiMutante.LEVANTA_DO_CHAO}, {ZumbiMutante.LEVANTA_DO_CHAO, ZumbiMutante.ERGUE_DO_CHAO, ZumbiMutante.NENHUM}, {ZumbiMutante.NENHUM, 0, ZumbiMutante.POCA}, {ZumbiMutante.SAINDO, ZumbiMutante.SAI, ZumbiMutante.NENHUM}, {ZumbiMutante.TAPA, ZumbiMutante.TAPA_FIM, ZumbiMutante.NENHUM}};
		for (int[] l : ligados) emenda(z.m, "zumbi " + l[0] + ">" + l[2], () -> z.anima(0, 0, 0, 0, 0, l[0], l[1], 0), () -> z.anima(0, 0, 0, 0, 0, l[2], 0, 0));
		ModeloAfogado a = new ModeloAfogado(ModeloMutante.camada("afogado").bakeRoot());
		emenda(a.m, "vômito", () -> a.anima(0, 0, 0, 0, 0, 0, 0, 0, 0), () -> a.anima(0, 0, 0, 0, 0, 0, 0, 1, 0));
		emenda(a.m, "fim do vômito", () -> a.anima(0, 0, 0, 0, 0, 0, 1, 1, AfogadoMutante.FIM), () -> a.anima(0, 0, 0, 0, 0, 0, 1, 0, 0));
		emenda(a.m, "barrigada", () -> a.anima(0, 0, 0, 0, 0, 0, .5F, 0, 0), () -> a.anima(0, 0, 0, 0, 0, 0, .5F, 2, 0));
		emenda(a.m, "fim da barrigada", () -> a.anima(0, 0, 0, 0, 0, 0, 0, 2, AfogadoMutante.BARRIGA_FIM), () -> a.anima(0, 0, 0, 0, 0, 0, 0, 0, 0));
		ModeloMumia u = new ModeloMumia(ModeloMutante.camada("mumia").bakeRoot());
		emenda(u.m, "lança", () -> u.anima(0, 0, 0, 0, 0, 0, 0, false), () -> u.anima(0, 0, 0, 0, 0, 1, 0, false));
		emenda(u.m, "lançou", () -> u.anima(0, 0, 0, 0, 0, 1, MumiaMutante.LANCA_FIM, true), () -> u.anima(0, 0, 0, 0, 0, 0, 0, true));
		emenda(u.m, "soco", () -> u.anima(0, 0, 0, 0, 0, 2, MumiaMutante.SOCO_FIM, false), () -> u.anima(0, 0, 0, 0, 0, 0, 0, false));
	}
	private static void emenda(ModeloDePoses m, String qual, Runnable antes, Runnable depois) {
		antes.run();
		var de = new java.util.HashMap<String, float[]>();
		m.pecas.forEach((n, p) -> de.put(n, new float[] {p.x, p.y, p.z, p.xScale, p.yScale, p.zScale}));
		var via = new java.util.HashSet<String>();
		m.pecas.forEach((n, p) -> { if (p.visible) via.add(n); });
		var giro = new java.util.HashMap<String, org.joml.Quaternionf>();
		m.pecas.forEach((n, p) -> giro.put(n, Junta.de(p)));
		depois.run();
		m.pecas.forEach((n, p) -> {
			if (!p.visible || !via.contains(n)) return;       // escondida: ninguém vê o salto
			float[] d = de.get(n), g = {p.x, p.y, p.z, p.xScale, p.yScale, p.zScale};
			for (int i = 0; i < 6; i++) assertEquals(d[i], g[i], i < 3 ? .6F : .06F, qual + ", " + n + ", medida " + i);
			assertTrue(Math.abs(giro.get(n).dot(Junta.de(p))) > .996F, qual + ": " + n + " gira de repente");
		});
	}

	/** O arco cai onde se mirou, em qualquer distância e desnível do alcance. */
	@Test void arcoDoVomito() {
		for (double d = 1; d <= 6; d += .5) for (double y = -5; y <= 1; y += .5) {
			Vec3 rumo = ArcoVomito.mira(new Vec3(1, 70, 2), new Vec3(1 + d, 70 + y, 2));
			double t = 8 + d * 1.3;
			Vec3 p = ArcoVomito.onde(rumo, t);
			assertEquals(d, p.x, 1e-6); assertEquals(y, p.y, 1e-6); assertEquals(0, p.z, 1e-6);
		}
		for (int i = 0; i < 300; i++) for (int q = 1; q < 7; q++) { float s = DesenhistaZumbis.sorte(i, q); assertTrue(s >= 0 && s < 1); }
	}

	@Test void arquivos() throws Exception {
		JsonObject pt = json(RES.resolve("lang/pt_br.json")), en = json(RES.resolve("lang/en_us.json"));
		assertEquals(pt.keySet(), en.keySet());
		for (String i : new String[] {"gosma_de_zumbi", "bucho_de_afogado", "faixa_da_mumia"}) {
			for (String s : new String[] {"item.maismutantes." + i, "item.maismutantes." + i + ".dica", "item.maismutantes." + i + ".dica2", "jei.maismutantes.item." + i}) assertTrue(pt.has(s), s);
			var img = ImageIO.read(new File(RES.toFile(), "textures/item/" + i + ".png"));
			assertEquals(16, img.getWidth()); assertEquals(16, img.getHeight());
			assertTrue(Files.exists(RES.resolve("models/item/" + i + ".json")));
		}
		for (String b : new String[] {"zumbi", "afogado", "mumia"}) {
			assertTrue(pt.has("entity.maismutantes." + b + "_mutante"));
			String saque = Files.readString(Path.of("src/main/resources/data/maismutantes/loot_tables/entities/" + b + "_mutante.json"));
			assertTrue(saque.contains(switch (b) { case "zumbi" -> "gosma_de_zumbi"; case "afogado" -> "bucho_de_afogado"; default -> "faixa_da_mumia"; }) && saque.contains("killed_by_player"));
		}
		for (String n : new String[] {"zumbi", "afogado", "mumia", "naco", "gotas", "voltas", "poca_zumbi", "poca_jogador", "poca_vomito", "faixas_voando"}) {
			JsonObject m = json(RES.resolve("modelos/" + n + ".json"));
			var img = ImageIO.read(new File(RES.toFile(), "textures/entity/" + n + ".png"));
			assertEquals(m.get("largura").getAsInt(), img.getWidth(), n); assertEquals(m.get("altura").getAsInt(), img.getHeight(), n);
		}
	}
}
