package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import maismutantes.Especie;
import maismutantes.MaisMutantes;
import maismutantes.Mutante;
import maismutantes.MutanteNether;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Mth;

/** Desenha os mutantes do Nether com as texturas que já estão no Minecraft de quem joga (e no pacote de texturas dele). */
class DesenhistaNether extends MobRenderer<Mutante, ModeloNether> {
	private static final Map<Especie, String[]> NOMES = Map.of(
		Especie.PIGLIN_BARBARO, new String[] {"barbaro_meia_lua", "barbaro_martelao", "barbaro_duplo_gancho"},
		Especie.PIGLIN, new String[] {"piglin_facao", "piglin_presa"},
		Especie.PIGLIN_ZUMBI, new String[] {"piglin_zumbi"});

	private final ModeloNether[] versoes;
	private final Map<Forma.Tinta, ResourceLocation> texturas = new HashMap<>();

	/** Refeito pelo jogo a cada troca de pacote de texturas: as peles montadas acompanham. */
	DesenhistaNether(EntityRendererProvider.Context c, Especie e) {
		super(c, null, e.largura * .5F);
		String[] nomes = NOMES.get(e);
		versoes = new ModeloNether[nomes.length];
		Map<String, NativeImage> lidas = new HashMap<>();
		try {
			for (int i = 0; i < nomes.length; i++) {
				Forma f = new Forma(nomes[i], (t, x, y) -> { NativeImage m = imagem(c.getResourceManager(), t, lidas); return m.getPixelRGBA((x * 2 + 1) * m.getWidth() / 32, (y * 2 + 1) * m.getWidth() / 32) >>> 24 >= 100; });
				versoes[i] = new ModeloNether(f);
				for (Forma.Tinta t : f.tintas) texturas.computeIfAbsent(t, q -> lugar(c.getResourceManager(), q.textura(), f.pele, lidas));
			}
		} finally { lidas.values().forEach(NativeImage::close); }
		model = versoes[0];
		addLayer(new Outras(this));
	}

	@Override public ResourceLocation getTextureLocation(Mutante m) { return viva(texturas.get(model.principal)); }

	@Override public void render(Mutante m, float giro, float parcial, PoseStack p, MultiBufferSource b, int luz) {
		model = versoes[Mth.clamp(((MutanteNether) m).versao(), 0, versoes.length - 1)];
		super.render(m, giro, parcial, p, b, luz);
	}

	// ---- texturas ----------------------------------------------------------------------------------------------
	private static NativeImage imagem(ResourceManager r, String t, Map<String, NativeImage> lidas) {
		return lidas.computeIfAbsent(t, k -> {
			try (var f = r.open(new ResourceLocation(k))) { return NativeImage.read(f); }
			catch (IOException x) { MaisMutantes.LOG.warn("Textura {} não encontrada", k, x); NativeImage v = new NativeImage(16, 16, false); v.fillRect(0, 0, 16, 16, 0xFFFF00FF); return v; }
		});
	}

	static ResourceLocation lugar(ResourceManager r, String t, String pele, Map<String, NativeImage> lidas) {
		if (t.startsWith("arma:")) return nossa(t.substring(5));
		if (!t.equals("pele")) return new ResourceLocation(t);
		return pele.endsWith(".png") ? nossa(pele) : receita(r, pele.replace(".receita.json", ""), lidas);
	}
	private static ResourceLocation nossa(String arquivo) { return new ResourceLocation(MaisMutantes.ID, "textures/entity/nether/" + arquivo); }

	/** Monta a pele na hora: cada cor é nossa (#hex) ou vem de um ponto de uma textura do Minecraft [fonte, x, y, claridade]. */
	static ResourceLocation receita(ResourceManager r, String nome, Map<String, NativeImage> lidas) {
		JsonObject o = Forma.ler("peles/" + nome + ".receita");
		JsonArray cores = o.getAsJsonArray("cores"), fontes = o.getAsJsonArray("fontes"), linhas = o.getAsJsonArray("pixels");
		int[] cor = new int[cores.size()];
		for (int i = 1; i < cor.length; i++) {
			JsonElement q = cores.get(i);
			if (q.isJsonPrimitive()) { int v = Integer.parseInt(q.getAsString().substring(1), 16); cor[i] = 0xFF000000 | (v & 255) << 16 | v & 0xFF00 | v >> 16; continue; }
			float[] a = Forma.numeros(q);
			String t = fontes.get((int) a[0]).getAsString();
			NativeImage m = imagem(r, t, lidas);
			float[] n = Forma.tamanho(t);
			int v = m.getPixelRGBA((int) ((a[1] + .5F) * m.getWidth() / n[0]), (int) ((a[2] + .5F) * m.getHeight() / n[1])), s = 0;
			float claro = a.length > 3 ? a[3] : 1;
			for (int b = 0; b < 24; b += 8) s |= Math.min(255, Math.round((v >> b & 255) * claro)) << b;
			cor[i] = 0xFF000000 | s;
		}
		NativeImage pele = new NativeImage(linhas.get(0).getAsJsonArray().size(), linhas.size(), true);
		for (int y = 0; y < pele.getHeight(); y++) for (int x = 0; x < pele.getWidth(); x++) pele.setPixelRGBA(x, y, cor[linhas.get(y).getAsJsonArray().get(x).getAsInt()]);
		ResourceLocation id = new ResourceLocation(MaisMutantes.ID, MONTADA + nome);
		var guarda = Minecraft.getInstance().getTextureManager();
		AbstractTexture velha = FEITAS.remove(id);
		if (velha != null) velha.close();        // quem a tirou da lista pode não ter liberado a memória; fechar duas vezes não faz mal
		guarda.register(id, new DynamicTexture(pele));
		FEITAS.put(id, guarda.getTexture(id, null));
		return id;
	}

	private static final String MONTADA = "montada/";
	private static final Map<ResourceLocation, AbstractTexture> FEITAS = new HashMap<>();
	/** Ao sair de um mundo, algum mod do pacote joga fora as peles montadas, e o bicho voltava preto e rosa: se a nossa sumiu, monta de novo. */
	static ResourceLocation viva(ResourceLocation id) {
		var mc = Minecraft.getInstance();
		if (id == null || !id.getPath().startsWith(MONTADA) || mc.getTextureManager().getTexture(id, null) == FEITAS.get(id)) return id;
		MaisMutantes.LOG.info("Pele {} montada de novo", id);
		Map<String, NativeImage> lidas = new HashMap<>();
		try { return receita(mc.getResourceManager(), id.getPath().substring(MONTADA.length()), lidas); }
		finally { lidas.values().forEach(NativeImage::close); }
	}

	/** As outras texturas da mesma forma, na mesma pose. */
	private static class Outras extends RenderLayer<Mutante, ModeloNether> {
		private final DesenhistaNether dono;
		Outras(DesenhistaNether d) { super(d); dono = d; }
		@Override public void render(PoseStack p, MultiBufferSource b, int luz, Mutante m, float passo, float forca, float parcial, float idade, float giro, float inclina) {
			if (m.isInvisible()) return;
			ModeloNether modelo = getParentModel();
			int marca = LivingEntityRenderer.getOverlayCoords(m, 0);
			for (Forma.Tinta t : modelo.forma.tintas) if (t != modelo.principal)
				modelo.forma.desenha(t, p, b.getBuffer(RenderType.entityCutoutNoCull(viva(dono.texturas.get(t)))), t.brilha() ? LightTexture.FULL_BRIGHT : luz, marca, 1, 1, 1, 1);
		}
	}
}
