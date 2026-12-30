package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * A forma do Ghast Mutante (112 peças em cadeia, 381 caixas), feita para ser barata: os vértices ficam em uma lista só; cada quadro move
 * as peças uma vez e desenha a mesma lista quantas vezes for preciso (o shader desenha o bicho de novo para a sombra). As faces que nunca
 * aparecem, coladas dentro de outra caixa da mesma peça, saem ao carregar. Não usa o jogo aberto: dá para provar fora dele.
 */
public final class FormaGhast {
	/** Base da cabeça no desenho (y para baixo) e o tamanho aprovado. */
	public static final float BASE = 10, ESCALA = 2.677F;

	/** Animação: giro e lugar de cada peça por quadro (null = o do modelo). */
	public record Faixa(int quadros, float msPorQuadro, Quaternionf[][] giro, Vector3f[][] lugar) { }

	final String[] nomes;
	private final int[] pai, comeco;          // comeco[i]..comeco[i + 1]: faces da peça i
	private final Vector3f[] lugar0;
	private final Quaternionf[] giro0;
	private final float[] ponto, uv, normal;  // 12, 8 e 3 números por face
	final int caixas, facesTiradas;
	final Map<String, Faixa> faixas = new HashMap<>();
	private final Map<String, Integer> indice = new HashMap<>();

	// pose de agora
	final Quaternionf[] giro;
	final Vector3f[] lugar;
	private final Matrix4f[] mundo;
	private final float[] pontoAgora, normalAgora;

	public FormaGhast() {
		JsonObject o = Forma.ler("modelos/ghast");
		float[] tam = Forma.numeros(o.get("tamanho_da_pele"));
		JsonArray partes = o.getAsJsonArray("partes");
		int n = partes.size(), total = 0, tiradas = 0;
		nomes = new String[n]; pai = new int[n]; comeco = new int[n + 1];
		lugar0 = new Vector3f[n]; giro0 = new Quaternionf[n]; giro = new Quaternionf[n]; lugar = new Vector3f[n]; mundo = new Matrix4f[n];
		List<float[]> faces = new ArrayList<>();
		for (int i = 0; i < n; i++) {
			JsonObject p = partes.get(i).getAsJsonObject();
			nomes[i] = p.get("nome").getAsString();
			indice.put(nomes[i], i);
			pai[i] = p.get("pai").isJsonNull() ? -1 : indice.get(p.get("pai").getAsString());       // o pai sempre vem antes
			lugar0[i] = vetor(p.get("pivo")); giro0[i] = giro(p.get("rotacao"));
			lugar[i] = new Vector3f(lugar0[i]); giro[i] = new Quaternionf(giro0[i]); mundo[i] = new Matrix4f();
			List<float[][]> cx = new ArrayList<>();
			if (p.has("caixas")) for (JsonElement x : p.getAsJsonArray("caixas")) {
				JsonObject c = x.getAsJsonObject();
				float[] k = Forma.numeros(c.get("canto")), t = Forma.numeros(c.get("tamanho")), g = Forma.numeros(c.get("crescer")), q = Forma.numeros(c.get("uv"));
				cx.add(new float[][] {{k[0] - g[0], k[1] - g[1], k[2] - g[2]}, {k[0] + t[0] + g[0], k[1] + t[1] + g[1], k[2] + t[2] + g[2]}, t, q});
			}
			comeco[i] = faces.size();
			total += cx.size();
			for (float[][] c : cx) {
				float w = c[2][0], h = c[2][1], d = c[2][2], u = c[3][0], v = c[3][1];
				float[][] r = {Forma.parte(u + d + w, v + d, d, h, tam), Forma.parte(u, v + d, d, h, tam), Forma.parte(u + d, v, w, d, tam), Forma.parte(u + d + w, v + d, w, -d, tam), Forma.parte(u + d, v + d, w, h, tam), Forma.parte(u + 2 * d + w, v + d, w, h, tam)};
				for (int f = 0; f < 6; f++) { float[] q = Forma.face(f, c[0], c[1], r[f], false); if (escondida(q, c, cx)) tiradas++; else faces.add(q); }
			}
		}
		comeco[n] = faces.size();
		caixas = total; facesTiradas = tiradas;
		ponto = new float[faces.size() * 12]; uv = new float[faces.size() * 8]; normal = new float[faces.size() * 3];
		for (int f = 0; f < faces.size(); f++) {
			float[] q = faces.get(f);
			for (int c = 0; c < 4; c++) { for (int k = 0; k < 3; k++) ponto[f * 12 + c * 3 + k] = q[c * 5 + k] / 16; uv[f * 8 + c * 2] = q[c * 5 + 3]; uv[f * 8 + c * 2 + 1] = q[c * 5 + 4]; }
			System.arraycopy(q, 20, normal, f * 3, 3);
		}
		pontoAgora = new float[ponto.length]; normalAgora = new float[normal.length];
		for (var e : Forma.ler("animacoes/ghast").entrySet()) faixas.put(e.getKey(), faixa(e.getValue().getAsJsonObject()));
		arma();
	}

	private static Vector3f vetor(JsonElement x) { float[] v = Forma.numeros(x); return new Vector3f(v[0], v[1], v[2]); }
	/** Graus na ordem das peças do jogo. Guardado como quatérnio, para a passagem entre poses nunca dar a volta errada. */
	private static Quaternionf giro(JsonElement x) { float[] v = Forma.numeros(x); return new Quaternionf().rotationZYX(v[2] * Mth.DEG_TO_RAD, v[1] * Mth.DEG_TO_RAD, v[0] * Mth.DEG_TO_RAD); }

