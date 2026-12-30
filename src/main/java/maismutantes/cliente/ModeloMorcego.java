package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import maismutantes.MorcegoMutante;
import maismutantes.Mutante;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Desenho aprovado: Morcego A, "orelhas em V", com as três poses aprovadas (no chão, voando, pendurado). O modelo passa de uma para a outra e mexe por cima. */
public class ModeloMorcego extends HierarchicalModel<Mutante> {
	private record Lugar(Vector3f onde, Quaternionf giro) { }
	private static final String[] LADOS = {"e", "d"};
	private static Map<String, Map<String, Lugar>> poses;

	private final ModelPart raiz;
	private final Map<String, ModelPart> pecas = new LinkedHashMap<>();

	public ModeloMorcego(ModelPart raiz) {
		super(RenderType::entityCutout);       // com o avesso escondido, as asas, sem grossura, não piscam
		this.raiz = raiz;
		junta("corpo", raiz);
		for (String n : new String[] {"cabeca", "braco_e", "braco_d", "perna_e", "perna_d"}) junta(n, pecas.get("corpo"));
		for (String l : LADOS) { junta("orelha_" + l, pecas.get("cabeca")); junta("antebraco_" + l, pecas.get("braco_" + l)); junta("mao_" + l, pecas.get("antebraco_" + l)); }
		if (poses == null) poses = ler();
	}
	private void junta(String n, ModelPart pai) { pecas.put(n, pai.getChild(n)); }
	private static Map<String, Map<String, Lugar>> ler() {
		try (var f = ModeloMorcego.class.getResourceAsStream("/assets/maismutantes/modelos/morcego_poses.json")) {
			JsonObject o = JsonParser.parseReader(new InputStreamReader(f, StandardCharsets.UTF_8)).getAsJsonObject();
			Map<String, Map<String, Lugar>> r = new LinkedHashMap<>();
			for (var pose : o.entrySet()) {
				Map<String, Lugar> m = new LinkedHashMap<>();
				for (var e : pose.getValue().getAsJsonObject().entrySet()) {
					JsonArray p = e.getValue().getAsJsonArray().get(0).getAsJsonArray(), g = e.getValue().getAsJsonArray().get(1).getAsJsonArray();
					m.put(e.getKey(), new Lugar(new Vector3f(p.get(0).getAsFloat(), p.get(1).getAsFloat(), p.get(2).getAsFloat()), Junta.graus(g.get(0).getAsFloat(), g.get(1).getAsFloat(), g.get(2).getAsFloat())));
				}
				r.put(pose.getKey(), m);
			}
			return r;
		} catch (IOException x) { throw new UncheckedIOException(x); }
	}
	@Override public ModelPart root() { return raiz; }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		MorcegoMutante b = (MorcegoMutante) m;
		float p = idade - m.tickCount;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, suave(b.voo(p)), suave(b.pende(p)), suave(b.fecha(p)), b.golpe(), b.tempoGolpe(p));
	}
	private static float suave(float t) { return t * t * (3 - 2 * t); }

	private void passa(String pose, float quanto) {
		if (quanto <= 0) return;
		var alvo = poses.get(pose);
		pecas.forEach((n, p) -> {
			Lugar l = alvo.get(n);
			p.x = Mth.lerp(quanto, p.x, l.onde.x); p.y = Mth.lerp(quanto, p.y, l.onde.y); p.z = Mth.lerp(quanto, p.z, l.onde.z);
			Junta.poe(p, Junta.de(p).slerp(l.giro, quanto));
		});
	}

	/** Só contas, para poder ser provado fora do jogo. voo, pende e fecha vão de 0 a 1. */
	void anima(float passo, float forca, float idade, float giro, float inclina, float voo, float pende, float fecha, int golpe, float t) {
		raiz.getAllParts().forEach(ModelPart::resetPose);
		passa("voo", voo);
		passa("pendurado", pende);
		float chao = (1 - voo) * (1 - pende), anda = forca * chao, aberta = voo * (1 - fecha) * (1 - pende);
		boolean avisa = golpe == MorcegoMutante.AVISO, mergulha = golpe == MorcegoMutante.MERGULHO, tonto = golpe == MorcegoMutante.TONTO;
		float ergue = avisa ? Mth.clamp(t / 8, 0, 1) : 0, bate = idade * (avisa ? .9F : .42F);
		ModelPart corpo = pecas.get("corpo"), cabeca = pecas.get("cabeca");

		corpo.y += Mth.sin(idade * .08F) * .3F * chao - Mth.cos(bate) * 1.6F * aberta;
		if (mergulha) Junta.fora(corpo, .75F * Mth.clamp(t / 4, 0, 1), 0, 0);
		Junta.fora(corpo, -.3F * ergue, 0, Mth.sin(passo * .5F) * .05F * anda + (tonto ? Mth.sin(t * .5F) * .06F : 0));
		Junta.fora(corpo, 0, 0, Mth.sin(idade * .05F) * .03F * pende);

		for (int l = 0; l < 2; l++) {
			float lado = l == 0 ? 1 : -1, fase = passo * .55F + l * Mth.PI;
			ModelPart braco = pecas.get("braco_" + LADOS[l]), ante = pecas.get("antebraco_" + LADOS[l]), mao = pecas.get("mao_" + LADOS[l]), perna = pecas.get("perna_" + LADOS[l]), orelha = pecas.get("orelha_" + LADOS[l]);
			// batida: o braço puxa, o antebraço e a ponta chegam depois
			float b = Mth.sin(bate), b2 = Mth.sin(bate - .9F), b3 = Mth.sin(bate - 1.6F);
			Junta.dentro(braco, 0, -fecha * .75F * lado * voo, (b * .42F * aberta - ergue * .35F) * lado);
			Junta.dentro(ante, 0, -fecha * .55F * lado * voo, (b2 * .28F * aberta - ergue * .1F) * lado);
			Junta.dentro(mao, 0, -fecha * .5F * lado * voo, b3 * .25F * aberta * lado);
			// no chão, o braço vai com a perna do outro lado
			Junta.fora(braco, 0, Mth.cos(fase) * .28F * anda * lado, -Math.max(0, Mth.sin(fase)) * .16F * anda * lado);
			Junta.fora(perna, Mth.cos(fase + Mth.PI) * .55F * anda + Mth.sin(idade * .11F + l) * .08F * aberta, 0, 0);
			Junta.fora(orelha, Mth.sin(idade * .06F + l) * .03F + ergue * .3F - (mergulha ? .5F * Mth.clamp(t / 4, 0, 1) : 0) - (tonto ? .5F : 0), 0, Mth.sin(idade * .05F + l * 2) * .03F * lado);
		}
		if (golpe == MorcegoMutante.PATADA) {      // ergue o braço e desce no instante em que o servidor fere
			float e = MorcegoMutante.ERGUE, sobe = t < e - 3 ? Mth.sin(Mth.clamp(t / (e - 4), 0, 1) * Mth.HALF_PI) : Mth.clamp((e - t) / 3, -.35F, 1);
			if (t > e) sobe = -.35F * Mth.clamp(1 - (t - e) / 8, 0, 1);
			Junta.fora(pecas.get("braco_e"), -sobe * .9F, 0, -Math.max(0, sobe) * .5F);
			Junta.fora(corpo, -sobe * .12F, 0, 0);
		}
		// A cabeça olha no rumo do mundo, qualquer que seja a inclinação do corpo; dormindo, não
		float olha = (1 - pende) * (mergulha || tonto ? 0 : 1);
		if (olha > 0) {
			Quaternionf c = Junta.de(corpo), q = new Quaternionf(c).invert().rotateY(Mth.clamp(giro, -60, 60) * Mth.DEG_TO_RAD * .8F * olha).rotateX(Mth.clamp(inclina, -35, 40) * Mth.DEG_TO_RAD * .7F * olha).mul(c).mul(Junta.de(cabeca));
			Junta.poe(cabeca, q);
		}
	}
}
