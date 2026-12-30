package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.HashMap;
import java.util.Map;
import maismutantes.MaisMutantes;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;

/** Uma peça de vestir, lida de assets/maismutantes/nether/armadura (exportada de arte-nether/pronto/armadura), presa a uma parte do corpo. */
public final class Vestido {
	private static final Map<String, Vestido> FEITOS = new HashMap<>();
	public static Vestido de(String nome) { return FEITOS.computeIfAbsent(nome, Vestido::new); }

	/** Para girar ou esconder peças antes de desenhar: forma.pecas.get("costas/roda").parte.xRot = ... (chamar forma.parada() antes). */
	public final Forma forma;
	private final String onde;

	private Vestido(String nome) {
		forma = Forma.vestida(nome);
		onde = Forma.ler("armadura/" + nome).get("preso_a").getAsString();
	}

	private ModelPart parte(HumanoidModel<?> m) {
		return switch (onde) { case "cabeça" -> m.head; case "braço direito" -> m.rightArm; case "braço esquerdo" -> m.leftArm; case "corpo" -> m.body; default -> throw new IllegalArgumentException("Parte sem suporte: " + onde); };
	}

	private ResourceLocation textura(String t) {
		if (t.equals("pele")) t = "arma:" + forma.pele;
		return t.startsWith("arma:") ? new ResourceLocation(MaisMutantes.ID, "textures/entity/nether/" + t.substring(5)) : new ResourceLocation(t);
	}

	public void desenha(HumanoidModel<?> corpo, PoseStack p, MultiBufferSource b, int luz) {
		p.pushPose();
		parte(corpo).translateAndRotate(p);
		for (Forma.Tinta t : forma.tintas) forma.desenha(t, p, b.getBuffer(RenderType.entityCutoutNoCull(textura(t.textura()))), t.brilha() ? LightTexture.FULL_BRIGHT : luz, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
		p.popPose();
	}
}
