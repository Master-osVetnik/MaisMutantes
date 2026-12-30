package maismutantes;

import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Provas do Ghast Mutante e do Tentáculo num servidor de verdade. O jogador preso em LAN só se prova com dois computadores. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasGhast {
	private static final String VAZIO = "vazio", LOTE = "ghast";
	private static final BlockPos ALVO = new BlockPos(7, 2, 10);

	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static void chao(GameTestHelper h, Block b) { for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.setBlock(x, 1, z, b); }
	private static Vec3 em(GameTestHelper h, BlockPos p) { return Vec3.atBottomCenterOf(h.absolutePos(p)); }

	/** Parado de propósito, mas sujeito a empurrões e quedas. */
	private static Mob vitima(GameTestHelper h) {
		Mob m = h.spawn(EntityType.HUSK, ALVO);
		m.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0);
		m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
		m.getAttribute(Attributes.ARMOR).setBaseValue(0);
		m.setHealth(100);
		m.setPersistenceRequired();
		return m;
	}
	/** O Ghast no ponto em que os braços fecham bem em cima do alvo. */
	private static GhastMutante ghast(GameTestHelper h, LivingEntity alvo) {
		GhastMutante g = (GhastMutante) Especie.GHAST.tipo.get().create(h.getLevel());
		Vec3 p = alvo.position().add(0, GolpeGhast.PEGA_ABAIXO, -GolpeGhast.PEGA_FRENTE);
		g.moveTo(p.x, p.y, p.z, 0, 0);
		h.getLevel().addFreshEntity(g);
		g.setTarget(alvo);
		return g;
	}
	private static void fim(GameTestHelper h, GhastMutante g) {
		h.getLevel().getEntitiesOfClass(GhastPequeno.class, g.getBoundingBox().inflate(40)).forEach(GhastPequeno::discard);
		g.discard();
		h.succeed();
	}

	@GameTest(template = VAZIO, batch = LOTE + 1, timeoutTicks = 200) public static void ghastBolaAvisaEFere(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.FOGO;
		h.runAfterDelay(20, () -> exige(v.getHealth() == 100 && g.golpe() == GolpeGhast.FOGO, "feriu sem aviso, ou não começou: " + g.golpe()));
		h.runAfterDelay(75, () -> { exige(v.getHealth() < 100, "a bola não feriu"); fim(h, g); });
	}

	@GameTest(template = VAZIO, batch = LOTE + 2, timeoutTicks = 100) public static void ghastRebatidaTiraDezPorCento(GameTestHelper h) { rebate(h, GolpeGhast.FOGO, .1F); }
	@GameTest(template = VAZIO, batch = LOTE + 16, timeoutTicks = 100) public static void ghastRebatidaDaRajada(GameTestHelper h) { rebate(h, GolpeGhast.RAJADA, .03F); }
	@GameTest(template = VAZIO, batch = LOTE + 17, timeoutTicks = 100) public static void ghastRebatidaDoLeque(GameTestHelper h) { rebate(h, GolpeGhast.LEQUE, .05F); }
	private static void rebate(GameTestHelper h, GolpeGhast golpe, float parte) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.setNoAi(true);
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(v.position());
		Vec3 de = v.position().add(0, 3, -1), rumo = new Vec3(0, -1, 1);
		BolaDeGhast b = golpe == GolpeGhast.FOGO ? BolaDeGhast.atira(g, de, rumo, .1, 2, 10) : BolaDeGhast.menor(g, golpe, de, rumo, 10, null);
		Vec3 d = g.getBoundingBox().getCenter().subtract(b.position());
		j.setYRot((float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90);
		j.setXRot((float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance())));
		exige(b.hurt(h.getLevel().damageSources().playerAttack(j), 1) && b.rebatida(), "não rebateu");
		h.runAfterDelay(40, () -> {
			exige(b.isRemoved(), "a bola não chegou");
			exige(Math.abs(g.getHealth() - g.getMaxHealth() * (1 - parte)) < .1F, "vida " + g.getHealth() + " de " + g.getMaxHealth());
			exige(v.getHealth() == 100, "a volta feriu outro");
			fim(h, g);
		});
	}

	@GameTest(template = VAZIO, batch = LOTE + 3, timeoutTicks = 120) public static void ghastNaoQuebraNemQueima(GameTestHelper h) {
		chao(h, Blocks.TNT);
		for (int x = 5; x < 10; x++) h.setBlock(x, 2, 5, Blocks.OAK_LEAVES);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.setNoAi(true);
		for (int i = 0; i < 6; i++) BolaDeGhast.atira(g, em(h, new BlockPos(3 + i, 8, 5)), new Vec3(0, -1, 0), .6, i % 2 == 0 ? 2 : .7F, 10);
		h.runAfterDelay(60, () -> {
			for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) { h.assertBlockPresent(Blocks.TNT, new BlockPos(x, 1, z)); if (z != 5) h.assertBlockNotPresent(Blocks.FIRE, new BlockPos(x, 2, z)); }
			for (int x = 5; x < 10; x++) h.assertBlockPresent(Blocks.OAK_LEAVES, new BlockPos(x, 2, 5));
			exige(h.getLevel().getEntitiesOfClass(net.minecraft.world.entity.item.PrimedTnt.class, new AABB(h.absolutePos(ALVO)).inflate(20)).isEmpty(), "acendeu TNT");
			fim(h, g);
		});
	}

	@GameTest(template = VAZIO, batch = LOTE + 4, timeoutTicks = 120) public static void ghastVarreDepoisDoAviso(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.VARRE;
		h.runAfterDelay(24, () -> exige(v.getHealth() == 100, "feriu durante o aviso"));
		h.runAfterDelay(48, () -> { exige(v.getHealth() < 100, "não acertou"); fim(h, g); });
	}

	@GameTest(template = VAZIO, batch = LOTE + 5, timeoutTicks = 300) public static void ghastAbracoCompleto(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		double y = v.getY();
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.ABRACO;
		h.runAfterDelay(GolpeGhast.PRENDE - 4, () -> exige(v.getHealth() == 100 && !v.isPassenger(), "pegou antes da hora"));
		h.runAfterDelay(GolpeGhast.ERGUIDO + 4, () -> {
			exige(g.preso() == v, "não prendeu");
			exige(v.getY() > y + 7, "não ergueu: " + (v.getY() - y));
			exige(v.position().distanceTo(g.lugarDoPreso(g.tempoGolpe(0))) < .6, "fora dos braços: " + v.position().distanceTo(g.lugarDoPreso(g.tempoGolpe(0))));
		});
		float[] antes = {0};
		h.runAfterDelay(GolpeGhast.SOLTA + 5, () -> {
			exige(!v.isPassenger() && v.getDeltaMovement().y > .5, "não foi jogado para o alto: " + v.getDeltaMovement());
			exige(Math.abs(100 - v.getHealth() - 18) < 1.5, "os três apertos tiraram " + (100 - v.getHealth()));
			antes[0] = v.getHealth();
		});
		h.runAfterDelay(GolpeGhast.SOLTA + 75, () -> {
			exige(v.isAlive() && v.onGround(), "não voltou ao chão");
			exige(antes[0] - v.getHealth() <= 6.01F, "a queda tirou " + (antes[0] - v.getHealth()));
			fim(h, g);
		});
	}

	@GameTest(template = VAZIO, batch = LOTE + 6, timeoutTicks = 200) public static void ghastSoltaSeApanhar(GameTestHelper h) { interrompe(h, false); }
	@GameTest(template = VAZIO, batch = LOTE + 7, timeoutTicks = 200) public static void ghastSoltaSeMorrer(GameTestHelper h) { interrompe(h, true); }
	private static void interrompe(GameTestHelper h, boolean mata) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.ABRACO;
		h.runAfterDelay(GolpeGhast.ERGUIDO, () -> {
			exige(g.preso() == v, "não prendeu");
			g.hurt(h.getLevel().damageSources().magic(), mata ? 10000 : 30);
		});
		h.runAfterDelay(GolpeGhast.ERGUIDO + 4, () -> { exige(!v.isPassenger() && v.isAlive(), "continua preso"); exige(mata || g.golpe() != GolpeGhast.ABRACO, "continua abraçando o vazio"); });
		h.runAfterDelay(GolpeGhast.ERGUIDO + 50, () -> { exige(v.isAlive() && v.getHealth() >= 93, "a queda foi forte: " + v.getHealth()); fim(h, g); });
	}

	/** Quem está montado é tirado da montaria, que fica no chão. */
	@GameTest(template = VAZIO, batch = LOTE + 8, timeoutTicks = 200) public static void ghastPegaQuemEstaMontado(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h), porco = h.spawn(EntityType.PIG, ALVO);
		porco.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0);
		v.startRiding(porco, true);
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.ABRACO;
		h.runAfterDelay(GolpeGhast.ERGUIDO + 4, () -> { exige(g.preso() == v && v.getVehicle() instanceof AbracoDoGhast, "não prendeu"); exige(porco.isAlive() && porco.onGround(), "a montaria subiu junto"); fim(h, g); });
	}

	/** Uma laje no caminho: o preso não atravessa. */
	@GameTest(template = VAZIO, batch = LOTE + 9, timeoutTicks = 200) public static void ghastAbracoNaoAtravessaBlocos(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.ABRACO;
		h.runAfterDelay(GolpeGhast.PRENDE + 1, () -> { for (int x = 4; x < 11; x++) for (int z = 3; z < 14; z++) h.setBlock(x, 6, z, Blocks.STONE); });
		h.runAfterDelay(GolpeGhast.ERGUIDO + 25, () -> {
			exige(v.getY() < h.absolutePos(ALVO).getY() + 3, "atravessou a laje");
			exige(!v.isPassenger() && !v.isInWall(), "não escorregou dos braços");
			fim(h, g);
		});
	}

	@GameTest(template = VAZIO, batch = LOTE + 10, timeoutTicks = 200) public static void ghastChamaComLimite(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.setHealth(g.getMaxHealth() * .3F);
		g.pedido = GolpeGhast.CHAMA;
		h.runAfterDelay(20, () -> exige(pequenos(h, g).isEmpty(), "chamou sem aviso"));
		h.runAfterDelay(35, () -> {
			exige(pequenos(h, g).size() == 3 && g.chamados() == 1, "chamou " + pequenos(h, g).size());
			CompoundTag n = g.saveWithoutId(new CompoundTag());
			GhastMutante de = (GhastMutante) Especie.GHAST.tipo.get().create(h.getLevel());
			de.load(n);
			exige(de.chamados() == 1 && Math.abs(de.getHealth() - g.getHealth()) < .1, "não guardou o chamado ou a vida");
			exige(!pequenos(h, g).get(0).save(new CompoundTag()), "os pequenos seriam salvos com o mundo");
			g.kill();
		});
		h.runAfterDelay(45, () -> { exige(h.getLevel().getEntitiesOfClass(GhastPequeno.class, g.getBoundingBox().inflate(40)).isEmpty(), "os pequenos ficaram sem o dono"); fim(h, g); });
	}
	private static List<GhastPequeno> pequenos(GameTestHelper h, GhastMutante g) { return h.getLevel().getEntitiesOfClass(GhastPequeno.class, g.getBoundingBox().inflate(40), p -> p.dono() == g); }

	/** Nascido dentro de uma sala fechada: não sufoca, não quebra a parede e sai sozinho. */
	@GameTest(template = VAZIO, batch = LOTE + 11, timeoutTicks = 300) public static void ghastNasceApertado(GameTestHelper h) {
		for (int x = 4; x < 11; x++) for (int y = 1; y < 8; y++) for (int z = 4; z < 11; z++) if (x == 4 || x == 10 || y == 1 || y == 7 || z == 4 || z == 10) h.setBlock(x, y, z, Blocks.STONE);
		GhastMutante g = (GhastMutante) Especie.GHAST.tipo.get().create(h.getLevel());
		g.setPos(em(h, new BlockPos(7, 2, 7)));
		h.getLevel().addFreshEntity(g);
		h.runAfterDelay(160, () -> {
			exige(g.getHealth() == g.getMaxHealth(), "sufocou");
			exige(!h.getLevel().getBlockCollisions(g, g.getBoundingBox().deflate(.1)).iterator().hasNext(), "continua dentro da pedra");
			h.assertBlockPresent(Blocks.STONE, new BlockPos(4, 4, 4));
			h.assertBlockPresent(Blocks.STONE, new BlockPos(7, 7, 7));
			fim(h, g);
		});
	}

	@GameTest(template = VAZIO, batch = LOTE + 12, timeoutTicks = 100) public static void ghastSaqueETentaculos(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		GhastMutante g = ghast(h, v);
		g.setNoAi(true);
		Player j = h.makeMockSurvivalPlayer();
		exige(g.getParts().length == 5 && h.getLevel().getEntityOrPart(g.getId() + 1) == g.getParts()[0], "as partes não estão no mundo");
		exige(g.getParts()[0].hurt(h.getLevel().damageSources().playerAttack(j), 10) && g.getHealth() < g.getMaxHealth(), "bater no tentáculo não fere");
		g.invulnerableTime = 0;
		g.hurt(h.getLevel().damageSources().playerAttack(j), 100000);
		h.runAfterDelay(25, () -> {
			long n = h.getLevel().getEntitiesOfClass(ItemEntity.class, g.getBoundingBox().inflate(20)).stream().filter(i -> i.getItem().is(Tentaculo.ITEM.get())).count();
			exige(n == 1, "soltou " + n + " tentáculos");
			exige(h.getLevel().getEntitiesOfClass(ItemEntity.class, g.getBoundingBox().inflate(20)).stream().noneMatch(i -> i.getItem().is(Items.GHAST_TEAR)), "soltou lágrima");
			h.succeed();
		});
	}

	// ---- golpes novos e danos (27/12/2026) ------------------------------------------------------------------------
	/** Alvo que não sai do lugar nem com pancada: assim todas as bolas têm de contar. */
	private static Mob firme(GameTestHelper h) { Mob v = vitima(h); v.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1); return v; }
	private static List<BolaDeGhast> bolas(GameTestHelper h, GhastMutante g) { return h.getLevel().getEntitiesOfClass(BolaDeGhast.class, g.getBoundingBox().inflate(40), b -> b.getOwner() == g); }

	/** Seis bolas, uma a cada 8 ticks, só depois do aviso, e nenhuma se perde na proteção que o jogo dá a quem acabou de apanhar. */
	@GameTest(template = VAZIO, batch = LOTE + 18, timeoutTicks = 200) public static void ghastRajada(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = firme(h);
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.RAJADA;
		Map<Integer, Integer> vistas = new TreeMap<>();
		h.onEachTick(() -> { for (BolaDeGhast b : bolas(h, g)) if (b.golpe() == GolpeGhast.RAJADA) vistas.putIfAbsent(b.getId(), (int) h.getTick()); });
		h.runAfterDelay(GolpeGhast.RAJADA_DE - 4, () -> exige(g.golpe() == GolpeGhast.RAJADA && vistas.isEmpty() && v.getHealth() == 100, "sem aviso: " + g.golpe() + ", " + vistas));
		h.runAfterDelay(110, () -> {
			exige(vistas.size() == NumerosGhast.bolas(), "saíram " + vistas.size() + " bolas");
			Integer antes = null;
			for (int t : vistas.values()) { exige(antes == null || Math.abs(t - antes - NumerosGhast.intervalo()) <= 1, "intervalo errado: " + vistas.values()); antes = t; }
			double quer = NumerosGhast.bolas() * NumerosGhast.rajada();
			exige(Math.abs(100 - v.getHealth() - quer) < .5, "tirou " + (100 - v.getHealth()) + " em vez de " + quer);
			fim(h, g);
		});
	}

	/** Três bolas no mesmo instante; só a do meio acerta, e quem está nos vãos não sofre nada. */
	@GameTest(template = VAZIO, batch = LOTE + 19, timeoutTicks = 200) public static void ghastLeque(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = firme(h), a = firme(h), b = firme(h);
		a.setPos(v.position().add(GolpeGhast.VAO / 2, 0, 0));
		b.setPos(v.position().add(-GolpeGhast.VAO / 2, 0, 0));
		GhastMutante g = ghast(h, v);
		g.pedido = GolpeGhast.LEQUE;
		Map<Integer, Integer> vistas = new TreeMap<>();
		h.onEachTick(() -> { for (BolaDeGhast x : bolas(h, g)) if (x.golpe() == GolpeGhast.LEQUE) vistas.putIfAbsent(x.getId(), (int) h.getTick()); });
		h.runAfterDelay(GolpeGhast.LANCA - 4, () -> exige(g.golpe() == GolpeGhast.LEQUE && vistas.isEmpty(), "sem aviso: " + g.golpe() + ", " + vistas));
		h.runAfterDelay(65, () -> {
			exige(vistas.size() == 3 && vistas.values().stream().distinct().count() == 1, "bolas e ticks: " + vistas);
			exige(Math.abs(100 - v.getHealth() - NumerosGhast.leque()) < .1, "tirou " + (100 - v.getHealth()));
			exige(a.getHealth() == 100 && b.getHealth() == 100, "não havia vão: " + a.getHealth() + " e " + b.getHealth());
			fim(h, g);
		});
	}

	@GameTest(template = VAZIO, batch = LOTE + 20, timeoutTicks = 200) public static void ghastRajadaNaoQuebraNada(GameTestHelper h) { intacto(h, GolpeGhast.RAJADA); }
	@GameTest(template = VAZIO, batch = LOTE + 21, timeoutTicks = 200) public static void ghastLequeNaoQuebraNada(GameTestHelper h) { intacto(h, GolpeGhast.LEQUE); }
	private static void intacto(GameTestHelper h, GolpeGhast golpe) {
		chao(h, Blocks.TNT);
		Mob v = firme(h);
		GhastMutante g = ghast(h, v);
		g.pedido = golpe;
		h.runAfterDelay(24, () -> v.setPos(v.position().add(0, 0, 1)));
		h.runAfterDelay(golpe == GolpeGhast.LEQUE ? 70 : 110, () -> {
			for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) { h.assertBlockPresent(Blocks.TNT, new BlockPos(x, 1, z)); h.assertBlockNotPresent(Blocks.FIRE, new BlockPos(x, 2, z)); }
			exige(h.getLevel().getEntitiesOfClass(net.minecraft.world.entity.item.PrimedTnt.class, new AABB(h.absolutePos(ALVO)).inflate(20)).isEmpty(), "acendeu TNT");
			exige(!v.isOnFire(), "deixou o alvo em chamas");
			fim(h, g);
		});
	}

	@GameTest(template = VAZIO, batch = LOTE + 22, timeoutTicks = 200) public static void ghastDanosPedidos(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Mob v = firme(h);
		GhastMutante g = ghast(h, v);
		exige(g.getMaxHealth() == 150 && g.getAttributeValue(Attributes.ATTACK_DAMAGE) == 18, "vida ou dano: " + g.getMaxHealth() + ", " + g.getAttributeValue(Attributes.ATTACK_DAMAGE) + " (configuração antiga?)");
		g.pedido = GolpeGhast.VARRE;
		h.runAfterDelay(48, () -> { exige(Math.abs(100 - v.getHealth() - 16) < .1, "a varredura tirou " + (100 - v.getHealth())); fim(h, g); });
	}

	// ---- o item ----------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + 13, timeoutTicks = 100) public static void tentaculoPuxa(GameTestHelper h) { usa(h, InteractionHand.MAIN_HAND, false); }
	@GameTest(template = VAZIO, batch = LOTE + 14, timeoutTicks = 100) public static void tentaculoNaOutraMaoJogaParaOAlto(GameTestHelper h) { usa(h, InteractionHand.OFF_HAND, true); }
	private static void usa(GameTestHelper h, InteractionHand mao, boolean agachado) {
		chao(h, Blocks.STONE);
		Mob v = vitima(h);
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(em(h, new BlockPos(7, 2, 1)));
		j.setYRot(0);
		j.setXRot(5);
		j.setShiftKeyDown(agachado);
		ItemStack p = new ItemStack(Tentaculo.ITEM.get());
		j.setItemInHand(mao, p);
		double longe = v.distanceTo(j), y = v.getY();
		h.runAfterDelay(5, () -> {
			p.use(h.getLevel(), j, mao);
			exige(Math.abs(100 - v.getHealth() - 5) < .1, "dano " + (100 - v.getHealth()));
			exige(p.getDamageValue() == 1, "não gastou");
		});
		h.runAfterDelay(agachado ? 14 : 30, () -> {
			if (agachado) exige(v.getY() > y + 3, "não subiu"); else exige(v.distanceTo(j) < 3 && !v.getBoundingBox().intersects(j.getBoundingBox()), "não parou à frente do jogador: " + v.distanceTo(j) + ", estava a " + longe);
			h.succeed();
		});
	}
	@GameTest(template = VAZIO, batch = LOTE + 15, timeoutTicks = 100) public static void tentaculoPuxaItens(GameTestHelper h) {
		chao(h, Blocks.STONE);
		ItemEntity i = h.spawnItem(Items.DIAMOND, 7.5F, 2.2F, 9.5F);
		i.setDeltaMovement(Vec3.ZERO);
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(em(h, new BlockPos(7, 2, 1)));
		j.setYRot(0);
		j.setXRot(10);
		ItemStack p = new ItemStack(Tentaculo.ITEM.get());
		j.setItemInHand(InteractionHand.MAIN_HAND, p);
		h.runAfterDelay(5, () -> p.use(h.getLevel(), j, InteractionHand.MAIN_HAND));
		h.runAfterDelay(35, () -> { exige(i.getBoundingBox().intersects(j.getBoundingBox().inflate(1, .5, 1)), "o item não chegou onde se apanha: " + i.distanceTo(j)); h.succeed(); });
	}
}
