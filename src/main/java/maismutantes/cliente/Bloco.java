package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.InventoryMenu;
import org.joml.Vector3f;

/**
 * Texturas de bloco (fogo, magma, caule e as paradas) na folha de blocos que o jogo já monta e anima. O modelo fala só do quadro, de 0 a 1:
 * ritmo, número de quadros e tamanho são os do pacote de texturas de quem joga.
 * Não abrir o arquivo da tira direto: o GeckoLib troca toda textura animada solta por outra com a altura de um quadro só, e o fogo vira listras.
 */
final class Bloco {
	private Bloco() { }
	/** Um lugar na folha: do quadro (0 a 1) para a folha. */
	interface Lugar { float u(float u); float v(float v); }

	private static final Map<String, ResourceLocation> NOMES = new ConcurrentHashMap<>();
	private static final String PASTA = "textures/";

	static boolean e(String textura) { return textura.contains(":textures/block/"); }
	/** minecraft:textures/block/fire_0.png vira minecraft:block/fire_0. */
	static ResourceLocation nome(String textura) {
		return NOMES.computeIfAbsent(textura, t -> { ResourceLocation r = new ResourceLocation(t); return new ResourceLocation(r.getNamespace(), r.getPath().substring(PASTA.length(), r.getPath().length() - 4)); });
	}

	/** Pedir a figura a cada quadro também avisa o Embeddium de que ela está à vista; sem isso ele para a animação. */
	static Lugar lugar(String textura) {
		TextureAtlasSprite s = Minecraft.getInstance().getTextureAtlas(InventoryMenu.BLOCK_ATLAS).apply(nome(textura));
		return dentro(s.getU0(), s.getU1(), s.getV0(), s.getV1(), s.uvShrinkRatio());
	}
	/** Um fio para dentro da borda, como o jogo faz com os blocos, para não pegar a figura vizinha. */
	static Lugar dentro(float u0, float u1, float v0, float v1, float aperta) {
		return new Lugar() {
			@Override public float u(float u) { return u0 + (u1 - u0) * (u + (.5F - u) * aperta); }
			@Override public float v(float v) { return v0 + (v1 - v0) * (v + (.5F - v) * aperta); }
		};
	}

	/** Só a frente de cada face: nas lâminas a frente e as costas ficam no mesmo lugar, e desenhar as duas pisca. */
	static VertexConsumer em(MultiBufferSource b, String textura, PoseStack p) {
		VertexConsumer v = b.getBuffer(RenderType.entityCutout(InventoryMenu.BLOCK_ATLAS));
		return em(v, lugar(textura), textura.contains("fire_") ? p.last().normal().transform(new Vector3f(0, -1, 0)).normalize() : null);
	}
	/** "cima": o fogo recebe luz como se olhasse para o céu, igual ao fogo do jogo; senão uma chama girando clareia e escurece. */
	static VertexConsumer em(VertexConsumer v, Lugar l, Vector3f cima) {
		return new VertexConsumer() {
			@Override public void vertex(float x, float y, float z, float r, float g, float b, float a, float u, float w, int marca, int luz, float nx, float ny, float nz) {
				if (cima == null) v.vertex(x, y, z, r, g, b, a, l.u(u), l.v(w), marca, luz, nx, ny, nz);
				else v.vertex(x, y, z, r, g, b, a, l.u(u), l.v(w), marca, luz, cima.x, cima.y, cima.z);
			}
			@Override public VertexConsumer vertex(double x, double y, double z) { v.vertex(x, y, z); return this; }
			@Override public VertexConsumer color(int r, int g, int b, int a) { v.color(r, g, b, a); return this; }
			@Override public VertexConsumer uv(float u, float w) { v.uv(l.u(u), l.v(w)); return this; }
			@Override public VertexConsumer overlayCoords(int u, int w) { v.overlayCoords(u, w); return this; }
			@Override public VertexConsumer uv2(int u, int w) { v.uv2(u, w); return this; }
			@Override public VertexConsumer normal(float x, float y, float z) { if (cima == null) v.normal(x, y, z); else v.normal(cima.x, cima.y, cima.z); return this; }
			@Override public void endVertex() { v.endVertex(); }
			@Override public void defaultColor(int r, int g, int b, int a) { v.defaultColor(r, g, b, a); }
			@Override public void unsetDefaultColor() { v.unsetDefaultColor(); }
		};
	}
}
