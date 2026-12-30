package maismutantes;

import java.util.HashMap;
import java.util.Map;
import maismutantes.Besta.Estado;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Provas do Hoglin, do Zoglin, do Elmo e do Osso num servidor de verdade. ESCRITAS E COMPILADAS, NUNCA RODADAS até 27/12/2026. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasHoglinZoglin {
	private static final String VAZIO = "vazio";

	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static AABB arena(GameTestHelper h) { return new AABB(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(15, 12, 15))); }
	private static int soma(GameTestHelper h, Item i) { return h.getLevel().getEntitiesOfClass(ItemEntity.class, arena(h)).stream().map(ItemEntity::getItem).filter(p -> p.is(i)).mapToInt(ItemStack::getCount).sum(); }

	/** Chão de pedra com muro de 4 blocos em volta, e a lista do que havia, para provar que nada mudou. */
	private static Map<BlockPos, BlockState> sala(GameTestHelper h) {
		Map<BlockPos, BlockState> m = new HashMap<>();
		for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) {
			h.setBlock(x, 1, z, Blocks.STONE);
			if (x == 0 || z == 0 || x == 14 || z == 14) for (int y = 2; y < 6; y++) h.setBlock(x, y, z, Blocks.STONE);
		}
		for (BlockPos p : BlockPos.betweenClosed(0, 1, 0, 14, 8, 14)) m.put(p.immutable(), h.getBlockState(p));
		return m;
	}
	private static void igual(GameTestHelper h, Map<BlockPos, BlockState> antes) { antes.forEach((p, b) -> exige(h.getBlockState(p) == b, "mudou o bloco em " + p + ": " + h.getBlockState(p))); }

	@SuppressWarnings("unchecked") private static <T extends Besta> T poe(GameTestHelper h, Especie e, int x, int z) { return (T) h.spawn(e.tipo.get(), new BlockPos(x, 2, z)); }
	/** Alvo que não anda, com muita vida. */
	private static Mob boneco(GameTestHelper h, EntityType<? extends Mob> t, int x, int z) {
		Mob m = h.spawn(t, new BlockPos(x, 2, z));
		m.setNoAi(true);
		m.setPersistenceRequired();
		m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(500);
		m.setHealth(500);
		return m;
	}

	// ---- Hoglin ----------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, timeoutTicks = 200) public static void hoglinAvisaEArremessa(GameTestHelper h) {
		var antes = sala(h);
		MutanteHoglin m = poe(h, Especie.HOGLIN, 2, 7);
		Mob alvo = boneco(h, EntityType.COW, 11, 7);
		alvo.setNoAi(false);           // precisa de física para voar
		alvo.goalSelector.removeAllGoals(g -> true);
		m.proxima = 0;
		m.setTarget(alvo);
		boolean[] avisou = {false};
		double[] alto = {0};
		double chao = alvo.getY();
		h.onEachTick(() -> {
			if (m.estado() == Estado.AVISO) avisou[0] = true;
			if (alvo.getHealth() < 500) exige(avisou[0], "feriu sem avisar");
			alto[0] = Math.max(alto[0], alvo.getY() - chao);
		});
		h.succeedWhen(() -> { exige(avisou[0], "não avisou"); exige(alvo.getHealth() <= 490, "não feriu"); exige(alto[0] > 1.5, "não jogou para o alto: " + alto[0]); igual(h, antes); });
	}

	/** Alvo sai da frente depois do rumo travado: bate na parede, fica 3 s tonto, leva mais dano e depois volta ao normal. */
	@GameTest(template = VAZIO, timeoutTicks = 300) public static void hoglinBateEFicaTonto(GameTestHelper h) {
		var antes = sala(h);
		MutanteHoglin m = poe(h, Especie.HOGLIN, 2, 7);
		Mob alvo = boneco(h, EntityType.COW, 11, 7);
		m.vitima = alvo;
		m.comeca(Estado.AVISO);
		h.runAfterDelay(44, () -> { Vec3 p = h.absoluteVec(new Vec3(7.5, 2, 1.8)); alvo.setPos(p.x, p.y, p.z); });
		int[] tonto = {0};
		h.onEachTick(() -> { if (m.estado() == Estado.TONTO) tonto[0]++; });
		h.runAfterDelay(110, () -> {
			exige(m.estado() == Estado.TONTO, "não ficou tonto: " + m.estado());
			exige(alvo.getHealth() == 500, "feriu quem saiu da frente");
			m.invulnerableTime = 0;
			float vida = m.getHealth();
			m.hurt(h.getLevel().damageSources().magic(), 10);
			exige(Math.abs(vida - m.getHealth() - 15) < .01, "tonto, levou " + (vida - m.getHealth()));
		});
		h.runAfterDelay(200, () -> { exige(tonto[0] >= 58 && tonto[0] <= 62, "tontura de " + tonto[0] + " ticks"); exige(m.estado() != Estado.TONTO, "continua tonto"); igual(h, antes); h.succeed(); });
	}

	@GameTest(template = VAZIO, timeoutTicks = 400) public static void hoglinNaoViraNemTreme(GameTestHelper h) {
		sala(h);
		MutanteHoglin m = poe(h, Especie.HOGLIN, 7, 7);
		h.runAfterDelay(350, () -> { exige(m.isAlive() && !m.isFullyFrozen() && m.getType() == Especie.HOGLIN.tipo.get(), "mudou fora do Nether"); h.succeed(); });
	}

	/** Muro de 2 blocos no meio, com o alvo à vista por cima: nunca começa a investida. */
	@GameTest(template = VAZIO, timeoutTicks = 200) public static void hoglinSemCaminhoNaoInveste(GameTestHelper h) {
		sala(h);
		for (int z = 1; z < 14; z++) for (int y = 2; y < 4; y++) h.setBlock(6, y, z, Blocks.STONE);
		MutanteHoglin m = poe(h, Especie.HOGLIN, 2, 7);
		m.proxima = 0;
		m.setTarget(boneco(h, EntityType.IRON_GOLEM, 11, 7));
		h.onEachTick(() -> exige(m.estado() != Estado.AVISO && m.estado() != Estado.CORRIDA, "investiu contra a parede"));
		h.runAfterDelay(150, h::succeed);
	}

	// ---- Zoglin ----------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, timeoutTicks = 200) public static void zoglinRasgaDuasVezes(GameTestHelper h) {
		var antes = sala(h);
		MutanteZoglin m = poe(h, Especie.ZOGLIN, 5, 7);
		Mob alvo = boneco(h, EntityType.PILLAGER, 8, 7);
		m.setTarget(alvo);
		boolean[] avisou = {false};
		int[] feriu = {0};
		float[] vida = {500};
		h.onEachTick(() -> {
			if (m.estado() == Estado.ATAQUE) avisou[0] = true;
			if (alvo.getHealth() < vida[0]) { exige(avisou[0], "feriu sem avisar"); feriu[0]++; vida[0] = alvo.getHealth(); }
		});
		h.succeedWhen(() -> { exige(feriu[0] >= 2, "acertos: " + feriu[0]); igual(h, antes); });
	}

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void zoglinPoupaMutantes(GameTestHelper h) {
		sala(h);
		MutanteZoglin m = poe(h, Especie.ZOGLIN, 4, 7);
		Besta outro = poe(h, Especie.HOGLIN, 10, 7);
		h.onEachTick(() -> exige(m.getTarget() != outro && outro.getTarget() != m && outro.getHealth() == outro.getMaxHealth(), "mutantes brigando"));
		h.runAfterDelay(150, h::succeed);
	}

	/** Rastro: aparece na perseguição, fere quem o pisa, não deixa bloco e some. */
	@GameTest(template = VAZIO, timeoutTicks = 300) public static void zoglinRastro(GameTestHelper h) {
		var antes = sala(h);
		MutanteZoglin m = poe(h, Especie.ZOGLIN, 2, 3);
		Mob alvo = boneco(h, EntityType.PILLAGER, 12, 3), pisa = boneco(h, EntityType.PILLAGER, 6, 5);
		m.setTarget(alvo);
		int[] mais = {0};
		h.onEachTick(() -> {
			mais[0] = Math.max(mais[0], m.chamas());
			if (m.chamas() == 3) { Vec3 p = h.absoluteVec(new Vec3(4, 2, 3.5)); pisa.setPos(p.x, p.y, p.z); }
		});
		h.runAfterDelay(120, () -> { exige(mais[0] >= 3, "rastro curto: " + mais[0]); exige(pisa.getHealth() < 500, "o rastro não feriu"); igual(h, antes); alvo.discard(); pisa.discard(); m.setTarget(null); });
		h.runAfterDelay(200, () -> { exige(m.getTarget() != null || m.chamas() == 0, "o rastro não sumiu"); igual(h, antes); h.succeed(); });
	}

	/** Cai uma vez sem soltar nada, levanta com 30%, e na segunda morre e solta tudo uma vez só. */
	@GameTest(template = VAZIO, timeoutTicks = 300) public static void zoglinLevantaUmaVez(GameTestHelper h) {
		sala(h);
		MutanteZoglin m = poe(h, Especie.ZOGLIN, 7, 7);
		Player j = h.makeMockPlayer();
		mata(h, m, j);
		exige(m.isAlive() && m.levantou() && m.estado() == Estado.CAIDO, "não caiu: " + m.estado());
		exige(Math.abs(m.getHealth() - m.getMaxHealth() * .3F) < .01, "vida " + m.getHealth());
		exige(!m.hurt(h.getLevel().damageSources().playerAttack(j), 1000), "foi ferido no chão");
		h.runAfterDelay(20, () -> exige(soma(h, HoglinZoglin.OSSO.get()) == 0 && soma(h, Items.BONE) == 0, "soltou saque na primeira queda"));
		h.runAfterDelay(115, () -> { exige(m.estado() == Estado.NADA, "não levantou: " + m.estado()); mata(h, m, j); exige(m.isDeadOrDying(), "levantou duas vezes"); });
		h.runAfterDelay(150, () -> { exige(m.isRemoved(), "não sumiu"); exige(soma(h, HoglinZoglin.OSSO.get()) == 1, "ossos: " + soma(h, HoglinZoglin.OSSO.get())); h.succeed(); });
	}
	private static void mata(GameTestHelper h, LivingEntity m, Player j) { m.invulnerableTime = 0; m.hurt(h.getLevel().damageSources().playerAttack(j), 10000); }

	/** Salvo caído: volta terminando de levantar, e não ganha outra vida. Salvo intacto: ainda tem a segunda vida. */
	@GameTest(template = VAZIO, timeoutTicks = 200) public static void zoglinSalvaECarrega(GameTestHelper h) {
		sala(h);
		Player j = h.makeMockPlayer();
		MutanteZoglin novo = recarrega(h, poe(h, Especie.ZOGLIN, 4, 4));
		exige(!novo.levantou() && novo.estado() == Estado.NADA, "nasceu sem a segunda vida");
		mata(h, novo, j);
		MutanteZoglin caido = recarrega(h, novo);
		exige(caido.levantou() && caido.estado() == Estado.LEVANTA && caido.getHealth() > 1, "perdeu a marca ao carregar: " + caido.estado());
		h.runAfterDelay(70, () -> {
			exige(caido.estado() == Estado.NADA, "ficou preso no chão");
			MutanteZoglin fim = recarrega(h, caido);
			mata(h, fim, j);
			exige(fim.isDeadOrDying(), "ganhou outra vida ao carregar");
			h.succeed();
		});
	}
	private static MutanteZoglin recarrega(GameTestHelper h, MutanteZoglin m) {
		CompoundTag n = new CompoundTag();
		exige(m.save(n), "não salvou");
		m.discard();
		n.remove("UUID");
		Entity e = EntityType.loadEntityRecursive(n, h.getLevel(), q -> q);
		h.getLevel().addFreshEntity(e);
		return (MutanteZoglin) e;
	}

	@GameTest(template = VAZIO) public static void zoglinMorreComKill(GameTestHelper h) {
		sala(h);
		MutanteZoglin m = poe(h, Especie.ZOGLIN, 7, 7);
		m.kill();
		exige(m.isDeadOrDying(), "sobreviveu ao /kill");
		h.succeed();
	}

	// ---- saque e itens -----------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, timeoutTicks = 100) public static void hoglinSoltaOElmo(GameTestHelper h) {
		sala(h);
		mata(h, poe(h, Especie.HOGLIN, 7, 7), h.makeMockPlayer());
		h.runAfterDelay(30, () -> { exige(soma(h, HoglinZoglin.ELMO.get()) == 1 && soma(h, Items.PORKCHOP) >= 6, "saque errado"); h.succeed(); });
	}

	@GameTest(template = VAZIO) public static void elmoJogaParaOAlto(GameTestHelper h) {
		sala(h);
		Player j = h.makeMockPlayer();
		j.setItemSlot(EquipmentSlot.HEAD, new ItemStack(HoglinZoglin.ELMO.get()));
		Mob monstro = boneco(h, EntityType.HUSK, 8, 7), manso = boneco(h, EntityType.COW, 8, 8);
		Vec3 p = h.absoluteVec(new Vec3(6.9, 2, 7.9));
		j.setPos(p.x, p.y, p.z);
		ElmoDePresas.corre(j);
		j.setPos(p.x + .28, p.y, p.z);
		ElmoDePresas.corre(j);
		exige(monstro.getDeltaMovement().y < .1, "jogou sem correr");
		j.setSprinting(true);
		j.setPos(p.x + .56, p.y, p.z);
		ElmoDePresas.corre(j);
		exige(monstro.getDeltaMovement().y > .5 && monstro.getHealth() < 500, "não jogou o monstro");
		exige(manso.getDeltaMovement().y > .5 && manso.getHealth() == 500, "o bicho manso devia voar sem se ferir");
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void ossoSomaComTeto(GameTestHelper h) {
		sala(h);
		Player j = ProvasPiglins.jogador(h);
		Mob a = boneco(h, EntityType.COW, 7, 7);
		ProvasPiglins.mune(j, new ItemStack(Items.IRON_SWORD), ItemStack.EMPTY);       // dano 6
		j.setHealth(j.getMaxHealth() * .2F);
		confere(j, a, 6, "sem o Osso");
		ProvasPiglins.veste(j, new ItemStack(HoglinZoglin.OSSO.get()), "necklace");
		confere(j, a, 9, "pouca vida");
		j.setHealth(j.getMaxHealth());
		confere(j, a, 6, "vida cheia");
		j.setHealth(j.getMaxHealth() * .2F);
		ProvasPiglins.mune(j, ProvasPiglins.arma(Arma.Tipo.FACAO), ItemStack.EMPTY);
		confere(j, a, 10.5, "Facão, primeiro");
		confere(j, a, 10.5, "Facão, segundo");
		confere(j, a, 12.25, "Facão, terceiro: metade mais metade para no teto de 75%");
		a.invulnerableTime = 0;
		float antes = a.getHealth();
		a.hurt(h.getLevel().damageSources().arrow(new net.minecraft.world.entity.projectile.Arrow(h.getLevel(), j), j), 4);
		exige(Math.abs(antes - a.getHealth() - 6) < .02, "flecha: " + (antes - a.getHealth()));
		h.succeed();
	}
	private static void confere(Player j, Mob a, double quanto, String o) {
		a.invulnerableTime = 0;
		float antes = a.getHealth();
		ProvasPiglins.bate(j, a, true);
		exige(Math.abs(antes - a.getHealth() - quanto) < .02, o + ": " + (antes - a.getHealth()));
	}

	/** O alvo some para o outro lado da lava depois do rumo travado: ele freia na beira. */
	@GameTest(template = VAZIO, timeoutTicks = 200) public static void hoglinFreiaNaLava(GameTestHelper h) {
		sala(h);
		for (int z = 1; z < 14; z++) for (int x = 9; x < 12; x++) { h.setBlock(x, 0, z, Blocks.STONE); h.setBlock(x, 1, z, Blocks.LAVA); }
		MutanteHoglin m = poe(h, Especie.HOGLIN, 2, 7);
		Mob alvo = boneco(h, EntityType.COW, 7, 7);
		m.vitima = alvo;
		m.comeca(Estado.AVISO);
		boolean[] correu = {false};
		h.runAfterDelay(44, () -> { Vec3 p = h.absoluteVec(new Vec3(12.8, 2, 7.5)); alvo.setPos(p.x, p.y, p.z); });
		h.onEachTick(() -> { correu[0] |= m.estado() == Estado.CORRIDA; exige(!m.isInLava(), "caiu na lava"); });
		h.runAfterDelay(150, () -> { exige(correu[0], "nem correu"); h.succeed(); });
	}

	/** Corredor de 3 blocos: investe, acerta e não fica preso nas paredes. */
	@GameTest(template = VAZIO, timeoutTicks = 300) public static void hoglinNoCorredor(GameTestHelper h) {
		sala(h);
		for (int x = 1; x < 14; x++) for (int y = 2; y < 6; y++) { h.setBlock(x, y, 5, Blocks.STONE); h.setBlock(x, y, 9, Blocks.STONE); }
		MutanteHoglin m = poe(h, Especie.HOGLIN, 2, 7);
		Mob alvo = boneco(h, EntityType.COW, 11, 7);
		m.proxima = 0;
		m.setTarget(alvo);
		boolean[] correu = {false};
		h.onEachTick(() -> correu[0] |= m.estado() == Estado.CORRIDA);
		h.succeedWhen(() -> { exige(correu[0], "não investiu no corredor"); exige(alvo.getHealth() < 500, "não acertou"); });
	}

	/** Alvo encostado num canto: nunca passa mais de 8 s sem voltar a acertar. */
	@GameTest(template = VAZIO, timeoutTicks = 500) public static void hoglinNoCanto(GameTestHelper h) {
		var antes = sala(h);
		MutanteHoglin m = poe(h, Especie.HOGLIN, 7, 7);
		Mob alvo = boneco(h, EntityType.COW, 1, 1);
		m.proxima = 0;
		m.setTarget(alvo);
		int[] golpes = {0}, parado = {0};
		float[] vida = {500};
		h.onEachTick(() -> { if (alvo.getHealth() < vida[0]) { vida[0] = alvo.getHealth(); golpes[0]++; parado[0] = 0; } else exige(++parado[0] <= 160, "parou de atacar no canto: " + m.estado()); });
		h.runAfterDelay(450, () -> { exige(golpes[0] >= 4, "golpes: " + golpes[0]); igual(h, antes); h.succeed(); });
	}
}
