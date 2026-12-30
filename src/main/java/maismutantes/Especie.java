package maismutantes;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Supplier;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraftforge.registries.RegistryObject;

/** Ficha de cada mutante. A forma e a pintura ficam em arte/modelos.py; o poder, em Poderes. */
public enum Especie {
	//        largura, altura, vida, dano, veloc., armadura, espera do poder (ticks), modo, cores do ovo, item
	VACA(1.7F, 2.4F, 150, 12, .27, 6, 120, Modo.CHAO, 0x4a3528, 0xe4ddd2, "chifre_touro", 1, SoundEvents.COW_AMBIENT, SoundEvents.COW_HURT, SoundEvents.COW_DEATH),
	GALINHA(1.3F, 3.0F, 90, 8, .33, 2, 110, Modo.CHAO, 0xece9e2, 0xc22a22, "ovo_explosivo", 8, SoundEvents.CHICKEN_AMBIENT, SoundEvents.CHICKEN_HURT, SoundEvents.CHICKEN_DEATH),
	PORCO(1.6F, 2.0F, 130, 10, .29, 5, 110, Modo.CHAO, 0xdd9a96, 0x5a3c36, "pernil_mutante", 1, SoundEvents.PIG_AMBIENT, SoundEvents.PIG_HURT, SoundEvents.PIG_DEATH),
	OVELHA(1.8F, 2.5F, 140, 9, .24, 8, 130, Modo.CHAO, 0xe9e6df, 0x4fd8ff, "la_estatica", 1, SoundEvents.SHEEP_AMBIENT, SoundEvents.SHEEP_HURT, SoundEvents.SHEEP_DEATH),
	ALLAY(1.4F, 2.9F, 90, 8, .1, 2, 100, Modo.AR, 0x58b9ea, 0xc3f4ff, "sino_allay", 1, SoundEvents.ALLAY_AMBIENT_WITHOUT_ITEM, SoundEvents.ALLAY_HURT, SoundEvents.ALLAY_DEATH),
	COELHO(1.3F, 2.6F, 100, 10, .36, 2, 90, Modo.CHAO, 0x93755a, 0xcdb79c, "pe_coelho", 1, SoundEvents.RABBIT_AMBIENT, SoundEvents.RABBIT_HURT, SoundEvents.RABBIT_DEATH),
	ABELHA(1.7F, 1.7F, 80, 8, .1, 3, 90, Modo.AR, 0xe3a22e, 0x33231a, "ferrao_mutante", 1, SoundEvents.BEE_LOOP, SoundEvents.BEE_HURT, SoundEvents.BEE_DEATH),
	CABRA(1.5F, 3.0F, 130, 10, .31, 4, 100, Modo.CHAO, 0xcfc4b4, 0x8c7a5e, "trombeta_cabra", 1, SoundEvents.GOAT_AMBIENT, SoundEvents.GOAT_HURT, SoundEvents.GOAT_DEATH),
	LULA(1.7F, 3.2F, 130, 9, 1.1, 3, 110, Modo.AGUA, 0x4c5f77, 0x7b3f63, "tentaculo_mutante", 1, SoundEvents.SQUID_AMBIENT, SoundEvents.SQUID_HURT, SoundEvents.SQUID_DEATH),
	TARTARUGA(2.2F, 1.8F, 200, 10, .2, 14, 140, Modo.CHAO, 0x4f9a48, 0xcdbf86, "casco_mutante", 1, SoundEvents.TURTLE_AMBIENT_LAND, SoundEvents.TURTLE_HURT, SoundEvents.TURTLE_DEATH),
	ALDEAO(1.3F, 3.2F, 130, 11, .27, 5, 90, Modo.CHAO, 0x6a4532, 0x2fd860, "contrato_aldeao", 1, SoundEvents.VILLAGER_AMBIENT, SoundEvents.VILLAGER_HURT, SoundEvents.VILLAGER_DEATH),
	ARANHA(2.4F, 2.0F, 120, 9, .33, 4, 100, Modo.CHAO, 0x3a302b, 0xc01818, "glandula_teia", 1, SoundEvents.SPIDER_AMBIENT, SoundEvents.SPIDER_HURT, SoundEvents.SPIDER_DEATH),
	RAPOSA(1.3F, 1.9F, 100, 9, .36, 2, 90, Modo.CHAO, 0xd9772b, 0x5affd0, "cauda_espectral", 1, SoundEvents.FOX_AMBIENT, SoundEvents.FOX_HURT, SoundEvents.FOX_DEATH),
	CAVALO(1.6F, 2.8F, 140, 11, .35, 5, 110, Modo.CHAO, 0x3c3a44, 0x7c4dff, "ferradura_mutante", 1, SoundEvents.HORSE_AMBIENT, SoundEvents.HORSE_HURT, SoundEvents.HORSE_DEATH),
	// Nether: só pelo Mutagênico e por ovo. Vida e dano daqui são os iniciais da configuração; a arma que soltam depende da versão
	PIGLIN_BARBARO(1.9F, 3.2F, 100, 12, .31, 4, 0xe0a072, 0x2a2430, 3, SoundEvents.PIGLIN_BRUTE_AMBIENT, SoundEvents.PIGLIN_BRUTE_HURT, SoundEvents.PIGLIN_BRUTE_DEATH),
	PIGLIN(1.5F, 2.4F, 60, 8, .33, 2, 0xd9986a, 0xf5cc27, 2, SoundEvents.PIGLIN_AMBIENT, SoundEvents.PIGLIN_HURT, SoundEvents.PIGLIN_DEATH),
	PIGLIN_ZUMBI(1.4F, 2.4F, 100, 9, .28, 3, 0xea9393, 0x4c7129, 1, SoundEvents.ZOMBIFIED_PIGLIN_AMBIENT, SoundEvents.ZOMBIFIED_PIGLIN_HURT, SoundEvents.ZOMBIFIED_PIGLIN_DEATH),
	HOGLIN(1.9F, 2.3F, 120, 10, .3, 4, 0xc66e55, 0xff7a1a, 1, SoundEvents.HOGLIN_AMBIENT, SoundEvents.HOGLIN_HURT, SoundEvents.HOGLIN_DEATH),      // NETHER hoglin
	ZOGLIN(1.9F, 2.3F, 100, 9, .32, 2, 0xc07a6c, 0x3fd8e0, 1, SoundEvents.ZOGLIN_AMBIENT, SoundEvents.ZOGLIN_HURT, SoundEvents.ZOGLIN_DEATH),      // NETHER zoglin
	STRIDER(1.8F, 3.2F, 80, 0, .2, 3, 0x9c3436, 0x2ca894, 1, SoundEvents.STRIDER_AMBIENT, SoundEvents.STRIDER_HURT, SoundEvents.STRIDER_DEATH),       // NETHER strider
	BLAZE(2.0F, 4.2F, 120, 8, .12, 2, 0xf6b201, 0x2c1519, 1, SoundEvents.BLAZE_AMBIENT, SoundEvents.BLAZE_HURT, SoundEvents.BLAZE_DEATH),       // NETHER blaze
	CUBO_DE_MAGMA(3.4F, 4.7F, 150, 12, .24, 6, 0x340000, 0xfcfc00, 1, SoundEvents.MAGMA_CUBE_SQUISH, SoundEvents.MAGMA_CUBE_HURT, SoundEvents.MAGMA_CUBE_DEATH),      // NETHER cubo
	ESQUELETO_WITHER(1.2F, 2.2F, 120, 10, .28, 4, 0x141414, 0x8a5cff, 1, SoundEvents.WITHER_SKELETON_AMBIENT, SoundEvents.WITHER_SKELETON_HURT, SoundEvents.WITHER_SKELETON_DEATH),      // NETHER esqueleto wither
	// NETHER ghast: a caixa é só a cabeça. Sem as vozes do Ghast do jogo, que parecem choro
	GHAST(6.7F, 6.5F, 150, 18, .1, 2, 0xf4f4f4, 0xc04c6a, 1, SoundEvents.ELDER_GUARDIAN_AMBIENT, SoundEvents.ELDER_GUARDIAN_HURT, SoundEvents.ELDER_GUARDIAN_DEATH),
	// V3: vida e dano daqui são os iniciais da configuração; o item é registrado à parte
	AXOLOTE(2.2F, 1.5F, 140, 10, .28, 4, 0xfbc1e3, 0xc5427a, SoundEvents.AXOLOTL_IDLE_AIR, SoundEvents.AXOLOTL_HURT, SoundEvents.AXOLOTL_DEATH),
	MORCEGO(1.8F, 2.3F, 110, 9, .3, 2, 0x4c3e30, 0x8f6b4b, SoundEvents.BAT_AMBIENT, SoundEvents.BAT_HURT, SoundEvents.BAT_DEATH),
	ZUMBI(1.5F, 3.2F, 80, 8, .25, 2, 0x5f8a4a, 0x12a3a3, SoundEvents.ZOMBIE_AMBIENT, SoundEvents.ZOMBIE_HURT, SoundEvents.ZOMBIE_DEATH),
	AFOGADO(1.7F, 3.1F, 100, 10, .23, 3, 0x4f9280, 0x6a4527, SoundEvents.DROWNED_AMBIENT, SoundEvents.DROWNED_HURT, SoundEvents.DROWNED_DEATH),
	MUMIA(1.2F, 3.5F, 90, 9, .24, 3, 0xdcc692, 0x4a3d2c, SoundEvents.HUSK_AMBIENT, SoundEvents.HUSK_HURT, SoundEvents.HUSK_DEATH);

