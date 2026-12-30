package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import maismutantes.ArcoVomito;
import maismutantes.FaixaVoando;
import maismutantes.MaisMutantes;
import maismutantes.Mutante;
import maismutantes.Naco;
import maismutantes.PocaDeVomito;
import maismutantes.Vomito;
import maismutantes.ZumbiMutante;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.EyesLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.EntityRenderersEvent;

/** Desenhistas do Zumbi, do Afogado, da Múmia e do que eles soltam. */
final class DesenhistaZumbis {
	private DesenhistaZumbis() { }
	static ResourceLocation pele(String n) { return new ResourceLocation(MaisMutantes.ID, "textures/entity/" + n + ".png"); }

	static void registrar(EntityRenderersEvent.RegisterRenderers ev) {
		ev.registerEntityRenderer(Naco.TIPO.get(), DoNaco::new);
		ev.registerEntityRenderer(Vomito.TIPO.get(), DoVomito::new);
		ev.registerEntityRenderer(PocaDeVomito.TIPO.get(), DaPoca::new);
		ev.registerEntityRenderer(FaixaVoando.TIPO.get(), DaFaixa::new);
	}

	/** Os três bichos. Caindo morto, a poça não tomba de lado como um corpo. */
	static class Bicho<M extends EntityModel<Mutante>> extends MobRenderer<Mutante, M> {
		private final ResourceLocation pele;
		Bicho(EntityRendererProvider.Context c, M modelo, String nome, float sombra) { super(c, modelo, sombra); pele = pele(nome); }
		@Override public ResourceLocation getTextureLocation(Mutante m) { return pele; }
		@Override protected float getFlipDegrees(Mutante m) { return m instanceof ZumbiMutante z && z.derretido() ? 0 : 90; }
	}
	static Bicho<?> zumbi(EntityRendererProvider.Context c, ModelPart raiz) {
		var d = new Bicho<>(c, new ModeloZumbi(raiz), "zumbi", 1);
		d.addLayer(new PocaDoZumbi(d));
		return d;
	}
	static Bicho<?> afogado(EntityRendererProvider.Context c, ModelPart raiz) {
		var d = new Bicho<>(c, new ModeloAfogado(raiz), "afogado", 1.1F);
		RenderType brilho = RenderType.eyes(pele("afogado_brilho"));
		d.addLayer(new EyesLayer<>(d) { @Override public RenderType renderType() { return brilho; } });
		return d;
	}
	static Bicho<?> mumia(EntityRendererProvider.Context c, ModelPart raiz) { return new Bicho<>(c, new ModeloMumia(raiz), "mumia", .9F); }

	/** A poça grande, enquanto ele está esparramado ou derretido. */
	private static class PocaDoZumbi extends RenderLayer<Mutante, ModeloZumbi> {
		private static final RenderType TINTA = RenderType.entityCutoutNoCull(pele("poca_zumbi"));
		private final ModeloDePoses poca = new ModeloDePoses("poca_zumbi", false);
		PocaDoZumbi(Bicho<ModeloZumbi> d) { super(d); }
		@Override public void render(PoseStack p, MultiBufferSource b, int luz, Mutante m, float passo, float forca, float parcial, float idade, float giro, float inclina) {
			ZumbiMutante z = (ZumbiMutante) m;
			float[] q = ModeloZumbi.poca(z.golpe(), z.tempoGolpe(parcial));
			if (q[0] <= .02F || m.isInvisible()) return;
			borbulha(poca, q[0], q[1], idade, z.golpe() == ZumbiMutante.POCA);
			poca.desenha(p, b.getBuffer(TINTA), luz, LivingEntityRenderer.getOverlayCoords(m, 0));
		}
	}
	/** Poça do Zumbi no tamanho pedido; "ferve": bolhas sobem e estouram. */
	static void borbulha(ModeloDePoses m, float k, float alto, float idade, boolean ferve) {
		m.zera();
		m.pecas.forEach((n, p) -> {
			p.x *= k; p.z *= k;
			if (n.equals("poca_chao")) { p.xScale = p.zScale = k * (1 + Mth.sin(idade * .12F) * .015F); return; }
			int i = n.charAt(n.length() - 1) - '0';
			if (n.startsWith("monte")) { p.xScale = p.zScale = k; p.yScale = alto * (1 + Mth.sin(idade * .15F + i * 1.9F) * .18F); return; }
			p.visible = ferve;
			float f = (idade * .035F + i * .37F) % 1;
			p.y = 24 - 2 * alto - f * 3;
			p.xScale = p.yScale = p.zScale = f < .85F ? .35F + f * .8F : Math.max(.01F, (1 - f) * 6);
		});
	}

