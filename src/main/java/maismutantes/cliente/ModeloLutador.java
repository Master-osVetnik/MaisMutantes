package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.Map;
import maismutantes.Mutante;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;

/** Base dos modelos do Cubo de Magma e do Esqueleto Wither: a forma, as animações dela e o desenho da primeira textura. */
abstract class ModeloLutador extends HierarchicalModel<Mutante> {
	final Forma forma;
	final Forma.Tinta principal;
	final Map<String, Animacao> animas;

	ModeloLutador(Forma forma, String nome) {
		this.forma = forma;
		principal = forma.tintas.iterator().next();
		animas = Animacao.todas(nome);
	}

	ModelPart p(String nome) { return forma.pecas.get(nome).parte; }
	@Override public ModelPart root() { return forma.raiz; }
	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) { forma.desenha(principal, p, v, luz, marca, r, g, b, a); }

	/** Os 3 primeiros quadros misturam a pose de agora com a do golpe, para não dar tranco. */
	static float entra(float t) { return Math.min(1, t / 3.6F); }
}
