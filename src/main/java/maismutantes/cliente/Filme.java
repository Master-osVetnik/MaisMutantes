package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Animação aprovada, quadro a quadro (60 ms cada), com rotação, lugar e tamanho de cada peça. Aceita fração de quadro e mistura com a pose atual. */
final class Filme {
	/** Quadros por tick do jogo. */
	static final float RITMO = 50 / 60F;

	private record Trilha(float[][] rotacao, float[][] pivo, float[][] escala) { }
	final int quadros;
	private final boolean repete;
	private final Map<String, Trilha> trilhas = new LinkedHashMap<>();

	private Filme(JsonObject o) {
		quadros = o.get("quadros").getAsInt();
		repete = o.get("repete").getAsBoolean();
		for (var e : o.getAsJsonObject("partes").entrySet()) {
			JsonObject q = e.getValue().getAsJsonObject();
			trilhas.put(e.getKey(), new Trilha(lista(q.get("rotacao")), lista(q.get("pivo")), lista(q.get("escala"))));
		}
	}
	/** Todas as animações do bicho, pelo nome. */
	static Map<String, Filme> ler(String bicho) {
		Map<String, Filme> m = new HashMap<>();
		Forma.ler("animacoes/" + bicho).entrySet().forEach(e -> m.put(e.getKey(), new Filme(e.getValue().getAsJsonObject())));
		return m;
	}
	private static float[][] lista(JsonElement x) {
		if (x == null) return null;
		JsonArray a = x.getAsJsonArray();
		float[][] r = new float[a.size()][];
		for (int i = 0; i < r.length; i++) {
			if (a.get(i).isJsonArray()) { r[i] = Forma.numeros(a.get(i)); continue; }
			float v = a.get(i).getAsFloat();
			r[i] = new float[] {v, v, v};
		}
		return r;
	}

	/** Põe a forma no quadro. peso: 0 = fica como está, 1 = só o filme. */
	void poe(Forma f, float quadro, float peso) {
		trilhas.forEach((n, t) -> {
			ModelPart p = f.pecas.get(n).parte;
			if (t.rotacao != null) {
				float[] r = entre(t.rotacao, quadro, true);
				p.xRot = gira(p.xRot, r[0], peso); p.yRot = gira(p.yRot, r[1], peso); p.zRot = gira(p.zRot, r[2], peso);
			}
			if (t.pivo != null) { float[] r = entre(t.pivo, quadro, false); p.x = Mth.lerp(peso, p.x, r[0]); p.y = Mth.lerp(peso, p.y, r[1]); p.z = Mth.lerp(peso, p.z, r[2]); }
			if (t.escala != null) { float[] r = entre(t.escala, quadro, false); p.xScale = Mth.lerp(peso, p.xScale, r[0]); p.yScale = Mth.lerp(peso, p.yScale, r[1]); p.zScale = Mth.lerp(peso, p.zScale, r[2]); }
		});
	}
	private static float gira(float de, float graus, float peso) { return de + peso * Mth.wrapDegrees(graus - de * Mth.RAD_TO_DEG) * Mth.DEG_TO_RAD; }

	private float[] entre(float[][] q, float f, boolean giro) {
		if (!repete) f = Mth.clamp(f, 0, q.length - 1);
		int i = Mth.floor(f), n = q.length;
		float s = f - i;
		float[] a = q[Math.floorMod(i, n)], b = q[Math.floorMod(i + 1, n)], r = new float[3];
		for (int k = 0; k < 3; k++) r[k] = a[k] + s * (giro ? Mth.wrapDegrees(b[k] - a[k]) : b[k] - a[k]);
		return r;
	}

	/** Quadro para o tempo t, ligando momentos do servidor (ticks) a quadros do desenho: {tick, quadro, tick, quadro...}. */
	static float liga(float t, float... pontos) {
		for (int i = 2; i < pontos.length; i += 2) if (t <= pontos[i]) return Mth.lerp(Math.max(0, (t - pontos[i - 2]) / (pontos[i] - pontos[i - 2])), pontos[i - 1], pontos[i + 1]);
		return pontos[pontos.length - 1];
	}
}