	public enum Modo { CHAO, AR, AGUA }

	public final float largura, altura;
	public final double vida, dano, velocidade, armadura;
	public final int espera, cor1, cor2, quantidade, versoes;
	public final boolean nether;
	public final Modo modo;
	public final String item;
	public final SoundEvent voz, dor, morte;
	public RegistryObject<EntityType<Mutante>> tipo;
	public Supplier<Item> premio;

	Especie(float largura, float altura, double vida, double dano, double velocidade, double armadura, int espera, Modo modo, int cor1, int cor2, String item, int quantidade, SoundEvent voz, SoundEvent dor, SoundEvent morte) {
		this.largura = largura; this.altura = altura; this.vida = vida; this.dano = dano; this.velocidade = velocidade; this.armadura = armadura;
		this.espera = espera; this.modo = modo; this.cor1 = cor1; this.cor2 = cor2; this.item = item; this.quantidade = quantidade;
		this.voz = voz; this.dor = dor; this.morte = morte;
		versoes = 1; nether = false;
	}
	/** Mutante do Nether, com uma ou mais versões. */
	Especie(float largura, float altura, double vida, double dano, double velocidade, double armadura, int cor1, int cor2, int versoes, SoundEvent voz, SoundEvent dor, SoundEvent morte) {
		this.largura = largura; this.altura = altura; this.vida = vida; this.dano = dano; this.velocidade = velocidade; this.armadura = armadura;
		espera = 0; modo = Modo.CHAO; this.cor1 = cor1; this.cor2 = cor2; item = null; quantidade = 0;
		this.voz = voz; this.dor = dor; this.morte = morte;
		this.versoes = versoes; nether = true;
	}

