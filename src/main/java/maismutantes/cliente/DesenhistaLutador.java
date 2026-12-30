package maismutantes.cliente;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Function;
import maismutantes.CuboMagmaMutante;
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

/** Desenha o Cubo de Magma e o Esqueleto Wither, uma passada por textura, com as texturas do Minecraft de quem joga. */
class DesenhistaLutador extends MobRenderer<Mutante, ModeloLutador> {
	private final Map<String, ResourceLocation> texturas = new HashMap<>();
	private final float escala, sombra;

	DesenhistaLutador(EntityRendererProvider.Context c, Especie e, String nome, Function<Forma, ModeloLutador> modelo) {
		super(c, modelo.apply(new Forma(nome, (t, x, y) -> true)), e.largura * .5F);
		sombra = shadowRadius;
		escala = Forma.ler("modelos/" + nome).get("escala_no_jogo").getAsFloat();
		Map<String, NativeImage> lidas = new HashMap<>();
		try { for (Forma.Tinta t : model.forma.tintas) texturas.computeIfAbsent(t.textura(), q -> DesenhistaNether.lugar(c.getResourceManager(), q, model.forma.pele, lidas)); }
		finally { lidas.values().forEach(NativeImage::close); }
		addLayer(new Outras(this));
	}

	@Override public ResourceLocation getTextureLocation(Mutante m) { return DesenhistaNether.viva(texturas.get(model.principal.textura())); }

	private static float tamanho(Mutante m) { return m instanceof CuboMagmaMutante c && c.pequeno() ? .5F : 1; }
	@Override protected void scale(Mutante m, PoseStack p, float parcial) { float s = escala * tamanho(m); p.scale(s, s, s); }
	@Override public void render(Mutante m, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
		shadowRadius = sombra * tamanho(m);
		super.render(m, giro, parcial, p, b, luz);
	}
	/** O cubo grande não tomba ao morrer: incha e racha. */
	@Override protected float getFlipDegrees(Mutante m) { return m instanceof CuboMagmaMutante c && !c.pequeno() ? 0 : super.getFlipDegrees(m); }

	private static class Outras extends RenderLayer<Mutante, ModeloLutador> {
		private final DesenhistaLutador dono;
		Outras(DesenhistaLutador d) { super(d); dono = d; }
		@Override public void render(PoseStack p, MultiBufferSource b, int luz, Mutante m, float passo, float forca, float parcial, float idade, float giro, float inclina) {
			if (m.isInvisible()) return;
			ModeloLutador modelo = getParentModel();
			int marca = LivingEntityRenderer.getOverlayCoords(m, 0);
			for (Forma.Tinta t : modelo.forma.tintas) if (t != modelo.principal)
				modelo.forma.desenha(t, p, b.getBuffer(RenderType.entityCutoutNoCull(DesenhistaNether.viva(dono.texturas.get(t.textura())))), t.brilha() ? LightTexture.FULL_BRIGHT : luz, marca, 1, 1, 1, 1);
		}
	}
}
