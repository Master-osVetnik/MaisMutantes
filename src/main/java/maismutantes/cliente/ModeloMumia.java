package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import maismutantes.MumiaMutante;
import maismutantes.Mutante;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;

/** Desenho aprovado: Zumbi do Deserto A, "Múmia". As pontas soltas das mãos somem quando são lançadas e depois voltam. */
public class ModeloMumia extends EntityModel<Mutante> {
	private static final String[] MAOS = {"fita_md1", "fita_md2", "fita_me1", "fita_me2"}, FITAS = {"fita_md1", "fita_md2", "fita_me1", "fita_me2", "fita_cab", "fita_q"};
	final ModeloDePoses m;
	public ModeloMumia(ModelPart raiz) { super(RenderType::entityCutoutNoCull); m = new ModeloDePoses("mumia", raiz, true); }

	@Override public void setupAnim(Mutante e, float passo, float forca, float idade, float giro, float inclina) {
		MumiaMutante a = (MumiaMutante) e;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, a.golpe(), a.tempoGolpe(idade - e.tickCount), a.semFaixas());
	}

	void anima(float passo, float forca, float idade, float giro, float inclina, int golpe, float t, boolean semFaixas) {
		m.zera();
		boolean lanca = golpe == MumiaMutante.LANCA;
		if (semFaixas && !lanca) m.passa("segura", .8F);
		if (lanca) {
			m.entra("aviso", t, 0, 12);
			m.entra("lanca", t, MumiaMutante.SOLTA - 3, MumiaMutante.SOLTA + 1);
			m.passa("segura", ModeloDePoses.suave((t - MumiaMutante.LANCA_FIM + 9) / 9) * .8F);
		} else if (golpe == MumiaMutante.SOCO) {
			float b = MumiaMutante.BATE, sobe = t < b - 3 ? ModeloDePoses.suave(t / (b - 4)) : t < b ? 1 - (t - b + 3) * .5F : -.5F * Math.max(0, 1 - (t - b) / (MumiaMutante.SOCO_FIM - b));
			Junta.fora(m.p("braco_d"), -sobe * 1.2F, 0, 0);
			Junta.fora(m.p("braco_e"), -sobe * 1.2F, 0, 0);
			Junta.fora(m.p("corpo"), -sobe * .22F, 0, 0);
		}
		float anda = lanca ? 0 : forca, fase = passo * .5F;
		Junta.fora(m.p("perna_d"), Mth.cos(fase) * .5F * anda, 0, 0);
		Junta.fora(m.p("perna_e"), -Mth.cos(fase) * .5F * anda, 0, 0);
		Junta.fora(m.p("corpo"), 0, 0, Mth.sin(fase) * .05F * anda + Mth.sin(idade * .05F) * .015F);
		Junta.fora(m.p("braco_d"), Mth.sin(idade * .067F) * .04F, 0, 0);
		Junta.fora(m.p("braco_e"), -Mth.sin(idade * .067F) * .04F, 0, 0);
		if (!lanca) m.olha("cabeca", "corpo", giro, inclina, 1);
		boolean faltam = lanca ? t >= MumiaMutante.SOLTA : semFaixas;
		for (String n : MAOS) m.p(n).visible = !faltam;
		for (int i = 0; i < FITAS.length; i++) for (String s : new String[] {"", "b", "c"}) {
			float a = s.isEmpty() ? .05F : .08F;
			Junta.dentro(m.p(FITAS[i] + s), Mth.sin(idade * .1F + i * 1.4F - s.length() * .8F) * a + forca * .06F * Mth.sin(passo * .5F + i), 0, 0);
		}
	}
	public float[] lugarDoChapeu(PoseStack p) { return m.chapeu(p, 0, -13.2F, -.5F, 13, "corpo", "cabeca"); }
	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int sobre, float r, float g, float b, float a) { m.raiz.render(p, v, luz, sobre, r, g, b, a); }
}
