package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.client.CuriosRendererRegistry;
import top.theillusivec4.curios.api.client.ICurioRenderer;

/** Só é carregada quando o Curios está instalado. */
final class DesenhoCurios implements ICurioRenderer {
	private final AcessoriosCliente.Visual visual;
	private DesenhoCurios(AcessoriosCliente.Visual v) { visual = v; }

	static void registrar() { AcessoriosCliente.VISUAIS.forEach((i, v) -> CuriosRendererRegistry.register(i.get(), () -> new DesenhoCurios(v))); }

	@Override public <T extends LivingEntity, M extends EntityModel<T>> void render(ItemStack p, SlotContext c, PoseStack pose, RenderLayerParent<T, M> pai, MultiBufferSource b, int luz, float passo, float forca, float parcial, float idade, float giro, float inclina) {
		if (!c.entity().isInvisible() && pai.getModel() instanceof HumanoidModel<?> corpo) visual.apply(c.entity(), p).desenha(corpo, pose, b, luz);
	}
}
