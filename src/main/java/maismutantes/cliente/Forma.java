package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.ToDoubleFunction;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.util.Mth;
import org.joml.Vector3f;
import org.joml.Vector4f;

/**
 * Forma de um mutante do Nether, lida de assets/maismutantes/nether (exportada de arte-nether/pronto). Cada peça pode usar várias texturas,
 * quase todas do próprio Minecraft, e por isso as faces são guardadas por textura. Não usa o jogo aberto: dá para provar fora dele.
 */
public final class Forma {
	/** Diz se o ponto da textura de um item do jogo é visível, para dar espessura a ele. */
	public interface Pontos { boolean cheio(String textura, int x, int y); }
	/** Uma textura da forma. "brilha": desenhada sempre clara, como os olhos. */
	public record Tinta(String textura, boolean brilha) { }
	/** Animação: rotação e lugar de cada peça por quadro, e os quadros das três últimas poses: no alto, descendo e no fim do golpe. */
	public record Anima(int quadros, int alto, int fim, Map<String, float[][]> rotacao, Map<String, float[][]> pivo) { }

	public final class Peca {
		public final String nome;
		public final ModelPart parte;
		final float[] pivo, rotacao;
		final float escala;
		final List<Peca> filhas = new ArrayList<>();
		final Map<Tinta, List<float[]>> faces = new LinkedHashMap<>();

		Peca(JsonObject o, List<Peca> suas) {
			nome = o.get("nome").getAsString();
			pivo = numeros(o.get("pivo"));
			rotacao = numeros(o.get("rotacao"));
			escala = o.has("escala") ? o.get("escala").getAsFloat() : 1;
			filhas.addAll(suas);
			Map<String, ModelPart> m = new LinkedHashMap<>();
			for (Peca f : suas) m.put(f.nome.substring(f.nome.lastIndexOf('/') + 1), f.parte);
			parte = new ModelPart(List.of(), m);
			parte.setInitialPose(PartPose.offsetAndRotation(pivo[0], pivo[1], pivo[2], rotacao[0] * Mth.DEG_TO_RAD, rotacao[1] * Mth.DEG_TO_RAD, rotacao[2] * Mth.DEG_TO_RAD));
			volta();
		}
		void volta() { parte.resetPose(); parte.xScale = parte.yScale = parte.zScale = escala; }
	}

	public final ModelPart raiz;
	public final Map<String, Peca> pecas = new LinkedHashMap<>();
	public final Set<Tinta> tintas = new LinkedHashSet<>();
	public final Map<String, Anima> animas = new HashMap<>();
	/** Nome da pele: um .png nosso, ou uma receita que diz de que ponto do Minecraft vem cada cor. */
	public final String pele;
	private final List<Peca> topo = new ArrayList<>();

	public Forma(String nome, Pontos pontos) { this(ler("modelos/" + nome), ler("animacoes/" + nome), pontos); }
	/** Peça de vestir (armadura/): uma pele só e sem animação própria. */
	public static Forma vestida(String nome) { return new Forma(ler("armadura/" + nome), new JsonObject(), null); }

	private Forma(JsonObject o, JsonObject movimentos, Pontos pontos) {
		if (o.has("texturas_do_minecraft")) for (var t : o.getAsJsonObject("texturas_do_minecraft").entrySet()) if (!t.getValue().isJsonNull()) TAMANHOS.put(t.getKey(), numeros(t.getValue()));       // NETHER strider, NETHER blaze
		pele = !o.has("pele") ? null : o.get("pele").isJsonPrimitive() ? o.get("pele").getAsString() : o.getAsJsonObject("pele").get("normal").getAsString();
		float[] tamanhoPele = pele == null ? null : numeros(o.get("tamanho_da_pele"));
		JsonArray partes = o.getAsJsonArray("partes");
		topo.addAll(monta(partes, null));
		Map<String, ModelPart> m = new LinkedHashMap<>();
		for (Peca p : topo) m.put(p.nome, p.parte);
		raiz = new ModelPart(List.of(), m);
		for (JsonElement x : partes) veste(pecas.get(x.getAsJsonObject().get("nome").getAsString()), x.getAsJsonObject(), tamanhoPele, pontos);
		for (Peca p : pecas.values()) tintas.addAll(p.faces.keySet());
		for (var e : movimentos.entrySet()) if (e.getValue().getAsJsonObject().has("quadros")) animas.put(e.getKey(), anima(e.getValue().getAsJsonObject()));      // as poses soltas são lidas em Animacao
	}

