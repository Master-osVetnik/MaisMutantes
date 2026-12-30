package maismutantes;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.axolotl.Axolotl;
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

/** Provas do Axolote, do Morcego, da Brânquia e do Sonar num servidor de verdade. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasV3 {
	private static final String VAZIO = "vazio", LOTE = "v3_";
	private static final BlockPos MEIO = new BlockPos(7, 2, 7);
	private static final long DIA = 1000, NOITE = 18000;

	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static void diz(String s) { System.out.println("PROVA V3 " + s); }
	private static void enche(GameTestHelper h, int x0, int y0, int z0, int x1, int y1, int z1, Block b) { for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++) h.setBlock(x, y, z, b); }
	private static void chao(GameTestHelper h) { enche(h, 0, 1, 0, 14, 1, 14, Blocks.STONE); }
	private static void hora(GameTestHelper h, long t) { h.getLevel().setDayTime(t); h.getLevel().updateSkyBrightness(); }
	private static Vec3 em(GameTestHelper h, double x, double y, double z) { return h.absoluteVec(new Vec3(x, y, z)); }

	@SuppressWarnings("unchecked") private static <T extends Mutante> T poe(GameTestHelper h, Especie e, double x, double y, double z) {
		T m = (T) e.tipo.get().create(h.getLevel());
		Vec3 p = em(h, x, y, z);
		m.moveTo(p.x, p.y, p.z, 0, 0);
		h.getLevel().addFreshEntity(m);
		return m;
	}
	private static Mob husk(GameTestHelper h, double x, double y, double z, boolean parado) {
		Mob m = EntityType.HUSK.create(h.getLevel());
		Vec3 p = em(h, x, y, z);
		m.moveTo(p.x, p.y, p.z, 0, 0);
		m.setPersistenceRequired();
		m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(200);
		m.getAttribute(Attributes.ARMOR).setBaseValue(0);
		if (parado) m.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0);
		m.setHealth(200);
		h.getLevel().addFreshEntity(m);
		return m;
	}
	/** Jogador de sobrevivência que pode ser ferido e está no mundo. */
	private static Player jogador(GameTestHelper h, double x, double y, double z) {
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(em(h, x, y, z));
		return j;
	}
	private static int soma(GameTestHelper h, Item i) { return h.getLevel().getEntitiesOfClass(ItemEntity.class, new AABB(h.absolutePos(MEIO)).inflate(20), e -> e.getItem().is(i)).stream().mapToInt(e -> e.getItem().getCount()).sum(); }
	private static void fim(GameTestHelper h, Entity... es) { for (Entity e : es) e.discard(); h.getLevel().getEntitiesOfClass(ItemEntity.class, new AABB(h.absolutePos(MEIO)).inflate(25)).forEach(Entity::discard); hora(h, DIA); h.succeed(); }

	// ---- nascer ---------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "transforma") public static void v3TransformaCadaCor(GameTestHelper h) {
		chao(h);
		for (Axolotl.Variant v : Axolotl.Variant.values()) {
			Axolotl a = h.spawn(EntityType.AXOLOTL, MEIO);
			a.setVariant(v);
			Mutacao.transformar(h.getLevel(), a, Especie.AXOLOTE);
			var l = h.getLevel().getEntitiesOfClass(AxoloteMutante.class, new AABB(h.absolutePos(MEIO)).inflate(6));
			exige(l.size() == 1 && a.isRemoved(), "transformou em " + l.size());
			exige(l.get(0).cor() == v.getId(), v + " virou a cor " + l.get(0).cor());
			exige(l.get(0).getMaxHealth() == 140, "vida " + l.get(0).getMaxHealth());
			l.get(0).discard();
		}
		Mutacao.transformar(h.getLevel(), h.spawn(EntityType.BAT, MEIO), Especie.MORCEGO);
		var m = h.getLevel().getEntitiesOfClass(MorcegoMutante.class, new AABB(h.absolutePos(MEIO)).inflate(6));
		exige(m.size() == 1 && m.get(0).getMaxHealth() == 110, "morcego: " + m);
		fim(h, m.get(0));
	}
	/** O Elemento X é de outro mod e troca o bicho por conta própria: só o lugar liga um ao outro. */
	@GameTest(template = VAZIO, batch = LOTE + "cor_x") public static void v3CorAtravessaOElementoX(GameTestHelper h) {
		chao(h);
		Axolotl a = h.spawn(EntityType.AXOLOTL, MEIO);
		a.setVariant(Axolotl.Variant.BLUE);
		AxoloteMutante.lembra(a);
		a.discard();
		AxoloteMutante m = poe(h, Especie.AXOLOTE, 7.5, 2, 7.5);
		exige(m.cor() == Axolotl.Variant.BLUE.getId(), "cor " + m.cor());
		fim(h, m);
	}

	// ---- axolote ----------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "bote", timeoutTicks = 200) public static void v3AxoloteAvisaEFere(GameTestHelper h) {
		chao(h);
		Mob v = husk(h, 7.5, 2, 10.5, true);
		AxoloteMutante a = poe(h, Especie.AXOLOTE, 7.5, 2, 7);
		a.setTarget(v);
		int[] aviso = {0};
		h.onEachTick(() -> { if (a.golpe() == AxoloteMutante.BOTE && v.getHealth() == 200) aviso[0]++; });
		h.succeedWhen(() -> { exige(v.getHealth() < 200, "não feriu"); exige(aviso[0] >= AxoloteMutante.AVISO, "aviso de só " + aviso[0]); diz("bote: aviso " + aviso[0] + ", dano " + (200 - v.getHealth())); a.discard(); v.discard(); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "amigo", timeoutTicks = 160) public static void v3AxoloteNuncaAtacaJogador(GameTestHelper h) {
		chao(h);
		Player j = jogador(h, 7.5, 2, 9.5);
		h.getLevel().addFreshEntity(j);
		AxoloteMutante a = poe(h, Especie.AXOLOTE, 7.5, 2, 7);
		a.hurt(h.getLevel().damageSources().playerAttack(j), 5);
		a.setTarget(j);
		exige(a.getHealth() < a.getMaxHealth(), "não foi ferido");
		exige(!a.canAttack(j) && a.getTarget() == null, "aceitou o jogador como alvo");
		Mob vaca = h.spawn(EntityType.COW, new BlockPos(4, 2, 7));
		a.setTarget(vaca);
		exige(a.getTarget() == null, "aceitou a vaca como alvo");
		float[] pior = {20};
		h.onEachTick(() -> { pior[0] = Math.min(pior[0], j.getHealth()); exige(a.getTarget() == null, "mira em " + a.getTarget()); });
		h.runAfterDelay(120, () -> { exige(pior[0] == 20 && vaca.getHealth() == vaca.getMaxHealth(), "feriu: " + pior[0]); fim(h, a, vaca, j); });
	}
	private static void piscina(GameTestHelper h) { enche(h, 0, 1, 0, 14, 6, 14, Blocks.GLASS); enche(h, 1, 2, 1, 13, 5, 13, Blocks.WATER); enche(h, 1, 6, 1, 13, 6, 13, Blocks.AIR); }
	@GameTest(template = VAZIO, batch = LOTE + "ajuda", timeoutTicks = 500) public static void v3AxoloteAjudaNaAgua(GameTestHelper h) {
		piscina(h);
		Player j = jogador(h, 3.5, 3, 3.5);
		h.getLevel().addFreshEntity(j);
		Mob d = EntityType.DROWNED.create(h.getLevel());
		Vec3 p = em(h, 11, 3, 11);
		d.moveTo(p.x, p.y, p.z, 0, 0);
		d.setNoAi(true);
		h.getLevel().addFreshEntity(d);
		AxoloteMutante a = poe(h, Especie.AXOLOTE, 7.5, 3, 7.5);
		h.runAfterDelay(30, () -> { exige(j.isInWaterOrBubble(), "jogador fora da água"); exige(a.getTarget() == null, "atacou sem motivo"); j.setLastHurtMob(d); });
		h.onEachTick(() -> { if (h.getTick() > 31 && h.getTick() % 40 == 0 && d.isAlive()) j.setLastHurtMob(d); exige(j.getHealth() == 20, "feriu o jogador"); });
		h.runAfterDelay(60, () -> exige(a.getTarget() == d, "não foi ajudar: " + a.getTarget()));
		h.succeedWhen(() -> { exige(d.isDeadOrDying(), "afogado vivo, vida " + d.getHealth() + ", distância " + a.distanceTo(d)); exige(j.hasEffect(net.minecraft.world.effect.MobEffects.REGENERATION), "sem prêmio"); a.discard(); j.discard(); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "finge", timeoutTicks = 400) public static void v3AxoloteFingeECura(GameTestHelper h) {
		chao(h);
		Mob v = husk(h, 7.5, 2, 12.5, true);
		AxoloteMutante a = poe(h, Especie.AXOLOTE, 7.5, 2, 5);
		v.setTarget(a);
		a.setHealth(60);
		a.hurt(h.getLevel().damageSources().mobAttack(v), 20);
		exige(a.finge(), "não fingiu, vida " + a.getHealth());
		exige(a.getTarget() == null && v.getTarget() == null && !v.canAttack(a), "a briga não parou");
		float ini = a.getHealth();
		Vec3 onde = a.position();
		h.runAfterDelay(100, () -> {      // salva e carrega no meio
			exige(a.finge() && a.position().distanceTo(onde) < .5, "mexeu-se");
			CompoundTag n = a.saveWithoutId(new CompoundTag());
			AxoloteMutante b = (AxoloteMutante) Especie.AXOLOTE.tipo.get().create(h.getLevel());
			b.load(n);
			exige(b.finge() && b.cor() == a.cor() && b.getHealth() == a.getHealth(), "perdeu o estado: " + n);
		});
		h.runAfterDelay(204, () -> {
			diz("fingiu: vida " + ini + " -> " + a.getHealth());
			exige(!a.finge() && Math.abs(a.getHealth() - ini - 70) < 1.5, "cura " + (a.getHealth() - ini));
			exige(a.esperaFingir() > 1700, "sem espera");
			a.invulnerableTime = 0;
			a.setHealth(30);
			a.hurt(h.getLevel().damageSources().mobAttack(v), 5);
			exige(!a.finge(), "fingiu de novo sem esperar");
			fim(h, a, v);
		});
	}
	@GameTest(template = VAZIO, batch = LOTE + "seco", timeoutTicks = 500) public static void v3AxoloteNaoSecaNemSeAfoga(GameTestHelper h) {
		chao(h);
		enche(h, 0, 2, 0, 14, 4, 5, Blocks.WATER);
		enche(h, 0, 2, 6, 14, 4, 6, Blocks.GLASS);
		AxoloteMutante a = poe(h, Especie.AXOLOTE, 7.5, 2, 11), b = poe(h, Especie.AXOLOTE, 7.5, 2, 3);
		a.setAirSupply(1); b.setAirSupply(1);
		h.runAfterDelay(400, () -> { exige(a.getHealth() == a.getMaxHealth() && b.getHealth() == b.getMaxHealth(), "perdeu vida: " + a.getHealth() + " " + b.getHealth()); fim(h, a, b); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "presente") public static void v3AxoloteDaBranquia(GameTestHelper h) {
		chao(h);
		AxoloteMutante a = poe(h, Especie.AXOLOTE, 7.5, 2, 7);
		Player j = jogador(h, 7.5, 2, 9.5);
		j.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.TROPICAL_FISH_BUCKET));
		a.mobInteract(j, InteractionHand.MAIN_HAND);
		exige(soma(h, Branquia.ITEM.get()) == 1 && j.getMainHandItem().is(Items.WATER_BUCKET), "não deu: " + j.getMainHandItem());
		j.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.TROPICAL_FISH_BUCKET));
		a.mobInteract(j, InteractionHand.MAIN_HAND);
		exige(soma(h, Branquia.ITEM.get()) == 1 && j.getMainHandItem().is(Items.TROPICAL_FISH_BUCKET), "deu a segunda sem esperar, ou gastou o peixe");
		a.setHealth(100);
		a.mobInteract(j, InteractionHand.MAIN_HAND);
		exige(a.getHealth() == 120, "não curou: " + a.getHealth());
		fim(h, a);
	}

	// ---- brânquia -----------------------------------------------------------------------------------------------------
	private static void apanha(Player j, DamageSource d, float q) { j.invulnerableTime = 0; j.hurt(d, q); }
	@GameTest(template = VAZIO, batch = LOTE + "branquia") public static void v3BranquiaETotem(GameTestHelper h) {
		chao(h);
		var danos = h.getLevel().damageSources();
		Player j = jogador(h, 7.5, 2, 7.5);
		ProvasPiglins.veste(j, new ItemStack(Branquia.ITEM.get()), "charm");
		j.setItemInHand(InteractionHand.OFF_HAND, new ItemStack(Items.TOTEM_OF_UNDYING));
		apanha(j, danos.generic(), 10);
		exige(j.getHealth() == 10 && Branquia.falta(j) == 0, "agiu num golpe que não mataria");
		apanha(j, danos.generic(), 500);
		exige(j.getHealth() == 20 && j.isAlive(), "não encheu: " + j.getHealth());
		exige(j.getOffhandItem().is(Items.TOTEM_OF_UNDYING), "gastou o Totem");
		exige(Acessorios.usa(j, Branquia.ITEM.get()), "gastou-se");
		exige(Branquia.falta(j) == 12000, "espera " + Branquia.falta(j));
		j.removeAllEffects();
		apanha(j, danos.generic(), 500);
		exige(j.isAlive() && j.getHealth() == 1 && j.getOffhandItem().isEmpty(), "o Totem não agiu na espera: vida " + j.getHealth());
		j.removeAllEffects();
		apanha(j, danos.generic(), 500);
		exige(j.isDeadOrDying(), "não morreu sem Totem e na espera");
		// a morte não zera a espera
		Player k = jogador(h, 7.5, 2, 7.5);
		net.minecraftforge.event.ForgeEventFactory.onPlayerClone(k, j, true);
		exige(Branquia.falta(k) > 11000, "a espera zerou ao morrer");
		// sem o item, e contra o vazio
		Player s = jogador(h, 7.5, 2, 7.5);
		apanha(s, danos.generic(), 500);
		exige(s.isDeadOrDying(), "salvou sem o item");
		if (Acessorios.temCurios()) {       // guardada na mochila não vale: tem de estar no espaço
			Player g = jogador(h, 7.5, 2, 7.5);
			g.getInventory().setItem(20, new ItemStack(Branquia.ITEM.get()));
			apanha(g, danos.generic(), 500);
			exige(g.isDeadOrDying(), "com o Curios, valeu fora do espaço");
		}
		Player v = jogador(h, 7.5, 2, 7.5);
		ProvasPiglins.veste(v, new ItemStack(Branquia.ITEM.get()), "charm");
		apanha(v, danos.genericKill(), 500);
		exige(v.isDeadOrDying(), "impediu o /kill");
		h.succeed();
	}

	// ---- morcego --------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "calmo", timeoutTicks = 160) public static void v3MorcegoCalmoAteApanhar(GameTestHelper h) {
		chao(h);
		hora(h, NOITE);
		Player j = jogador(h, 7.5, 2, 10.5);
		h.getLevel().addFreshEntity(j);
		MorcegoMutante m = poe(h, Especie.MORCEGO, 7.5, 2, 5);
		h.runAfterDelay(60, () -> { exige(m.getTarget() == null && j.getHealth() == 20, "atacou sem apanhar"); m.hurt(h.getLevel().damageSources().playerAttack(j), 3); });
		h.runAfterDelay(70, () -> { exige(m.getTarget() == j, "não revidou: " + m.getTarget()); fim(h, m, j); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "mergulho", timeoutTicks = 500) public static void v3MorcegoAvisaEMergulha(GameTestHelper h) {
		chao(h);
		hora(h, NOITE);
		Mob v = husk(h, 7.5, 2, 7.5, true);
		MorcegoMutante m = poe(h, Especie.MORCEGO, 7.5, 2, 1.5);
		m.setTarget(v);
		int[] aviso = {0};
		boolean[] voou = {false};
		h.onEachTick(() -> {
			if (m.golpe() == MorcegoMutante.AVISO) { aviso[0]++; exige(v.getHealth() == 200, "feriu no aviso"); exige(m.modo() == MorcegoMutante.VOO, "avisou no chão"); }
			voou[0] |= m.modo() == MorcegoMutante.VOO;
			exige(!m.isInWall(), "dentro de bloco");
		});
		h.succeedWhen(() -> { exige(v.getHealth() < 200, "não acertou; modo " + m.modo() + " golpe " + m.golpe() + " em " + m.position()); exige(aviso[0] >= MorcegoMutante.AVISA - 1, "aviso " + aviso[0]); diz("mergulho: aviso " + aviso[0] + ", dano " + (200 - v.getHealth())); m.discard(); v.discard(); hora(h, DIA); });
	}
	/** Quem sai do lugar marcado escapa, e ele fica tonto. */
	@GameTest(template = VAZIO, batch = LOTE + "erra", timeoutTicks = 500) public static void v3MorcegoErraEFicaTonto(GameTestHelper h) {
		chao(h);
		hora(h, NOITE);
		Mob v = husk(h, 7.5, 2, 7.5, true);
		v.setNoAi(true);
		MorcegoMutante m = poe(h, Especie.MORCEGO, 7.5, 2, 1.5);
		m.setTarget(v);
		boolean[] saiu = {false};
		h.onEachTick(() -> { if (!saiu[0] && m.golpe() == MorcegoMutante.MERGULHO) { saiu[0] = true; v.setPos(em(h, 13.5, 2, 13.5)); } });
		h.succeedWhen(() -> { exige(m.golpe() == MorcegoMutante.TONTO, "golpe " + m.golpe()); exige(v.getHealth() == 200, "feriu quem saiu"); m.discard(); v.discard(); hora(h, DIA); });
	}
	@GameTest(template = VAZIO, batch = LOTE + "apertado", timeoutTicks = 400) public static void v3MorcegoNaoVoaApertado(GameTestHelper h) {
		enche(h, 0, 1, 0, 14, 7, 14, Blocks.GLASS);
		enche(h, 4, 2, 1, 10, 6, 13, Blocks.AIR);        // corredor de 7 de largura e 5 de altura
		hora(h, NOITE);
		Mob v = husk(h, 7.5, 2, 11.5, true);
		MorcegoMutante m = poe(h, Especie.MORCEGO, 7.5, 2, 3);
		exige(m.decolagem() == null, "acha que cabe");
		m.setTarget(v);
		h.onEachTick(() -> { exige(m.modo() == MorcegoMutante.CHAO, "saiu do chão: " + m.modo()); exige(!m.isInWall(), "dentro de bloco"); });
		h.runAfterDelay(300, () -> { exige(v.getHealth() < 200, "não lutou no chão"); diz("apertado: dano no chão " + (200 - v.getHealth())); fim(h, m, v); });
	}
	private static void sala(GameTestHelper h) { chao(h); enche(h, 0, 9, 0, 14, 9, 14, Blocks.STONE); }
	@GameTest(template = VAZIO, batch = LOTE + "pendura", timeoutTicks = 900) public static void v3MorcegoPenduraDeDia(GameTestHelper h) {
		sala(h);
		hora(h, DIA);
		MorcegoMutante m = poe(h, Especie.MORCEGO, 7.5, 2, 7.5);
		double teto = em(h, 0, 9, 0).y;
		boolean[] passo = {false, false};
		h.onEachTick(() -> {
			exige(!m.isInWall(), "dentro de bloco");
			if (m.modo() != MorcegoMutante.PENDURADO) return;
			if (!passo[0]) {
				passo[0] = true;
				h.runAfterDelay(60, () -> {
					exige(m.modo() == MorcegoMutante.PENDURADO && Math.abs(m.getBoundingBox().maxY - teto) < .05, "topo em " + m.getBoundingBox().maxY + ", teto em " + teto);
					CompoundTag n = m.saveWithoutId(new CompoundTag());
					MorcegoMutante b = (MorcegoMutante) Especie.MORCEGO.tipo.get().create(h.getLevel());
					b.load(n);
					exige(b.modo() == MorcegoMutante.PENDURADO && b.position().distanceTo(m.position()) < .01 && Math.abs(b.getBbHeight() - MorcegoMutante.PENDE) < .01, "não acordaria pendurado: " + b.modo());
					h.getLevel().addFreshEntity(b);
					m.discard();
					h.runAfterDelay(40, () -> {
						exige(b.modo() == MorcegoMutante.PENDURADO && Math.abs(b.getBoundingBox().maxY - teto) < .05, "carregado, soltou-se");
						b.hurt(h.getLevel().damageSources().generic(), 2);
						exige(b.modo() != MorcegoMutante.PENDURADO, "não acordou ao apanhar");
						h.runAfterDelay(80, () -> { exige(!b.isInWall() && b.isAlive() && b.getHealth() == b.getMaxHealth() - 2, "feriu-se ao descer: " + b.getHealth()); b.discard(); passo[1] = true; });
					});
				});
			}
		});
		h.succeedWhen(() -> exige(passo[1], "ainda não: modo " + m.modo()));
	}
	/** Ao acordar numa sala larga, abre as asas no ar em vez de despencar. */
	@GameTest(template = VAZIO, batch = LOTE + "acorda", timeoutTicks = 900) public static void v3MorcegoAcordaVoando(GameTestHelper h) {
		sala(h);
		hora(h, DIA);
		MorcegoMutante m = poe(h, Especie.MORCEGO, 7.5, 2, 7.5);
		int[] acordou = {0};
		h.onEachTick(() -> {
			exige(!m.isInWall(), "dentro de bloco");
			if (acordou[0] == 0 && m.modo() == MorcegoMutante.PENDURADO) { acordou[0] = m.tickCount; m.hurt(h.getLevel().damageSources().generic(), 1); exige(m.modo() == MorcegoMutante.FECHADO, "modo " + m.modo()); }
		});
		h.succeedWhen(() -> { exige(acordou[0] > 0 && m.modo() == MorcegoMutante.VOO && m.tickCount - acordou[0] < 20, "modo " + m.modo()); exige(!m.onGround(), "bateu no chão"); m.discard(); });
	}
	/** Num túnel de 3 de largura ele se pendura sem abrir as asas; tirado o teto, desce. */
	@GameTest(template = VAZIO, batch = LOTE + "tunel", timeoutTicks = 900) public static void v3MorcegoPenduraNoTunel(GameTestHelper h) {
		enche(h, 4, 1, 0, 10, 8, 14, Blocks.GLASS);
		enche(h, 6, 2, 1, 8, 7, 13, Blocks.AIR);
		enche(h, 6, 8, 1, 8, 8, 13, Blocks.STONE);
		hora(h, DIA);
		MorcegoMutante m = poe(h, Especie.MORCEGO, 7.5, 2, 7.5);
		boolean[] passo = {false};
		h.onEachTick(() -> {
			exige(m.modo() != MorcegoMutante.VOO, "abriu as asas no túnel");
			exige(!m.isInWall(), "dentro de bloco");
			if (m.modo() == MorcegoMutante.PENDURADO && !passo[0]) { passo[0] = true; h.runAfterDelay(20, () -> enche(h, 6, 8, 1, 8, 8, 13, Blocks.AIR)); }
		});
		h.succeedWhen(() -> { exige(passo[0] && m.modo() == MorcegoMutante.CHAO && m.onGround(), "modo " + m.modo() + " pendurou " + passo[0]); m.discard(); });
	}

	// ---- sonar ------------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "sonar", timeoutTicks = 300) public static void v3SonarSoParaQuemUsou(GameTestHelper h) {
		chao(h);
		Player a = jogador(h, 7.5, 2, 7.5), b = jogador(h, 9.5, 2, 7.5);
		Mob perto = husk(h, 3.5, 2, 3.5, true), longe = husk(h, 7.5, 2, 45.5, true), sumido = husk(h, 4.5, 2, 9.5, true);
		sumido.setInvisible(true);
		a.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Sonar.ITEM.get()));
		Sonar.ITEM.get().use(h.getLevel(), a, InteractionHand.MAIN_HAND);
		exige(Sonar.falta(a) == 160 && Sonar.falta(b) == 0, "vê: " + Sonar.falta(a) + " e " + Sonar.falta(b));
		List<Mob> l = Sonar.escuta(a);
		exige(l.contains(perto) && !l.contains(longe) && !l.contains(sumido), "lista " + l);
		exige(!perto.isCurrentlyGlowing() && !perto.hasEffect(net.minecraft.world.effect.MobEffects.GLOWING), "brilha para todos");
		exige(a.getCooldowns().isOnCooldown(Sonar.ITEM.get()) && !b.getCooldowns().isOnCooldown(Sonar.ITEM.get()) && a.getMainHandItem().getDamageValue() == 1, "sem espera ou sem gasto");
		h.runAfterDelay(165, () -> { exige(Sonar.falta(a) == 0, "não acabou"); fim(h, perto, longe, sumido); });
	}

	// ---- saque e blocos ---------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE + "saque", timeoutTicks = 60) public static void v3Saques(GameTestHelper h) {
		chao(h);
		Player j = jogador(h, 7.5, 2, 12);
		for (Especie e : new Especie[] {Especie.AXOLOTE, Especie.MORCEGO}) for (boolean porJogador : new boolean[] {true, false}) {
			Mutante m = poe(h, e, 7.5, 2, 7);
			m.hurt(porJogador ? h.getLevel().damageSources().playerAttack(j) : h.getLevel().damageSources().generic(), 100000);
			exige(m.isDeadOrDying(), "vivo");
		}
		h.runAfterDelay(5, () -> {
			exige(soma(h, Branquia.ITEM.get()) == 1 && soma(h, Sonar.ITEM.get()) == 1, "itens " + soma(h, Branquia.ITEM.get()) + " " + soma(h, Sonar.ITEM.get()));
			int p = soma(h, Items.TROPICAL_FISH), q = soma(h, Items.PHANTOM_MEMBRANE);
			exige(p >= 8 && p <= 16 && q >= 4 && q <= 8, "peixes " + p + " membranas " + q);
			fim(h);
		});
	}
	/** Os dois lutando por 40 segundos entre folhas, vidro e TNT: nada muda. */
	@GameTest(template = VAZIO, batch = LOTE + "blocos", timeoutTicks = 900) public static void v3NadaQuebraBlocos(GameTestHelper h) {
		enche(h, 0, 1, 0, 14, 1, 14, Blocks.TNT);
		for (int i = 0; i < 15; i += 7) { h.setBlock(i, 2, 0, Blocks.OAK_LEAVES); h.setBlock(i, 2, 14, Blocks.GLASS); }
		hora(h, NOITE);
		Mob v = husk(h, 11.5, 2, 9.5, true), w = husk(h, 2.5, 2, 11.5, true);       // longe um do outro: cada um briga com o seu
		for (Mob q : new Mob[] {v, w}) { q.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1000); q.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1); q.setHealth(1000); }
		MorcegoMutante m = poe(h, Especie.MORCEGO, 10.5, 2, 3);
		AxoloteMutante a = poe(h, Especie.AXOLOTE, 3.5, 2, 4);
		m.setTarget(v); a.setTarget(w);
		int[] mergulhos = {0, 0};
		h.onEachTick(() -> { int g = m.golpe(); if (g == MorcegoMutante.MERGULHO && mergulhos[1] != g) mergulhos[0]++; mergulhos[1] = g; });
		h.runAfterDelay(800, () -> {
			for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.assertBlockPresent(Blocks.TNT, new BlockPos(x, 1, z));
			for (int i = 0; i < 15; i += 7) { h.assertBlockPresent(Blocks.OAK_LEAVES, new BlockPos(i, 2, 0)); h.assertBlockPresent(Blocks.GLASS, new BlockPos(i, 2, 14)); }
			diz("40 s de luta: " + mergulhos[0] + " mergulhos, dano do Morcego " + (1000 - v.getHealth()) + ", do Axolote " + (1000 - w.getHealth()));
			exige(mergulhos[0] >= 3 && w.getHealth() < 950, "lutaram pouco");
			fim(h, m, a, v, w);
		});
	}
}
