package maismutantes;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.WitherSkull;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.EntityMobGriefingEvent;
import net.minecraftforge.eventbus.api.Event;

/**
 * O Wither que nasce do Esqueleto Wither não quebra blocos: nem ao terminar de crescer, nem ao apanhar, nem com as caveiras.
 * Ele leva uma marca salva no mundo, e só quem tem a marca é barrado. A regra mobGriefing e os Withers dos jogadores não mudam.
 */
final class WitherDaEvolucao {
	private WitherDaEvolucao() { }

	private static final String MARCA = MaisMutantes.ID + ":da_evolucao";

	static void marca(Entity e) { e.getPersistentData().putBoolean(MARCA, true); }
	static boolean marcado(Entity e) { return e != null && e.getPersistentData().getBoolean(MARCA); }

	static void ligar() {
		// A caveira guarda a marca: continua valendo se o Wither morrer ou o mundo fechar com ela no ar
		MinecraftForge.EVENT_BUS.addListener((EntityJoinLevelEvent ev) -> { if (!ev.getLevel().isClientSide && ev.getEntity() instanceof WitherSkull c && marcado(c.getOwner())) marca(c); });
		MinecraftForge.EVENT_BUS.addListener((EntityMobGriefingEvent ev) -> { if (marcado(ev.getEntity()) && !NumerosCuboWither.quebraBlocos()) ev.setResult(Event.Result.DENY); });
	}
}