	/** A face inteira está encostada ou enfiada em outra caixa da mesma peça. */
	private static boolean escondida(float[] face, float[][] sua, List<float[][]> todas) {
		fora: for (float[][] b : todas) {
			if (b == sua) continue;
			for (int c = 0; c < 4; c++) for (int k = 0; k < 3; k++) {
				float v = face[c * 5 + k] + face[20 + k] * .02F;
				if (v < b[0][k] - .001F || v > b[1][k] + .001F) continue fora;
			}
			return true;
		}
		return false;
	}

	private Faixa faixa(JsonObject o) {
		int n = nomes.length;
		Quaternionf[][] g = new Quaternionf[n][];
		Vector3f[][] l = new Vector3f[n][];
		for (var e : o.getAsJsonObject("partes").entrySet()) {
			int i = indice.get(e.getKey());
			JsonObject q = e.getValue().getAsJsonObject();
			if (q.has("rotacao")) { JsonArray a = q.getAsJsonArray("rotacao"); g[i] = new Quaternionf[a.size()]; for (int k = 0; k < a.size(); k++) g[i][k] = giro(a.get(k)); }
			if (q.has("pivo")) { JsonArray a = q.getAsJsonArray("pivo"); l[i] = new Vector3f[a.size()]; for (int k = 0; k < a.size(); k++) l[i][k] = vetor(a.get(k)); }
		}
		return new Faixa(o.get("quadros").getAsInt(), o.get("ms_por_quadro").getAsFloat(), g, l);
	}
	public int peca(String nome) { return indice.get(nome); }

	// ---- pose -----------------------------------------------------------------------------------------------------
	private java.lang.ref.WeakReference<Object> dono = new java.lang.ref.WeakReference<>(null);
	private float quando;
	/** Se a pose guardada já é a deste bicho neste instante. A forma é uma só para todos, por isso a lembrança fica aqui. */
	boolean jaEsta(Object bicho, float idade) {
		if (dono.get() == bicho && quando == idade) return true;
		dono = new java.lang.ref.WeakReference<>(bicho);
		quando = idade;
		return false;
	}

	private final Quaternionf q = new Quaternionf();
	private final Vector3f v = new Vector3f();

	/** Leva a pose de agora em direção a um quadro da animação: peso 1 = só ela, 0 = nada muda. */
	void mistura(Faixa a, float quadro, float peso) {
		if (peso <= 0) return;
		int i = Mth.floor(quadro);
		float s = quadro - i;
		int de = Math.floorMod(i, a.quadros), ate = Math.floorMod(i + 1, a.quadros);
		for (int p = 0; p < nomes.length; p++) {
			if (a.giro[p] == null) q.set(giro0[p]); else a.giro[p][de].nlerp(a.giro[p][ate], s, q);
			if (a.lugar[p] == null) v.set(lugar0[p]); else a.lugar[p][de].lerp(a.lugar[p][ate], s, v);
			if (peso >= 1) { giro[p].set(q); lugar[p].set(v); } else { giro[p].nlerp(q, peso); lugar[p].lerp(v, peso); }
		}
	}

	/** Acaba a pose: calcula de uma vez onde está cada ponto. */
	void arma() {
		Vector3f t = new Vector3f();
		for (int p = 0; p < nomes.length; p++) {
			Matrix4f m = mundo[p];
			if (pai[p] < 0) m.identity(); else m.set(mundo[pai[p]]);
			m.translate(lugar[p].x / 16, lugar[p].y / 16, lugar[p].z / 16).rotate(giro[p]);
			for (int f = comeco[p]; f < comeco[p + 1]; f++) {
				for (int k = f * 12; k < f * 12 + 12; k += 3) { m.transformPosition(t.set(ponto[k], ponto[k + 1], ponto[k + 2])); pontoAgora[k] = t.x; pontoAgora[k + 1] = t.y; pontoAgora[k + 2] = t.z; }
				m.transformDirection(t.set(normal[f * 3], normal[f * 3 + 1], normal[f * 3 + 2]));
				normalAgora[f * 3] = t.x; normalAgora[f * 3 + 1] = t.y; normalAgora[f * 3 + 2] = t.z;
			}
		}
	}
	/** Onde está a ponta de uma peça, em blocos do jogo a partir da base da cabeça: esquerda, cima e frente. Para as provas. */
	Vector3f lugarNoJogo(int peca) { Vector3f t = mundo[peca].getTranslation(new Vector3f()); return new Vector3f(t.x, BASE / 16 - t.y, -t.z).mul(ESCALA); }
	Matrix4f mundo(int peca) { return mundo[peca]; }
	int faces() { return normal.length / 3; }
	float[] pontos() { return pontoAgora; }

	// ---- desenho --------------------------------------------------------------------------------------------------
	void desenha(PoseStack p, VertexConsumer c, int luz, int marca, float r, float g, float b, float a) {
		Matrix4f m = p.last().pose();
		var mn = p.last().normal();
		Vector3f t = new Vector3f(), n = new Vector3f();
		for (int f = 0, total = faces(); f < total; f++) {
			mn.transform(n.set(normalAgora[f * 3], normalAgora[f * 3 + 1], normalAgora[f * 3 + 2])).normalize();
			for (int i = 0; i < 4; i++) {
				int k = f * 12 + i * 3;
				m.transformPosition(t.set(pontoAgora[k], pontoAgora[k + 1], pontoAgora[k + 2]));
				c.vertex(t.x, t.y, t.z, r, g, b, a, uv[f * 8 + i * 2], uv[f * 8 + i * 2 + 1], marca, luz, n.x, n.y, n.z);
			}
		}
	}
}
