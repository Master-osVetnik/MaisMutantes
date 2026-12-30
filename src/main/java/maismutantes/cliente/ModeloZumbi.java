package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import maismutantes.Mutante;
import maismutantes.ZumbiMutante;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;

/** Desenho aprovado: Zumbi K, "Meio Derretido", com as poses aprovadas. O modelo passa de uma para a outra e balança os pingos por cima. */
public class ModeloZumbi extends EntityModel<Mutante> {
	private static final String[] PINGOS = {"q1", "q2", "q3", "fc1", "fc2", "de0", "de1"};
	final ModeloDePoses m;
	public ModeloZumbi(ModelPart raiz) { super(RenderType::entityCutoutNoCull); m = new ModeloDePoses("zumbi", raiz, true); }

	@Override public void setupAnim(Mutante e, float passo, float forca, float idade, float giro, float inclina) {
		float p = idade - e.tickCount;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, ((ZumbiMutante) e).golpe(), ((ZumbiMutante) e).tempoGolpe(p), Math.max(0, e.hurtTime - p) / 10);
	}

	/** A poça grande que o acompanha no chão: tamanho (1 = 3 blocos) e altura dos montes; tamanho 0, sem poça. */
	static float[] poca(int golpe, float t) {
		return switch (golpe) {
			case ZumbiMutante.ESPARRAMADO -> new float[] {.95F * ModeloDePoses.suave(t / 6), .4F};
			case ZumbiMutante.LEVANTA_DO_CHAO -> new float[] {.95F * (1 - ModeloDePoses.suave(t / ZumbiMutante.ERGUE_DO_CHAO)), .4F};
			case ZumbiMutante.POCA -> new float[] {.55F + .45F * ModeloDePoses.suave(t / 14), 1};
			case ZumbiMutante.SAINDO -> { float s = ModeloDePoses.suave((t - 8) / (ZumbiMutante.SAI - 8)); yield new float[] {1 - s, 1 - .6F * s}; }
			default -> new float[] {0, 0};
		};
	}

	void anima(float passo, float forca, float idade, float giro, float inclina, int golpe, float t, float dor) {
		m.zera();
		// andar: vai e volta entre as duas poses aprovadas, arrastando o pé derretido
		float c = (Mth.cos(passo * .5F) + 1) / 2, w = golpe == ZumbiMutante.NENHUM || golpe == ZumbiMutante.TAPA ? forca : 0;
		if (w > 0) { float b = w * c; m.passa("andando", b >= 1 ? 0 : (w - b) / (1 - b)); m.passa("andando2", b); }
		boolean chao = false;
		switch (golpe) {
			case ZumbiMutante.TAPA -> {
				float sobe = t < ZumbiMutante.TAPA_BATE ? ModeloDePoses.suave(t / (ZumbiMutante.TAPA_BATE - 3)) : Math.max(-.5F, 1 - (t - ZumbiMutante.TAPA_BATE + 3) * .5F) * Math.max(0, 1 - (t - ZumbiMutante.TAPA_BATE) / 8);
				Junta.fora(m.p("braco_d"), -sobe * 1.1F, 0, 0);
				Junta.fora(m.p("corpo"), -sobe * .15F, sobe * .2F, 0);
			}
			case ZumbiMutante.DESABA -> {
				m.entra("aviso", t, 0, 11);
				m.entra("cai", t, ZumbiMutante.AVISO, ZumbiMutante.AVISO + ZumbiMutante.QUEDA);
				if (t < ZumbiMutante.AVISO) Junta.fora(m.p("queda"), 0, 0, Mth.sin(t * .7F) * .07F * Math.min(1, t / 8));      // balança
			}
			case ZumbiMutante.LEVANTA -> { m.passa("cai", 1); m.entra("parado", t, 2, ZumbiMutante.ERGUE); }
			case ZumbiMutante.ESPARRAMADO -> { m.passa("cai", 1); m.entra("esparramado", t, 0, 5); chao = true; m.p("corpo").zScale *= 1 + Mth.sin(t * .2F) * .05F; }
			case ZumbiMutante.LEVANTA_DO_CHAO -> { m.passa("esparramado", 1); m.entra("levanta", t, 0, 10); m.entra("parado", t, 9, ZumbiMutante.ERGUE_DO_CHAO); chao = t < 9; }
			case ZumbiMutante.POCA -> { m.entra("derrete", t, 0, 8); m.p("queda").y += 34 * ModeloDePoses.suave((t - 7) / 8); m.p("queda").visible = t < 15; chao = true; }
			case ZumbiMutante.SAINDO -> { m.passa("sai", 1); m.p("queda").y += 30 * (1 - ModeloDePoses.suave(t / 9)); m.entra("levanta", t, 9, 20); m.entra("parado", t, 20, ZumbiMutante.SAI); chao = t < 20; }
			default -> { }
		}
		m.p("poca_pe").visible = m.p("poca_v").visible = !chao;
		if (dor > 0 && golpe == ZumbiMutante.NENHUM) m.passa("apanha", dor * .8F);
		if (golpe <= ZumbiMutante.TAPA) { m.olha("cabeca", "corpo", giro, inclina, 1); Junta.fora(m.p("corpo"), Mth.sin(idade * .07F) * .02F, 0, Mth.sin(idade * .05F) * .025F); }
		// tudo o que pende balança devagar, cada fio no seu tempo
		for (int i = 0; i < PINGOS.length; i++) {
			ModelPart q = m.p(PINGOS[i]);
			Junta.fora(q, Mth.sin(idade * .09F + i * 1.3F) * .07F + forca * .1F * Mth.sin(passo * .5F + i), 0, Mth.sin(idade * .07F + i * 2.1F) * .05F);
			q.yScale *= 1 + Mth.sin(idade * .06F + i * 1.7F) * .07F;
		}
	}
	/** O alto da cabeça desce para o lado derretido: o chapéu acompanha, meio torto. */
	public float[] lugarDoChapeu(PoseStack p) { float[] r = m.chapeu(p, -.6F, -11.3F, -.5F, 13, "zumbi", "queda", "corpo", "cabeca"); p.mulPose(com.mojang.math.Axis.ZP.rotationDegrees(18)); return r; }
	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int sobre, float r, float g, float b, float a) { m.raiz.render(p, v, luz, sobre, r, g, b, a); }
}
