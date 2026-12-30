package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import maismutantes.Caveira;
import net.minecraft.client.model.SkullModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** A caveira que o bicho e o cajado atiram: a cabeça do Wither do próprio jogo, com 5,5 pixels, como no desenho aprovado. */
class DesenhistaCaveira extends EntityRenderer<Caveira> {
	private static final ResourceLocation TEXTURA = new ResourceLocation("textures/entity/wither/wither.png");
	private final SkullModel modelo;

	DesenhistaCaveira(EntityRendererProvider.Context c) { super(c); modelo = new SkullModel(c.bakeLayer(ModelLayers.WITHER_SKULL)); }

	@Override public ResourceLocation getTextureLocation(Caveira c) { return TEXTURA; }
	@Override protected int getBlockLightLevel(Caveira c, BlockPos p) { return 15; }
	@Override public void render(Caveira c, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
		p.pushPose();
		p.scale(-.6875F, -.6875F, .6875F);
		modelo.setupAnim(0, Mth.rotLerp(parcial, c.yRotO, c.getYRot()), Mth.lerp(parcial, c.xRotO, c.getXRot()));
		modelo.renderToBuffer(p, b.getBuffer(modelo.renderType(TEXTURA)), luz, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
		p.popPose();
		super.render(c, giro, parcial, p, b, luz);
	}
}
