package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.google.gson.JsonArray;
import java.util.List;
import java.util.Set;
import maismutantes.BlazeMutante;
import maismutantes.Mutante;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/** Flutua, soca, solta o anel e cai com as animações aprovadas. A roda gira em código, para poder acelerar no aviso e parar na queda. */
class ModeloBlaze extends ModeloFogo {
	/** As varas, separadas da cabeça para escurecerem sozinhas. */
	private static final Forma.Tinta VARAS = new Forma.Tinta("varas", false);
	/** Fogo que não é da roda: some quando ele cai. */
	private static final List<String> FOGOS = List.of("c/elmo/zcr", "c/tr/zft", "c/pud/zf", "c/pue/zf");
	/** A roda e as varas do corpo giram pelo ângulo da roda, não pelo quadro do golpe. */
	private static final Set<String> GIRAM = Set.of("c/sol", "c/a2");
	private static final float MAIS_ALTO = 9 / 16F;
	private static final int CHAO = 18, FIM_QUEDA = 26;

	private final float[] escalaDaRoda;
	/** 0 = inteiro, 1 = caído e apagado. */
	private float apagado;

	ModeloBlaze(Forma f) {
		super(f);
		for (Forma.Peca p : f.pecas.values()) if (!p.nome.equals("c")) { List<float[]> q = p.faces.remove(principal); if (q != null) p.faces.put(VARAS, q); }
		f.tintas.add(VARAS);
		JsonArray e = Forma.ler("animacoes/blaze").getAsJsonObject("solta_anel").getAsJsonObject("partes").getAsJsonObject("c/sol").getAsJsonArray("escala");
		escalaDaRoda = Forma.numeros(e);
	}

	@Override String textura(Forma.Tinta t) { return t.equals(VARAS) ? principal.textura() : t.textura(); }
	@Override float claro(Forma.Tinta t) { return t.equals(VARAS) ? 1 - .68F * apagado : t.textura().contains("magma") ? 1 - .5F * apagado : 1; }
	@Override boolean brilha(Forma.Tinta t) { return t.brilha() && !(t.textura().contains("magma") && apagado > .5F); }

	/** Onde o AjustesNostalgicMagic põe o chapéu do Hats; é achado pelo nome. */
	public float[] lugarDoChapeu(PoseStack p) { return forma.chapeu(p, "c/elmo", 0, -1, 0, 13); }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		BlazeMutante b = (BlazeMutante) m;
		float parcial = idade - m.tickCount;
		anima(idade, b.giro(parcial), giro, inclina, b.golpe(), b.tempoGolpe(parcial), quadroDaQueda(b, parcial), b.chamas());
	}

	/** De -1 (não está caindo) a 26 (no chão). Levantar é a queda de trás para a frente. */
	static float quadroDaQueda(BlazeMutante b, float parcial) {
		if (!b.caido()) return -1;
		float q = Math.min(FIM_QUEDA, b.tempoQueda(parcial) / BlazeMutante.QUADRO);
		return b.golpe() == BlazeMutante.LEVANTA ? Math.max(0, FIM_QUEDA - b.tempoGolpe(parcial) / BlazeMutante.QUADRO) : q;
	}

	void anima(float idade, float roda, float giro, float inclina, int golpe, float t, float queda, int chamas) {
		forma.parada();
		Forma.Anima flutua = forma.animas.get("flutuar");
		mistura(flutua, n -> n.equals("c/a2") ? roda / 360 * flutua.quadros() : idade / BlazeMutante.QUADRO, 1, Set.of("c/sol"));
		forma.pecas.get("c/sol").parte.zRot = roda * Mth.DEG_TO_RAD;
		if (queda >= 0) mistura(forma.animas.get("cair_sem_chamas"), n -> queda, Math.min(1, queda / 3), GIRAM);
		else if (golpe == BlazeMutante.SOCO || golpe == BlazeMutante.ANEL) {
			Forma.Anima a = forma.animas.get(golpe == BlazeMutante.SOCO ? "soco" : "solta_anel");
			float q = Math.min(a.quadros() - 1, t / BlazeMutante.QUADRO), peso = Math.max(0, Math.min(1, Math.min(q / 3, (a.quadros() - 1 - q) / 3)));
			mistura(a, n -> q, peso, GIRAM);
			if (golpe == BlazeMutante.ANEL) {
				int i = (int) q;
				ModelPart s = forma.pecas.get("c/sol").parte;
				s.xScale = s.yScale = s.zScale = Mth.lerp(q - i, escalaDaRoda[i], escalaDaRoda[Math.min(i + 1, escalaDaRoda.length - 1)]);
			}
		}
		apagado = queda < 0 ? 0 : Math.min(1, queda / CHAO);
		if (queda < 0) {
			ModelPart elmo = forma.pecas.get("c/elmo").parte;
			elmo.yRot += Mth.clamp(giro, -35, 35) * Mth.DEG_TO_RAD * .5F;
			elmo.xRot += Mth.clamp(inclina, -25, 25) * Mth.DEG_TO_RAD * .4F;
		}
		for (int i = 0; i < 8; i++) forma.pecas.get("c/sol/fs" + i).parte.visible = (chamas >> i & 1) != 0;
		// O resto do fogo encolhe na queda e some no chão
		for (String n : FOGOS) { ModelPart p = forma.pecas.get(n).parte; p.visible = apagado < 1; p.xScale = p.yScale = p.zScale = 1 - apagado * .9F; }
	}

	/** O modelo passa 9 pontos abaixo dos pés; caído, já termina encostado no chão. */
	@Override float sobe(Mutante m, float parcial) { float q = quadroDaQueda((BlazeMutante) m, parcial); return q < 0 ? MAIS_ALTO : MAIS_ALTO * (1 - Math.min(1, q / CHAO)); }
}