	private static class DoNaco extends EntityRenderer<Naco> {
		private static final RenderType TINTA = RenderType.entityCutoutNoCull(pele("naco"));
		private final ModeloDePoses m = new ModeloDePoses("naco", true);
		DoNaco(EntityRendererProvider.Context c) { super(c); shadowRadius = .25F; }
		@Override public ResourceLocation getTextureLocation(Naco n) { return pele("naco"); }
		@Override public void render(Naco n, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
			super.render(n, giro, parcial, p, b, luz);
			if (n.isInvisible()) return;
			p.pushPose();
			p.mulPose(Axis.YP.rotationDegrees(180 - Mth.rotLerp(parcial, n.yBodyRotO, n.yBodyRot)));
			if (!n.onGround() && n.isAlive()) p.mulPose(Axis.XP.rotationDegrees((n.tickCount + parcial) * 25));
			ModeloDePoses.espaco(p);
			if (n.deathTime > 0) { float f = Math.max(.05F, 1 - (n.deathTime + parcial) / 20); p.translate(0, 1.5F * (1 - f), 0); p.scale(1 + (1 - f) * .6F, f, 1 + (1 - f) * .6F); }
			rasteja(m, n.walkAnimation.position(parcial), Math.min(1, n.walkAnimation.speed(parcial) * 3));
			m.desenha(p, b.getBuffer(TINTA), luz, OverlayTexture.pack(0, OverlayTexture.v(n.hurtTime > 0 || n.deathTime > 0)));
			p.popPose();
		}
	}
	/** Como lesma: a frente estica, o resto alcança. */
	static void rasteja(ModeloDePoses m, float passo, float forca) {
		m.zera();
		float s = Mth.sin(passo * 2.2F);
		m.passa("parado", 1);
		m.passa(s > 0 ? "esticado" : "encolhido", Math.abs(s) * forca);
		m.p("naco_rastro").visible = forca > .25F;
	}

	/** Gotas soltas, cada uma no seu lugar do arco: nunca um cano. A conta é a mesma do servidor. */
	private static class DoVomito extends EntityRenderer<Vomito> {
		private static final RenderType TINTA = RenderType.entityCutoutNoCull(pele("gotas"));
		private static final int POR_TICK = 5;
		private final ModeloDePoses m = new ModeloDePoses("gotas", false);
		DoVomito(EntityRendererProvider.Context c) { super(c); }
		@Override public ResourceLocation getTextureLocation(Vomito v) { return pele("gotas"); }
		@Override public boolean shouldRender(Vomito v, Frustum f, double x, double y, double z) { return f.isVisible(v.getBoundingBoxForCulling()); }
		@Override public void render(Vomito v, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
			VertexConsumer t = b.getBuffer(TINTA);
			float agora = v.tickCount + parcial, voo = v.voo();
			Vec3 rumo = v.rumo();
			for (int i = 0; i < v.dura() * POR_TICK; i++) {
				float a = agora - i / (float) POR_TICK;
				if (a < 0 || a > voo) continue;
				gota(m, i, a, a / Math.max(1, voo), rumo, p, t, luz);
			}
		}
	}
	private static final String[] GOTAS = {"liq0", "liq1", "liq0", "folha", "liq2", "liq1", "bolha", "liq0", "liq3", "liq2"};
	/** Um número de 0 a 1, sempre o mesmo para a mesma gota. */
	static float sorte(int i, int qual) { return Mth.frac(Mth.sin(i * 12.9898F + qual * 78.233F) * 43758.547F); }
	private static void gota(ModeloDePoses m, int i, float t, float parte, Vec3 rumo, PoseStack p, VertexConsumer v, int luz) {
		Vec3 o = ArcoVomito.onde(rumo, t);
		double abre = .05 + .45 * parte;        // o jato se espalha no caminho
		float s = (1.15F + .75F * parte) * (.7F + .6F * sorte(i, 1));
		p.pushPose();
		p.translate(o.x + (sorte(i, 2) - .5) * 2 * abre, o.y + (sorte(i, 3) - .5) * 2 * abre, o.z + (sorte(i, 4) - .5) * 2 * abre);
		p.mulPose(Axis.YP.rotationDegrees(sorte(i, 5) * 360 + t * 9));
		p.mulPose(Axis.XP.rotationDegrees(sorte(i, 6) * 360 + t * 13));
		p.scale(s, s, s);
		m.p(GOTAS[Math.floorMod(i * 7, GOTAS.length)]).render(p, v, luz, OverlayTexture.NO_OVERLAY);
		p.popPose();
	}

