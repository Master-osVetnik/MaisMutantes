package maismutantes.cliente;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.HashMap;
import java.util.Map;
import maismutantes.AnelDeFogo;
import maismutantes.MaisMutantes;
import maismutantes.RodaDeFogo;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** A Roda de Fogo no computador de quem joga: a tecla, o contador na tela e a roda nas costas de cada jogador, como o servidor informou. */
@Mod.EventBusSubscriber(modid = MaisMutantes.ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class RodaCliente {
	private RodaCliente() { }

	/** Sem tecla de fábrica, para não brigar com as dos outros mods. */
	private static final KeyMapping TECLA = new KeyMapping(RodaDeFogo.TECLA, InputConstants.UNKNOWN.getValue(), "key.categories.maismutantes");
	private record Estado(boolean usa, long abriu, long fecha, long pronta) { }
	private static final Map<Integer, Estado> ESTADOS = new HashMap<>();

	private static long agora() { var m = Minecraft.getInstance().level; return m == null ? 0 : m.getGameTime(); }

	public static void marcar(int id, boolean usa, int aberta, int espera) { ESTADOS.put(id, new Estado(usa, agora() - (RodaDeFogo.ABERTA - aberta), agora() + aberta, agora() + espera)); }

	@SubscribeEvent public static void teclas(RegisterKeyMappingsEvent ev) { ev.register(TECLA); }
	@SubscribeEvent public static void desenhistas(EntityRenderersEvent.RegisterRenderers ev) { ev.registerEntityRenderer(AnelDeFogo.TIPO.get(), DesenhistaAnel::new); }
	@SubscribeEvent public static void camadas(EntityRenderersEvent.AddLayers ev) {
		for (String s : ev.getSkins()) { PlayerRenderer r = ev.getSkin(s); if (r != null) r.addLayer(new Costas(r)); }
	}
	@SubscribeEvent public static void tela(RegisterGuiOverlaysEvent ev) { ev.registerAbove(VanillaGuiOverlay.HOTBAR.id(), "roda_de_fogo", (gui, g, parcial, l, a) -> contador(g, l, a)); }

	/** À direita da barra de itens: segundos que faltam para fechar (amarelo) ou para poder abrir de novo (cinza). Some quando está pronta. */
	private static void contador(GuiGraphics g, int largura, int altura) {
		var mc = Minecraft.getInstance();
		if (mc.player == null || mc.options.hideGui || mc.player.isSpectator()) return;
		Estado e = ESTADOS.get(mc.player.getId());
		if (e == null || !e.usa || e.pronta <= agora()) return;
		boolean aberta = e.fecha > agora();
		int x = largura / 2 + 118, y = altura - 19;
		g.renderItem(new ItemStack(RodaDeFogo.ITEM.get()), x, y);
		if (!aberta) g.fill(RenderType.guiOverlay(), x, y, x + 16, y + 16, 0x90000000);
		g.pose().pushPose();
		g.pose().translate(0, 0, 250);
		g.drawCenteredString(mc.font, String.valueOf(((aberta ? e.fecha : e.pronta) - agora() + 19) / 20), x + 8, y + 5, aberta ? 0xFFE070 : 0xE0E0E0);
		g.pose().popPose();
	}

	@Mod.EventBusSubscriber(modid = MaisMutantes.ID, value = Dist.CLIENT)
	public static final class Jogo {
		private Jogo() { }
		@SubscribeEvent public static void tique(TickEvent.ClientTickEvent ev) {
			if (ev.phase != TickEvent.Phase.END) return;
			boolean pediu = false;
			while (TECLA.consumeClick()) pediu = true;
			if (pediu && Minecraft.getInstance().player != null) RodaDeFogo.pedir();
		}
		@SubscribeEvent public static void saiu(ClientPlayerNetworkEvent.LoggingOut ev) { ESTADOS.clear(); }
	}

	/** Fechada, pequena e parada; aberta, grande, afastada das costas e girando. */
	private static class Costas extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
		private final Forma fechada = new Forma("roda_fechada", (t, x, y) -> true), aberta = new Forma("roda_aberta", (t, x, y) -> true);

		Costas(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> dono) { super(dono); }

		@Override public void render(PoseStack p, MultiBufferSource b, int luz, AbstractClientPlayer j, float passo, float forca, float parcial, float idade, float giro, float inclina) {
			Estado e = ESTADOS.get(j.getId());
			if (e == null || !e.usa || j.isInvisible()) return;
			boolean abre = e.fecha > agora();
			Forma f = abre ? aberta : fechada;
			f.parada();
			if (abre) {
				ModelPart r = f.pecas.get("costas/roda").parte;
				float t = agora() - e.abriu + parcial, cresce = Mth.clamp(Math.min(t, e.fecha - agora() - parcial) / 6, 0, 1);
				r.xRot = t * .45F;       // o eixo da figura é o x
				r.xScale = r.yScale = r.zScale = r.xScale * Mth.lerp(cresce, .4F, 1);
			}
			p.pushPose();
			getParentModel().body.translateAndRotate(p);
			p.translate(0, 0, PorFora.roda(j));
			for (Forma.Tinta t : f.tintas) {
				String arquivo = t.textura().startsWith("arma:") ? t.textura().substring(5) : f.pele;
				f.desenha(t, p, b.getBuffer(RenderType.entityCutoutNoCull(new ResourceLocation(MaisMutantes.ID, "textures/entity/nether/" + arquivo))), arquivo.contains("brilho") ? LightTexture.FULL_BRIGHT : luz, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
			}
			p.popPose();
		}
	}
}
