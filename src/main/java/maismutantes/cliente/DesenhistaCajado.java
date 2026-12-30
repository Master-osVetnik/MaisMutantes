package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** Desenha o Cajado em 3D em todo lugar: inventário, mão, chão e moldura. As posições de cada lugar estão em models/item/cajado_esqueleto_wither.json. */
public class DesenhistaCajado extends BlockEntityWithoutLevelRenderer {
	private static DesenhistaCajado unico;
	private final Forma forma = new Forma("cajado", (t, x, y) -> true);

	private DesenhistaCajado(Minecraft m) { super(m.getBlockEntityRenderDispatcher(), m.getEntityModels()); }
	public static DesenhistaCajado unico() { if (unico == null) unico = new DesenhistaCajado(Minecraft.getInstance()); return unico; }

	@Override public void renderByItem(ItemStack pilha, ItemDisplayContext onde, PoseStack p, MultiBufferSource b, int luz, int marca) {
		p.pushPose();
		p.translate(.5F, .5F, .5F);
		p.scale(1, -1, -1);          // no nosso modelo o y cresce para baixo
		for (Forma.Tinta t : forma.tintas) forma.desenha(t, p, ItemRenderer.getFoilBufferDirect(b, RenderType.entityCutoutNoCull(new ResourceLocation(t.textura())), true, pilha.hasFoil()), luz, marca, 1, 1, 1, 1);
		p.popPose();
	}
}
