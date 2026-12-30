package maismutantes.cliente;

import maismutantes.AxoloteMutante;
import maismutantes.Mutante;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;

/** Desenho aprovado: Axolote C, "juba ao vento". Só se mexe; a forma e a pintura vêm de arte-futuro/v3-axolote-morcego/pronto. */
public class ModeloAxolote extends HierarchicalModel<Mutante> {
	private final ModelPart raiz, corpo, cabeca, cauda, cauda2, cauda3;
	/** [dianteira, traseira][esquerda, direita] e [as três brânquias][esquerda, direita]. */
	private final ModelPart[][] pernas = new ModelPart[2][2], branquias = new ModelPart[3][2];

	public ModeloAxolote(ModelPart raiz) {
		super(RenderType::entityCutout);       // com o avesso escondido, as folhas da juba, sem grossura, não piscam
		this.raiz = raiz;
		corpo = raiz.getChild("corpo");
		cabeca = corpo.getChild("cabeca");
		cauda = corpo.getChild("cauda");
		cauda2 = cauda.getChild("cauda2");
		cauda3 = cauda2.getChild("cauda3");
		for (int l = 0; l < 2; l++) {
			String s = l == 0 ? "e" : "d";
			for (int i = 0; i < 2; i++) pernas[i][l] = raiz.getChild("perna_" + s + i);
			for (int i = 0; i < 3; i++) branquias[i][l] = cabeca.getChild("branquia_" + s + i);
		}
	}
	@Override public ModelPart root() { return raiz; }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		AxoloteMutante a = (AxoloteMutante) m;
		float parcial = idade - m.tickCount;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, a.nado(parcial), a.mole(parcial), a.golpe() == AxoloteMutante.BOTE ? a.tempoGolpe(parcial) : -1);
	}

	/** Só contas, para poder ser provado fora do jogo. "bote": ticks desde o aviso, ou -1. */
	void anima(float passo, float forca, float idade, float giro, float inclina, float nado, float mole, float bote) {
		raiz.getAllParts().forEach(ModelPart::resetPose);
		float vivo = 1 - mole, anda = forca * (1 - nado) * vivo, onda = idade * (.09F + .16F * nado);
		float recua = bote < 0 ? 0 : bote < AxoloteMutante.AVISO ? Mth.sin(Math.min(1, bote / 8) * Mth.HALF_PI) : Math.max(0, 1 - (bote - AxoloteMutante.AVISO) / 2);
		float avanca = bote < AxoloteMutante.AVISO ? 0 : Mth.sin(Mth.clamp((bote - AxoloteMutante.AVISO) / (AxoloteMutante.SALTO + 1F), 0, 1) * Mth.PI);

		corpo.y += (Mth.sin(idade * .08F) * .3F + Mth.sin(idade * .1F) * nado) * vivo + mole * 2.6F;
		corpo.z += recua * 3;
		corpo.yRot += Mth.sin(passo * .5F) * .07F * anda + Mth.sin(onda) * .05F * nado * vivo;
		corpo.zRot += mole * .16F;
		corpo.xRot += nado * vivo * inclina * Mth.DEG_TO_RAD * .6F;

		cabeca.yRot += giro * Mth.DEG_TO_RAD * .55F * vivo - Mth.sin(onda) * .08F * nado * vivo;
		cabeca.xRot += Mth.clamp(inclina * Mth.DEG_TO_RAD, -.5F, .35F) * .7F * vivo * (1 - nado) - recua * .4F + avanca * .35F + mole * .12F;
		cabeca.zRot += mole * .18F;
		cabeca.z -= avanca * 3;

		for (int i = 0; i < 3; i++) for (int l = 0; l < 2; l++) {
			float lado = l == 0 ? 1 : -1, v = Mth.sin(idade * .07F + i * .9F + l * .4F);
			// abre no aviso, deita para trás na água e no salto, e murcha ao fingir
			Junta.fora(branquias[i][l], v * .05F * vivo + mole * (i == 0 ? -.75F : -.25F), (v * .06F * vivo + recua * .45F - avanca * .2F - nado * vivo * .12F) * lado, (mole * (i == 0 ? .35F : .1F) + v * .03F) * lado);
		}
		ModelPart[] rabo = {cauda, cauda2, cauda3};
		for (int i = 0; i < 3; i++) {
			rabo[i].yRot += (Mth.sin(onda - i * .8F) * (.1F + .22F * nado) + Mth.sin(passo * .5F - i * .8F) * .1F * anda) * vivo + mole * .12F;
			rabo[i].xRot += -mole * (i == 0 ? .12F : .02F) + recua * .1F;
		}
		for (int i = 0; i < 2; i++) for (int l = 0; l < 2; l++) {
			ModelPart p = pernas[i][l];
			float lado = l == 0 ? 1 : -1, f = passo * .8F + (i + l) % 2 * Mth.PI;
			Junta.fora(p, nado * vivo * (1.15F + Mth.sin(onda + i + l) * .15F) + mole * (i == 0 ? -.15F : .15F), Mth.cos(f) * .45F * anda, -mole * .95F * lado - nado * vivo * .25F * lado);
			p.y += -Math.max(0, Mth.sin(f)) * 1.8F * anda + mole * 3.5F - nado * vivo * 2;
			if (avanca > 0 && i == 0) Junta.fora(p, -avanca * .7F, 0, 0);
		}
	}
}
