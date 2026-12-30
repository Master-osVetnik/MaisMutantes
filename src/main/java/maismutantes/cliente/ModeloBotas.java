package maismutantes.cliente;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;

/** Botas de Strider em relevo, presas às pernas. O jogo copia para cá a pose de quem as veste; a sola de magma brilha no escuro. */
public class ModeloBotas extends HumanoidModel<LivingEntity> {
	public static final IClientItemExtensions EXTENSAO = new IClientItemExtensions() {
		private ModeloBotas modelo;
		@Override public HumanoidModel<?> getHumanoidArmorModel(LivingEntity e, ItemStack p, EquipmentSlot onde, HumanoidModel<?> original) { return modelo == null ? modelo = new ModeloBotas() : modelo; }
	};

	private final ModelPart[] pernas = {rightLeg, leftLeg};

	ModeloBotas() { super(camada().bakeRoot()); }

	static LayerDefinition camada() {
		MeshDefinition m = new MeshDefinition();
		var raiz = m.getRoot();
		for (String n : new String[] {"head", "hat", "body", "right_arm", "left_arm"}) raiz.addOrReplaceChild(n, CubeListBuilder.create(), PartPose.ZERO);
		JsonObject o = Forma.ler("armadura/botas_3d");
		float[] pele = Forma.numeros(o.get("tamanho_da_pele"));
		for (JsonElement x : o.getAsJsonArray("partes")) {
			JsonObject q = x.getAsJsonObject();
			float[] v = Forma.numeros(q.get("pivo"));
			CubeListBuilder apagadas = CubeListBuilder.create(), acesas = CubeListBuilder.create();
			for (JsonElement y : q.getAsJsonArray("caixas")) {
				JsonObject c = y.getAsJsonObject();
				float[] k = Forma.numeros(c.get("canto")), t = Forma.numeros(c.get("tamanho")), g = Forma.numeros(c.get("crescer")), uv = Forma.numeros(c.get("uv"));
				(c.has("brilha") ? acesas : apagadas).texOffs((int) uv[0], (int) uv[1]).addBox(k[0], k[1], k[2], t[0], t[1], t[2], new CubeDeformation(g[0], g[1], g[2]));
			}
			raiz.addOrReplaceChild(q.get("nome").getAsString().endsWith("direita") ? "right_leg" : "left_leg", apagadas, PartPose.offset(v[0], v[1], v[2])).addOrReplaceChild("sola", acesas, PartPose.ZERO);
		}
		return LayerDefinition.create(m, (int) pele[0], (int) pele[1]);
	}

	@Override public void renderToBuffer(PoseStack p, VertexConsumer v, int luz, int marca, float r, float g, float b, float a) {
		p.pushPose();
		if (young) { p.scale(.5F, .5F, .5F); p.translate(0, 1.5F, 0); }       // como as pernas dos filhotes no jogo
		for (ModelPart q : pernas) {
			if (!q.visible) continue;
			ModelPart sola = q.getChild("sola");
			sola.visible = false;
			q.render(p, v, luz, marca, r, g, b, a);
			sola.visible = true;
			p.pushPose();
			q.translateAndRotate(p);
			sola.render(p, v, LightTexture.FULL_BRIGHT, marca, r, g, b, a);
			p.popPose();
		}
		p.popPose();
	}
}