	private List<Peca> monta(JsonArray partes, String pai) {
		List<Peca> l = new ArrayList<>();
		for (JsonElement x : partes) {
			JsonObject o = x.getAsJsonObject();
			String p = o.get("pai").isJsonNull() ? null : o.get("pai").getAsString();
			if (!java.util.Objects.equals(p, pai)) continue;
			Peca q = new Peca(o, monta(partes, o.get("nome").getAsString()));
			pecas.put(q.nome, q);
			l.add(q);
		}
		return l;
	}

	/** Leva "p" até o alto da cabeça (ponto em 1/16 de bloco, a partir da peça) e devolve o tamanho do chapéu: 1 serve numa cabeça de 8 pontos. */
	float[] chapeu(PoseStack p, String peca, float x, float y, float z, float largura) {
		raiz.translateAndRotate(p);
		for (int i = peca.indexOf('/'); ; i = peca.indexOf('/', i + 1)) {
			Peca q = pecas.get(i < 0 ? peca : peca.substring(0, i));
			if (q != null) q.parte.translateAndRotate(p);
			if (i < 0) break;
		}
		p.translate(x / 16, y / 16, z / 16);
		return new float[] {largura / 8};
	}

	public static JsonObject ler(String nome) {
		try (var f = Forma.class.getResourceAsStream("/assets/maismutantes/nether/" + nome + ".json")) {
			return JsonParser.parseReader(new InputStreamReader(f, StandardCharsets.UTF_8)).getAsJsonObject();
		} catch (IOException x) { throw new UncheckedIOException(x); }
	}
	static float[] numeros(JsonElement x) {
		JsonArray a = x.getAsJsonArray();
		float[] r = new float[a.size()];
		for (int i = 0; i < r.length; i++) r[i] = a.get(i).getAsFloat();
		return r;
	}

	/** NETHER strider, NETHER blaze: o que cada modelo diz em "texturas_do_minecraft". */
	private static final Map<String, float[]> TAMANHOS = new java.util.concurrent.ConcurrentHashMap<>();
	/** Tamanho das texturas do jogo que usamos, no desenho original; pacotes de textura maiores guardam a proporção. */
	static float[] tamanho(String t) {
		if (Bloco.e(t)) return new float[] {16, 16};       // só um quadro: das tiras animadas cuida Bloco
		if (TAMANHOS.containsKey(t)) return TAMANHOS.get(t);       // NETHER strider, NETHER blaze
		if (t.contains("/skeleton/") || t.contains("/slime/")) return new float[] {64, 32};      // NETHER cubo e esqueleto wither
		if (t.contains("/wither/")) return new float[] {64, 64};      // NETHER esqueleto wither
		if (t.contains("/ghast/")) return new float[] {64, 32};       // NETHER ghast
		if (t.contains("/hoglin/")) return new float[] {128, 64};
		if (t.contains("/models/armor/")) return new float[] {64, 32};
		if (t.contains("/piglin/")) return new float[] {64, 64};
		if (t.contains("/item/")) return new float[] {16, 16};
		throw new IllegalArgumentException("Tamanho desconhecido: " + t);
	}

	// ---- faces ---------------------------------------------------------------------------------------------------
	private static final String[] FACES = {"esq", "dir", "cima", "baixo", "frente", "tras"};
	private static final int[][] CANTOS = {{5, 1, 2, 6}, {0, 4, 7, 3}, {5, 4, 0, 1}, {2, 3, 7, 6}, {1, 0, 3, 2}, {4, 5, 6, 7}};
	private static final float[][] NORMAIS = {{1, 0, 0}, {-1, 0, 0}, {0, -1, 0}, {0, 1, 0}, {0, 0, -1}, {0, 0, 1}};

	/** Uma face: 4 cantos (x, y, z, u, v) e a normal, na mesma ordem das caixas do jogo. "r": u1, v1, u2, v2 já de 0 a 1. */
	static float[] face(int f, float[] a, float[] b, float[] r, boolean espelha) {
		float x0 = espelha ? b[0] : a[0], x1 = espelha ? a[0] : b[0];
		float[] q = new float[23];
		for (int i = 0; i < 4; i++) {
			int c = CANTOS[f][i], k = i * 5;
			boolean leste = c == 1 || c == 2 || c == 5 || c == 6;
			q[k] = leste ? x1 : x0;
			q[k + 1] = c % 4 >= 2 ? b[1] : a[1];
			q[k + 2] = c >= 4 ? b[2] : a[2];
			q[k + 3] = i == 0 || i == 3 ? r[2] : r[0];
			q[k + 4] = i < 2 ? r[1] : r[3];
		}
		for (int i = 0; i < 3; i++) q[20 + i] = NORMAIS[f][i] * (espelha && i == 0 ? -1 : 1);
		return q;
	}
	static float[] parte(float u, float v, float w, float h, float[] t) { return new float[] {u / t[0], v / t[1], (u + w) / t[0], (v + h) / t[1]}; }

