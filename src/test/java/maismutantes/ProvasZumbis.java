package maismutantes;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Provas do Zumbi, do Afogado, da Múmia, da Gosma, do Bucho e da Faixa num servidor de verdade. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasZumbis {
	private static final String VAZIO = "vazio", LOTE = "zb_";
	private static final BlockPos MEIO = new BlockPos(7, 2, 7);

	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static void diz(String s) { System.out.println("PROVA ZUMBIS " + s); }
	private static void enche(GameTestHelper h, int x0, int y0, int z0, int x1, int y1, int z1, Block b) { for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) h.setBlock(x, y, z, b); }
	private static void chao(GameTestHelper h) { enche(h, 0, 1, 0, 14, 1, 14, Blocks.STONE); h.getLevel().setDayTime(18000); }
	private static Vec3 em(GameTestHelper h, double x, double y, double z) { return h.absoluteVec(new Vec3(x, y, z)); }
	private static AABB area(GameTestHelper h) { return new AABB(h.absolutePos(MEIO)).inflate(14); }
	private static <T extends Entity> List<T> todos(GameTestHelper h, Class<T> c) { return h.getLevel().getEntitiesOfClass(c, area(h)); }
	@SuppressWarnings("unchecked") private static <T extends Mutante> T poe(GameTestHelper h, Especie e, double x, double z) {
		T m = (T) e.tipo.get().create(h.getLevel());
		Vec3 p = em(h, x, 2, z);
		m.moveTo(p.x, p.y, p.z, 0, 0);
		h.getLevel().addFreshEntity(m);
		return m;
	}
	/** Alvo que não anda, não bate e aguenta muito. */
	private static Mob alvo(GameTestHelper h, EntityType<? extends Mob> t, double x, double z) {
		Mob m = t.create(h.getLevel());
		Vec3 p = em(h, x, 2, z);
		m.moveTo(p.x, p.y, p.z, 0, 0);
		m.setPersistenceRequired();
		m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(500);
		m.getAttribute(Attributes.ARMOR).setBaseValue(0);
		m.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0);
		m.setHealth(500);
		h.getLevel().addFreshEntity(m);
		return m;
	}
	private static Mob vaca(GameTestHelper h, double x, double z) { return alvo(h, EntityType.COW, x, z); }
	private static Player jogador(GameTestHelper h, double x, double z) { Player j = h.makeMockSurvivalPlayer(); j.setPos(em(h, x, 2, z)); return j; }
	private static void bate(LivingEntity e, float dano) { e.invulnerableTime = 0; e.hurt(e.level().damageSources().generic(), dano); }
	private static int soma(GameTestHelper h, Item i) { return todos(h, ItemEntity.class).stream().filter(e -> e.getItem().is(i)).mapToInt(e -> e.getItem().getCount()).sum(); }
	private static String quem(GameTestHelper h, Mob m, Player j) { return "alvo " + m.getTarget() + " em " + m.position() + ", jogador da prova " + j.getId() + " em " + j.position() + " vivo=" + j.isAlive() + " poça=" + GosmaDeZumbi.poca(j) + ", linha de visão " + m.hasLineOfSight(j) + ", jogadores no mundo " + h.getLevel().players().stream().map(p -> p.getId() + "@" + p.position() + " " + p.isAlive()).toList() + ", perto " + h.getLevel().getEntitiesOfClass(LivingEntity.class, m.getBoundingBox().inflate(40), e -> e != m); }
	private static void fim(GameTestHelper h) { limpa(h); h.succeed(); }
	private static void limpa(GameTestHelper h) { todos(h, Entity.class).forEach(Entity::discard); h.getLevel().setDayTime(1000); }

	// ---- os três ------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "nascem", timeoutTicks = 60) public static void zbTransforma(GameTestHelper h) {
		chao(h);
		Object[][] l = {{EntityType.ZOMBIE, Especie.ZUMBI, 80}, {EntityType.DROWNED, Especie.AFOGADO, 100}, {EntityType.HUSK, Especie.MUMIA, 90}};
		for (Object[] o : l) {
			Mob m = (Mob) ((EntityType<?>) o[0]).create(h.getLevel());
			m.setPos(em(h, 7.5, 2, 7.5));
			h.getLevel().addFreshEntity(m);
			m.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.GOLDEN_HELMET));
			m.setGuaranteedDrop(EquipmentSlot.HEAD);      // como o que ele pega do chão; a armadura de nascença cai só às vezes
			exige(Especie.ORIGENS.get(o[0]) == o[1], "origem de " + o[1]);
			Mutacao.transformar(h.getLevel(), m, (Especie) o[1]);
			var r = todos(h, Mutante.class);
			exige(r.size() == 1 && m.isRemoved() && r.get(0).especie() == o[1] && r.get(0).getMaxHealth() == (int) o[2], o[1] + " virou " + r);
			r.get(0).discard();
		}
		h.runAfterDelay(3, () -> { exige(soma(h, Items.GOLDEN_HELMET) == 3, "capacetes no chão: " + soma(h, Items.GOLDEN_HELMET)); fim(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "veem", timeoutTicks = 120) public static void zbAtacamAoVerENaoQueimam(GameTestHelper h) {
		chao(h);
		h.getLevel().setDayTime(6000);
		// Os bichos procuram na lista de jogadores do mundo: o jogador de mentira comum não entra nela
		var j = new net.minecraftforge.common.util.FakePlayer(h.getLevel(), new com.mojang.authlib.GameProfile(java.util.UUID.randomUUID(), "alvo"));
		j.setPos(em(h, 7.5, 2, 13));
		j.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
		h.getLevel().addNewPlayer(j);
		Mutante[] m = {poe(h, Especie.ZUMBI, 2.5, 2), poe(h, Especie.AFOGADO, 7.5, 2), poe(h, Especie.MUMIA, 12.5, 2)};
		boolean[] viu = new boolean[3];
		h.onEachTick(() -> { for (int i = 0; i < 3; i++) { viu[i] |= m[i].getTarget() == j; exige(!m[i].isOnFire(), m[i].especie() + " pegou fogo de dia"); } });
		h.runAfterDelay(100, () -> { for (int i = 0; i < 3; i++) exige(viu[i], m[i].especie() + " não viu o jogador: " + quem(h, m[i], j)); h.getLevel().removePlayerImmediately(j, Entity.RemovalReason.DISCARDED); fim(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "saque", timeoutTicks = 60) public static void zbSaques(GameTestHelper h) {
		chao(h);
		Player j = jogador(h, 7.5, 12);
		for (Especie e : new Especie[] {Especie.ZUMBI, Especie.AFOGADO, Especie.MUMIA}) for (boolean dele : new boolean[] {true, false}) for (int vez = 0; vez < 2; vez++) {
			Mutante m = vez == 0 || e == Especie.ZUMBI && vez == 1 ? (vez == 0 ? poe(h, e, 7.5, 7) : todos(h, ZumbiMutante.class).stream().filter(LivingEntity::isAlive).findFirst().orElse(null)) : null;
			if (m == null) continue;       // só o Zumbi precisa ser morto duas vezes
			m.invulnerableTime = 0;
			m.hurt(dele ? h.getLevel().damageSources().playerAttack(j) : h.getLevel().damageSources().generic(), 100000);
		}
		h.runAfterDelay(5, () -> {
			for (Item i : new Item[] {GosmaDeZumbi.ITEM.get(), BuchoDeAfogado.ITEM.get(), FaixaDaMumia.ITEM.get()}) exige(soma(h, i) == 1, i + ": " + soma(h, i));
			fim(h);
		});
	}
	@GameTest(template = VAZIO, batch = LOTE + "blocos", timeoutTicks = 900) public static void zbNadaQuebraBlocos(GameTestHelper h) {
		chao(h);
		enche(h, 0, 1, 0, 14, 1, 14, Blocks.TNT);
		for (int i = 0; i < 15; i += 7) { h.setBlock(i, 2, 0, Blocks.OAK_LEAVES); h.setBlock(i, 2, 14, Blocks.GLASS); }
		int i = 0;
		for (Especie e : new Especie[] {Especie.ZUMBI, Especie.AFOGADO, Especie.MUMIA}) {
			Mutante m = poe(h, e, 2.5 + 5 * i, 3);
			Mob v = vaca(h, 2.5 + 5 * i++, 8);
			m.setTarget(v);
		}
		h.runAfterDelay(800, () -> {
			for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.assertBlockPresent(Blocks.TNT, new BlockPos(x, 1, z));
			for (int q = 0; q < 15; q += 7) { h.assertBlockPresent(Blocks.OAK_LEAVES, new BlockPos(q, 2, 0)); h.assertBlockPresent(Blocks.GLASS, new BlockPos(q, 2, 14)); }
			fim(h);
		});
	}

	// ---- Zumbi ----------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "nacos", timeoutTicks = 500) public static void zbNacosVoltamECuram(GameTestHelper h) {
		chao(h);
		ZumbiMutante z = poe(h, Especie.ZUMBI, 7.5, 7.5);
		int[] mais = {0};
		float[] vida = {0};
		for (int i = 0; i < 8; i++) h.runAfterDelay(5 + i * 10, () -> bate(z, 3));
		h.onEachTick(() -> mais[0] = Math.max(mais[0], z.nacos().size()));
		h.runAfterDelay(80, () -> { vida[0] = z.getHealth(); exige(mais[0] >= 2 && mais[0] <= 4, "nacos ao mesmo tempo: " + mais[0]); });
		h.runAfterDelay(400, () -> {
			exige(z.nacos().isEmpty(), "não voltaram: " + z.nacos().size());
			exige(z.getHealth() > vida[0], "não curou: " + vida[0] + " -> " + z.getHealth());
			diz("nacos: até " + mais[0] + ", vida " + vida[0] + " -> " + z.getHealth());
			fim(h);
		});
	}
	/** Com o Zumbi parado em qualquer canto do bloco, todo naco chega até ele: o caminho do jogo acaba no bloco ao lado, e alguns ficavam ali. */
	private static void deTodoLado(GameTestHelper h, double x, double z) {
		chao(h);
		ZumbiMutante q = poe(h, Especie.ZUMBI, x, z);
		q.setNoAi(true);
		for (int i = 0; i < 16; i++) {
			Naco n = Naco.TIPO.get().create(h.getLevel());
			double a = i * Math.PI / 8;
			n.dono(q.getUUID());
			n.setPos(em(h, x + Math.cos(a) * 4, 2, z + Math.sin(a) * 4));
			h.getLevel().addFreshEntity(n);
		}
		h.runAfterDelay(260, () -> { exige(q.nacos().isEmpty(), "ficaram " + q.nacos().size() + ", a " + q.nacos().stream().map(n -> String.format("%.2f", n.position().subtract(q.position()).horizontalDistance())).toList()); fim(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "nacos_lado0", timeoutTicks = 400) public static void zbNacosDeTodoLado0(GameTestHelper h) { deTodoLado(h, 7.5, 7.5); }
	@GameTest(template = VAZIO, batch = LOTE + "nacos_lado1", timeoutTicks = 400) public static void zbNacosDeTodoLado1(GameTestHelper h) { deTodoLado(h, 7.05, 7.05); }
	@GameTest(template = VAZIO, batch = LOTE + "nacos_lado2", timeoutTicks = 400) public static void zbNacosDeTodoLado2(GameTestHelper h) { deTodoLado(h, 7.95, 7.3); }
	@GameTest(template = VAZIO, batch = LOTE + "naco_morre", timeoutTicks = 120) public static void zbNacoSemPremioESomeSemDono(GameTestHelper h) {
		chao(h);
		Player j = jogador(h, 2.5, 2.5);
		ZumbiMutante z = poe(h, Especie.ZUMBI, 7.5, 7.5);
		z.setNoAi(true);
		bate(z, 3);
		h.runAfterDelay(9, () -> bate(z, 3));
		h.runAfterDelay(12, () -> {
			var l = z.nacos();
			exige(l.size() == 2, "nacos " + l.size());
			l.get(0).invulnerableTime = 0;
			l.get(0).hurt(h.getLevel().damageSources().playerAttack(j), 100);
			CompoundTag n = l.get(1).saveWithoutId(new CompoundTag());
			Naco c = Naco.TIPO.get().create(h.getLevel());
			c.load(n);
			exige(z.getUUID().equals(c.dono()), "esqueceu o dono ao salvar");
			z.discard();
		});
		h.runAfterDelay(70, () -> { exige(todos(h, Naco.class).isEmpty(), "ficou naco sem dono"); exige(todos(h, ItemEntity.class).isEmpty() && todos(h, ExperienceOrb.class).isEmpty(), "naco deu prêmio"); fim(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "desaba", timeoutTicks = 300) public static void zbDesabaComAviso(GameTestHelper h) {
		chao(h);
		Mob v = vaca(h, 7.5, 9.5);
		ZumbiMutante z = poe(h, Especie.ZUMBI, 7.5, 5.5);
		z.setTarget(v);
		int[] t = {0};
		float[] antes = {500};
		h.onEachTick(() -> { if (z.golpe() == ZumbiMutante.DESABA) { if (t[0]++ == 0) antes[0] = v.getHealth(); } });
		h.succeedWhen(() -> { exige(z.golpe() == ZumbiMutante.LEVANTA, "golpe " + z.golpe()); exige(t[0] >= ZumbiMutante.AVISO, "aviso " + t[0]); exige(antes[0] - v.getHealth() >= 13, "dano " + (antes[0] - v.getHealth())); limpa(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "erra", timeoutTicks = 400) public static void zbErraEFicaEsparramado(GameTestHelper h) {
		chao(h);
		Mob v = vaca(h, 7.5, 9.5);
		ZumbiMutante z = poe(h, Especie.ZUMBI, 7.5, 5.5);
		z.setTarget(v);
		int[] chao = {0};
		h.onEachTick(() -> {
			if (z.golpe() == ZumbiMutante.DESABA && z.tempoGolpe(0) > ZumbiMutante.AVISO - 3) v.setPos(em(h, 1.5, 2, 13));
			if (z.golpe() == ZumbiMutante.ESPARRAMADO) { chao[0]++; exige(z.getBbHeight() == 1, "altura " + z.getBbHeight()); }
		});
		h.succeedWhen(() -> { exige(z.golpe() == ZumbiMutante.LEVANTA_DO_CHAO, "golpe " + z.golpe()); exige(Math.abs(chao[0] - 60) < 4, "no chão por " + chao[0]); limpa(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "chance", timeoutTicks = 400) public static void zbUltimaChanceUmaVezEMesmoSalvando(GameTestHelper h) {
		chao(h);
		ZumbiMutante z = poe(h, Especie.ZUMBI, 7.5, 7.5);
		bate(z, 1000);
		exige(z.isAlive() && z.golpe() == ZumbiMutante.POCA && z.getHealth() == 8 && z.getBbHeight() < .7F, "não derreteu: " + z.golpe() + " " + z.getHealth());
		h.runAfterDelay(50, () -> {
			ZumbiMutante b = (ZumbiMutante) Especie.ZUMBI.tipo.get().create(h.getLevel());
			b.load(z.saveWithoutId(new CompoundTag()));
			z.discard();
			b.setUUID(java.util.UUID.randomUUID());
			h.getLevel().addFreshEntity(b);
			exige(b.golpe() == ZumbiMutante.POCA && b.usouChance() && b.getHealth() == 8, "esqueceu a poça: " + b.golpe() + " " + b.getHealth());
			h.runAfterDelay(40, () -> exige(b.derretido(), "levantou cedo"));
			h.runAfterDelay(110, () -> {
				exige(b.golpe() == ZumbiMutante.NENHUM && b.getHealth() == 20 && b.getBbHeight() > 3, "não se levantou: " + b.golpe() + " " + b.getHealth());
				bate(b, 1000);
				exige(b.isDeadOrDying(), "segunda chance");
				fim(h);
			});
		});
	}
	@GameTest(template = VAZIO, batch = LOTE + "poca", timeoutTicks = 60) public static void zbPocaMorreEKillMataDireto(GameTestHelper h) {
		chao(h);
		ZumbiMutante a = poe(h, Especie.ZUMBI, 4.5, 7.5), b = poe(h, Especie.ZUMBI, 10.5, 7.5);
		bate(a, 1000);
		bate(a, 5);
		exige(a.isAlive() && a.nacos().isEmpty(), "poça morreu cedo ou soltou nacos");
		bate(a, 5);
		exige(a.isDeadOrDying(), "a poça não morreu");
		b.kill();
		exige(b.isDeadOrDying(), "o /kill não matou direto");
		fim(h);
	}

	// ---- Afogado --------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "vomito", timeoutTicks = 500) public static void zbVomitoAvisaMolhaEDeixaPoca(GameTestHelper h) {
		chao(h);
		Mob v = vaca(h, 7.5, 8.5);
		AfogadoMutante a = poe(h, Especie.AFOGADO, 7.5, 4);
		a.setTarget(v);
		a.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0);
		int[] aviso = {0}, poca = {0};
		boolean[] fim = {false};
		h.onEachTick(() -> {
			if (a.golpe() == AfogadoMutante.VOMITO && v.getHealth() == 500) aviso[0]++;
			if (!todos(h, PocaDeVomito.class).isEmpty()) poca[0]++;
			if (v.getHealth() < 500 && !fim[0]) {
				fim[0] = true;
				exige(aviso[0] >= AfogadoMutante.JATO, "aviso " + aviso[0]);
				exige(500 - v.getHealth() == 4 && v.hasEffect(MobEffects.MOVEMENT_SLOWDOWN) && v.hasEffect(MobEffects.CONFUSION), "dano " + (500 - v.getHealth()));
				a.setTarget(null); a.setNoAi(true);
				h.runAfterDelay(220, () -> { exige(poca[0] > 100 && todos(h, PocaDeVomito.class).isEmpty() && todos(h, Vomito.class).isEmpty(), "poça durou " + poca[0]); exige(v.getHealth() == 496, "feriu mais de uma vez"); diz("vômito: aviso " + aviso[0] + ", poça " + poca[0]); fim(h); });
			}
		});
	}
	@GameTest(template = VAZIO, batch = LOTE + "longe", timeoutTicks = 200) public static void zbVomitoNaoPassaDe5NemDeParede(GameTestHelper h) {
		chao(h);
		AfogadoMutante a = poe(h, Especie.AFOGADO, 4.5, 2);
		Mob longe = vaca(h, 4.5, 9.5);
		Vec3 de = em(h, 4.5, 4.2, 3.15);
		Vomito.solta(a, de, ArcoVomito.mira(de, em(h, 4.5, 2, 7)), 18);
		Mob atras = vaca(h, 11.5, 6.5);
		enche(h, 9, 2, 5, 13, 5, 5, Blocks.STONE);
		Vec3 d2 = em(h, 11.5, 4.2, 3.5);
		Vomito.solta(a, d2, ArcoVomito.mira(d2, em(h, 11.5, 2, 6.5)), 18);
		a.setNoAi(true);
		h.runAfterDelay(60, () -> { exige(longe.getHealth() == 500, "passou dos 5 blocos"); exige(atras.getHealth() == 500, "atravessou a parede"); fim(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "barrigada", timeoutTicks = 300) public static void zbBarrigadaJogaLonge(GameTestHelper h) {
		chao(h);
		Mob v = vaca(h, 7.5, 6);
		AfogadoMutante a = poe(h, Especie.AFOGADO, 7.5, 3.8);
		a.setTarget(v);
		double z = v.getZ();
		double[] longe = {0};
		int[] parado = {0};       // conta depois que ela cai no chão, e não no primeiro instante do voo
		h.onEachTick(() -> { double d = v.getZ() - z; parado[0] = d > 2 && d - longe[0] < .01 ? parado[0] + 1 : 0; longe[0] = Math.max(longe[0], d); });
		h.succeedWhen(() -> { exige(parado[0] > 4, "ainda voando"); exige(longe[0] > 5 && longe[0] < 10, "foi a " + longe[0]); diz("barrigada: " + longe[0] + " blocos, dano " + (500 - v.getHealth())); limpa(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "agua", timeoutTicks = 400) public static void zbAfogadoRapidoNaAgua(GameTestHelper h) {
		enche(h, 0, 1, 0, 14, 7, 14, Blocks.GLASS);
		enche(h, 1, 2, 1, 13, 6, 13, Blocks.WATER);
		enche(h, 1, 7, 1, 13, 7, 13, Blocks.AIR);
		Mob v = alvo(h, EntityType.GUARDIAN, 11.5, 11.5);
		v.setNoAi(true);
		AfogadoMutante a = poe(h, Especie.AFOGADO, 3, 3);
		a.setTarget(v);
		double[] maior = {0};
		h.onEachTick(() -> { maior[0] = Math.max(maior[0], a.getDeltaMovement().horizontalDistance()); exige(a.getAirSupply() == a.getMaxAirSupply(), "perde o ar"); });
		h.succeedWhen(() -> { exige(v.getHealth() < 500, "não acertou na água, a " + a.distanceTo(v)); exige(maior[0] > .29 && maior[0] < .4, "devia ser pouco mais rápido que um jogador nadando (.28): " + maior[0]); diz("na água: " + maior[0] * 20 + " blocos por segundo"); limpa(h); });
	}

	// ---- Múmia e faixas -------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "prende", timeoutTicks = 400) public static void zbMumiaPrendeSemPuxar(GameTestHelper h) {
		chao(h);
		Mob v = vaca(h, 7.5, 12.5);
		MumiaMutante m = poe(h, Especie.MUMIA, 7.5, 2.5);
		m.setTarget(v);
		int[] aviso = {0}, preso = {0};
		Vec3 onde = v.position();
		h.onEachTick(() -> {
			if (m.golpe() == MumiaMutante.LANCA && !Enrolado.preso(v)) aviso[0]++;
			if (Enrolado.preso(v)) { preso[0]++; exige(v.position().subtract(onde).horizontalDistance() < .3, "foi puxado: " + v.position().subtract(onde)); exige(v.getHealth() == 500 || preso[0] > 20, "as faixas feriram"); }
		});
		h.succeedWhen(() -> { exige(preso[0] > 0 && !Enrolado.preso(v), "preso " + preso[0]); exige(aviso[0] >= MumiaMutante.SOLTA, "aviso " + aviso[0]); exige(Math.abs(preso[0] - 40) < 4, "preso por " + preso[0]); exige(!Enrolado.pode(v), "dá para prender de novo na hora"); limpa(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "pulos", timeoutTicks = 200) public static void zbPularSolta(GameTestHelper h) {
		chao(h);
		Player j = jogador(h, 7.5, 7.5);
		h.getLevel().addFreshEntity(j);
		exige(Enrolado.prende(j, 200) && j.getAttributeValue(Attributes.MOVEMENT_SPEED) == 0, "não prendeu");
		for (int i = 0; i < 20; i++) Enrolado.pulo(j);
		exige(Enrolado.preso(j), "vinte pulos no mesmo instante soltaram");
		for (int i = 1; i <= 4; i++) h.runAfterDelay(i * 5, () -> Enrolado.pulo(j));
		h.runAfterDelay(16, () -> exige(Enrolado.preso(j), "soltou cedo"));
		h.runAfterDelay(22, () -> { exige(!Enrolado.preso(j) && j.getAttributeValue(Attributes.MOVEMENT_SPEED) > 0, "não soltou"); exige(!Enrolado.prende(j, 40), "sem folga"); });
		h.runAfterDelay(125, () -> { exige(Enrolado.prende(j, 40), "a folga não acabou"); Enrolado.solta(j); fim(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "fogo", timeoutTicks = 300) public static void zbMumiaFogoEFome(GameTestHelper h) {
		chao(h);
		MumiaMutante m = poe(h, Especie.MUMIA, 7.5, 5);
		m.getAttribute(Attributes.ARMOR).setBaseValue(0);
		m.hurt(h.getLevel().damageSources().inFire(), 10);
		exige(Math.abs(m.getHealth() - 75) < .01, "fogo: vida " + m.getHealth());
		bate(m, 10);
		exige(Math.abs(m.getHealth() - 65) < .01, "golpe comum: vida " + m.getHealth());
		Mob v = vaca(h, 7.5, 7);
		m.setTarget(v);
		h.succeedWhen(() -> { exige(v.hasEffect(MobEffects.HUNGER) && 500 - v.getHealth() == 9, "sem fome, dano " + (500 - v.getHealth())); limpa(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "faixa", timeoutTicks = 200) public static void zbFaixaDoJogador(GameTestHelper h) {
		chao(h);
		Player j = jogador(h, 7.5, 3);
		Mob v = alvo(h, EntityType.HUSK, 7.5, 8);
		Mob w = EntityType.WITHER.create(h.getLevel());
		MumiaMutante m = poe(h, Especie.MUMIA, 2.5, 12);
		m.setNoAi(true);
		exige(Enrolado.chefe(w) && !Enrolado.pode(m), "prenderia chefe ou mutante");
		j.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(FaixaDaMumia.ITEM.get()));
		j.setYRot(0); j.setXRot(5);
		FaixaDaMumia.ITEM.get().use(h.getLevel(), j, InteractionHand.MAIN_HAND);
		exige(j.getMainHandItem().getDamageValue() == 1 && j.getCooldowns().isOnCooldown(FaixaDaMumia.ITEM.get()), "sem gasto ou espera");
		int[] preso = {0};
		h.onEachTick(() -> { if (Enrolado.preso(v)) { preso[0]++; exige(!j.hurt(h.getLevel().damageSources().mobAttack(v), 3), "bateu preso"); } });
		h.runAfterDelay(110, () -> { exige(Math.abs(preso[0] - 80) < 4, "preso por " + preso[0]); exige(v.getHealth() == 500, "feriu"); fim(h); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "bucho", timeoutTicks = 100) public static void zbBuchoMachucaEAtrasa(GameTestHelper h) {
		chao(h);
		Player j = jogador(h, 7.5, 3);
		Mob v = alvo(h, EntityType.HUSK, 7.5, 6);
		j.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(BuchoDeAfogado.ITEM.get()));
		j.setYRot(0); j.setXRot(0);
		BuchoDeAfogado.ITEM.get().use(h.getLevel(), j, InteractionHand.MAIN_HAND);
		h.runAfterDelay(50, () -> { exige(500 - v.getHealth() == 6 && v.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "dano " + (500 - v.getHealth())); exige(todos(h, PocaDeVomito.class).isEmpty(), "deixou poça"); exige(j.getHealth() == 20 && j.getCooldowns().isOnCooldown(BuchoDeAfogado.ITEM.get()), "feriu quem usou ou sem espera"); fim(h); });
	}

	// ---- Gosma ------------------------------------------------------------------------------------------------------------
	private static Player comGosma(GameTestHelper h) {
		Player j = jogador(h, 7.5, 7.5);
		h.getLevel().addFreshEntity(j);
		j.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(GosmaDeZumbi.ITEM.get()));
		return j;
	}
	@GameTest(template = VAZIO, batch = LOTE + "gosma", timeoutTicks = 200) public static void zbGosmaNadaAcerta(GameTestHelper h) {
		chao(h);
		Player j = comGosma(h);
		Mob v = vaca(h, 7.5, 9), z = alvo(h, EntityType.HUSK, 3.5, 3.5);
		z.setTarget(j);
		Enrolado.prende(j, 100);
		GosmaDeZumbi.ITEM.get().use(h.getLevel(), j, InteractionHand.MAIN_HAND);
		exige(GosmaDeZumbi.poca(j) && !Enrolado.preso(j) && z.getTarget() == null, "não virou poça");
		h.runAfterDelay(2, () -> {
			exige(j.getBbHeight() < 1, "altura " + j.getBbHeight());
			var d = h.getLevel().damageSources();
			for (var f : List.of(d.mobAttack(z), d.lava(), d.explosion(null, null), d.magic(), d.fall())) { j.invulnerableTime = 0; exige(!j.hurt(f, 10) && j.getHealth() == 20, "acertou: " + f); }
			j.attack(v);
			exige(v.getHealth() == 500, "atacou em poça");
			exige(!j.addEffect(new net.minecraft.world.effect.MobEffectInstance(MobEffects.POISON, 100)), "pegou veneno");
			z.setTarget(j);
			exige(z.getTarget() != j, "virou alvo: " + quem(h, z, j));
			exige(j.getCooldowns().isOnCooldown(GosmaDeZumbi.ITEM.get()) && GosmaDeZumbi.espera(j) > 590, "espera " + GosmaDeZumbi.espera(j));
		});
		h.runAfterDelay(57, () -> exige(GosmaDeZumbi.poca(j), "acabou cedo"));
		h.runAfterDelay(66, () -> {
			exige(!GosmaDeZumbi.poca(j) && j.getForcedPose() == null && j.getBbHeight() > 1.7, "não voltou: " + j.getBbHeight());
			exige(Math.abs(j.getAttributeValue(Attributes.MOVEMENT_SPEED) - .1) < .001, "ficou rápido");
			j.invulnerableTime = 0;
			exige(j.hurt(h.getLevel().damageSources().magic(), 2), "continua intocável");
			fim(h);
		});
	}
	/** Quem já luta com outro continua com o outro: a poça não vira alvo nem faz o bicho esquecer o que mirava. */
	@GameTest(template = VAZIO, batch = LOTE + "gosma_golem", timeoutTicks = 200) public static void zbGosmaComGolemPorPerto(GameTestHelper h) {
		chao(h);
		Player j = comGosma(h);
		Mob g = alvo(h, EntityType.IRON_GOLEM, 11.5, 11.5), z = alvo(h, EntityType.HUSK, 3.5, 3.5);
		g.setNoAi(true);
		h.runAfterDelay(100, () -> {
			exige(z.getTarget() == g, "o husk devia mirar o golem sozinho: " + quem(h, z, j));
			GosmaDeZumbi.ITEM.get().use(h.getLevel(), j, InteractionHand.MAIN_HAND);
			z.setTarget(j);
			exige(z.getTarget() == g, "trocou de alvo: " + quem(h, z, j));
			fim(h);
		});
	}
	/** Sair do mundo em poça: ao voltar, continua o que falta e a espera; o vazio e o /kill matam sempre. */
	@GameTest(template = VAZIO, batch = LOTE + "gosma_sai", timeoutTicks = 120) public static void zbGosmaSaiEVolta(GameTestHelper h) {
		chao(h);
		Player j = comGosma(h);
		GosmaDeZumbi.ITEM.get().use(h.getLevel(), j, InteractionHand.MAIN_HAND);
		h.runAfterDelay(20, () -> {
			CompoundTag n = j.saveWithoutId(new CompoundTag());
			j.discard();
			Player b = jogador(h, 7.5, 7.5);
			b.load(n);
			b.setPos(em(h, 7.5, 2, 7.5));
			exige(GosmaDeZumbi.falta(b) > 30 && GosmaDeZumbi.falta(b) <= 41 && GosmaDeZumbi.espera(b) > 500, "falta " + GosmaDeZumbi.falta(b) + ", espera " + GosmaDeZumbi.espera(b));
			h.runAfterDelay(50, () -> { GosmaDeZumbi.tique(b); exige(!GosmaDeZumbi.poca(b) && b.getForcedPose() == null, "ficou preso em poça"); });
			Player c = comGosma(h), d = comGosma(h);
			for (Player q : new Player[] {c, d}) GosmaDeZumbi.ITEM.get().use(h.getLevel(), q, InteractionHand.MAIN_HAND);
			c.hurt(h.getLevel().damageSources().genericKill(), 1000);
			d.hurt(h.getLevel().damageSources().fellOutOfWorld(), 1000);
			exige(c.isDeadOrDying() && d.isDeadOrDying(), "sobreviveu ao vazio ou ao /kill");
			h.runAfterDelay(55, () -> fim(h));
		});
	}
}
