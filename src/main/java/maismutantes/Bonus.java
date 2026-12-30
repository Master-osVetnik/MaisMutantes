package maismutantes;

import com.google.common.collect.Multimap;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.entity.living.LivingHurtEvent;

/**
 * Tudo que os itens do Nether acrescentam a um golpe do jogador, com qualquer arma na mão. Cada fonte diz uma parte (0,5 = metade) do dano
 * próprio da arma; as partes se somam, param no teto da configuração e entram por último, sem multiplicar encantamento, crítico ou Força.
 */
public final class Bonus {
	private Bonus() { }

	/** Parte do dano da arma a somar neste golpe; 0 = nada. */
	public interface Fonte { double parte(Player j, LivingEntity alvo); }
	/** Efeito ao acertar um golpe com a barra cheia, uma vez por clique. */
	public interface Efeito { void acertou(Player j, LivingEntity alvo); }

	private static final List<Fonte> FONTES = new ArrayList<>();
	private static final List<Efeito> EFEITOS = new ArrayList<>();
	public static void dano(Fonte f) { FONTES.add(f); }
	public static void aoAcertar(Efeito e) { EFEITOS.add(e); }

	/** O dano próprio da arma: sem encantamento, crítico, Força nem carga. */
	static double daArma(Player j) {
		Arma.Tipo a = Arma.de(j.getMainHandItem());
		if (a != null) return Numeros.dano(a);
		Multimap<Attribute, AttributeModifier> m = j.getMainHandItem().getAttributeModifiers(EquipmentSlot.MAINHAND);
		return 1 + m.get(Attributes.ATTACK_DAMAGE).stream().filter(x -> x.getOperation() == AttributeModifier.Operation.ADDITION).mapToDouble(AttributeModifier::getAmount).sum();
	}

	/** Soma de todas as partes, já com o teto. */
	static double partes(Player j, LivingEntity alvo, double daArma) {
		double s = daArma;
		for (Fonte f : FONTES) s += Math.max(0, f.parte(j, alvo));
		return Math.min(s, Numeros.teto());
	}

	/** Chamado por Combate, só no alvo do clique. Golpe fraco (barra vazia) leva menos bônus, na mesma proporção do jogo. */
	static void aplica(LivingHurtEvent ev, Player j, double partesDaArma, float carga) {
		double p = partes(j, ev.getEntity(), partesDaArma);
		if (p > 0) ev.setAmount(ev.getAmount() + (float) (p * Math.max(0, daArma(j)) * (.2 + carga * carga * .8)));
		if (carga >= .9F) for (Efeito e : EFEITOS) e.acertou(j, ev.getEntity());
	}
}