	private static void veste(Peca p, JsonObject o, float[] tamanhoPele, Pontos pontos) {
		if (o.has("caixas")) for (JsonElement x : o.getAsJsonArray("caixas")) {
			JsonObject c = x.getAsJsonObject();
			String tex = c.get("textura").getAsString();
			float[] t = tex.equals("pele") ? tamanhoPele : tamanho(tex), k = numeros(c.get("canto")), n = numeros(c.get("tamanho")), g = numeros(c.get("crescer")), uv = numeros(c.get("uv"));
			float[] a = {k[0] - g[0], k[1] - g[1], k[2] - g[2]}, b = {k[0] + n[0] + g[0], k[1] + n[1] + g[1], k[2] + n[2] + g[2]};
			float u = uv[0], v = uv[1], w = n[0], h = n[1], d = n[2];
			float[][] r = {parte(u + d + w, v + d, d, h, t), parte(u, v + d, d, h, t), parte(u + d, v, w, d, t), parte(u + d + w, v + d, w, -d, t), parte(u + d, v + d, w, h, t), parte(u + 2 * d + w, v + d, w, h, t)};
			var l = p.faces.computeIfAbsent(new Tinta(tex, c.has("brilha")), q -> new ArrayList<>());
			for (int f = 0; f < 6; f++) l.add(face(f, a, b, r[f], c.has("espelhada")));
		}
		if (o.has("blocos")) for (JsonElement x : o.getAsJsonArray("blocos")) {
			JsonObject c = x.getAsJsonObject();
			String tex = c.get("textura").getAsString();
			float[] t = tamanho(tex), a = numeros(c.get("canto")), n = numeros(c.get("tamanho")), b = {a[0] + n[0], a[1] + n[1], a[2] + n[2]};
			var l = p.faces.computeIfAbsent(new Tinta(tex, c.has("brilha")), q -> new ArrayList<>());
			for (int f = 0; f < 6; f++) if (c.getAsJsonObject("uv_por_face").has(FACES[f])) {
				float[] r = numeros(c.getAsJsonObject("uv_por_face").get(FACES[f]));
				l.add(face(f, a, b, f == 3 ? parte(r[0], r[1] + r[3], r[2], -r[3], t) : parte(r[0], r[1], r[2], r[3], t), false));
			}
		}
		if (o.has("arma")) {
			JsonObject arma = ler("armas/" + o.get("arma").getAsString());
			List<float[]> cubos = new ArrayList<>();
			for (JsonElement x : arma.getAsJsonArray("cubos_lista")) { float[] c = numeros(x); cubos.add(new float[] {c[0], c[1], c[2], c[3], 1, c[4], c[5]}); }
			figura(p, "arma:" + arma.get("textura").getAsString(), numeros(arma.get("tamanho_da_textura")), cubos);
		}
		if (o.has("item_do_minecraft")) {
			JsonObject i = o.getAsJsonObject("item_do_minecraft");
			String tex = i.get("textura").getAsString();
			float e = i.get("tamanho_do_pixel").getAsFloat();
			float[] cabo = numeros(i.get("pixel_do_cabo"));
			List<float[]> cubos = new ArrayList<>();
			for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) if (pontos.cheio(tex, x, y)) cubos.add(new float[] {-e / 2, (y - cabo[1]) * e, -(x - cabo[0] + 1) * e, e, e, x, y});
			figura(p, tex, tamanho(tex), cubos);
		}
	}

	/** Figura com espessura: um cubinho por ponto {x, y, z, grossura, lado, u, v}. As faces escondidas entre vizinhos ficam de fora. */
	private static void figura(Peca p, String tex, float[] t, List<float[]> cubos) {
		Map<Long, Float> grossura = new HashMap<>();
		for (float[] c : cubos) grossura.put(chave(c[5], c[6]), c[3]);
		var l = p.faces.computeIfAbsent(new Tinta(tex, false), q -> new ArrayList<>());
		int[][] vizinho = {null, null, {0, -1}, {0, 1}, {1, 0}, {-1, 0}};       // cima, baixo, frente (u cresce para a frente), trás
		for (float[] c : cubos) {
			float[] a = {c[0], c[1], c[2]}, b = {c[0] + c[3], c[1] + c[4], c[2] + c[4]}, r = parte(c[5] + .1F, c[6] + .1F, .8F, .8F, t);
			for (int f = 0; f < 6; f++) if (vizinho[f] == null || grossura.getOrDefault(chave(c[5] + vizinho[f][0], c[6] + vizinho[f][1]), 0F) < c[3]) l.add(face(f, a, b, r, false));
		}
	}
	private static long chave(float u, float v) { return Math.round(u) * 1000L + Math.round(v); }

	// ---- poses -----------------------------------------------------------------------------------------------------
	private static Anima anima(JsonObject o) {
		JsonArray poses = o.has("poses_principais") ? o.getAsJsonArray("poses_principais") : new JsonArray();      // as que só repetem não têm poses
		int n = poses.size();
		Map<String, float[][]> r = new HashMap<>(), v = new HashMap<>();
		for (var e : o.getAsJsonObject("partes").entrySet()) {
			JsonObject q = e.getValue().getAsJsonObject();
			if (q.has("rotacao")) r.put(e.getKey(), lista(q.getAsJsonArray("rotacao")));
			if (q.has("pivo")) v.put(e.getKey(), lista(q.getAsJsonArray("pivo")));
		}
		return new Anima(o.get("quadros").getAsInt(), n < 3 ? 0 : poses.get(n - 3).getAsJsonObject().get("quadro").getAsInt(), n < 3 ? 0 : poses.get(n - 1).getAsJsonObject().get("quadro").getAsInt(), r, v);
	}
	private static float[][] lista(JsonArray a) { float[][] r = new float[a.size()][]; for (int i = 0; i < r.length; i++) r[i] = numeros(a.get(i)); return r; }

	public void parada() { pecas.values().forEach(Peca::volta); }

	/** Põe cada peça no seu quadro (com fração). Assim um braço pode golpear antes do outro. */
	public void anima(Anima a, ToDoubleFunction<String> quadro) {
		a.rotacao.forEach((n, q) -> { float[] r = entre(q, (float) quadro.applyAsDouble(n), true); ModelPart p = pecas.get(n).parte; p.setRotation(r[0] * Mth.DEG_TO_RAD, r[1] * Mth.DEG_TO_RAD, r[2] * Mth.DEG_TO_RAD); });
		a.pivo.forEach((n, q) -> { float[] r = entre(q, (float) quadro.applyAsDouble(n), false); pecas.get(n).parte.setPos(r[0], r[1], r[2]); });
	}
	private static float[] entre(float[][] q, float f, boolean giro) {
		int i = Mth.floor(f);
		float s = f - i;
		float[] a = q[Math.floorMod(i, q.length)], b = q[Math.floorMod(i + 1, q.length)], r = new float[3];
		for (int k = 0; k < 3; k++) r[k] = a[k] + s * (giro ? Mth.wrapDegrees(b[k] - a[k]) : b[k] - a[k]);
		return r;
	}

	// ---- desenho ---------------------------------------------------------------------------------------------------
	public void desenha(Tinta tinta, PoseStack pose, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) {
		pose.pushPose();
		raiz.translateAndRotate(pose);
		for (Peca p : topo) desenha(p, tinta, pose, v, luz, marca, r, g, b, a);
		pose.popPose();
	}
	private static void desenha(Peca p, Tinta tinta, PoseStack pose, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) {
		if (!p.parte.visible) return;
		pose.pushPose();
		p.parte.translateAndRotate(pose);
		List<float[]> l = p.faces.get(tinta);
		if (l != null) {
			var m = pose.last();
			Vector4f c = new Vector4f();
			Vector3f n = new Vector3f();
			for (float[] q : l) {
				m.normal().transform(n.set(q[20], q[21], q[22])).normalize();
				for (int i = 0; i < 20; i += 5) {
					m.pose().transform(c.set(q[i] / 16, q[i + 1] / 16, q[i + 2] / 16, 1));
					v.vertex(c.x, c.y, c.z, r, g, b, a, q[i + 3], q[i + 4], marca, luz, n.x, n.y, n.z);
				}
			}
		}
		for (Peca f : p.filhas) desenha(f, tinta, pose, v, luz, marca, r, g, b, a);
		pose.popPose();
	}
}
