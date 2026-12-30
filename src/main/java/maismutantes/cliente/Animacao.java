package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Uma animação de arte-nether/pronto, com giro, lugar e tamanho (que pode ser diferente em cada direção) de cada peça por quadro. Um quadro dura 1,2 tick. */
final class Animacao {
	static final float TICKS_POR_QUADRO = 1.2F;

	final int quadros;
	private final Map<String, float[][]> giro = new HashMap<>(), lugar = new HashMap<>(), tamanho = new HashMap<>();

	private Animacao(JsonObject o) {
		quadros = o.has("quadros") ? o.get("quadros").getAsInt() : 1;
		for (var e : o.getAsJsonObject("partes").entrySet()) {
			JsonObject q = e.getValue().getAsJsonObject();
			if (q.has("rotacao")) giro.put(e.getKey(), le(q.getAsJsonArray("rotacao"), false));
			if (q.has("pivo")) lugar.put(e.getKey(), le(q.getAsJsonArray("pivo"), false));
			if (q.has("escala")) tamanho.put(e.getKey(), le(q.getAsJsonArray("escala"), true));
		}
	}

	static Map<String, Animacao> todas(String nome) {
		Map<String, Animacao> m = new HashMap<>();
		for (var e : Forma.ler("animacoes/" + nome).entrySet()) m.put(e.getKey(), new Animacao(e.getValue().getAsJsonObject()));
		return m;
	}

	/** Lista de quadros, ou uma pose só. Na escala, um número sozinho vale para as três direções. */
	private static float[][] le(JsonArray a, boolean escala) {
		if (!escala && a.get(0).isJsonPrimitive()) return new float[][] {Forma.numeros(a)};
		float[][] r = new float[a.size()][];
		for (int i = 0; i < r.length; i++) {
			JsonElement x = a.get(i);
			r[i] = x.isJsonPrimitive() ? new float[] {x.getAsFloat(), x.getAsFloat(), x.getAsFloat()} : Forma.numeros(x);
		}
		return r;
	}

	/** Põe a forma no quadro (com fração). "peso" mistura com a pose em que ela já está: 0 não muda, 1 é só a animação. */
	void poe(Forma f, float quadro, float peso, boolean laco) {
		if (peso <= 0) return;
		giro.forEach((n, q) -> { float[] r = entre(q, quadro, laco, true); ModelPart p = f.pecas.get(n).parte; p.setRotation(Mth.lerp(peso, p.xRot, r[0] * Mth.DEG_TO_RAD), Mth.lerp(peso, p.yRot, r[1] * Mth.DEG_TO_RAD), Mth.lerp(peso, p.zRot, r[2] * Mth.DEG_TO_RAD)); });
		lugar.forEach((n, q) -> { float[] r = entre(q, quadro, laco, false); ModelPart p = f.pecas.get(n).parte; p.setPos(Mth.lerp(peso, p.x, r[0]), Mth.lerp(peso, p.y, r[1]), Mth.lerp(peso, p.z, r[2])); });
		tamanho.forEach((n, q) -> { float[] r = entre(q, quadro, laco, false); ModelPart p = f.pecas.get(n).parte; p.xScale = Mth.lerp(peso, p.xScale, r[0]); p.yScale = Mth.lerp(peso, p.yScale, r[1]); p.zScale = Mth.lerp(peso, p.zScale, r[2]); });
	}

	private static float[] entre(float[][] q, float f, boolean laco, boolean giro) {
		if (!laco) f = Mth.clamp(f, 0, q.length - 1);
		int i = Mth.floor(f);
		float s = f - i;
		float[] a = q[laco ? Math.floorMod(i, q.length) : i], b = q[laco ? Math.floorMod(i + 1, q.length) : Math.min(i + 1, q.length - 1)], r = new float[3];
		for (int k = 0; k < 3; k++) r[k] = a[k] + s * (giro ? Mth.wrapDegrees(b[k] - a[k]) : b[k] - a[k]);
		return r;
	}
}
