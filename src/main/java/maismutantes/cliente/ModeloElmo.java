package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

/** O Elmo de Presas vestido: o desenho aprovado, preso à cabeça de quem usa. */
public class ModeloElmo extends HumanoidModel<LivingEntity> {
	private static ModeloElmo unico;
	private final Forma forma = new Forma("elmo_de_presas", (t, x, y) -> false);

	private ModeloElmo(ModelPart corpo) { super(corpo); }

	public static IClientItemExtensions extensao() {
		return new IClientItemExtensions() {
			@Override public HumanoidModel<?> getHumanoidArmorModel(LivingEntity e, ItemStack p, EquipmentSlot s, HumanoidModel<?> original) {
				if (s != EquipmentSlot.HEAD) return original;
				if (unico == null) unico = new ModeloElmo(LayerDefinition.create(HumanoidModel.createMesh(CubeDeformation.NONE, 0), 64, 32).bakeRoot());
				return unico;       // o Forge copia a pose do corpo para ele
			}
		};
	}

	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) {
		if (!head.visible) return;
		p.pushPose();
		if (young) { p.scale(.75F, .75F, .75F); p.translate(0, 1, 0); }       // filhotes: a mesma conta da cabeça deles
		head.translateAndRotate(p);
		for (Forma.Tinta t : forma.tintas) forma.desenha(t, p, v, t.brilha() ? LightTexture.FULL_BRIGHT : luz, marca, r, g, b, a);
		p.popPose();
	}
}
