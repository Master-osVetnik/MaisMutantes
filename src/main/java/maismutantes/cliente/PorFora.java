package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.Collections;
import java.util.Map;
import java.util.WeakHashMap;
import java.util.function.Function;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.ForgeHooksClient;

/**
 * Acessórios por fora da armadura, que é mais grossa que o corpo e os engolia. A folga é medida no modelo da peça vestida (serve para outros mods).
 * Colar e roda só mudam de lugar; a faixa do cinto e a manopla, que dão a volta no corpo, alargam. Sem armadura nada muda.
 * O élitro fica por cima da tira da nuca, como uma capa sobre um cordão.
 */
final class PorFora {
	private PorFora() { }
	/** Quanto a peça passa do corpo, em pontos do modelo. */
	record Folga(float frente, float tras, float cima, float lado) {
		static Folga igual(float f) { return new Folga(f, f, f, f); }
		/** A maior em volta, sem contar as costas: capa ou mochila presa à peça não alarga o cinto. */
		float volta() { return Math.max(frente, lado); }
	}
	static final Folga NENHUMA = Folga.igual(0);

	/** Pedaço do corpo por onde o acessório passa: limites do corpo ali, faixa de altura, e até quanto se afasta (enfeite enorme não o leva para longe). */
	enum Lugar {
		PEITO(-4, 4, -1, 8.5F, 3.6F, 4, h -> h.body), CINTURA(-4, 4, 9.8F, 11.9F, 4, 2.5F, h -> h.body), COSTAS(-4, 4, 3.5F, 7.7F, 2, 4, h -> h.body), BRACO(-3, 1, 2.5F, 9.3F, 2, 2, h -> h.rightArm);
		private final float x0, x1, y0, y1, meio, maior;
		private final Function<HumanoidModel<?>, ModelPart> parte;
		private final Map<Model, Folga> medidas = Collections.synchronizedMap(new WeakHashMap<>());
		Lugar(float x0, float x1, float y0, float y1, float meio, float maior, Function<HumanoidModel<?>, ModelPart> parte) { this.x0 = x0; this.x1 = x1; this.y0 = y0; this.y1 = y1; this.meio = meio; this.maior = maior; this.parte = parte; }
	}

	private static HumanoidModel<LivingEntity> grossa, fina;

	// ---- cada acessório ----------------------------------------------------------------------------------------------
	static Vestido colar(LivingEntity e) { Vestido v = Vestido.de("colar_osso_furioso"); colar(v.forma, folga(e, EquipmentSlot.CHEST, Lugar.PEITO)); return v; }
	static Vestido manopla(LivingEntity e) { Vestido v = Vestido.de("manopla_podre"); manopla(v.forma, folga(e, EquipmentSlot.CHEST, Lugar.BRACO).volta()); return v; }
	/** A calça também cobre a cintura: vale a mais grossa das duas. */
	static Vestido cinto(LivingEntity e) {
		Vestido v = Vestido.de("nucleo_de_magma");
		cinto(v.forma, Math.max(folga(e, EquipmentSlot.CHEST, Lugar.CINTURA).volta(), folga(e, EquipmentSlot.LEGS, Lugar.CINTURA).volta()));
		return v;
	}
	/** Quanto a Roda de Fogo recua nas costas, em blocos. */
	static float roda(LivingEntity e) { return folga(e, EquipmentSlot.CHEST, Lugar.COSTAS).tras / 16; }

	/** A raiz leva a tira da nuca; o resto, preso nela, vai para o outro lado. */
	static void colar(Forma f, Folga g) {
		f.parada();
		ModelPart raiz = f.pecas.get("colar").parte;
		raiz.y -= Math.min(1.5F, g.cima);
		raiz.z += g.tras;
		for (Forma.Peca p : f.pecas.values()) if (p.nome.startsWith("colar/")) p.parte.z -= g.frente + g.tras;
	}
	/** A faixa (meia largura 4,32 e meia fundura 2,32) alarga; a fivela só vai para a frente, do mesmo tamanho. */
	static void cinto(Forma f, float g) {
		f.parada();
		ModelPart faixa = f.pecas.get("cinto").parte, fivela = f.pecas.get("cinto/nucleo").parte;
		faixa.xScale = 1 + g / 4.32F;
		faixa.zScale = 1 + g / 2.32F;
		fivela.xScale = 1 / faixa.xScale;
		fivela.zScale = 1 / faixa.zScale;
		fivela.z = (fivela.z - g) / faixa.zScale;
	}
	/** Alarga em volta do próprio meio (x -0,45, meia largura 2,5), sem mudar o comprimento. */
	static void manopla(Forma f, float g) {
		f.parada();
		ModelPart m = f.pecas.get("mao").parte;
		m.xScale = m.zScale = 1 + g / 2.5F;
		m.x -= .45F * (1 - m.xScale);
	}

