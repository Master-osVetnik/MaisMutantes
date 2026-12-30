package maismutantes;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.RegistryObject;

/** Luva do Piglin Zumbi Mutante: meio coração por acerto, com qualquer arma. A aliança com os Piglins Zumbis está em Combate. */
public final class ManoplaPodre {
	private ManoplaPodre() { }

	public static RegistryObject<Item> ITEM;

	static void registrar() {
		ITEM = Acessorios.item("manopla_podre", Acessorios.Onde.MAOS, Acessorios.Peca::new);
		Bonus.aoAcertar((j, alvo) -> {
			if (!usa(j) || j.getHealth() >= j.getMaxHealth()) return;
			j.heal(1);
			Poderes.particulas(j, ParticleTypes.HEART, j.position().add(0, 2, 0), 1, .3, 0);
		});
	}
	static boolean usa(Player j) { return Acessorios.usa(j, ITEM.get()); }
}
