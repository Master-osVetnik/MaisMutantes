package maismutantes.cliente;

import maismutantes.Especie;
import maismutantes.MaisMutantes;
import maismutantes.Mutagenico;
import maismutantes.Mutante;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.entity.layers.EyesLayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = MaisMutantes.ID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class Cliente {
	private Cliente() { }

	private static ModelLayerLocation camada(Especie e) { return new ModelLayerLocation(new ResourceLocation(MaisMutantes.ID, e.id()), "main"); }

	@SubscribeEvent public static void camadas(EntityRenderersEvent.RegisterLayerDefinitions ev) { for (Especie e : Especie.values()) if (!e.nether) ev.registerLayerDefinition(camada(e), () -> ModeloMutante.camada(e.nome())); }

	@SubscribeEvent public static void pronto(net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent ev) { ev.enqueueWork(AcessoriosCliente::ligar); }

	@SubscribeEvent public static void desenhistas(EntityRenderersEvent.RegisterRenderers ev) {
		for (Especie e : Especie.values()) ev.registerEntityRenderer(e.tipo.get(), c -> switch (e) {
			case CUBO_DE_MAGMA -> new DesenhistaLutador(c, e, "cubo_de_magma", ModeloCubo::new);      // NETHER cubo
			case ESQUELETO_WITHER -> new DesenhistaLutador(c, e, "esqueleto_wither", ModeloEsqueletoWither::new);      // NETHER esqueleto wither
			case STRIDER, BLAZE -> new DesenhistaFogo(c, e);
			case HOGLIN, ZOGLIN -> new DesenhistaBesta(c, e);
			case GHAST -> new DesenhistaGhast<Mutante>(c, 1);
			case AXOLOTE -> new DesenhistaV3.Axolote(c, c.bakeLayer(camada(e)));
			case MORCEGO -> new DesenhistaV3.Morcego(c, c.bakeLayer(camada(e)));
			case ZUMBI -> DesenhistaZumbis.zumbi(c, c.bakeLayer(camada(e)));
			case AFOGADO -> DesenhistaZumbis.afogado(c, c.bakeLayer(camada(e)));
			case MUMIA -> DesenhistaZumbis.mumia(c, c.bakeLayer(camada(e)));
			default -> e.nether ? new DesenhistaNether(c, e) : new Desenhista(c, e);
		});
		ev.registerEntityRenderer(maismutantes.ItensCuboWither.CAVEIRA.get(), DesenhistaCaveira::new);      // NETHER esqueleto wither
		ev.registerEntityRenderer(MaisMutantes.OVO.get(), ThrownItemRenderer::new);
		ev.registerEntityRenderer(Mutagenico.FRASCO.get(), ThrownItemRenderer::new);
		ev.registerEntityRenderer(Mutagenico.NUVEM.get(), NoopRenderer::new);
		DesenhistaGhast.registrar(ev);       // NETHER ghast
		DesenhistaZumbis.registrar(ev);
	}

	private static class Desenhista extends MobRenderer<Mutante, ModeloMutante> {
		private final ResourceLocation textura;

		Desenhista(EntityRendererProvider.Context c, Especie e) {
			super(c, new ModeloMutante(e.nome(), e.modo, c.bakeLayer(camada(e))), e.largura * .55F);
			textura = new ResourceLocation(MaisMutantes.ID, "textures/entity/" + e.nome() + ".png");
			RenderType brilho = RenderType.eyes(new ResourceLocation(MaisMutantes.ID, "textures/entity/" + e.nome() + "_brilho.png"));
			addLayer(new EyesLayer<>(this) { @Override public RenderType renderType() { return brilho; } });
		}

		@Override public ResourceLocation getTextureLocation(Mutante m) { return textura; }
	}
}