	// ---- medida ------------------------------------------------------------------------------------------------------
	private static Folga folga(LivingEntity e, EquipmentSlot onde, Lugar l) {
		ItemStack peca = e.getItemBySlot(onde);
		if (!(peca.getItem() instanceof ArmorItem a) || a.getEquipmentSlot() != onde) return NENHUMA;
		boolean calca = onde == EquipmentSlot.LEGS;
		if (grossa == null) {
			var modelos = Minecraft.getInstance().getEntityModels();
			grossa = new HumanoidModel<>(modelos.bakeLayer(ModelLayers.PLAYER_OUTER_ARMOR));
			fina = new HumanoidModel<>(modelos.bakeLayer(ModelLayers.PLAYER_INNER_ARMOR));
		}
		Folga comum = Folga.igual(calca ? .5F : 1);       // também para modelo que não se consegue medir (os do GeckoLib não têm caixas)
		Model m = ForgeHooksClient.getArmorModel(e, peca, onde, calca ? fina : grossa);
		return m instanceof HumanoidModel<?> h ? l.medidas.computeIfAbsent(m, k -> mede(l.parte.apply(h), l, comum)) : comum;
	}

	static Folga mede(ModelPart corpo, Lugar l, Folga comum) {
		float[] g = {Float.MAX_VALUE, -Float.MAX_VALUE, Float.MAX_VALUE, Float.MAX_VALUE, -Float.MAX_VALUE};       // z menor e maior, y menor, x menor e maior
		float x = corpo.x, y = corpo.y, z = corpo.z, a = corpo.xRot, b = corpo.yRot, c = corpo.zRot;
		boolean visivel = corpo.visible;
		corpo.setPos(0, 0, 0);
		corpo.setRotation(0, 0, 0);
		corpo.visible = true;
		try { corpo.render(new PoseStack(), new Fita(g, l), 0, 0); }
		finally { corpo.setPos(x, y, z); corpo.setRotation(a, b, c); corpo.visible = visivel; }
		if (g[0] > g[1]) return comum;
		return new Folga(Mth.clamp(-2 - g[0], 0, l.maior), Mth.clamp(g[1] - 2, 0, l.maior), Mth.clamp(-g[2], 0, l.maior), Mth.clamp(Math.max(l.x0 - g[3], g[4] - l.x1), 0, l.maior));
	}

	/** Recebe as faces da peça e guarda só os limites das que cruzam o lugar do acessório. */
	private static final class Fita implements VertexConsumer {
		private final float[] g, q = new float[12];
		private final Lugar l;
		private int n;
		Fita(float[] g, Lugar l) { this.g = g; this.l = l; }
		private float menor(int i) { return Math.min(Math.min(q[i], q[i + 3]), Math.min(q[i + 6], q[i + 9])); }
		private float maior(int i) { return Math.max(Math.max(q[i], q[i + 3]), Math.max(q[i + 6], q[i + 9])); }
		@Override public void vertex(float x, float y, float z, float r, float gg, float b, float a, float u, float v, int marca, int luz, float nx, float ny, float nz) { vertex(x, y, z); }
		@Override public VertexConsumer vertex(double x, double y, double z) {
			q[n++] = (float) x * 16; q[n++] = (float) y * 16; q[n++] = (float) z * 16;
			if (n < 12) return this;
			n = 0;
			float centro = (l.x0 + l.x1) / 2;
			if (maior(1) < l.y0 || menor(1) > l.y1) return this;
			g[3] = Math.min(g[3], menor(0)); g[4] = Math.max(g[4], maior(0));
			if (maior(0) < centro - l.meio || menor(0) > centro + l.meio) return this;
			g[0] = Math.min(g[0], menor(2)); g[1] = Math.max(g[1], maior(2)); g[2] = Math.min(g[2], menor(1));
			return this;
		}
		@Override public VertexConsumer color(int r, int g, int b, int a) { return this; }
		@Override public VertexConsumer uv(float u, float v) { return this; }
		@Override public VertexConsumer overlayCoords(int u, int v) { return this; }
		@Override public VertexConsumer uv2(int u, int v) { return this; }
		@Override public VertexConsumer normal(float x, float y, float z) { return this; }
		@Override public void endVertex() { }
		@Override public void defaultColor(int r, int g, int b, int a) { }
		@Override public void unsetDefaultColor() { }
	}
}
