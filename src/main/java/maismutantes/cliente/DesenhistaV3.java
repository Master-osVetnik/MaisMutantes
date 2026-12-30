package maismutantes.cliente;

import maismutantes.AxoloteMutante;
import maismutantes.MaisMutantes;
import maismutantes.Mutante;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.EyesLayer;
import net.minecraft.resources.ResourceLocation;

/** Desenhistas do Axolote e do Morcego. As caixas já existem quando a peça nasce, como o Oculus precisa. */
final class DesenhistaV3 {
	private DesenhistaV3() { }
	private static ResourceLocation pele(String n) { return new ResourceLocation(MaisMutantes.ID, "textures/entity/" + n + ".png"); }

	static class Axolote extends MobRenderer<Mutante, ModeloAxolote> {
		private static final ResourceLocation[] CORES = {pele("axolote_rosa"), pele("axolote_marrom"), pele("axolote_dourado"), pele("axolote_ciano"), pele("axolote_azul")};
		Axolote(EntityRendererProvider.Context c, ModelPart raiz) { super(c, new ModeloAxolote(raiz), 1.2F); }
		@Override public ResourceLocation getTextureLocation(Mutante m) { return CORES[((AxoloteMutante) m).cor()]; }
	}

	static class Morcego extends MobRenderer<Mutante, ModeloMorcego> {
		private static final ResourceLocation PELE = pele("morcego");
		Morcego(EntityRendererProvider.Context c, ModelPart raiz) {
			super(c, new ModeloMorcego(raiz), 1.1F);
			RenderType brilho = RenderType.eyes(pele("morcego_brilho"));
			addLayer(new EyesLayer<>(this) { @Override public RenderType renderType() { return brilho; } });
		}
		@Override public ResourceLocation getTextureLocation(Mutante m) { return PELE; }
	}
}
