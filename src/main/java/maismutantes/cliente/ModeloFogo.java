package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.function.ToDoubleFunction;
import maismutantes.Mutante;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Base dos modelos do Strider e do Blaze: a forma aprovada e a mistura suave entre poses. */
abstract class ModeloFogo extends HierarchicalModel<Mutante> {
	final Forma forma;
	/** A textura do próprio bicho; os blocos vêm depois, em camadas. */
	final Forma.Tinta principal;

	ModeloFogo(Forma forma) {
		this.forma = forma;
		principal = forma.tintas.stream().filter(t -> t.textura().contains("/entity/")).findFirst().orElseThrow();
	}

	@Override public ModelPart root() { return forma.raiz; }
	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) { forma.desenha(principal, p, v, luz, marca, r, g, b, a); }

	/** De onde vem a textura de uma camada. */
	String textura(Forma.Tinta t) { return t.textura(); }
	/** Claridade da camada, de 0 a 1, e se ela ainda brilha no escuro. */
	float claro(Forma.Tinta t) { return 1; }
	boolean brilha(Forma.Tinta t) { return t.brilha(); }
	/** Quanto o desenho sobe em relação ao pé da entidade, em blocos. */
	float sobe(Mutante m, float parcial) { return 0; }

	/** Leva cada peça da pose em que está para a da animação: peso 0 não muda nada, 1 chega lá. */
	void mistura(Forma.Anima a, ToDoubleFunction<String> quadro, float peso, Set<String> fora) {
		Map<String, float[]> antes = new HashMap<>();
		Set<String> nomes = new HashSet<>(a.rotacao().keySet());
		nomes.addAll(a.pivo().keySet());
		for (String n : nomes) { ModelPart p = forma.pecas.get(n).parte; antes.put(n, new float[] {p.x, p.y, p.z, p.xRot, p.yRot, p.zRot}); }
		forma.anima(a, quadro);
		antes.forEach((n, q) -> {
			ModelPart p = forma.pecas.get(n).parte;
			float s = fora.contains(n) ? 0 : peso;
			p.setPos(Mth.lerp(s, q[0], p.x), Mth.lerp(s, q[1], p.y), Mth.lerp(s, q[2], p.z));
			p.setRotation(volta(s, q[3], p.xRot), volta(s, q[4], p.yRot), volta(s, q[5], p.zRot));
		});
	}
	/** Pelo caminho mais curto. */
	private static float volta(float s, float de, float ate) { return de + s * Mth.wrapDegrees((ate - de) * Mth.RAD_TO_DEG) * Mth.DEG_TO_RAD; }
}
