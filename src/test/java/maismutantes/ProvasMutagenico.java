package maismutantes;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.NonNullList;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.horse.Donkey;
import net.minecraft.world.entity.decoration.LeashFenceKnotEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.TransientCraftingContainer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potion;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DispenserBlock;
import net.minecraft.world.level.block.entity.BrewingStandBlockEntity;
import net.minecraft.world.level.block.entity.DispenserBlockEntity;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.brewing.BrewingRecipeRegistry;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Provas do Mutagênico num servidor de verdade. Só no desenvolvimento: não vão para o jar. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasMutagenico {
	private static final String VAZIO = "vazio";
	private static final BlockPos MEIO = new BlockPos(7, 2, 7);

	/** Todo dano que passou, para explicar uma prova que falhe. */
	private static String ultimoDano = "";
	static { net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.entity.living.LivingDamageEvent ev) -> {
		if (ev.getEntity().level().isClientSide || ev.getAmount() > 1000) return;
		String d = ev.getEntity().getType() + " em " + ev.getEntity().blockPosition() + " perdeu " + ev.getAmount() + " por " + ev.getSource() + " (direto " + ev.getSource().getDirectEntity() + ", autor " + ev.getSource().getEntity() + ")";
		if (ev.getSource().getMsgId().equals("inWall")) for (BlockPos p : BlockPos.betweenClosed(ev.getEntity().blockPosition().offset(-2, 0, -2), ev.getEntity().blockPosition().offset(2, 5, 2))) { var b = ev.getEntity().level().getBlockState(p); if (!b.isAir()) d += " | " + p.toShortString() + "=" + b; }
		ultimoDano = d; diz("DANO " + d);
	}); }
	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static void diz(String s) { System.out.println("PROVA " + s); }

	private static void chao(GameTestHelper h) { for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.setBlock(x, 1, z, Blocks.STONE); }
	private static AABB arena(GameTestHelper h) { return new AABB(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(15, 12, 15))); }
	private static <T extends Entity> List<T> todos(GameTestHelper h, Class<T> c) { return h.getLevel().getEntitiesOfClass(c, arena(h)); }
	private static int soma(GameTestHelper h, Item i) { return todos(h, ItemEntity.class).stream().map(ItemEntity::getItem).filter(p -> p.is(i)).mapToInt(ItemStack::getCount).sum(); }
	private static void limpa(GameTestHelper h) { todos(h, Entity.class).stream().filter(e -> !(e instanceof Player)).forEach(Entity::discard); }

	/** Solta o frasco logo acima do alvo, caindo. */
	private static void quebra(GameTestHelper h, Item frasco, Vec3 em) {
		FrascoMutagenico f = new FrascoMutagenico(h.getLevel(), em.x, em.y, em.z);
		f.setItem(new ItemStack(frasco));
		f.setDeltaMovement(0, -.4, 0);
		h.getLevel().addFreshEntity(f);
	}
	private static void quebra(GameTestHelper h, Item frasco, Entity alvo) { quebra(h, frasco, alvo.position().add(0, alvo.getBbHeight() + .6, 0)); }

	// ---- suporte de poções -------------------------------------------------------------------------------------
	private static ItemStack pocao(Item frasco, Potion p) { return PotionUtils.setPotion(new ItemStack(frasco), p); }
	private static ItemStack mistura(ItemStack a, Item b) { return BrewingRecipeRegistry.getOutput(a, new ItemStack(b)); }

	@GameTest(template = VAZIO) public static void receitas(GameTestHelper h) {
		Item coracao = Mutagenico.CORACAO.get(), comum = Mutagenico.COMUM.get(), arremessa = Mutagenico.ARREMESSAVEL.get(), nuvem = Mutagenico.PROLONGADO.get();
		exige(mistura(pocao(Items.POTION, Potions.AWKWARD), coracao).is(comum), "Poção Estranha + coração");
		exige(mistura(new ItemStack(comum), Items.GUNPOWDER).is(arremessa), "comum + pólvora");
		exige(mistura(new ItemStack(arremessa), Items.DRAGON_BREATH).is(nuvem), "arremessável + bafo");
		exige(mistura(pocao(Items.SPLASH_POTION, Potions.AWKWARD), coracao).is(arremessa), "Estranha de arremessar + coração");
		for (Potion p : List.of(Potions.WATER, Potions.THICK, Potions.MUNDANE, Potions.REGENERATION)) exige(mistura(pocao(Items.POTION, p), coracao).isEmpty(), "não devia misturar com " + p.getName(""));
		for (Item i : List.of(Items.REDSTONE, Items.GLOWSTONE_DUST, Items.FERMENTED_SPIDER_EYE, Items.DRAGON_BREATH, coracao)) exige(mistura(new ItemStack(comum), i).isEmpty(), "o frasco comum não devia aceitar " + i);
		exige(mistura(pocao(Items.POTION, Potions.AWKWARD), Items.GHAST_TEAR).is(Items.POTION), "a regeneração do jogo parou de funcionar");
		// flecha com ponta: 8 flechas em volta do prolongado não dão nada
		NonNullList<ItemStack> grade = NonNullList.withSize(9, new ItemStack(Items.ARROW));
		grade.set(4, new ItemStack(nuvem));
		exige(h.getLevel().getRecipeManager().getRecipeFor(RecipeType.CRAFTING, new TransientCraftingContainer(null, 3, 3, grade), h.getLevel()).isEmpty(), "existe flecha de Mutagênico");
		h.succeed();
	}

	@GameTest(template = VAZIO, timeoutTicks = 1500) public static void suporteDeVerdade(GameTestHelper h) {
		h.setBlock(MEIO, Blocks.BREWING_STAND);
		var s = (BrewingStandBlockEntity) h.getBlockEntity(MEIO);
		for (int i = 0; i < 3; i++) { ItemStack p = pocao(Items.POTION, Potions.AWKWARD); exige(s.canPlaceItem(i, p), "espaço recusou a poção"); s.setItem(i, p); }
		exige(s.canPlaceItem(3, new ItemStack(Mutagenico.CORACAO.get())), "o suporte recusou o coração");
		s.setItem(4, new ItemStack(Items.BLAZE_POWDER));
		etapa(h, s, List.of(Mutagenico.CORACAO.get(), Items.GUNPOWDER, Items.DRAGON_BREATH), List.of(Mutagenico.COMUM.get(), Mutagenico.ARREMESSAVEL.get(), Mutagenico.PROLONGADO.get()), 0);
	}
	private static void etapa(GameTestHelper h, BrewingStandBlockEntity s, List<Item> poe, List<Item> sai, int n) {
		if (n == poe.size()) { h.succeed(); return; }
		s.setItem(3, new ItemStack(poe.get(n)));
		h.runAfterDelay(410, () -> {
			for (int i = 0; i < 3; i++) exige(s.getItem(i).is(sai.get(n)), "espaço " + i + " deu " + s.getItem(i) + " em vez de " + sai.get(n));
			ItemStack sobra = s.getItem(3);       // o Bafo do Dragão devolve o frasco de vidro, como nas poções do jogo
			exige(poe.get(n) == Items.DRAGON_BREATH ? sobra.is(Items.GLASS_BOTTLE) && sobra.getCount() == 1 : sobra.isEmpty(), "etapa " + n + ": sobrou " + sobra);
			etapa(h, s, poe, sai, n + 1);
		});
	}

	// ---- cada bicho vira o seu mutante ---------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = "mutagenico_todos_frasco", timeoutTicks = 2400) public static void todosComArremessavel(GameTestHelper h) { chao(h); proximo(h, new ArrayList<>(Especie.ORIGENS.keySet()), Mutagenico.ARREMESSAVEL.get(), 60); }
	@GameTest(template = VAZIO, batch = "mutagenico_todos_nuvem", timeoutTicks = 4000) public static void todosComNuvem(GameTestHelper h) { chao(h); proximo(h, new ArrayList<>(Especie.ORIGENS.keySet()), Mutagenico.PROLONGADO.get(), 85); }

	private static void proximo(GameTestHelper h, List<EntityType<?>> fila, Item frasco, int espera) {
		if (fila.isEmpty()) {
			exige(new java.util.HashSet<>(Especie.ORIGENS.values()).size() == Especie.values().length, "há espécie sem bicho de origem");
			h.succeed();
			return;
		}
		h.getLevel().setDayTime(18000);      // de dia, o Zumbi e o Afogado queimam sozinhos
		EntityType<?> t = fila.remove(0);
		Mob m = (Mob) h.spawn(t, MEIO);
		m.setNoAi(true);
		m.setBaby(false);
		float vida = m.getHealth();
		quebra(h, frasco, m);
		h.runAfterDelay(espera * 47 / 100, () -> {
			exige(m.isAlive() && Mutacao.mudando(m), t + " não começou a mudar");
			exige(!m.hurt(h.getLevel().damageSources().generic(), 1000) && m.getHealth() == vida, t + " foi ferido enquanto mudava: " + vida + " -> " + m.getHealth() + " " + ultimoDano);
		});
		h.runAfterDelay(espera, () -> {
			List<Mutante> l = todos(h, Mutante.class);
			exige(m.isRemoved() && !m.isDeadOrDying(), t + " continua no mundo ou morreu");
			exige(l.size() == 1 && l.get(0).especie() == Especie.queVemDe(t), t + " virou " + l);
			exige(l.get(0).getHealth() == l.get(0).getMaxHealth(), t + ": mutante ferido");
			diz("certo: " + EntityType.getKey(t) + " -> " + l.get(0).especie().id() + " (" + frasco + ")");
			limpa(h);
			h.runAfterDelay(2, () -> proximo(h, fila, frasco, espera));
		});
	}

	// ---- quem não muda -------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, timeoutTicks = 200) public static void intactosArremessavel(GameTestHelper h) { intactos(h, Mutagenico.ARREMESSAVEL.get()); }
	@GameTest(template = VAZIO, timeoutTicks = 200) public static void intactosNuvem(GameTestHelper h) { intactos(h, Mutagenico.PROLONGADO.get()); }

	private static void intactos(GameTestHelper h, Item frasco) {
		chao(h);
		List<LivingEntity> l = new ArrayList<>();
		for (EntityType<?> t : List.of(EntityType.ZOMBIE_VILLAGER, EntityType.CREEPER, EntityType.SKELETON, EntityType.ENDERMAN, EntityType.WOLF, EntityType.IRON_GOLEM, Especie.VACA.tipo.get())) l.add((LivingEntity) h.spawn(t, MEIO));
		for (EntityType<?> t : List.of(EntityType.COW, EntityType.SHEEP, EntityType.VILLAGER, EntityType.HORSE)) { Mob m = (Mob) h.spawn(t, MEIO); m.setBaby(true); l.add(m); }
		h.setBlock(MEIO.above(4), Blocks.STONE);      // sombra para o zumbi e o esqueleto
		for (LivingEntity e : l) if (e instanceof Mob m) m.setNoAi(true);
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(Vec3.atBottomCenterOf(h.absolutePos(MEIO)));
		List<Float> vidas = l.stream().map(LivingEntity::getHealth).toList();
		quebra(h, frasco, Vec3.atCenterOf(h.absolutePos(MEIO.offset(1, 1, 1))));
		h.runAfterDelay(90, () -> {
			for (int i = 0; i < l.size(); i++) exige(l.get(i).isAlive() && l.get(i).getHealth() >= vidas.get(i) && l.get(i).getActiveEffects().isEmpty(), l.get(i) + " mudou: vivo=" + l.get(i).isAlive() + " vida " + vidas.get(i) + " -> " + l.get(i).getHealth() + " efeitos " + l.get(i).getActiveEffects() + " última dor " + l.get(i).getLastDamageSource() + " de " + l.get(i).getLastHurtByMob());
			exige(todos(h, Mutante.class).size() == 1, "apareceu mutante a mais");
			exige(j.isAlive() && j.getHealth() == j.getMaxHealth() && j.getActiveEffects().isEmpty(), "o jogador sentiu algo");
			h.succeed();
		});
	}

	@GameTest(template = VAZIO) public static void frascoVoltaSeAcertaCreeper(GameTestHelper h) {
		chao(h);
		Mob z = h.spawn(EntityType.CREEPER, MEIO);
		z.setNoAi(true);
		quebra(h, Mutagenico.ARREMESSAVEL.get(), z);
		h.runAfterDelay(20, () -> {
			exige(z.getHealth() == z.getMaxHealth(), "feriu");
			exige(soma(h, Mutagenico.ARREMESSAVEL.get()) == 1, "o frasco devia cair inteiro, uma vez");
			h.succeed();
		});
	}

	// ---- beber, clicar e arremessar --------------------------------------------------------------------------------
	@GameTest(template = VAZIO, timeoutTicks = 120) public static void frascoComumTravado(GameTestHelper h) {
		chao(h);
		Mob vaca = h.spawn(EntityType.COW, MEIO);
		vaca.setNoAi(true);
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(Vec3.atBottomCenterOf(h.absolutePos(MEIO.offset(2, 0, 0))));
		ItemStack p = new ItemStack(Mutagenico.COMUM.get());
		j.setItemInHand(InteractionHand.MAIN_HAND, p);
		exige(p.getUseDuration() == 0 && !p.isEdible(), "dá para beber");
		exige(p.use(h.getLevel(), j, InteractionHand.MAIN_HAND).getResult() == InteractionResult.PASS && !j.isUsingItem(), "usar fez algo");
		exige(!j.interactOn(vaca, InteractionHand.MAIN_HAND).consumesAction(), "clicar na vaca fez algo");
		exige(p.getCount() == 1 && j.getMainHandItem() == p, "gastou");
		h.runAfterDelay(60, () -> { exige(vaca.isAlive() && !Mutacao.mudando(vaca) && todos(h, Mutante.class).isEmpty(), "a vaca mudou"); h.succeed(); });
	}

	@GameTest(template = VAZIO, timeoutTicks = 120) public static void jogadorArremessa(GameTestHelper h) {
		chao(h);
		Mob vaca = h.spawn(EntityType.COW, MEIO);
		vaca.setNoAi(true);
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(Vec3.atBottomCenterOf(h.absolutePos(MEIO)));
		j.setXRot(90);
		ItemStack p = new ItemStack(Mutagenico.ARREMESSAVEL.get());
		j.setItemInHand(InteractionHand.MAIN_HAND, p);
		p.use(h.getLevel(), j, InteractionHand.MAIN_HAND);
		exige(p.isEmpty(), "não gastou o frasco arremessado");
		h.runAfterDelay(80, () -> { exige(vaca.isRemoved() && todos(h, Mutante.class).size() == 1, "a vaca não virou"); exige(j.getHealth() == j.getMaxHealth(), "feriu quem arremessou"); h.succeed(); });
	}

	@GameTest(template = VAZIO, timeoutTicks = 160) public static void ejetor(GameTestHelper h) {
		chao(h);
		BiConsumer<BlockPos, Item> poe = (b, i) -> {
			h.setBlock(b, Blocks.DISPENSER.defaultBlockState().setValue(DispenserBlock.FACING, Direction.DOWN));
			((DispenserBlockEntity) h.getBlockEntity(b)).setItem(0, new ItemStack(i));
			h.setBlock(b.above(), Blocks.REDSTONE_BLOCK);
		};
		Mob vaca = h.spawn(EntityType.COW, new BlockPos(2, 2, 2)), porco = h.spawn(EntityType.PIG, new BlockPos(12, 2, 12));
		vaca.setNoAi(true);
		porco.setNoAi(true);
		poe.accept(new BlockPos(2, 6, 2), Mutagenico.COMUM.get());
		poe.accept(new BlockPos(12, 6, 12), Mutagenico.ARREMESSAVEL.get());
		h.runAfterDelay(100, () -> {
			exige(vaca.isAlive() && soma(h, Mutagenico.COMUM.get()) == 1, "o frasco comum no ejetor devia só cair");
			List<Mutante> l = todos(h, Mutante.class);
			exige(l.size() == 1 && l.get(0).especie() == Especie.PORCO, "ejetor de arremessável: " + l);
			h.succeed();
		});
	}

	// ---- o que se preserva -----------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, timeoutTicks = 120) public static void nomeGuiaCargaECavaleiro(GameTestHelper h) {
		chao(h);
		ServerLevel s = h.getLevel();
		Mob vaca = h.spawn(EntityType.COW, new BlockPos(2, 2, 2));
		vaca.setNoAi(true);
		vaca.setCustomName(Component.literal("Mimosa"));
		h.setBlock(new BlockPos(2, 2, 4), Blocks.OAK_FENCE);
		vaca.setLeashedTo(LeashFenceKnotEntity.getOrCreateKnot(s, h.absolutePos(new BlockPos(2, 2, 4))), true);
		Donkey burro = h.spawn(EntityType.DONKEY, new BlockPos(12, 2, 2));
		burro.setNoAi(true);
		burro.setBaby(false);
		burro.setTamed(true);
		burro.setChest(true);
		// reabre o inventário com o baú, como o jogo faz ao carregar o bicho
		CompoundTag nbt = burro.saveWithoutId(new CompoundTag());
		burro.load(nbt);
		burro.equipSaddle(null);
		burro.getCapability(ForgeCapabilities.ITEM_HANDLER).ifPresent(inv -> exige(inv.insertItem(inv.getSlots() - 1, new ItemStack(Items.DIAMOND, 7), false).isEmpty(), "sem lugar no baú do burro"));
		Mob aranha = h.spawn(EntityType.SPIDER, new BlockPos(7, 2, 12)), esqueleto = h.spawn(EntityType.WITHER_SKELETON, new BlockPos(7, 2, 12));
		aranha.setNoAi(true);
		esqueleto.setNoAi(true);
		exige(esqueleto.startRiding(aranha, true), "não montou");
		for (Mob m : List.of(vaca, burro, aranha)) exige(Mutacao.comecar(m), m + " não começou");
		exige(!Mutacao.comecar(vaca), "começou duas vezes");
		h.runAfterDelay(50, () -> {
			List<Mutante> l = todos(h, Mutante.class);
			exige(l.size() == 3, "mutantes: " + l);
			Mutante v = l.stream().filter(m -> m.especie() == Especie.VACA).findFirst().orElseThrow();
			exige(v.hasCustomName() && v.getCustomName().getString().equals("Mimosa"), "perdeu o nome");
			exige(v.isLeashed() && v.getLeashHolder() instanceof LeashFenceKnotEntity, "soltou da guia");
			exige(soma(h, Items.LEAD) == 0, "sobrou uma guia no chão");
			exige(soma(h, Items.CHEST) == 1 && soma(h, Items.SADDLE) == 1 && soma(h, Items.DIAMOND) == 7, "carga do burro: baú " + soma(h, Items.CHEST) + ", sela " + soma(h, Items.SADDLE) + ", diamante " + soma(h, Items.DIAMOND));
			exige(esqueleto.isAlive() && !esqueleto.isPassenger() && l.stream().noneMatch(Entity::isVehicle), "cavaleiro ainda montado");
			h.succeed();
		});
	}

	@GameTest(template = VAZIO, timeoutTicks = 120) public static void continuaDepoisDeSalvar(GameTestHelper h) {
		chao(h);
		Mob vaca = h.spawn(EntityType.COW, MEIO);
		vaca.setNoAi(true);
		Mutacao.comecar(vaca);
		h.runAfterDelay(15, () -> {
			CompoundTag nbt = new CompoundTag();
			exige(vaca.save(nbt), "não salvou");
			vaca.remove(Entity.RemovalReason.UNLOADED_TO_CHUNK);
			h.runAfterDelay(5, () -> {
				exige(todos(h, Mutante.class).isEmpty(), "virou fora do mundo");
				Entity volta = EntityType.loadEntityRecursive(nbt, h.getLevel(), e -> e);
				exige(volta != null && h.getLevel().addFreshEntity(volta), "não voltou");
				h.runAfterDelay(50, () -> { exige(volta.isRemoved() && todos(h, Mutante.class).size() == 1, "não terminou de virar depois de voltar"); h.succeed(); });
			});
		});
	}

	// ---- de onde vem o coração ---------------------------------------------------------------------------------------
	private static int[] sorteia(GameTestHelper h, String tabela, int vezes, Player quem, boolean bicho) {
		ServerLevel s = h.getLevel();
		var t = s.getServer().getLootData().getLootTable(new ResourceLocation(tabela));
		Mob w = bicho ? EntityType.WARDEN.create(s) : null;
		int com = 0, total = 0;
		for (int i = 0; i < vezes; i++) {
			LootParams.Builder b = new LootParams.Builder(s).withParameter(LootContextParams.ORIGIN, Vec3.atCenterOf(h.absolutePos(MEIO)));
			if (bicho) {
				b.withParameter(LootContextParams.THIS_ENTITY, w).withParameter(LootContextParams.DAMAGE_SOURCE, quem == null ? s.damageSources().generic() : s.damageSources().playerAttack(quem));
				if (quem != null) b.withParameter(LootContextParams.LAST_DAMAGE_PLAYER, quem).withParameter(LootContextParams.KILLER_ENTITY, quem);
			}
			Collection<ItemStack> l = t.getRandomItems(b.create(bicho ? LootContextParamSets.ENTITY : LootContextParamSets.CHEST));
			int n = l.stream().filter(p -> p.is(Mutagenico.CORACAO.get())).mapToInt(ItemStack::getCount).sum();
			if (n > 0) com++;
			total += n;
		}
		return new int[] {com, total};
	}

	@GameTest(template = VAZIO) public static void chances(GameTestHelper h) {
		Player j = h.makeMockSurvivalPlayer();
		int n = 10000;
		int[] w = sorteia(h, "minecraft:entities/warden", n, j, true);
		ItemStack espada = new ItemStack(Items.NETHERITE_SWORD);
		espada.enchant(Enchantments.MOB_LOOTING, 3);
		j.setItemInHand(InteractionHand.MAIN_HAND, espada);
		int[] saque = sorteia(h, "minecraft:entities/warden", n, j, true), sozinho = sorteia(h, "minecraft:entities/warden", 1000, null, true);
		int[] bau = sorteia(h, "minecraft:chests/ancient_city", n, null, false), gelo = sorteia(h, "minecraft:chests/ancient_city_ice_box", n, null, false);
		int[] outro = sorteia(h, "minecraft:chests/simple_dungeon", 1000, null, false), zumbi = sorteia(h, "minecraft:entities/zombie", 1000, j, true);
		diz(String.format("chances em %d: Warden %d, com Saque III %d, sem jogador %d; baú %d, baú de gelo %d; masmorra %d, zumbi %d", n, w[0], saque[0], sozinho[0], bau[0], gelo[0], outro[0], zumbi[0]));
		// 5 desvios-padrão para cada lado: 30% dá 3000 +- 230; 5% dá 500 +- 110
		for (int[] x : List.of(w, saque)) exige(Math.abs(x[0] - 3000) < 230 && x[1] == x[0], "Warden: " + x[0]);
		for (int[] x : List.of(bau, gelo)) exige(Math.abs(x[0] - 500) < 110 && x[1] == x[0], "baú: " + x[0]);
		exige(sozinho[0] == 0 && outro[0] == 0 && zumbi[0] == 0, "coração onde não devia");
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void wardenMortoDeVerdade(GameTestHelper h) {
		chao(h);
		Player j = h.makeMockSurvivalPlayer();
		int mortos = 100;
		for (int i = 0; i < mortos; i++) { Mob w = h.spawn(EntityType.WARDEN, MEIO); w.setNoAi(true); w.invulnerableTime = 0; w.hurt(h.getLevel().damageSources().playerAttack(j), 100000); exige(w.isDeadOrDying(), "Warden vivo"); }
		h.runAfterDelay(5, () -> {
			int n = soma(h, Mutagenico.CORACAO.get());
			diz("de " + mortos + " Wardens mortos caíram " + n + " corações e " + soma(h, Items.SCULK_CATALYST) + " catalisadores");
			exige(n > 7 && n < 53, "corações: " + n);
			exige(soma(h, Items.SCULK_CATALYST) == mortos, "mexeu no saque do jogo");
			h.succeed();
		});
	}

	// ---- com e sem o Mutant Monsters ------------------------------------------------------------------------------------
	@GameTest(template = VAZIO) public static void mutantMonsters(GameTestHelper h) throws Exception {
		boolean tem = ModList.get().isLoaded("mutantmonsters");
		diz("Mutant Monsters instalado: " + tem);
		exige(tem == Boolean.getBoolean("maismutantes.comMM"), "a prova rodou com os mods errados");
		exige(BuiltInRegistries.ITEM.containsKey(new ResourceLocation(MaisMutantes.ID, "chifre_touro")) && BuiltInRegistries.ENTITY_TYPE.containsKey(new ResourceLocation(MaisMutantes.ID, "vaca_mutante")), "id antigo sumiu");
		if (tem) {
			var f = Class.forName("fuzs.mutantmonsters.world.effect.ChemicalXMobEffect").getDeclaredMethod("getMutantOf", LivingEntity.class);
			f.setAccessible(true);
			for (var o : Especie.ORIGENS.entrySet()) {
				Mob m = (Mob) o.getKey().create(h.getLevel());
				m.setBaby(false);
				Object r = f.invoke(null, m);
				diz("Elemento X: " + EntityType.getKey(o.getKey()) + " -> " + r);
				if (o.getValue().nether) { exige(r != o.getValue().tipo.get(), "Elemento X não devia dar o do Nether: " + o.getKey()); continue; }
				exige(r != null && (r == o.getValue().tipo.get() || o.getKey() == EntityType.PIG || o.getKey() == EntityType.ZOMBIE), "Elemento X não oferece o nosso para " + o.getKey());
			}
			Object z = f.invoke(null, EntityType.ZOMBIE.create(h.getLevel()));
			exige(z instanceof EntityType<?> t && EntityType.getKey(t).getNamespace().equals("mutantmonsters"), "Elemento X no zumbi: " + z);
		}
		h.succeed();
	}
}
