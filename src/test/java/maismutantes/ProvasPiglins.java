package maismutantes;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.ZombifiedPiglin;
import net.minecraft.world.entity.monster.piglin.Piglin;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Provas dos três Piglins mutantes, das armas e da Manopla, num servidor de verdade. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasPiglins {
	private static final String VAZIO = "vazio";
	private static final BlockPos MEIO = new BlockPos(7, 2, 7);

	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static void diz(String s) { System.out.println("PROVA " + s); }
	private static void chao(GameTestHelper h) { for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.setBlock(x, 1, z, Blocks.STONE); }
	private static AABB arena(GameTestHelper h) { return new AABB(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(15, 12, 15))); }
	private static <T extends Entity> List<T> todos(GameTestHelper h, Class<T> c) { return h.getLevel().getEntitiesOfClass(c, arena(h)); }
	private static int soma(GameTestHelper h, Item i) { return todos(h, ItemEntity.class).stream().map(ItemEntity::getItem).filter(p -> p.is(i)).mapToInt(ItemStack::getCount).sum(); }

	private static MutanteNether mutante(GameTestHelper h, Especie e, int versao, BlockPos onde) {
		MutanteNether m = (MutanteNether) h.spawn(e.tipo.get(), onde);
		m.versao(versao);
		return m;
	}
	/** Alvo parado que aguenta tudo e não tem armadura. */
	private static Mob alvo(GameTestHelper h, EntityType<? extends Mob> t, Vec3 onde) {
		Mob m = h.spawn(t, new BlockPos(1, 2, 1));
		m.moveTo(h.absoluteVec(onde));
		m.setNoAi(true);
		m.setBaby(false);
		m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1000);
		m.getAttribute(Attributes.ARMOR).setBaseValue(0);
		m.setHealth(1000);
		return m;
	}

	// ---- quanto cada um apanhou --------------------------------------------------------------------------------------
	private static final Map<UUID, List<Float>> DORES = new HashMap<>();
	static { MinecraftForge.EVENT_BUS.addListener((LivingDamageEvent ev) -> { if (!ev.getEntity().level().isClientSide) DORES.computeIfAbsent(ev.getEntity().getUUID(), u -> new ArrayList<>()).add(ev.getAmount()); }); }
	private static List<Float> dores(Entity e) { return DORES.getOrDefault(e.getUUID(), List.of()); }

	// ---- os bichos ---------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO) public static void versoes(GameTestHelper h) {
		for (Especie e : List.of(Especie.PIGLIN_BARBARO, Especie.PIGLIN, Especie.PIGLIN_ZUMBI)) {
			int[] n = new int[e.versoes];
			int total = 3000;
			for (int i = 0; i < total; i++) {
				MutanteNether m = (MutanteNether) e.tipo.get().create(h.getLevel());
				n[m.versao()]++;
				if (i < 30) {
					CompoundTag c = m.saveWithoutId(new CompoundTag());
					MutanteNether outro = (MutanteNether) e.tipo.get().create(h.getLevel());
					outro.load(c);
					exige(outro.versao() == m.versao(), "a versão mudou ao salvar");
				}
			}
			diz("versões de " + e + ": " + java.util.Arrays.toString(n));
			for (int x : n) exige(Math.abs(x - total / e.versoes) < 150, "versões desiguais: " + e);
			MutanteNether m = mutante(h, e, 0, MEIO);
			exige(m.getMaxHealth() == Numeros.vida(e) && m.getHealth() == m.getMaxHealth(), e + " vida " + m.getHealth() + "/" + m.getMaxHealth());
			m.discard();
		}
		h.succeed();
	}

	private static void luta(GameTestHelper h, Especie e, int versao, double longe, Golpe... quero) {
		chao(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 3.5 + longe));
		a.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
		MutanteNether m = mutante(h, e, versao, new BlockPos(7, 2, 3));
		List<BlockState> antes = blocos(h);
		List<Golpe> vistos = new ArrayList<>();
		int[] t = {0, 999, 0};      // tempo no golpe, menor aviso até ferir, acertos vistos
		m.setTarget(a);
		h.onEachTick(() -> {
			if (m.isRemoved() || !a.isAlive()) return;
			if (m.getTarget() == null) m.setTarget(a);
			a.setHealth(1000);
			Golpe g = m.golpe();
			boolean novo = vistos.isEmpty() ? g != Golpe.NENHUM : vistos.get(vistos.size() - 1) != g;
			if (novo) { vistos.add(g); t[0] = 0; } else t[0]++;
			int n = dores(a).size();
			if (n > t[2]) { t[2] = n; exige(g != Golpe.NENHUM, "feriu fora de um golpe"); if (g != Golpe.POUSO) t[1] = Math.min(t[1], t[0]); }
		});
		h.runAfterDelay(280, () -> {
			diz("luta " + e + " " + versao + ": golpes " + vistos + ", acertos " + dores(a) + ", menor aviso " + t[1]);
			for (Golpe g : quero) exige(vistos.contains(g), e + " " + versao + " não fez " + g + ": " + vistos);
			exige(!dores(a).isEmpty(), "não feriu");
			exige(t[1] >= 8, "aviso curto demais: " + t[1]);
			exige(blocos(h).equals(antes), "mudou blocos");
			m.discard();
			h.succeed();
		});
	}
	private static List<BlockState> blocos(GameTestHelper h) { List<BlockState> l = new ArrayList<>(); for (BlockPos p : BlockPos.betweenClosed(new BlockPos(0, 1, 0), new BlockPos(14, 8, 14))) l.add(h.getBlockState(p)); return l; }

	@GameTest(template = VAZIO, timeoutTicks = 400) public static void lutaMeiaLua(GameTestHelper h) { luta(h, Especie.PIGLIN_BARBARO, 0, 4, Golpe.MEIA_LUA); }
	@GameTest(template = VAZIO, timeoutTicks = 400) public static void lutaMartelao(GameTestHelper h) { luta(h, Especie.PIGLIN_BARBARO, 1, 4, Golpe.MARTELAO); }
	@GameTest(template = VAZIO, timeoutTicks = 400) public static void lutaDuploGancho(GameTestHelper h) { luta(h, Especie.PIGLIN_BARBARO, 2, 7, Golpe.GANCHO, Golpe.DUPLO); }
	@GameTest(template = VAZIO, timeoutTicks = 400) public static void lutaFacao(GameTestHelper h) { luta(h, Especie.PIGLIN, 0, 7, Golpe.SALTO, Golpe.POUSO, Golpe.FACAO); }
	@GameTest(template = VAZIO, timeoutTicks = 400) public static void lutaPresa(GameTestHelper h) { luta(h, Especie.PIGLIN, 1, 4, Golpe.PRESA); }
	@GameTest(template = VAZIO, timeoutTicks = 400) public static void lutaZumbi(GameTestHelper h) { luta(h, Especie.PIGLIN_ZUMBI, 0, 3, Golpe.ESPADA); }

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void ganchoPuxa(GameTestHelper h) {
		chao(h);
		MutanteNether m = mutante(h, Especie.PIGLIN_BARBARO, 2, new BlockPos(7, 2, 2));
		Mob a = h.spawn(EntityType.HUSK, new BlockPos(7, 2, 10));
		a.goalSelector.removeAllGoals(g -> true);
		a.targetSelector.removeAllGoals(g -> true);
		a.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1000);
		a.setHealth(1000);
		m.setTarget(a);
		double x = a.getX(), z = a.getZ();
		h.succeedWhen(() -> exige(a.position().subtract(x, a.getY(), z).horizontalDistance() > 2 && !dores(a).isEmpty(), "não puxou"));
	}

	@GameTest(template = VAZIO, timeoutTicks = 400) public static void ouroDistrai(GameTestHelper h) {
		chao(h);
		MutanteNether m = mutante(h, Especie.PIGLIN, 0, new BlockPos(7, 2, 3));
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 12.5));
		m.setTarget(a);
		h.spawnItem(Items.GOLD_INGOT, 7.5F, 2.2F, 6.5F);
		int[] viu = {0};
		h.onEachTick(() -> { if (!m.isRemoved() && m.olhandoOuro()) { viu[0]++; exige(m.golpe() == Golpe.NENHUM, "golpeou olhando o ouro"); } });
		h.runAfterDelay(190, () -> {
			diz("Piglin olhou o ouro por " + viu[0] + " ticks");
			exige(viu[0] >= 110 && viu[0] <= 125, "olhou por " + viu[0]);
			exige(soma(h, Items.GOLD_INGOT) == 0, "não pegou o ouro");
			CompoundTag n = m.saveWithoutId(new CompoundTag());
			MutanteNether outro = (MutanteNether) Especie.PIGLIN.tipo.get().create(h.getLevel());
			outro.load(n);
			exige(outro.saveWithoutId(new CompoundTag()).getList("Guardado", 10).size() == 1, "perdeu o ouro ao salvar");
			m.discard();
			h.succeed();
		});
	}

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void ouroNaoDistraiBarbaro(GameTestHelper h) {
		chao(h);
		MutanteNether m = mutante(h, Especie.PIGLIN_BARBARO, 0, new BlockPos(7, 2, 3));
		h.spawnItem(Items.GOLD_INGOT, 7.5F, 2.2F, 6.5F);
		h.runAfterDelay(80, () -> { exige(!m.olhandoOuro() && soma(h, Items.GOLD_INGOT) == 1, "o Bárbaro mexeu no ouro"); h.succeed(); });
	}

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void zumbiCalmoChamaAjuda(GameTestHelper h) {
		chao(h);
		MutanteNether m = mutante(h, Especie.PIGLIN_ZUMBI, 0, MEIO);
		ZombifiedPiglin z = h.spawn(EntityType.ZOMBIFIED_PIGLIN, new BlockPos(3, 2, 3));
		Mob a = alvo(h, EntityType.HUSK, new Vec3(12.5, 2, 12.5));
		h.runAfterDelay(30, () -> {
			exige(m.getTarget() == null, "devia estar calmo");
			m.hurt(h.getLevel().damageSources().mobAttack(a), 1);
			exige(z.getTarget() == a, "não chamou o Piglin Zumbi");
			h.runAfterDelay(20, () -> { exige(m.getTarget() == a, "não revidou"); h.succeed(); });
		});
	}

	@GameTest(template = VAZIO, timeoutTicks = 100) public static void saques(GameTestHelper h) {
		chao(h);
		Player j = h.makeMockSurvivalPlayer();
		Map<String, Integer> conta = new java.util.TreeMap<>();
		for (Especie e : List.of(Especie.PIGLIN_BARBARO, Especie.PIGLIN, Especie.PIGLIN_ZUMBI)) for (int v = 0; v < e.versoes; v++) for (int i = 0; i < 40; i++) {
			MutanteNether m = mutante(h, e, v, MEIO);
			m.setNoAi(true);
			boolean porJogador = i % 2 == 0;
			m.hurt(porJogador ? h.getLevel().damageSources().playerAttack(j) : h.getLevel().damageSources().generic(), 100000);
			List<ItemEntity> l = todos(h, ItemEntity.class);
			List<Item> premios = l.stream().map(x -> x.getItem().getItem()).filter(x -> x instanceof Arma || x == ManoplaPodre.ITEM.get()).toList();
			exige(premios.size() == (porJogador ? 1 : 0), e + " " + v + " soltou " + premios);
			exige(l.size() > premios.size(), e + " sem saque comum");
			if (porJogador) conta.merge(e + " " + v + " " + premios.get(0), 1, Integer::sum);
			l.forEach(Entity::discard);
			m.discard();
		}
		diz("saques: " + conta);
		exige(conta.size() == 7, "saques: " + conta);
		h.succeed();
	}

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void piglinLargaOQueTem(GameTestHelper h) {
		chao(h);
		Piglin p = h.spawn(EntityType.PIGLIN, MEIO);
		p.setBaby(false);
		p.setNoAi(true);
		p.getInventory().addItem(new ItemStack(Items.GOLD_INGOT, 5));
		p.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.GOLDEN_SWORD));
		p.setDropChance(EquipmentSlot.MAINHAND, 2);
		Mutacao.comecar(p);
		h.runAfterDelay(50, () -> {
			exige(p.isRemoved() && todos(h, Mutante.class).size() == 1 && todos(h, ZombifiedPiglin.class).isEmpty(), "não virou");
			exige(soma(h, Items.GOLD_INGOT) == 5 && soma(h, Items.GOLDEN_SWORD) == 1, "largou ouro " + soma(h, Items.GOLD_INGOT) + ", espada " + soma(h, Items.GOLDEN_SWORD));
			h.succeed();
		});
	}

	// ---- as armas -------------------------------------------------------------------------------------------------------
	static Player jogador(GameTestHelper h) {
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(h.absoluteVec(new Vec3(7.5, 2, 5.5)));
		j.setYRot(0);
		j.setXRot(0);
		return j;
	}
	/** Põe os itens nas mãos com os atributos, como o jogo faz a cada tique num jogador de verdade. */
	static void mune(Player j, ItemStack a, ItemStack b) {
		j.getAttributes().removeAttributeModifiers(j.getMainHandItem().getAttributeModifiers(EquipmentSlot.MAINHAND));
		j.setItemInHand(InteractionHand.MAIN_HAND, a);
		j.setItemInHand(InteractionHand.OFF_HAND, b);
		j.getAttributes().addTransientAttributeModifiers(a.getAttributeModifiers(EquipmentSlot.MAINHAND));
		Combate.maos(j);
	}
	static ItemStack arma(Arma.Tipo t) { return new ItemStack(t.item()); }
	private static final Field CARGA;
	static { try { CARGA = LivingEntity.class.getDeclaredField("attackStrengthTicker"); CARGA.setAccessible(true); } catch (NoSuchFieldException x) { throw new IllegalStateException(x); } }
	/** Um golpe com a barra cheia ou vazia; devolve o dano no alvo. */
	static float bate(Player j, LivingEntity a, boolean cheia) {
		try { CARGA.setInt(j, cheia ? 200 : 0); } catch (IllegalAccessException x) { throw new IllegalStateException(x); }
		a.invulnerableTime = 0;
		int n = dores(a).size();
		j.attack(a);
		return dores(a).size() > n ? dores(a).get(n) : 0;
	}
	static boolean perto(double a, double b) { return Math.abs(a - b) < .02; }

	@GameTest(template = VAZIO) public static void facaoTerceiro(GameTestHelper h) {
		chao(h);
		Player j = jogador(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7));
		mune(j, arma(Arma.Tipo.FACAO), ItemStack.EMPTY);
		List<Float> l = new ArrayList<>();
		for (int i = 0; i < 6; i++) l.add(bate(j, a, true));
		diz("Facão: " + l);
		for (int i = 0; i < 6; i++) exige(perto(l.get(i), i % 3 == 2 ? 10.5 : 7), "Facão: " + l);
		float fraco = bate(j, a, false);
		exige(fraco < 2, "golpe fraco: " + fraco);
		// Encantado: a afiação soma, mas não é multiplicada
		ItemStack afiado = arma(Arma.Tipo.FACAO);
		afiado.enchant(Enchantments.SHARPNESS, 5);
		mune(j, arma(Arma.Tipo.DUPLO), ItemStack.EMPTY);
		bate(j, a, true);
		mune(j, afiado, ItemStack.EMPTY);
		l.clear();
		for (int i = 0; i < 3; i++) l.add(bate(j, a, true));
		diz("Facão com Afiação V: " + l);
		exige(perto(l.get(0), 10) && perto(l.get(2), 13.5), "Afiação: " + l);
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void presaAcelera(GameTestHelper h) {
		chao(h);
		Player j = jogador(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7));
		mune(j, arma(Arma.Tipo.PRESA), ItemStack.EMPTY);
		List<Double> l = new ArrayList<>();
		for (int i = 0; i < 9; i++) { exige(perto(bate(j, a, true), 5), "dano da Presa"); l.add(j.getAttributeValue(Attributes.ATTACK_SPEED)); }
		diz("Presa, golpes por segundo: " + l);
		exige(l.get(4) > l.get(0) && perto(l.get(8), l.get(4)) && l.get(8) < 5, "Presa: " + l);
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void duploEGancho(GameTestHelper h) {
		chao(h);
		Player j = jogador(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7)), b = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7));
		mune(j, arma(Arma.Tipo.DUPLO), ItemStack.EMPTY);
		exige(perto(bate(j, a, true), 9), "Duplo solto");
		mune(j, arma(Arma.Tipo.GANCHO), ItemStack.EMPTY);
		exige(perto(bate(j, a, true), 6) && Combate.preso(a), "Gancho não prendeu");
		mune(j, arma(Arma.Tipo.DUPLO), arma(Arma.Tipo.GANCHO));
		float preso = bate(j, a, true);
		exige(perto(preso, 11.7), "Duplo no preso: " + preso);
		exige(perto(bate(j, b, true), 9) && !Combate.preso(b), "o par não devia prender de novo antes de 5 s");
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void meiaLua(GameTestHelper h) {
		chao(h);
		Player j = jogador(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7)), lado = alvo(h, EntityType.HUSK, new Vec3(9, 2, 7)), atras = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 3.5)), aldeao = alvo(h, EntityType.VILLAGER, new Vec3(6, 2, 7));
		mune(j, arma(Arma.Tipo.MEIA_LUA), ItemStack.EMPTY);
		double um = j.getAttributeValue(Attributes.ATTACK_SPEED);
		exige(perto(bate(j, a, true), 7), "Meia-lua");
		exige(dores(lado).size() == 1 && perto(dores(lado).get(0), 7) && dores(a).size() == 1, "lado: " + dores(lado) + " alvo: " + dores(a));
		exige(dores(atras).isEmpty() && dores(aldeao).isEmpty(), "feriu quem não devia");
		mune(j, arma(Arma.Tipo.MEIA_LUA), arma(Arma.Tipo.MEIA_LUA));
		double dois = j.getAttributeValue(Attributes.ATTACK_SPEED);
		diz("Meia-lua: uma " + um + ", par " + dois);
		exige(dois > um * 1.3 && dois < um * 3, "par não acelera direito");
		mune(j, new ItemStack(Items.DIAMOND_SWORD), arma(Arma.Tipo.MEIA_LUA));
		exige(perto(j.getAttributeValue(Attributes.ATTACK_SPEED), 1.6), "sobrou bônus do par");
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void martelao(GameTestHelper h) {
		chao(h);
		Player j = jogador(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7)), lado = alvo(h, EntityType.HUSK, new Vec3(9, 2, 7.5));
		mune(j, arma(Arma.Tipo.MARTELAO), new ItemStack(Items.SHIELD));
		exige(perto(bate(j, a, true), 5) && lado.getDeltaMovement().lengthSqr() < .01, "com a outra mão ocupada");
		mune(j, arma(Arma.Tipo.MARTELAO), ItemStack.EMPTY);
		exige(perto(bate(j, a, true), 10), "Martelão");
		exige(a.getDeltaMovement().horizontalDistance() > .3 && lado.getDeltaMovement().horizontalDistance() > .3 && dores(lado).isEmpty(), "empurrão: " + a.getDeltaMovement() + " " + lado.getDeltaMovement());
		h.succeed();
	}

	// ---- acessórios ------------------------------------------------------------------------------------------------------
	private static class ComCurios {
		static void veste(Player j, ItemStack p, String onde) {
			var c = top.theillusivec4.curios.api.CuriosApi.getCuriosInventory(j).resolve().orElseThrow(() -> new GameTestAssertException("sem inventário do Curios"));
			exige(c.getStacksHandler(onde).isPresent(), "falta o espaço " + onde + ": " + c.getCurios().keySet());
			c.setEquippedCurio(onde, 0, p);
		}
		static boolean cabe(Player j, ItemStack p, String onde) { return top.theillusivec4.curios.api.CuriosApi.isStackValid(new top.theillusivec4.curios.api.SlotContext(onde, j, 0, false, true), p); }
	}
	private static void veste(Player j, ItemStack p) { veste(j, p, "hands"); }
	/** Com o Curios, no espaço dele; sem, no inventário. */
	static void veste(Player j, ItemStack p, String onde) { if (Acessorios.temCurios()) ComCurios.veste(j, p, onde); else j.getInventory().setItem(20, p); }

	@GameTest(template = VAZIO) public static void manoplaCura(GameTestHelper h) {
		chao(h);
		Player j = jogador(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7));
		ItemStack m = new ItemStack(ManoplaPodre.ITEM.get());
		diz("Curios instalado: " + Acessorios.temCurios());
		exige(Acessorios.temCurios() == Boolean.getBoolean("maismutantes.comMM"), "a prova rodou com os mods errados");
		mune(j, new ItemStack(Items.DIAMOND_SWORD), ItemStack.EMPTY);
		j.setHealth(10);
		bate(j, a, true);
		exige(j.getHealth() == 10, "curou sem a Manopla");
		if (Acessorios.temCurios()) {
			exige(ComCurios.cabe(j, m, "hands") && !ComCurios.cabe(j, m, "belt"), "espaço errado");
			j.getInventory().setItem(20, m.copy());
			exige(!ManoplaPodre.usa(j), "com o Curios, no inventário não devia valer");
			j.getInventory().setItem(20, ItemStack.EMPTY);
		}
		veste(j, m);
		exige(ManoplaPodre.usa(j), "vestida, mas não reconhecida");
		bate(j, a, true);
		exige(j.getHealth() == 11, "espada de diamante: vida " + j.getHealth());
		mune(j, arma(Arma.Tipo.MEIA_LUA), ItemStack.EMPTY);
		alvo(h, EntityType.HUSK, new Vec3(9, 2, 7));
		bate(j, a, true);
		exige(j.getHealth() == 12, "a Meia-lua devia curar uma vez só: vida " + j.getHealth());
		bate(j, a, false);
		exige(j.getHealth() == 12, "golpe fraco curou");
		h.succeed();
	}

	/** Duas fontes de +50%, só para quem estiver marcado: juntas param em +75%. */
	static { for (int i = 0; i < 2; i++) Bonus.dano((j, alvo) -> j.getPersistentData().getBoolean("prova_bonus") ? .5 : 0); }
	@GameTest(template = VAZIO) public static void bonusTemTeto(GameTestHelper h) {
		chao(h);
		Player j = jogador(h);
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7));
		j.getPersistentData().putBoolean("prova_bonus", true);
		mune(j, new ItemStack(Items.DIAMOND_SWORD), ItemStack.EMPTY);
		float d = bate(j, a, true);
		exige(perto(d, 7 * 1.75), "espada de diamante com dois bônus: " + d);
		mune(j, arma(Arma.Tipo.FACAO), ItemStack.EMPTY);
		bate(j, a, true); bate(j, a, true);
		float terceiro = bate(j, a, true);
		exige(perto(terceiro, 7 * 1.75), "Facão com dois bônus: " + terceiro);
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void alianca(GameTestHelper h) {
		chao(h);
		Player j = jogador(h), outro = jogador(h);
		ZombifiedPiglin z = h.spawn(EntityType.ZOMBIFIED_PIGLIN, new BlockPos(4, 2, 4));
		Mob a = alvo(h, EntityType.HUSK, new Vec3(7.5, 2, 7)), aldeao = alvo(h, EntityType.VILLAGER, new Vec3(9, 2, 9));
		z.setTarget(j);
		exige(z.getTarget() == j, "sem a Manopla ele devia poder mirar no jogador");
		veste(j, new ItemStack(ManoplaPodre.ITEM.get()));
		Combate.convoca(j);
		exige(Combate.aliado(z) && z.getTarget() == null, "não se acalmou");
		z.setTarget(j); exige(z.getTarget() != j, "mirou em quem veste a Manopla");
		z.setTarget(outro); exige(z.getTarget() != outro, "aliado mirou em outro jogador");
		j.setLastHurtMob(aldeao); Combate.convoca(j);
		exige(z.getTarget() == null, "atacaria um aldeão");
		j.setLastHurtMob(a); Combate.convoca(j);
		exige(z.getTarget() == a, "não ajudou");
		z.hurt(h.getLevel().damageSources().playerAttack(j), 1);
		exige(!Combate.aliado(z), "continuou aliado depois de apanhar de quem o chamou");
		h.succeed();
	}
}
