package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.Map;
import maismutantes.Besta;
import maismutantes.Besta.Estado;
import maismutantes.Mutante;
import maismutantes.MutanteZoglin;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Hoglin e Zoglin: andar, respirar e olhar em código; os golpes, pelas animações aprovadas, no compasso do servidor. */
public class ModeloBesta extends HierarchicalModel<Mutante> {
	final Forma forma;
	final Forma.Tinta principal;
	private final Map<String, Filme> filmes;

	public ModeloBesta(String nome) {
		forma = new Forma(nome, (t, x, y) -> false);
		filmes = Filme.ler(nome);
		principal = forma.tintas.stream().filter(t -> t.textura().contains("/entity/")).findFirst().orElseThrow();
	}

	@Override public ModelPart root() { return forma.raiz; }
	/** Onde o AjustesNostalgicMagic põe o chapéu do Hats; é achado pelo nome. */
	public float[] lugarDoChapeu(PoseStack p) { return forma.chapeu(p, "cabeca/cb", 0, -4.05F, -11, 16); }
	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) { forma.desenha(principal, p, v, luz, marca, r, g, b, a); }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		Besta b = (Besta) m;
		anima(passo, Math.min(forca, 1), idade, giro, inclina, b.estado(), b.tempoEstado(idade - m.tickCount), m instanceof MutanteZoglin z && z.levantou());
	}

	/** Só contas, para poder ser provado fora do jogo. */
	void anima(float passo, float forca, float idade, float giro, float inclina, Estado e, float t, boolean levantou) {
		forma.parada();
		boolean livre = e == Estado.NADA || e == Estado.CABECADA;
		if (livre || t < 3) anda(passo, forca, idade, giro, inclina);        // nos 3 primeiros ticks de um golpe, mistura com a pose de antes
		float entra = Math.min(1, t / 3), quadro = t * Filme.RITMO;
		switch (e) {
			case CABECADA -> cabecada(t);
			case AVISO -> filmes.get("investida_aviso").poe(forma, quadro, entra);
			case CORRIDA -> filmes.get("investida_corrida").poe(forma, quadro * 1.6F, 1);
			case ARREMESSO -> filmes.get("investida_arremesso").poe(forma, quadro, 1);
			case BATIDA -> filmes.get("investida_batida").poe(forma, quadro, 1);
			case TONTO -> filmes.get("tonto").poe(forma, quadro, 1);
			case ATAQUE -> filmes.get("ataque").poe(forma, Filme.liga(t, 0, 0, MutanteZoglin.GOLPE_1, 15, MutanteZoglin.GOLPE_2, 22, e.dura, 30), entra);
			case CAIDO -> filmes.get("cair").poe(forma, quadro, entra);
			case LEVANTA -> filmes.get("levantar").poe(forma, quadro, 1);
			default -> { }
		}
		// Fogo: ondula sempre; na segunda vida do Zoglin fica 20% maior
		float maior = !levantou || e == Estado.CAIDO ? 1 : e == Estado.LEVANTA ? 1 + .2F * Mth.clamp((t - 40) / 16, 0, 1) : 1.2F;
		int i = 0;
		for (Forma.Peca q : forma.pecas.values()) {
			String n = q.nome.substring(q.nome.lastIndexOf('/') + 1);
			if (!n.startsWith("zfo") && !n.startsWith("zaf") && !n.equals("zo")) continue;
			q.parte.zRot += Mth.sin(idade * .12F + i) * .05F;
			q.parte.yScale *= 1 + Mth.sin(idade * .23F + i++ * 1.7F) * .06F;
			q.parte.xScale *= maior; q.parte.yScale *= maior; q.parte.zScale *= maior;
		}
	}

	private void anda(float passo, float forca, float idade, float giro, float inclina) {
		float a = Mth.cos(passo * .55F) * .6F * forca, respira = Mth.sin(idade * .08F);
		peca("fd").xRot += a; peca("te").xRot += a;
		peca("fe").xRot -= a; peca("td").xRot -= a;
		ModelPart corpo = peca("c"), cabeca = peca("cabeca");
		float pulo = Math.abs(Mth.sin(passo * .55F)) * -.8F * forca + respira * .2F;
		corpo.y += pulo;
		corpo.zRot += Mth.sin(passo * .55F) * .03F * forca;
		cabeca.y += pulo;
		cabeca.yRot += Mth.clamp(giro, -45, 45) * Mth.DEG_TO_RAD * .7F;
		cabeca.xRot += Mth.clamp(inclina, -30, 30) * Mth.DEG_TO_RAD * .6F + respira * .02F + Mth.cos(passo * 1.1F) * .04F * forca;
		peca("cabeca/cb/oe").zRot += Mth.sin(idade * .06F) * .05F + Mth.abs(a) * .3F;
		peca("cabeca/cb/od").zRot -= Mth.sin(idade * .06F) * .05F + Mth.abs(a) * .3F;
		for (String c : new String[] {"co1", "co2"}) if (forma.pecas.containsKey(c)) { peca(c).xRot += Mth.sin(passo * .55F + 1) * .25F * forca + respira * .03F; peca(c).zRot += Mth.cos(idade * .05F) * .03F; }
	}
	private ModelPart peca(String n) { return forma.pecas.get(n).parte; }

	/** PROVISÓRIA: a cabeçada de perto não tem animação aprovada. Abaixa até o tick 8 e sobe de uma vez até o 11, quando fere. */
	private void cabecada(float t) {
		float baixa = Filme.liga(t, 0, 0, 7, 1, 8, 1, 11, -1, 14, -1, 24, 0);
		peca("cabeca").xRot += baixa * (baixa > 0 ? .28F : .45F);
		peca("cabeca").z += baixa > 0 ? baixa * 2 : baixa * 3;
		peca("c").xRot += baixa * .08F;
	}
}
