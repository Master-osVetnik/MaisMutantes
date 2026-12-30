package maismutantes;

import com.mojang.serialization.Codec;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.ForgeSpawnEggItem;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.loot.IGlobalLootModifier;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingFallEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

@Mod(MaisMutantes.ID)
public class MaisMutantes {
	public static final String ID = "maismutantes";
	public static final org.slf4j.Logger LOG = com.mojang.logging.LogUtils.getLogger();
	private static final ResourceLocation ESPIRITO = new ResourceLocation("mutantmonsters", "skull_spirit");
	static final DeferredRegister<EntityType<?>> TIPOS = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, ID);
	private static final DeferredRegister<Item> ITENS = DeferredRegister.create(ForgeRegistries.ITEMS, ID);
	private static final DeferredRegister<CreativeModeTab> ABAS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);
	static final DeferredRegister<Codec<? extends IGlobalLootModifier>> SAQUES = DeferredRegister.create(ForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS, ID);
	private static final List<RegistryObject<Item>> TODOS = new ArrayList<>();
	public static final RegistryObject<EntityType<OvoExplosivo>> OVO = TIPOS.register("ovo_explosivo", () -> EntityType.Builder.<OvoExplosivo>of(OvoExplosivo::new, MobCategory.MISC)
		.sized(.35F, .35F).clientTrackingRange(4).updateInterval(10).build("ovo_explosivo"));

	static {
		for (Especie e : Especie.values()) {
			// CREATURE com persistência: não some sozinho, e o pacífico não o apaga
			e.tipo = TIPOS.register(e.id(), () -> {
				EntityType.EntityFactory<Mutante> nasce = switch (e) {
					case HOGLIN, ZOGLIN -> HoglinZoglin.fabrica(e);
					case STRIDER -> StriderMutante::new;
					case BLAZE -> BlazeMutante::new;
					case CUBO_DE_MAGMA -> CuboMagmaMutante::new;
					case ESQUELETO_WITHER -> EsqueletoWitherMutante::new;
					case GHAST -> GhastMutante::new;
					case AXOLOTE -> AxoloteMutante::new;
					case MORCEGO -> MorcegoMutante::new;
					case ZUMBI -> ZumbiMutante::new;
					case AFOGADO -> AfogadoMutante::new;
					case MUMIA -> MumiaMutante::new;
					default -> e.nether ? MutanteNether::new : Mutante::new;
				};
				var b = EntityType.Builder.<Mutante>of(nasce, MobCategory.CREATURE).sized(e.largura, e.altura).clientTrackingRange(10);
				// Não se queimam, como os do jogo; o Bárbaro e o Piglin, sim
				return (e.nether && e != Especie.PIGLIN && e != Especie.PIGLIN_BARBARO ? b.fireImmune() : b).build(e.id());
			});
			if (e.item == null) continue;
			RegistryObject<Item> premio = ITENS.register(e.item, () -> ItemMutante.criar(e));
			e.premio = premio;
			TODOS.add(premio);
		}
		Arma.registrar();
		ManoplaPodre.registrar();
		HoglinZoglin.registrar();      // NETHER hoglin, zoglin
		BotasDeStrider.registrar();       // NETHER strider
		RodaDeFogo.registrar();       // NETHER blaze
		AnelDeFogo.registrar();       // NETHER blaze
		ItensCuboWither.iniciar();      // NETHER cubo e esqueleto wither
		GhastMutante.registrar();       // NETHER ghast
		Branquia.registrar();
		Sonar.registrar();
		GosmaDeZumbi.registrar();
		BuchoDeAfogado.registrar();
		FaixaDaMumia.registrar();
		Naco.registrar();
		Vomito.registrar();
		PocaDeVomito.registrar();
		FaixaVoando.registrar();
		Mutagenico.iniciar();
		for (Especie e : Especie.values()) TODOS.add(ITENS.register(e.id() + "_spawn_egg", () -> new ForgeSpawnEggItem(e.tipo, e.cor1, e.cor2, new Item.Properties())));
		ABAS.register("principal", () -> CreativeModeTab.builder().title(Component.translatable("itemGroup.maismutantes"))
			.icon(() -> new ItemStack(Especie.VACA.premio.get())).displayItems((p, saida) -> TODOS.forEach(i -> saida.accept(i.get()))).build());
	}

	/** Registra um item e o põe na aba do criativo. */
	static RegistryObject<Item> item(String id, Supplier<Item> item) {
		RegistryObject<Item> r = ITENS.register(id, item);
		TODOS.add(r);
		return r;
	}

	public MaisMutantes() {
		IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
		TIPOS.register(bus);
		ITENS.register(bus);
		ABAS.register(bus);
		SAQUES.register(bus);
		ModLoadingContext.get().registerConfig(ModConfig.Type.SERVER, Mutagenico.CONFIG);
		bus.addListener((FMLCommonSetupEvent ev) -> ev.enqueueWork(() -> { Mutagenico.preparar(); if (Acessorios.temCurios()) AcessoriosCurios.registrar(); }));
		Mutacao.ligar();
		Combate.ligar();
		HoglinZoglin.ligar();      // NETHER hoglin, zoglin: depois de Combate
		StriderMutante.ligar();       // NETHER strider
		BotasDeStrider.ligar();       // NETHER strider
		RodaDeFogo.ligar();       // NETHER blaze
		ItensCuboWither.ligar();      // NETHER cubo e esqueleto wither
		GhastMutante.ligar(bus);       // NETHER ghast
		AxoloteMutante.ligar();
		Branquia.ligar();
		Sonar.ligar();
		RedeZumbi.ligar();
		Enrolado.ligar();
		GosmaDeZumbi.ligar();
		bus.addListener((EntityAttributeCreationEvent ev) -> { for (Especie e : Especie.values()) ev.put(e.tipo.get(), Mutante.atributos(e).build()); ev.put(Naco.TIPO.get(), Naco.atributos().build()); });
		MinecraftForge.EVENT_BUS.addListener(MaisMutantes::espirito);
		MinecraftForge.EVENT_BUS.addListener(MaisMutantes::queda);
	}

	/** Quem já é mutante não sofre com o Elemento X: o espírito que o atacaria nem aparece. */
	private static void espirito(EntityJoinLevelEvent ev) {
		if (ev.getLevel().isClientSide || !ESPIRITO.equals(ForgeRegistries.ENTITY_TYPES.getKey(ev.getEntity().getType()))) return;
		var pos = ev.getEntity().position();
		if (!ev.getLevel().getEntitiesOfClass(Mutante.class, ev.getEntity().getBoundingBox().inflate(1), m -> m.distanceToSqr(pos) < .01).isEmpty()) ev.setCanceled(true);
	}

	/** O pé de coelho mutante, guardado no inventário, tira o dano de queda. */
	private static void queda(LivingFallEvent ev) {
		if (ev.getEntity() instanceof Player j && j.getInventory().hasAnyOf(java.util.Set.of(Especie.COELHO.premio.get()))) ev.setCanceled(true);
	}
}
