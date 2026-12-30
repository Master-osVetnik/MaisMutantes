package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.List;
import java.util.Set;
import maismutantes.Mutante;
import maismutantes.StriderMutante;
import net.minecraft.util.Mth;

/** Anda com a animação aprovada, no ritmo da velocidade de verdade. Com sela, três plantinhas saem do lugar dos jogadores. */
class ModeloStrider extends ModeloFogo {
	static final List<String> SOB_A_SELA = List.of("c/il/za", "c/il/zb", "c/il/zd");

	ModeloStrider(Forma f) { super(f); }

	/** Onde o AjustesNostalgicMagic põe o chapéu do Hats; é achado pelo nome. */
	public float[] lugarDoChapeu(PoseStack p) { return forma.chapeu(p, "c", 0, -12.4F, -5, 14); }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giro, float inclina) {
		StriderMutante s = (StriderMutante) m;
		float parcial = idade - m.tickCount;
		anima(s.fase(parcial), s.peso(parcial), idade, s.isSaddled());
	}

	void anima(float quadro, float peso, float idade, boolean sela) {
		forma.parada();
		if (peso > .001F) mistura(forma.animas.get("andar"), n -> quadro, peso, Set.of());
		for (String n : new String[] {"c/cd0", "c/cd1", "c/cd2"}) forma.pecas.get(n).parte.zRot += Mth.sin(idade * .06F) * .05F * (1 - peso);
		for (String n : new String[] {"c/ce0", "c/ce1", "c/ce2"}) forma.pecas.get(n).parte.zRot -= Mth.sin(idade * .06F) * .05F * (1 - peso);
		for (String n : SOB_A_SELA) forma.pecas.get(n).parte.visible = !sela;
	}
}
