package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Predicate;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Uma forma e as poses aprovadas dela (posição, giro e escala de cada peça), exportadas de arte-futuro/v3-zumbi. Só contas: serve no jogo e nos testes. */
class ModeloDePoses {
	private record Lugar(Vector3f onde, Quaternionf giro, Vector3f escala) { }
	private static final Map<String, Map<String, Map<String, Lugar>>> LIDAS = new LinkedHashMap<>();

	final ModelPart raiz;
	final Map<String, ModelPart> pecas = new LinkedHashMap<>();
	private final Map<String, Map<String, Lugar>> poses;

	/** As caixas já existem quando a peça nasce, como o Oculus precisa. */
	ModeloDePoses(String nome, ModelPart raiz, boolean temPoses) {
		this.raiz = raiz;
		junta(ModeloMutante.ler(nome).getAsJsonArray("pecas"), raiz);
		poses = temPoses ? LIDAS.computeIfAbsent(nome, ModeloDePoses::ler) : Map.of();
	}
	ModeloDePoses(String nome, boolean temPoses) { this(nome, ModeloMutante.camada(nome).bakeRoot(), temPoses); }

	private void junta(JsonArray lista, ModelPart pai) {
		for (JsonElement x : lista) {
			String n = x.getAsJsonObject().get("n").getAsString();
			ModelPart p = pai.getChild(n);
			pecas.put(n, p);
			junta(x.getAsJsonObject().getAsJsonArray("f"), p);
		}
	}
	private static Map<String, Map<String, Lugar>> ler(String nome) {
		JsonObject o = ModeloMutante.ler(nome + "_poses");
		Map<String, Map<String, Lugar>> r = new LinkedHashMap<>();
		for (var pose : o.entrySet()) {
			Map<String, Lugar> m = new LinkedHashMap<>();
			for (var e : pose.getValue().getAsJsonObject().entrySet()) {
				JsonArray a = e.getValue().getAsJsonArray();
				Vector3f g = tres(a.get(1));
				m.put(e.getKey(), new Lugar(tres(a.get(0)), Junta.graus(g.x, g.y, g.z), tres(a.get(2))));
			}
			r.put(pose.getKey(), m);
		}
		return r;
	}
	private static Vector3f tres(JsonElement x) { JsonArray a = x.getAsJsonArray(); return new Vector3f(a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()); }

	ModelPart p(String n) { ModelPart q = pecas.get(n); if (q == null) throw new IllegalArgumentException("Sem a peça " + n); return q; }
	static float suave(float t) { t = Mth.clamp(t, 0, 1); return t * t * (3 - 2 * t); }

	/** Volta à pose de pé, com tudo à mostra. */
	void zera() { raiz.getAllParts().forEach(q -> { q.resetPose(); q.xScale = q.yScale = q.zScale = 1; q.visible = true; }); }

	void passa(String pose, float quanto) { passa(pose, quanto, n -> true); }
	/** Leva as peças escolhidas da pose atual para a pedida: 0 não muda nada, 1 chega nela. */
	void passa(String pose, float quanto, Predicate<String> quais) {
		if (quanto <= 0) return;
		float k = Math.min(1, quanto);
		var alvo = poses.get(pose);
		if (alvo == null) throw new IllegalArgumentException("Sem a pose " + pose);
		pecas.forEach((n, p) -> {
			Lugar l = alvo.get(n);
			if (l == null || !quais.test(n)) return;
			p.x = Mth.lerp(k, p.x, l.onde.x); p.y = Mth.lerp(k, p.y, l.onde.y); p.z = Mth.lerp(k, p.z, l.onde.z);
			p.xScale = Mth.lerp(k, p.xScale, l.escala.x); p.yScale = Mth.lerp(k, p.yScale, l.escala.y); p.zScale = Mth.lerp(k, p.zScale, l.escala.z);
			Junta.poe(p, Junta.de(p).slerp(l.giro, k));
		});
	}
	/** A pose entra entre dois instantes do golpe. */
	void entra(String pose, float t, float de, float ate) { passa(pose, suave((t - de) / (ate - de))); }

	/** Vira a cabeça no rumo do mundo, qualquer que seja a inclinação do corpo que a segura. */
	void olha(String cabeca, String corpo, float giro, float inclina, float quanto) {
		if (quanto <= 0) return;
		ModelPart c = p(cabeca);
		Quaternionf b = Junta.de(p(corpo));
		Junta.poe(c, new Quaternionf(b).invert().rotateY(Mth.clamp(giro, -55, 55) * Mth.DEG_TO_RAD * .8F * quanto).rotateX(Mth.clamp(inclina, -35, 40) * Mth.DEG_TO_RAD * .7F * quanto).mul(b).mul(Junta.de(c)));
	}

	/** Para o AjustesNostalgicMagic: leva "p" ao alto da cabeça (1/16 de bloco, a partir da peça) e devolve o tamanho do chapéu, 1 numa cabeça de 8 pontos; 0, sem chapéu, se a cabeça sumiu. */
	float[] chapeu(PoseStack p, float x, float y, float z, float largura, String... caminho) {
		raiz.translateAndRotate(p);
		for (String n : caminho) {
			ModelPart q = p(n);
			if (!q.visible) return new float[] {0};
			q.translateAndRotate(p);
		}
		p.translate(x / 16, y / 16, z / 16);
		return new float[] {largura / 8};
	}

	void desenha(PoseStack p, VertexConsumer v, int luz, int sobre) { raiz.render(p, v, luz, sobre); }
	/** Do mundo para o espaço das peças: y para baixo, chão em 24. Chamar depois de girar para o rumo da criatura. */
	static void espaco(PoseStack p) { p.scale(-1, -1, 1); p.translate(0, -1.501F, 0); }
}
