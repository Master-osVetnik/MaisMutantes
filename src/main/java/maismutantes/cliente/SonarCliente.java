package maismutantes.cliente;

import it.unimi.dsi.fastutil.ints.Int2BooleanOpenHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.Entity;

/** O que o Sonar mostra neste computador, e só nele. ContornoMixin desenha o contorno; CorDoContornoMixin, a cor. */
public final class SonarCliente {
	private SonarCliente() { }

	/** Vermelho para monstros, amarelo-claro para os calmos. */
	private static final int MONSTRO = 0xFF5038, CALMO = 0xFFE9A0;
	private static Int2BooleanOpenHashMap vistos = new Int2BooleanOpenHashMap();
	private static ClientLevel mundo;
	private static long ate;

	public static void ouve(int dura, int[] quem) {
		mundo = Minecraft.getInstance().level;
		if (mundo == null) return;
		Int2BooleanOpenHashMap m = new Int2BooleanOpenHashMap();
		for (int i : quem) m.put(Math.abs(i), i > 0);
		vistos = m;
		ate = mundo.getGameTime() + dura;
	}

	public static boolean mostra(Entity e) {
		if (vistos.isEmpty() || !e.level().isClientSide) return false;
		if (e.level() != mundo || mundo.getGameTime() >= ate) { if (e.level() == Minecraft.getInstance().level) vistos = new Int2BooleanOpenHashMap(); return false; }
		return vistos.containsKey(e.getId());
	}
	public static int cor(Entity e) { return vistos.get(e.getId()) ? MONSTRO : CALMO; }
}
