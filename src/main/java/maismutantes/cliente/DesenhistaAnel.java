package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import maismutantes.AnelDeFogo;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import org.joml.Vector3f;

/** O aro de fogo: 16 labaredas do próprio Minecraft em roda, apontadas para fora, com uma cinta por dentro para se ver de lado. */
class DesenhistaAnel extends EntityRenderer<AnelDeFogo> {
	/** As duas figuras do fogo do jogo, alternadas, para o aro não repetir a mesma labareda. */
	private static final String[] FOGO = {"minecraft:textures/block/fire_0.png", "minecraft:textures/block/fire_1.png"};
	private static final int N = 16;

	DesenhistaAnel(EntityRendererProvider.Context c) { super(c); }

	@Override public ResourceLocation getTextureLocation(AnelDeFogo a) { return InventoryMenu.BLOCK_ATLAS; }

	@Override public void render(AnelDeFogo a, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
		float idade = a.tickCount + parcial, r = (float) maismutantes.ContasDoFogo.raio(idade);
		VertexConsumer v = b.getBuffer(RenderType.entityCutoutNoCull(InventoryMenu.BLOCK_ATLAS));       // as faces daqui são simples: vistas dos dois lados
		Bloco.Lugar[] fogo = {Bloco.lugar(FOGO[0]), Bloco.lugar(FOGO[1])};
		Vector3f cima = p.last().normal().transform(new Vector3f(0, 1, 0)).normalize();
		p.pushPose();
		p.translate(0, r, 0);
		p.mulPose(Axis.YP.rotationDegrees(a.getYRot()));
		aro(p, v, fogo, cima, idade, r);
		p.popPose();
		super.render(a, giro, parcial, p, b, luz);
	}

	static void aro(PoseStack p, VertexConsumer v, Bloco.Lugar[] fogo, Vector3f cima, float idade, float r) {
		float h = .55F, l = r * Mth.PI / N * 1.15F;
		p.mulPose(Axis.ZP.rotationDegrees(idade * 14));
		for (int i = 0; i < N; i++) {
			p.pushPose();
			p.mulPose(Axis.ZP.rotationDegrees(i * 360F / N));
			p.translate(0, r - .2F, 0);
			VertexConsumer q = Bloco.em(v, fogo[i % 2], cima);
			face(p.last(), q, -l, 0, 0, l, h, 0);
			face(p.last(), q, -l, 0, -.3F, l, h * .7F, 0);
			face(p.last(), q, -l, 0, .3F, l, h * .7F, 0);
			p.popPose();
		}
	}

	/** Labareda da base (z = funda) à ponta (z = ponta). */
	private static void face(PoseStack.Pose p, VertexConsumer v, float x0, float y0, float funda, float x1, float y1, float ponta) {
		ponto(p, v, x0, y0, funda, 0, 1); ponto(p, v, x1, y0, funda, 1, 1); ponto(p, v, x1, y1, ponta, 1, 0); ponto(p, v, x0, y1, ponta, 0, 0);
	}
	private static void ponto(PoseStack.Pose p, VertexConsumer v, float x, float y, float z, float u, float w) {
		v.vertex(p.pose(), x, y, z).color(255, 255, 255, 255).uv(u, w).overlayCoords(OverlayTexture.NO_OVERLAY).uv2(LightTexture.FULL_BRIGHT).normal(p.normal(), 0, 1, 0).endVertex();
	}
}
