package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import maismutantes.AfogadoMutante;
import maismutantes.Mutante;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;

/** Desenho aprovado: Afogado F, "Inchado". A barriga estufa e murcha por escala; a boca abre cortando a cabeça na linha da boca. */
public class ModeloAfogado extends EntityModel<Mutante> {
	final ModeloDePoses m;
	public ModeloAfogado(ModelPart raiz) { super(RenderType::entityCutoutNoCull); m = new ModeloDePoses("afogado", raiz, true); }

	@Override public void setupAnim(Mutante e, float passo, float forca, float idade, float giro, float inclina) {
		AfogadoMutante a = (AfogadoMutante) e;
		float p = idade - e.tickCount;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, a.nado(p), a.murcha(p), a.golpe(), a.tempoGolpe(p));
	}
	private static boolean pele(String n) { return n.startsWith("barriga") || n.startsWith("tronco"); }

	void anima(float passo, float forca, float idade, float giro, float inclina, float nado, float murcha, int golpe, float t) {
		m.zera();
		nado = ModeloDePoses.suave(nado) * (golpe == 0 ? 1 : 0);
		m.passa("nadando", nado);
		float anda = golpe == 0 ? forca * (1 - nado) : 0, fase = passo * .55F;
		Junta.fora(m.p("perna_d"), Mth.cos(fase) * .75F * anda + Mth.sin(idade * .35F) * .35F * nado, 0, 0);
		Junta.fora(m.p("perna_e"), -Mth.cos(fase) * .75F * anda - Mth.sin(idade * .35F) * .35F * nado, 0, 0);
		Junta.fora(m.p("corpo"), 0, 0, Mth.sin(fase) * .07F * anda);        // bamboleia
		Junta.fora(m.p("braco_d"), -Mth.cos(fase) * .3F * anda + Mth.sin(idade * .17F) * .3F * nado, 0, 0);
		Junta.fora(m.p("braco_e"), Mth.cos(fase) * .3F * anda - Mth.sin(idade * .17F) * .3F * nado, 0, 0);

		if (golpe == AfogadoMutante.VOMITO) {
			m.entra("estufa", t, 0, 15);
			if (t < AfogadoMutante.AVISO) { float treme = Math.min(1, t / 12); m.p("corpo").x += Mth.sin(t * 2.4F) * .35F * treme; }
			m.entra("bote", t, AfogadoMutante.AVISO - 1, AfogadoMutante.JATO);
			m.entra("jato", t, AfogadoMutante.JATO, AfogadoMutante.JATO + 3);
			if (t > AfogadoMutante.JATO && t < AfogadoMutante.SECA) Junta.fora(m.p("cabeca"), Mth.sin(t * 1.9F) * .06F, 0, 0);
			m.entra("murcho", t, AfogadoMutante.JATO + 6, AfogadoMutante.SECA + 5);
			m.passa("parado", ModeloDePoses.suave((t - AfogadoMutante.FIM + 10) / 10), n -> !pele(n));
		} else if (golpe == AfogadoMutante.BARRIGADA) {
			m.passa("murcho", murcha, ModeloAfogado::pele);
			m.entra("encolhe", t, 0, 10);
			m.entra("bate", t, AfogadoMutante.ENCOLHE - 1, AfogadoMutante.BATE);
			m.entra("volta", t, AfogadoMutante.BATE + 2, AfogadoMutante.BATE + 8);
			m.entra("parado", t, AfogadoMutante.BATE + 7, AfogadoMutante.BARRIGA_FIM);
		} else m.passa("murcho", murcha, ModeloAfogado::pele);

		// respira: a barriga nunca fica parada
		for (String n : new String[] {"barriga1", "barriga2"}) { float r = 1 + Mth.sin(idade * .09F) * .015F; m.p(n).xScale *= r; m.p(n).zScale *= r; }
		boolean aberta = m.p("queixo").xRot > .03F;
		m.p("goela").visible = m.p("boch_d").visible = m.p("boch_e").visible = aberta;
		m.p("bochecha").visible = !aberta;
		m.p("pingo").visible = aberta && golpe == AfogadoMutante.VOMITO && (t < AfogadoMutante.JATO || t > AfogadoMutante.SECA);
		if (golpe == 0) m.olha("cabeca", "corpo", giro, inclina, 1 - nado * .6F);
	}
	public float[] lugarDoChapeu(PoseStack p) { return m.chapeu(p, 0, -10.8F, -.5F, 12, "corpo", "cabeca"); }
	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int sobre, float r, float g, float b, float a) { m.raiz.render(p, v, luz, sobre, r, g, b, a); }
}