	private static class DaPoca extends EntityRenderer<PocaDeVomito> {
		private static final RenderType TINTA = RenderType.entityCutoutNoCull(pele("poca_vomito"));
		private final ModeloDePoses m = new ModeloDePoses("poca_vomito", false);
		DaPoca(EntityRendererProvider.Context c) { super(c); }
		@Override public ResourceLocation getTextureLocation(PocaDeVomito q) { return pele("poca_vomito"); }
		@Override public void render(PocaDeVomito q, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
			float k = q.tamanho(parcial);
			if (k <= .01F) return;
			p.pushPose();
			p.mulPose(Axis.YP.rotationDegrees(q.getYRot()));
			ModeloDePoses.espaco(p);
			m.zera();
			m.pecas.forEach((n, x) -> { x.x *= k; x.z *= k; if (n.equals("poca")) x.xScale = x.zScale = k; else x.visible = k > .8F; });
			m.desenha(p, b.getBuffer(TINTA), luz, OverlayTexture.NO_OVERLAY);
			p.popPose();
		}
	}

	private static class DaFaixa extends EntityRenderer<FaixaVoando> {
		private static final RenderType TINTA = RenderType.entityCutoutNoCull(pele("faixas_voando"));
		private final ModeloDePoses m = new ModeloDePoses("faixas_voando", false);
		DaFaixa(EntityRendererProvider.Context c) { super(c); }
		@Override public ResourceLocation getTextureLocation(FaixaVoando f) { return pele("faixas_voando"); }
		@Override public boolean shouldRender(FaixaVoando f, Frustum q, double x, double y, double z) { return q.isVisible(f.getBoundingBox().inflate(3)); }
		@Override public void render(FaixaVoando f, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
			p.pushPose();
			p.translate(0, f.getBbHeight() / 2, 0);
			// flechas e afins guardam o giro ao contrário das criaturas
			p.mulPose(Axis.YP.rotationDegrees(180 + Mth.rotLerp(parcial, f.yRotO, f.getYRot())));
			p.mulPose(Axis.XP.rotationDegrees(Mth.lerp(parcial, f.xRotO, f.getXRot())));
			p.scale(-1, -1, 1);
			ondula(m, f.tickCount + parcial);
			m.desenha(p, b.getBuffer(TINTA), luz, OverlayTexture.NO_OVERLAY);
			p.popPose();
		}
	}
	/** Uma onda corre pelas duas faixas; pedaços vizinhos sobem quase juntos, e elas não se partem. */
	static void ondula(ModeloDePoses m, float t) {
		m.zera();
		m.pecas.values().forEach(x -> x.y += Mth.sin(x.z * .16F + t * .9F) * 1.4F);
	}
}
