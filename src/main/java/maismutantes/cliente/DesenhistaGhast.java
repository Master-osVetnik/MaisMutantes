package maismutantes.cliente;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.util.HashMap;
import java.util.Map;
import maismutantes.BolaDeGhast;
import maismutantes.GhastMutante;
import maismutantes.GolpeGhast;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.client.event.EntityRenderersEvent;
import org.joml.Vector3f;

/** Desenha o Ghast Mutante e, em miniatura, os pequenos que ele chama. As duas peles são montadas com a textura do Ghast de quem joga, sem as lágrimas. */
public class DesenhistaGhast<T extends Mob> extends MobRenderer<T, ModeloGhast<T>> {
	/** Tamanho dos pequenos em relação ao Mutante: 5 blocos no total. */
	private static final float PEQUENO = .3F;
	private static FormaGhast forma;       // uma só para todos: a pose é refeita antes de cada desenho

	private final float tamanho;
	private final ResourceLocation calmo, atacando;

	DesenhistaGhast(EntityRendererProvider.Context c, float tamanho) {
		super(c, new ModeloGhast<>(forma()), 3 * tamanho);
		this.tamanho = tamanho;
		Map<String, NativeImage> lidas = new HashMap<>();
		try {
			calmo = DesenhistaNether.receita(c.getResourceManager(), "ghast_calmo", lidas);
			atacando = DesenhistaNether.receita(c.getResourceManager(), "ghast_atacando", lidas);
		} finally { lidas.values().forEach(NativeImage::close); }
	}
	private static FormaGhast forma() { if (forma == null) forma = new FormaGhast(); return forma; }

	static void registrar(EntityRenderersEvent.RegisterRenderers ev) {
		ev.registerEntityRenderer(GhastMutante.PEQUENO.get(), c -> new DesenhistaGhast<>(c, PEQUENO));
		ev.registerEntityRenderer(GhastMutante.ABRACO.get(), NoopRenderer::new);
		ev.registerEntityRenderer(GhastMutante.BOLA.get(), Bola::new);
	}

	/** No lugar do "aperte agachar para descer" do jogo, que aqui não vale. */
	public static void avisaPreso(int quem) {
		var mc = Minecraft.getInstance();
		if (mc.player != null && mc.player.getId() == quem) mc.gui.setOverlayMessage(Component.translatable("entity.maismutantes.abraco_do_ghast.preso"), false);
	}

	@Override public ResourceLocation getTextureLocation(T m) { return DesenhistaNether.viva(!(m instanceof GhastMutante g) || g.rostoBravo() ? atacando : calmo); }
	@Override protected void scale(T m, PoseStack p, float parcial) {
		float e = FormaGhast.ESCALA * tamanho * (m instanceof GhastMutante g ? incha(g, parcial) : 1);
		p.scale(e, e, e);
		// O jogo põe o ponto 24 do desenho no pé da entidade; aqui o pé é a base da cabeça. O resto acerta o 1,501 dele com a nossa escala
		p.translate(0, (24 - FormaGhast.BASE) / 16, 0);
	}
	/** Na rajada ele incha até ficar 18% maior. */
	private static float incha(GhastMutante g, float parcial) { return 1 + .18F * GolpeGhast.suave(g.incha(parcial)); }

	/** As brasas dos avisos são desenhadas, e não partículas: assim se veem de qualquer distância e também por quem está em LAN. */
	@Override public void render(T m, float giro, float parcial, PoseStack p, MultiBufferSource s, int luz) {
		super.render(m, giro, parcial, p, s, luz);
		if (!(m instanceof GhastMutante g) || g.isInvisible() || !g.isAlive()) return;
		float t = g.tempoGolpe(parcial);
		if (g.golpe() == GolpeGhast.LEQUE && t < GolpeGhast.LANCA) {
			float e = 3.2F * GolpeGhast.suave(t / (GolpeGhast.LANCA - 4)) * (1 + .12F * Mth.sin(t * 1.3F));
			for (int i = 0; i < 3; i++) brasa(g, model.brasa(i), e, parcial, p, s);
		}
		if (g.golpe() == GolpeGhast.RAJADA && GolpeGhast.bocaAberta(t)) {
			float i = incha(g, parcial);
			brasa(g, new Vector3f(0, 1.7F * i, 4.2F * i), 1.2F + 2 * g.incha(parcial), parcial, p, s);
		}
	}
	private void brasa(GhastMutante g, Vector3f onde, float tamanho, float parcial, PoseStack p, MultiBufferSource s) {
		if (tamanho < .05F) return;
		float a = Mth.rotLerp(parcial, g.yBodyRotO, g.yBodyRot) * Mth.DEG_TO_RAD, fx = -Mth.sin(a), fz = Mth.cos(a);
		p.pushPose();
		p.translate(fx * onde.z + fz * onde.x, onde.y, fz * onde.z - fx * onde.x);
		p.mulPose(entityRenderDispatcher.cameraOrientation());
		p.mulPose(Axis.YP.rotationDegrees(180));
		p.scale(tamanho, tamanho, tamanho);
		p.translate(0, -.125F, 0);
		Minecraft.getInstance().getItemRenderer().renderStatic(BRASA, ItemDisplayContext.GROUND, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, p, s, g.level(), g.getId());
		p.popPose();
	}
	private static final ItemStack BRASA = new ItemStack(Items.FIRE_CHARGE);

	/** Morrendo, tomba só um pouco: virar 90 graus atravessaria tudo em volta. */
	@Override protected float getFlipDegrees(T m) { return 25; }

	private static class Bola extends ThrownItemRenderer<BolaDeGhast> {
		Bola(EntityRendererProvider.Context c) { super(c, 1, true); }
		@Override public void render(BolaDeGhast b, float giro, float parcial, PoseStack p, MultiBufferSource s, int luz) {
			float e = b.tamanho() * 1.9F;
			p.pushPose();
			p.translate(0, b.tamanho() / 2 - e / 8, 0);        // no meio da caixa em que se bate
			p.scale(e, e, e);
			super.render(b, giro, parcial, p, s, luz);
			p.popPose();
		}
	}
}
