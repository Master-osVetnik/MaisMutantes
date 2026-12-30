package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import maismutantes.Golpe;
import maismutantes.Mutante;
import maismutantes.MutanteNether;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Move a forma: anda, respira, olha e faz os golpes aprovados, com a arma chegando embaixo no instante em que o servidor fere. */
public class ModeloNether extends HierarchicalModel<Mutante> {
	public final Forma forma;
	/** A textura principal: a que o jogo desenha; as outras vêm logo depois, em camadas. */
	final Forma.Tinta principal;

	public ModeloNether(Forma forma) {
		this.forma = forma;
		principal = forma.tintas.iterator().next();
	}

	@Override public ModelPart root() { return forma.raiz; }
	/** Onde o AjustesNostalgicMagic põe o chapéu do Hats; é achado pelo nome. */
	public float[] lugarDoChapeu(PoseStack p) { return forma.pecas.containsKey("raiz/c/t/cabeca") ? forma.chapeu(p, "raiz/c/t/cabeca", 0, -8, 0, 10) : forma.pecas.containsKey("pd") && forma.pecas.containsKey("c/om1") ? forma.chapeu(p, "c/cabeca", 0, -11.6F, 0, 14.5F) : forma.chapeu(p, "c/cabeca", 0, -10.8F, 0, 13.5F); }
	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) { forma.desenha(principal, p, v, luz, marca, r, g, b, a); }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		MutanteNether n = (MutanteNether) m;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, n.golpe(), n.tempoGolpe(idade - m.tickCount), n.olhandoOuro());
	}

	/** Só contas, para poder ser provado fora do jogo. */
	void anima(float passo, float forca, float idade, float giro, float inclina, Golpe g, float t, boolean ouro) {
		forma.parada();
		if (g != Golpe.NENHUM) {
			Forma.Anima a = forma.animas.getOrDefault("golpe", forma.animas.get(g == Golpe.BRACAO ? "bracao" : "espada"));
			forma.anima(a, peca -> quadro(g, t, peca, a));
		}
		float calma = g == Golpe.NENHUM ? 1 : .25F;
		for (Forma.Peca q : forma.pecas.values()) {
			ModelPart p = q.parte;
			switch (q.nome.substring(q.nome.lastIndexOf('/') + 1)) {
				case "cabeca" -> {
					p.yRot += Mth.clamp(giro, -50, 50) * Mth.DEG_TO_RAD * .7F * calma;
					p.xRot += Mth.clamp(inclina, -35, 35) * Mth.DEG_TO_RAD * .7F * calma + Mth.sin(idade * .07F) * .025F + (ouro ? .3F + Mth.sin(idade * .25F) * .05F : 0);
				}
				case "pd" -> p.xRot += Mth.cos(passo * .55F) * .8F * forca;
				case "pe" -> p.xRot += Mth.cos(passo * .55F + Mth.PI) * .8F * forca;
				case "b-1" -> { if (forma.pecas.containsKey("c/b-1/mao")) balanca(p, passo, forca, idade, calma, 1); }     // com o Martelão, as duas mãos ficam no cabo
				case "b1" -> { if (forma.pecas.containsKey("c/b-1/mao")) balanca(p, passo, forca, idade, calma, -1); else if (!forma.pecas.containsKey("c/b-1")) balanca(p, passo, forca, idade, calma, 1); }
				case "b2" -> { balanca(p, passo, forca, idade, calma, -1); if (ouro) p.xRot -= 1.35F; }
				case "oe" -> p.zRot += Mth.sin(idade * .06F) * .05F - forca * .12F;
				case "od" -> p.zRot -= Mth.sin(idade * .06F) * .05F - forca * .12F;
				default -> { }
			}
		}
		Forma.Peca corpo = forma.pecas.getOrDefault("c", forma.pecas.get("raiz/c"));
		corpo.parte.y += Mth.sin(idade * .08F) * .2F + Math.abs(Mth.sin(passo * .55F)) * -.6F * forca * calma;
	}
	private static void balanca(ModelPart p, float passo, float forca, float idade, float calma, int lado) { p.xRot += (Mth.cos(passo * .55F + Mth.PI) * .35F * forca * lado + Mth.sin(idade * .08F) * .02F) * calma; }

	/** Se esta peça participa do acerto. Meia-lua: direita, esquerda, as duas. Gancho: a esquerda puxa e a direita bate. */
	private static boolean participa(Golpe g, int acerto, String peca) {
		boolean direita = peca.startsWith("c/b-1"), esquerda = peca.startsWith("c/b1");
		if (g == Golpe.MEIA_LUA) return acerto == 2 || (acerto == 0 ? !esquerda : !direita);
		if (g == Golpe.GANCHO) return acerto == 0 ? !direita : !esquerda;
		return true;
	}

	/** Em que quadro da animação aprovada a peça está, no tempo t do golpe. */
	static float quadro(Golpe g, float t, String peca, Forma.Anima a) {
		if (g == Golpe.SALTO) return a.alto() * Math.min(t / 10, 1);
		if (g == Golpe.POUSO) return t < 2 ? Mth.lerp(t / 2, a.alto(), a.fim()) : t < 6 ? a.fim() : Mth.lerp(Math.min(1, (t - 6) / (g.fim - 6)), a.fim(), a.quadros());
		int ultimo = -1;
		for (int i = 0; i < g.acertos.length; i++) {
			if (!participa(g, i, peca)) continue;
			int h = g.acertos[i];
			if (t < h) {
				float sobe = ultimo < 0 ? 0 : ultimo + 3, alto = Math.max(sobe + 1, ultimo < 0 ? h * .7F : h - 4), desce = h - 3;
				if (t >= desce && t >= alto) return Mth.lerp((t - Math.max(alto, desce)) / (h - Math.max(alto, desce)), a.alto(), a.fim());
				if (t >= alto) return a.alto();
				return ultimo < 0 ? a.alto() * t / alto : t < sobe ? a.fim() : Mth.lerp((t - sobe) / (alto - sobe), a.fim(), a.alto());
			}
			ultimo = h;
		}
		return t < ultimo + 3 ? a.fim() : Mth.lerp(Math.min(1, (t - ultimo - 3) / (g.fim - ultimo - 3)), a.fim(), a.quadros());
	}
}
