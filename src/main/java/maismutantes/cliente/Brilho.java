package maismutantes.cliente;

import java.util.HashMap;
import java.util.Map;
import maismutantes.Mutacao;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** Quem está virando mutante neste momento, para o desenho tremer e piscar (BrilhoMixin). Não decide nada no jogo. */
public final class Brilho {
	private Brilho() { }

	private static final Map<Integer, Long> FIM = new HashMap<>();

	public static void marcar(int id, int falta) {
		var mundo = Minecraft.getInstance().level;
		if (mundo != null) FIM.put(id, mundo.getGameTime() + falta);
	}

	/** De 0 (não está mudando) a 1 (prestes a virar). */
	private static float andamento(LivingEntity e) {
		if (FIM.isEmpty()) return 0;
		Long fim = FIM.get(e.getId());
		if (fim == null) return 0;
		float falta = fim - e.level().getGameTime() - Minecraft.getInstance().getFrameTime();
		if (falta > Mutacao.DURACAO + 1 || falta < -10) { FIM.remove(e.getId()); return 0; }      // acabou, ou sobrou de outro mundo
		return Mth.clamp(1 - falta / Mutacao.DURACAO, .01F, 1);
	}

	public static boolean treme(LivingEntity e) { return andamento(e) > 0; }

	/** Quanto o bicho clareia agora: pulsa cada vez mais depressa e mais forte. */
	public static float forca(LivingEntity e) {
		float a = andamento(e);
		return a <= 0 ? 0 : (.35F + .55F * a) * (.5F - .5F * Mth.cos(a * a * 10 * Mth.PI));
	}
}