	/** V3: bicho do mundo comum com classe própria, item próprio e números na configuração. */
	Especie(float largura, float altura, double vida, double dano, double velocidade, double armadura, int cor1, int cor2, SoundEvent voz, SoundEvent dor, SoundEvent morte) {
		this.largura = largura; this.altura = altura; this.vida = vida; this.dano = dano; this.velocidade = velocidade; this.armadura = armadura;
		espera = 0; modo = Modo.CHAO; this.cor1 = cor1; this.cor2 = cor2; item = null; quantidade = 0;
		this.voz = voz; this.dor = dor; this.morte = morte;
		versoes = 1; nether = false;
	}

	/** Axolote, Morcego, Zumbi, Afogado e Múmia: nem da primeira leva (item na ficha) nem do Nether. */
	public boolean v3() { return !nether && item == null; }

	/** Nome da textura, do modelo e base do id. */
	public String nome() { return name().toLowerCase(java.util.Locale.ROOT); }
	public String id() { return nome() + "_mutante"; }

	static Especie doTipo(EntityType<?> t) {
		for (Especie e : values()) if (e.tipo.get() == t) return e;
		throw new IllegalArgumentException("Tipo sem ficha: " + t);
	}

	/** Bicho comum -> mutante, na ordem em que o JEI mostra. */
	public static final Map<EntityType<?>, Especie> ORIGENS = new LinkedHashMap<>();
	private static void origem(Especie e, EntityType<?>... tipos) { for (EntityType<?> t : tipos) ORIGENS.put(t, e); }
	static {
		origem(VACA, EntityType.COW, EntityType.MOOSHROOM);
		origem(GALINHA, EntityType.CHICKEN);
		origem(PORCO, EntityType.PIG);
		origem(OVELHA, EntityType.SHEEP);
		origem(ALLAY, EntityType.ALLAY);
		origem(COELHO, EntityType.RABBIT);
		origem(ABELHA, EntityType.BEE);
		origem(CABRA, EntityType.GOAT);
		origem(LULA, EntityType.SQUID, EntityType.GLOW_SQUID);
		origem(TARTARUGA, EntityType.TURTLE);
		origem(ALDEAO, EntityType.VILLAGER, EntityType.WANDERING_TRADER);
		origem(ARANHA, EntityType.SPIDER, EntityType.CAVE_SPIDER);
		origem(RAPOSA, EntityType.FOX);
		origem(CAVALO, EntityType.HORSE, EntityType.DONKEY, EntityType.MULE);
		origem(PIGLIN_BARBARO, EntityType.PIGLIN_BRUTE);
		origem(PIGLIN, EntityType.PIGLIN);
		origem(PIGLIN_ZUMBI, EntityType.ZOMBIFIED_PIGLIN);
		origem(HOGLIN, EntityType.HOGLIN);      // NETHER hoglin
		origem(ZOGLIN, EntityType.ZOGLIN);      // NETHER zoglin
		origem(STRIDER, EntityType.STRIDER);       // NETHER strider
		origem(BLAZE, EntityType.BLAZE);       // NETHER blaze
		origem(CUBO_DE_MAGMA, EntityType.MAGMA_CUBE);      // NETHER cubo
		origem(ESQUELETO_WITHER, EntityType.WITHER_SKELETON);      // NETHER esqueleto wither
		origem(GHAST, EntityType.GHAST);       // NETHER ghast
		origem(AXOLOTE, EntityType.AXOLOTL);
		origem(MORCEGO, EntityType.BAT);
		origem(ZUMBI, EntityType.ZOMBIE);
		origem(AFOGADO, EntityType.DROWNED);
		origem(MUMIA, EntityType.HUSK);
	}

	/** Em que mutante o bicho comum se transforma, ou null. */
	public static Especie queVemDe(EntityType<?> t) { return ORIGENS.get(t); }
}
