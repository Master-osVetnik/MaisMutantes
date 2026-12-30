package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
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

/** Desenha o Hoglin e o Zoglin mutantes, só com texturas que já estão no Minecraft de quem joga. O fogo e o magma se mexem (Bloco). */
class DesenhistaBesta extends MobRenderer<Mutante, ModeloBesta> {
	DesenhistaBesta(EntityRendererProvider.Context c, Especie e) {
		super(c, new ModeloBesta(e.nome()), 1.1F);
		addLayer(new Outras(this));
	}

	@Override public ResourceLocation getTextureLocation(Mutante m) { return new ResourceLocation(model.principal.textura()); }

	private static class Outras extends RenderLayer<Mutante, ModeloBesta> {
		Outras(DesenhistaBesta d) { super(d); }
		@Override public void render(PoseStack p, MultiBufferSource b, int luz, Mutante m, float passo, float forca, float parcial, float idade, float giro, float inclina) {
			if (m.isInvisible()) return;
			Forma f = getParentModel().forma;
			int marca = LivingEntityRenderer.getOverlayCoords(m, 0);
			for (Forma.Tinta t : f.tintas) {
				if (t == getParentModel().principal) continue;
				VertexConsumer v = Bloco.e(t.textura()) ? Bloco.em(b, t.textura(), p) : b.getBuffer(RenderType.entityCutout(new ResourceLocation(t.textura())));
				f.desenha(t, p, v, t.brilha() ? LightTexture.FULL_BRIGHT : luz, marca, 1, 1, 1, 1);
			}
		}
	}
}
