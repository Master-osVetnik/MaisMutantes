package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import maismutantes.GhastMutante;
import maismutantes.GolpeGhast;
import net.minecraft.client.model.EntityModel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Move o Ghast: flutua com as duas animações aprovadas, faz o abraço aprovado e, por enquanto em código, a bola de fogo, a varredura e o chamado. */
public class ModeloGhast<T extends LivingEntity> extends EntityModel<T> {
	final FormaGhast forma;
	private final FormaGhast.Faixa calmo, bravo, abraco;
	private final int cabeca;
	private final int[] bracos, raizes = new int[3], pontas = new int[3];

	public ModeloGhast(FormaGhast forma) {
		this.forma = forma;
		calmo = forma.faixas.get("balanco"); bravo = forma.faixas.get("balanco_atacando"); abraco = forma.faixas.get("abraco");
		cabeca = forma.peca("c");
		bracos = new int[] {forma.peca("c/t0_0"), forma.peca("c/t10_0"), forma.peca("c/t1_0"), forma.peca("c/t9_0")};
		String[] leque = {"c/t1_0", "c/t2", "c/t8"};       // na ordem de GolpeGhast.BRASAS
		for (int i = 0; i < 3; i++) for (int p = 0; p < forma.nomes.length; p++) {
			if (forma.nomes[p].equals(leque[i])) raizes[i] = p;
			if (forma.nomes[p].equals(leque[i]) || forma.nomes[p].startsWith(leque[i] + "/")) pontas[i] = p;       // a última da cadeia
		}
	}

	/** Onde o AjustesNostalgicMagic põe o chapéu do Hats; é achado pelo nome. */
	public float[] lugarDoChapeu(PoseStack p) { p.mulPoseMatrix(forma.mundo(cabeca)); p.translate(0, -29F / 16, 0); return new float[] {4}; }

	@Override public void setupAnim(T e, float passo, float forca, float idade, float giro, float inclina) {
		if (forma.jaEsta(e, idade)) return;        // o shader pede a mesma pose outra vez para a sombra
		float parcial = idade - e.tickCount;
		if (e instanceof GhastMutante g) pose(idade, g.raiva(parcial), g.golpe(), g.tempoGolpe(parcial), g.tempoAntes(), inclina);
		else pose(idade * 1.6F + e.getId() * 7, 1, GolpeGhast.NENHUM, 0, 0);
	}

	/** Só contas, para poder ser provado fora do jogo. */
	void pose(float idade, float raiva, GolpeGhast g, float t, float antes) { pose(idade, raiva, g, t, antes, 0); }
	/** "olhar": quantos graus o rosto se inclina para o jogador lá embaixo. */
	void pose(float idade, float raiva, GolpeGhast g, float t, float antes, float olhar) {
		float q = idade * 50 / calmo.msPorQuadro();
		boolean soAbraco = g == GolpeGhast.ABRACO && t >= 6 && t < 139;
		if (!soAbraco) { forma.mistura(calmo, q, 1); forma.mistura(bravo, q, GolpeGhast.suave(raiva) * (g == GolpeGhast.VARRE ? 1 - sobeEDesce(t, 14, 42, g.fim) : 1)); }
		if (!soAbraco && olhar != 0) inclina(olhar);
		switch (g) {
			case ABRACO -> forma.mistura(abraco, Math.min(t / GolpeGhast.QUADRO, abraco.quadros() - 1.001F), soAbraco ? 1 : t < 6 ? GolpeGhast.suave(t / 6) : 1 - GolpeGhast.suave((t - 139) / 8));
			case ERROU -> forma.mistura(abraco, Math.min(antes / GolpeGhast.QUADRO, abraco.quadros() - 1.001F), 1 - GolpeGhast.suave(t / g.fim));
			case FOGO -> inclina(tranco(t, GolpeGhast.ATIRA) + tranco(t - 14, GolpeGhast.ATIRA) * .5F);
			case LEQUE -> {
				float sobe = sobeEDesce(t, GolpeGhast.ERGUE, GolpeGhast.LANCA + 3, g.fim);
				forma.arma();
				for (int i = 0; i < 3; i++) ergue(i, sobe);
			}
			case CHAMA -> {           // abre os braços, como no aviso do abraço
				forma.mistura(abraco, 18, sobeEDesce(t, 16, 34, g.fim) * .9F);
				inclina(-6 * sobeEDesce(t, 16, 34, g.fim));
			}
			case VARRE -> {
				float a = GolpeGhast.varrida(t), desce = 8 * sobeEDesce(t, 14, 42, g.fim);        // as pontas encostam no chão
				for (int i = 0; i < bracos.length; i++) forma.giro[bracos[i]].rotateLocalX(desce * Mth.DEG_TO_RAD).rotateLocalY(a * (i < 2 ? 1 : .45F) * Mth.DEG_TO_RAD);
				forma.giro[cabeca].rotateLocalZ(a * .08F * Mth.DEG_TO_RAD);
			}
			default -> { }
		}
		forma.arma();
	}
	/** Gira o tentáculo inteiro pela raiz, até a ponta ir para o lugar de onde a bola sai no servidor. */
	private void ergue(int i, float quanto) {
		Vector3f raiz = forma.lugarNoJogo(raizes[i]), agora = forma.lugarNoJogo(pontas[i]).sub(raiz);
		Vec3 b = GolpeGhast.BRASAS[i];
		Vector3f quer = new Vector3f((float) b.x, (float) b.y, (float) b.z).sub(raiz);
		// Do lado do jogo para o do desenho: y e z trocam de sinal
		Quaternionf q = new Quaternionf().rotationTo(agora.x, -agora.y, -agora.z, quer.x, -quer.y, -quer.z);
		// A conta está no lado do corpo; a raiz gira presa à cabeça, que balança e se inclina
		Quaternionf c = forma.giro[cabeca];
		q.mul(c).premul(new Quaternionf(c).conjugate());
		forma.giro[raizes[i]].premul(new Quaternionf().slerp(q, quanto));
	}
	/** Onde está agora a brasa de um dos três tentáculos do leque: esquerda, cima e frente, em blocos. */
	Vector3f brasa(int i) { return forma.lugarNoJogo(pontas[i]); }
	private void inclina(float graus) { forma.giro[cabeca].rotateX(graus * Mth.DEG_TO_RAD); }
	/** Recua a cabeça no aviso e dá o tranco quando a bola sai. */
	private static float tranco(float t, int tiro) { return t <= 0 ? 0 : t < tiro ? -10 * GolpeGhast.suave(t / tiro) : Mth.lerp(GolpeGhast.suave((t - tiro) / 4), -10, 7) * (1 - GolpeGhast.suave((t - tiro - 4) / 10)); }
	private static float sobeEDesce(float t, float alto, float desce, float fim) { return t < alto ? GolpeGhast.suave(t / alto) : 1 - GolpeGhast.suave((t - desce) / (fim - desce)); }

	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) { forma.desenha(p, v, luz, marca, r, g, b, a); }
}
