package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import maismutantes.CuboMagmaMutante;
import maismutantes.Mutante;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Move o Cubo de Magma: apoiado nos punhos, respira como gelatina; os golpes são as animações da arte, no tempo do servidor. */
class ModeloCubo extends ModeloLutador {
	/** Quadros da arte: sai do chão, começa a descer, último antes de bater, bate. */
	private static final float SAI = 14, DESCE = 24, QUASE = 28, BATE = 29;

	ModeloCubo(Forma f) { super(f, "cubo_de_magma"); }

	/** Onde o AjustesNostalgicMagic põe o chapéu do Hats; é achado pelo nome. */
	public float[] lugarDoChapeu(PoseStack p) { return forma.chapeu(p, "raiz/c", 0, -26, 0, 22); }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		CuboMagmaMutante c = (CuboMagmaMutante) m;
		float parcial = idade - m.tickCount;
		anima(passo * (c.pequeno() ? 1 : .55F), Math.min(forca, 1), idade, giro, c.golpe(), c.tempoGolpe(parcial), !c.pequeno() && c.deathTime > 0 ? c.deathTime + parcial : 0);
	}

	/** Só contas, para poder ser provado fora do jogo. */
	void anima(float passo, float forca, float idade, float giro, int golpe, float t, float morte) {
		forma.parada();
		animas.get("pulo").poe(forma, 0, 1, false);        // a pose de pé: os punhos encostam no chão
		float anda = Mth.sin(passo * .6F), incha = Mth.sin(idade * .09F) * .018F, pula = Math.abs(Mth.cos(passo * .6F)) * forca;
		ModelPart raiz = p("raiz"), corpo = p("raiz/c");
		raiz.yScale *= 1 + incha + pula * .05F;
		raiz.xScale *= 1 - incha * .6F - pula * .025F;
		raiz.zScale = raiz.xScale;
		raiz.y -= pula * 1.2F;
		corpo.zRot += anda * .06F * forca;
		corpo.yRot += Mth.clamp(giro, -40, 40) * Mth.DEG_TO_RAD * .35F;
		p("raiz/b-1").xRot += anda * .45F * forca;
		p("raiz/b1").xRot -= anda * .45F * forca;
		p("raiz/p-1").xRot -= anda * .5F * forca;
		p("raiz/p1").xRot += anda * .5F * forca;

		float q = t / Animacao.TICKS_POR_QUADRO;
		if (morte > 0) { animas.get("divisao").poe(forma, morte / Animacao.TICKS_POR_QUADRO, entra(morte), false); return; }
		switch (golpe) {
			case CuboMagmaMutante.PULO -> animas.get("pulo").poe(forma, quadroDoPulo(t), entra(t), false);
			case CuboMagmaMutante.ESMAGA -> animas.get("pulo").poe(forma, BATE + q, 1, false);
			case CuboMagmaMutante.SOCO -> animas.get("soco_no_chao").poe(forma, q, entra(t), false);
			case CuboMagmaMutante.NASCE -> animas.get("nascer").poe(forma, q, 1, false);
			default -> { }
		}
	}

	/** O salto muda de duração conforme o teto e a distância: no ar, os punhos ficam erguidos até o servidor avisar que bateu. */
	static float quadroDoPulo(float t) {
		if (t < CuboMagmaMutante.DECOLA) return SAI * t / CuboMagmaMutante.DECOLA;
		float q = SAI + (t - CuboMagmaMutante.DECOLA) / Animacao.TICKS_POR_QUADRO;
		return q < DESCE ? q : Math.min(QUASE, DESCE + (q - DESCE) * .5F);
	}
}
