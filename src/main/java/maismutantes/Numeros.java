package maismutantes;

import java.util.HashMap;
import java.util.Map;
import net.minecraftforge.common.ForgeConfigSpec;

/** Vidas e danos dos mutantes do Nether e das armas deles, no mesmo arquivo de configuração do Mutagênico. */
public final class Numeros {
	private Numeros() { }

	private static final Map<Especie, ForgeConfigSpec.DoubleValue> VIDA = new HashMap<>(), DANO = new HashMap<>();
	private static final Map<Arma.Tipo, ForgeConfigSpec.DoubleValue> ARMA = new HashMap<>();
	private static ForgeConfigSpec.DoubleValue TETO;

	static void monta(ForgeConfigSpec.Builder c) {
		c.comment("Mutantes do Nether: vida e dano de um golpe normal (2 = um coração). Os golpes fortes batem um pouco mais que isso.").push("mutantes_do_nether");
		for (Especie e : Especie.values()) if (e.nether) {
			VIDA.put(e, c.defineInRange(e.nome() + "_vida", e.vida, 1D, 1024D));
			DANO.put(e, c.defineInRange(e.nome() + "_dano", e.dano, 0D, 1000D));
		}
		c.pop();
		c.comment("Dano das armas que eles soltam, como aparece na descrição do item.").push("armas_do_nether");
		for (Arma.Tipo t : Arma.Tipo.values()) ARMA.put(t, c.defineInRange(t.id, t.dano, 1D, 1000D));
		TETO = c.comment("Bônus de dano de armas e acessórios juntos: no máximo esta porcentagem do dano próprio da arma.").defineInRange("teto_do_bonus_de_dano", 75D, 0D, 1000D);
		RodaDeFogo.monta(c);       // NETHER blaze
		c.pop();
		HoglinZoglin.monta(c);      // NETHER hoglin, zoglin
		NumerosCuboWither.monta(c);      // NETHER cubo e esqueleto wither
		NumerosGhast.monta(c);       // NETHER ghast
		NumerosV3.monta(c);
		NumerosZumbi.monta(c);
	}

	private static double le(ForgeConfigSpec.DoubleValue v) { return Mutagenico.CONFIG.isLoaded() ? v.get() : v.getDefault(); }
	public static double vida(Especie e) { return e.nether ? le(VIDA.get(e)) : NumerosZumbi.tem(e) ? NumerosZumbi.vida(e) : e.v3() ? NumerosV3.vida(e) : e.vida; }
	public static double dano(Especie e) { return e.nether ? le(DANO.get(e)) : NumerosZumbi.tem(e) ? NumerosZumbi.dano(e) : e.v3() ? NumerosV3.dano(e) : e.dano; }
	/** 0,75 = até 75% do dano da arma. */
	static double teto() { return le(TETO) / 100; }
	public static double dano(Arma.Tipo t) { return le(ARMA.get(t)); }
}
