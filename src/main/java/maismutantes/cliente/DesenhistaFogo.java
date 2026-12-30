package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.HashMap;
import java.util.Map;
import maismutantes.Especie;
import maismutantes.Mutante;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.resources.ResourceLocation;

/** Desenha o Strider e o Blaze mutantes só com texturas que já estão no Minecraft de quem joga. */
class DesenhistaFogo extends MobRenderer<Mutante, ModeloFogo> {
	private final Map<Forma.Tinta, ResourceLocation> texturas = new HashMap<>();

	DesenhistaFogo(EntityRendererProvider.Context c, Especie e) {
		super(c, modelo(e), e.largura * .5F);
		for (Forma.Tinta t : model.forma.tintas) texturas.put(t, new ResourceLocation(model.textura(t)));
		addLayer(new Blocos(this));
	}
	private static ModeloFogo modelo(Especie e) { Forma f = new Forma(e.nome(), (t, x, y) -> true); return e == Especie.BLAZE ? new ModeloBlaze(f) : new ModeloStrider(f); }

	@Override public ResourceLocation getTextureLocation(Mutante m) { return texturas.get(model.principal); }
	/** Aqui o y já cresce para baixo. */
	@Override protected void scale(Mutante m, PoseStack p, float parcial) { p.translate(0, -model.sobe(m, parcial), 0); }
	/** Morrendo já caído, não tomba de novo. */
	@Override protected float getFlipDegrees(Mutante m) { return m instanceof maismutantes.BlazeMutante b && b.caido() ? 0 : 90; }

	/** As outras texturas, na mesma pose. */
	private static class Blocos extends RenderLayer<Mutante, ModeloFogo> {
		private final DesenhistaFogo dono;
		Blocos(DesenhistaFogo d) { super(d); dono = d; }
		@Override public void render(PoseStack p, MultiBufferSource b, int luz, Mutante m, float passo, float forca, float parcial, float idade, float giro, float inclina) {
			if (m.isInvisible()) return;
			ModeloFogo modelo = getParentModel();
			int marca = LivingEntityRenderer.getOverlayCoords(m, 0);
			for (Forma.Tinta t : modelo.forma.tintas) {
				if (t.equals(modelo.principal)) continue;
				VertexConsumer v = Bloco.e(modelo.textura(t)) ? Bloco.em(b, modelo.textura(t), p) : b.getBuffer(RenderType.entityCutoutNoCull(dono.texturas.get(t)));
				float c = modelo.claro(t);
				modelo.forma.desenha(t, p, v, modelo.brilha(t) ? LightTexture.FULL_BRIGHT : luz, marca, c, c, c, 1);
			}
		}
	}
}
