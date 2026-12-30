package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import maismutantes.EsqueletoWitherMutante;
import maismutantes.Mutante;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Move o Esqueleto Wither. A terceira cabeça só aparece durante a evolução. */
class ModeloEsqueletoWither extends ModeloLutador {
	/** Na evolução da arte: do 10 ao 26 algo empurra de dentro. É esse trecho que se estica, para dar tempo de fugir; o resto anda no tempo normal. */
	private static final float CURVA = 10, ABRE = 26, FIM = 54;
	private static final float FIM_CURVA = CURVA * Animacao.TICKS_POR_QUADRO, FIM_TREME = EsqueletoWitherMutante.EVOLUI - (FIM - ABRE) * Animacao.TICKS_POR_QUADRO;

	ModeloEsqueletoWither(Forma f) { super(f, "esqueleto_wither"); }

	/** Onde o AjustesNostalgicMagic põe o chapéu do Hats; é achado pelo nome. */
	public float[] lugarDoChapeu(PoseStack p) { return forma.chapeu(p, "c/c1", 0, -8, 0, 8); }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		EsqueletoWitherMutante e = (EsqueletoWitherMutante) m;
		float parcial = idade - m.tickCount;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, e.golpe(), e.tempoGolpe(parcial), e.evoluindo() ? e.tempoEvolucao(parcial) : -1);
	}

	/** Só contas, para poder ser provado fora do jogo. "evolui": ticks desde o começo da evolução, ou -1. */
	void anima(float passo, float forca, float idade, float giro, float inclina, int golpe, float t, float evolui) {
		forma.parada();
		animas.get("andar").poe(forma, passo * 2.6F, forca, true);
		ModelPart c1 = p("c/c1"), c2 = p("c/c2");
		p("c").y += Mth.sin(idade * .08F) * .2F;
		p("c/bz").zRot += Mth.sin(idade * .06F) * .03F;
		p("c/be").zRot -= Mth.sin(idade * .06F) * .04F;

		if (golpe == EsqueletoWitherMutante.BATIDA) animas.get("batida_do_cajado").poe(forma, t / Animacao.TICKS_POR_QUADRO, entra(t), false);
		if (golpe == EsqueletoWitherMutante.CAVEIRAS || golpe == EsqueletoWitherMutante.RAJADA) {
			float fim = golpe == EsqueletoWitherMutante.RAJADA ? EsqueletoWitherMutante.FIM_RAJADA : EsqueletoWitherMutante.FIM_CAVEIRAS, desde = t - EsqueletoWitherMutante.AVISO_CAVEIRA;
			animas.get("lancando_caveira").poe(forma, 0, Mth.clamp(Math.min(t / 8, (fim - t) / 7), 0, 1), false);
			if (desde >= 0 && t < fim) p("c/be").xRot += Math.max(0, 1 - desde % EsqueletoWitherMutante.ENTRE_CAVEIRAS / 5) * .4F;      // o coice de cada caveira
		}
		p("c/c3").visible = evolui >= FIM_CURVA;
		if (evolui >= 0) {
			animas.get("terceira_cabeca").poe(forma, quadroDaEvolucao(evolui), entra(evolui), false);
			// O tremor da arte dura pouco; aqui ele continua, e cada vez mais forte
			float forte = Mth.clamp((evolui - FIM_CURVA) / (FIM_TREME - FIM_CURVA), 0, 1) * (evolui < FIM_TREME ? 1 : .3F);
			p("c").zRot += Mth.sin(idade * 2.3F) * .07F * forte;
			c1.zRot += Mth.sin(idade * 1.9F) * .1F * forte;
			c2.zRot += Mth.sin(idade * 2.1F + 1) * .1F * forte;
			return;
		}
		float olha = Mth.clamp(giro, -45, 45) * Mth.DEG_TO_RAD * .7F, abaixa = Mth.clamp(inclina, -30, 30) * Mth.DEG_TO_RAD * .7F;
		c1.yRot += olha; c2.yRot += olha;
		c1.xRot += abaixa + Mth.sin(idade * .07F) * .03F;
		c2.xRot += abaixa + Mth.sin(idade * .07F + 2) * .03F;
	}

	static float quadroDaEvolucao(float t) {
		if (t < FIM_CURVA) return t / Animacao.TICKS_POR_QUADRO;
		if (t < FIM_TREME) return Mth.lerp((t - FIM_CURVA) / (FIM_TREME - FIM_CURVA), CURVA, ABRE);
		return Math.min(FIM, ABRE + (t - FIM_TREME) / Animacao.TICKS_POR_QUADRO);
	}
}
