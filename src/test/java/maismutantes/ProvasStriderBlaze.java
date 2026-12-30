package maismutantes;

import java.util.List;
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
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.entity.projectile.Snowball;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** NETHER strider, NETHER blaze: provas para o integrador rodar. Escritas e compiladas, nunca executadas. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasStriderBlaze {
	private static final String VAZIO = "vazio";
	private static final BlockPos MEIO = new BlockPos(7, 2, 7);

	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static AABB arena(GameTestHelper h) { return new AABB(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(15, 12, 15))); }
	private static <T extends Entity> List<T> todos(GameTestHelper h, Class<T> c) { return h.getLevel().getEntitiesOfClass(c, arena(h)); }
	private static int soma(GameTestHelper h, Item i) { return todos(h, ItemEntity.class).stream().map(ItemEntity::getItem).filter(p -> p.is(i)).mapToInt(ItemStack::getCount).sum(); }
	private static void chao(GameTestHelper h, Block b) { for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.setBlock(x, 1, z, b); }
	/** Piscina de lava de um bloco, com fundo e borda de pedra. */
	private static void lava(GameTestHelper h, int borda) {
		for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) { h.setBlock(x, 0, z, Blocks.STONE); h.setBlock(x, 1, z, x < borda || z < borda || x >= 15 - borda || z >= 15 - borda ? Blocks.STONE : Blocks.LAVA); }
	}
	private static Vec3 em(GameTestHelper h, double x, double y, double z) { return Vec3.atLowerCornerOf(h.absolutePos(BlockPos.ZERO)).add(x, y, z); }
	private static Player jogador(GameTestHelper h, double x, double y, double z) { Player j = h.makeMockSurvivalPlayer(); j.setPos(em(h, x, y, z)); return j; }
	private static StriderMutante strider(GameTestHelper h) { return (StriderMutante) h.spawn(Especie.STRIDER.tipo.get(), MEIO); }
	private static BlazeMutante blaze(GameTestHelper h) { return (BlazeMutante) h.spawn(Especie.BLAZE.tipo.get(), MEIO); }
	private static int blocos(GameTestHelper h) { int n = 0; for (BlockPos p : BlockPos.betweenClosed(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(14, 11, 14)))) n = n * 31 + Block.getId(h.getLevel().getBlockState(p)); return n; }
	private static void neve(BlazeMutante b) { b.hurt(b.damageSources().thrown(new Snowball(b.level(), b.getX(), b.getY(), b.getZ()), null), 0); }

	// ---- Strider -------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO) public static void striderDoisLugares(GameTestHelper h) {
		chao(h, Blocks.STONE);
		StriderMutante s = strider(h);
		s.setNoAi(true);
		Player a = jogador(h, 5, 2, 5), b = jogador(h, 9, 2, 9), c = jogador(h, 5, 2, 9);
		s.mobInteract(a, InteractionHand.MAIN_HAND);
		exige(!a.isPassenger(), "montou sem sela");
		s.equipSaddle(null);
		s.mobInteract(a, InteractionHand.MAIN_HAND);
		s.mobInteract(b, InteractionHand.MAIN_HAND);
		s.mobInteract(c, InteractionHand.MAIN_HAND);
		exige(s.getPassengers().equals(List.of(a, b)), "lugares: " + s.getPassengers());
		exige(s.getControllingPassenger() == a, "quem sentou primeiro não guia");
		s.positionRider(a);
		s.positionRider(b);
		exige(a.position().distanceTo(b.position()) > 1.2 && a.getY() - s.getY() > 2.3, "lugares errados: " + a.position() + " " + b.position());
		a.stopRiding();
		exige(s.getControllingPassenger() == b, "o de trás não assumiu");
		exige(a.onGround() || h.getLevel().noCollision(a), "desceu dentro da parede");
		h.succeed();
	}

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void striderNaLava(GameTestHelper h) {
		lava(h, 1);
		StriderMutante s = strider(h);
		s.equipSaddle(null);
		Player a = jogador(h, 5, 3, 5), b = jogador(h, 9, 3, 9);
		a.startRiding(s, true);
		b.startRiding(s, true);
		b.setSecondsOnFire(10);
		h.runAfterDelay(100, () -> {
			exige(s.getY() > em(h, 0, 1.7, 0).y, "afundou: " + s.position());
			exige(s.getHealth() == s.getMaxHealth() && !s.isOnFire(), "o Strider se queimou");
			for (Player j : List.of(a, b)) exige(j.getHealth() == j.getMaxHealth() && !j.isOnFire(), "um jogador se queimou");
			h.succeed();
		});
	}

	@GameTest(template = VAZIO) public static void striderDesceNaMargem(GameTestHelper h) {
		lava(h, 4);
		StriderMutante s = strider(h);
		s.setNoAi(true);
		Player a = jogador(h, 5, 3, 5);
		Vec3 v = s.lugarSeguro(a);
		exige(v != null && h.getLevel().getBlockState(BlockPos.containing(v).below()).is(Blocks.STONE), "não achou a margem: " + v);
		chao(h, Blocks.LAVA);
		exige(s.lugarSeguro(a) == null, "achou chão no meio da lava");
		s.equipSaddle(null);
		a.startRiding(s, true);
		a.setShiftKeyDown(true);
		a.stopRiding();
		exige(a.getVehicle() == s, "desceu na lava");
		a.setShiftKeyDown(false);
		s.kill();
		exige(!a.isPassenger() && a.hasEffect(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE), "sem proteção quando ele morreu na lava");
		h.succeed();
	}

	@GameTest(template = VAZIO) public static void striderTosquia(GameTestHelper h) {
		chao(h, Blocks.STONE);
		StriderMutante s = strider(h);
		s.setNoAi(true);
		Player j = jogador(h, 5, 2, 5);
		j.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.SHEARS));
		s.mobInteract(j, InteractionHand.MAIN_HAND);
		s.mobInteract(j, InteractionHand.MAIN_HAND);
		exige(soma(h, BotasDeStrider.COURO.get()) == 1, "couros: " + soma(h, BotasDeStrider.COURO.get()));
		exige(j.getMainHandItem().getDamageValue() == 1, "gasto da tesoura");
		s.equipSaddle(null);
		CompoundTag n = s.saveWithoutId(new CompoundTag());
		StriderMutante t = strider(h);
		t.load(n);
		exige(t.isSaddled() && !t.tosquia(), "a sela ou o dia da tosquia se perdeu ao salvar");
		n.putLong("ProximaTosquia", h.getLevel().getGameTime());
		t.load(n);
		exige(t.tosquia(), "não deu couro no dia seguinte");
		h.succeed();
	}

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void striderFogeSemAtacar(GameTestHelper h) {
		chao(h, Blocks.STONE);
		int antes = blocos(h);
		StriderMutante s = strider(h);
		Player j = jogador(h, 7.5, 2, 5);
		Vec3 onde = s.position();
		s.hurt(h.getLevel().damageSources().playerAttack(j), 5);
		double[] longe = {0};       // a corrida é em zigue-zague: aos 3 segundos ele pode ter fugido e voltado
		h.onEachTick(() -> longe[0] = Math.max(longe[0], s.position().distanceTo(onde)));
		h.runAfterDelay(60, () -> {
			exige(s.getTarget() == null && j.getHealth() == j.getMaxHealth() && !j.isOnFire(), "atacou");
			exige(longe[0] > 1.5, "não fugiu: no máximo a " + longe[0]);
			exige(blocos(h) == antes, "mudou blocos");
			s.hurt(h.getLevel().damageSources().playerAttack(j), 1000);
			// Conta ao redor do corpo: na fuga ele pode ter saído da arena
			int couros = h.getLevel().getEntitiesOfClass(ItemEntity.class, s.getBoundingBox().inflate(1)).stream().map(ItemEntity::getItem).filter(p -> p.is(BotasDeStrider.COURO.get())).mapToInt(ItemStack::getCount).sum();
			exige(couros == 4 || couros == 5, "couros ao morrer: " + couros + ", em " + s.position());
			h.succeed();
		});
	}

	// ---- botas ----------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO) public static void botasNaLava(GameTestHelper h) {
		lava(h, 1);
		Player j = jogador(h, 7.5, 3, 7.5);
		j.move(MoverType.SELF, new Vec3(0, -1.5, 0));
		exige(j.getY() < em(h, 0, 1.6, 0).y, "sem botas, a lava segurou");
		j.setItemSlot(EquipmentSlot.FEET, new ItemStack(BotasDeStrider.BOTAS.get()));
		for (boolean agachado : new boolean[] {false, true}) {
			j.setPos(em(h, 7.5, 3, 7.5));
			j.setShiftKeyDown(agachado);
			j.move(MoverType.SELF, new Vec3(0, -1.5, 0));
			exige(Math.abs(j.getY() - em(h, 0, 1.889, 0).y) < .01, "não parou na superfície: " + j.getY());
			double x = j.getX();
			j.move(MoverType.SELF, new Vec3(1.5, -.08, 0));
			exige(j.getX() - x > 1.45, "ficou preso, agachado = " + agachado);
		}
		j.setPos(em(h, 7.5, 1.3, 7.5));
		j.setDeltaMovement(Vec3.ZERO);
		SobreLava.sobe(j);
		exige(j.getDeltaMovement().y > 0 && j.getDeltaMovement().horizontalDistance() == 0, "não sobe, ou é empurrado para o lado");
		h.succeed();
	}

	/** Corrente: dois degraus diferentes, sem parede nem buraco entre eles. */
	@GameTest(template = VAZIO, timeoutTicks = 300) public static void botasNaCorrente(GameTestHelper h) {
		chao(h, Blocks.STONE);
		h.setBlock(3, 2, 7, Blocks.LAVA);
		h.runAfterDelay(200, () -> {
			Player j = jogador(h, 3.5, 4, 7.5);
			j.setItemSlot(EquipmentSlot.FEET, new ItemStack(BotasDeStrider.BOTAS.get()));
			j.move(MoverType.SELF, new Vec3(0, -2, 0));
			double x = j.getX();
			for (int i = 0; i < 20; i++) { j.move(MoverType.SELF, new Vec3(.15, -.3, 0)); exige(!h.getLevel().getFluidState(j.blockPosition()).is(net.minecraft.tags.FluidTags.LAVA) || j.getY() >= j.blockPosition().getY() + h.getLevel().getFluidState(j.blockPosition()).getHeight(h.getLevel(), j.blockPosition()) - .01, "afundou na corrente"); }
			exige(j.getX() - x > 2.8, "a corrente segurou");
			for (int i = 0; i < 18; i++) j.move(MoverType.SELF, new Vec3(-.15, -.08, 0));
			exige(j.getX() - x < .5, "não subiu a corrente de volta");
			h.succeed();
		});
	}

	// ---- Blaze ----------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, timeoutTicks = 500) public static void blazeNeve(GameTestHelper h) {
		chao(h, Blocks.STONE);
		BlazeMutante b = blaze(h);
		for (int i = 1; i <= 8; i++) { neve(b); exige(Integer.bitCount(b.chamas()) == 8 - i, "bola " + i + " deixou " + Integer.bitCount(b.chamas())); }
		exige(b.caido(), "não caiu");
		CompoundTag n = b.saveWithoutId(new CompoundTag());
		exige(n.getInt("Chamas") == 0 && n.getInt("Fraco") > 0, "não salva a fraqueza");
		float antes = b.getHealth();
		b.invulnerableTime = 0;
		b.hurt(h.getLevel().damageSources().magic(), 10);
		exige(antes - b.getHealth() > 14, "caído não leva mais dano: " + (antes - b.getHealth()));
		h.runAfterDelay(80, () -> exige(b.caido() && b.onGround(), "não está no chão"));
		h.runAfterDelay(BlazeMutante.FRAQUEZA + 10, () -> { exige(b.chamas() == BlazeMutante.TODAS, "as chamas não voltaram"); h.succeed(); });
	}

	/** Só fere depois do aviso, e não muda nenhum bloco. */
	@GameTest(template = VAZIO, timeoutTicks = 400) public static void blazeGolpes(GameTestHelper h) {
		chao(h, Blocks.OAK_PLANKS);
		int antes = blocos(h);
		BlazeMutante b = blaze(h);
		var alvo = (LivingEntity) h.spawn(EntityType.IRON_GOLEM, new BlockPos(7, 2, 11));
		((net.minecraft.world.entity.Mob) alvo).setNoAi(true);
		b.setTarget(alvo);
		int[] aviso = {-1};
		boolean[] viu = new boolean[3], anelFeriu = {false};
		h.onEachTick(() -> {
			if (b.golpe() != BlazeMutante.NADA) viu[b.golpe()] = true;
			if (alvo.getLastDamageSource() != null && alvo.getLastDamageSource().getDirectEntity() instanceof AnelDeFogo) anelFeriu[0] = true;
			if (aviso[0] < 0 && b.golpe() != BlazeMutante.NADA) aviso[0] = b.tickCount;
			if (alvo.getHealth() < alvo.getMaxHealth()) exige(aviso[0] >= 0 && b.tickCount - aviso[0] >= BlazeMutante.SOCO_1 - 1, "feriu sem aviso");
		});
		h.runAfterDelay(380, () -> {
			exige(viu[BlazeMutante.SOCO] && viu[BlazeMutante.ANEL], "não usou os dois golpes");
			exige(anelFeriu[0], "o anel solto de perto não feriu");
			exige(alvo.getHealth() < alvo.getMaxHealth(), "nenhum golpe feriu");
			exige(blocos(h) == antes, "mudou blocos");
			h.succeed();
		});
	}

	@GameTest(template = VAZIO, timeoutTicks = 200) public static void blazeAnel(GameTestHelper h) {
		chao(h, Blocks.OAK_PLANKS);
		BlazeMutante b = (BlazeMutante) h.spawn(Especie.BLAZE.tipo.get(), new BlockPos(7, 2, 3));
		b.setNoAi(true);
		Zombie parado = (Zombie) h.spawn(EntityType.ZOMBIE, new BlockPos(7, 2, 10)), alto = (Zombie) h.spawn(EntityType.ZOMBIE, new BlockPos(7, 4, 7));
		for (Zombie z : List.of(parado, alto)) { z.setNoAi(true); z.setNoGravity(true); z.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.IRON_HELMET)); }
		alto.setPos(alto.getX(), em(h, 0, 3.1, 0).y, alto.getZ());
		AnelDeFogo.solta(b, parado);
		h.runAfterDelay(40, () -> {
			exige(parado.getHealth() < parado.getMaxHealth(), "o anel não feriu");
			exige(alto.getHealth() == alto.getMaxHealth(), "quem pulou por dentro se queimou");
			h.succeed();
		});
	}

	@GameTest(template = VAZIO) public static void blazeSaque(GameTestHelper h) {
		chao(h, Blocks.STONE);
		BlazeMutante b = blaze(h);
		b.hurt(h.getLevel().damageSources().playerAttack(jogador(h, 5, 2, 5)), 10000);
		exige(soma(h, RodaDeFogo.ITEM.get()) == 1 && soma(h, Items.BLAZE_ROD) >= 4, "saque errado");
		h.succeed();
	}

	// ---- Roda de Fogo ------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO) public static void rodaQueima(GameTestHelper h) {
		chao(h, Blocks.OAK_PLANKS);
		Player dono = jogador(h, 7.5, 2, 7.5);
		exige(!RodaDeFogo.abrir(dono), "abriu sem o item");
		ProvasPiglins.veste(dono, new ItemStack(RodaDeFogo.ITEM.get()), "back");
		Zombie z = (Zombie) h.spawn(EntityType.ZOMBIE, new BlockPos(9, 2, 7));
		Wolf lobo = (Wolf) h.spawn(EntityType.WOLF, new BlockPos(5, 2, 7));
		LivingEntity aldeao = (LivingEntity) h.spawn(EntityType.VILLAGER, new BlockPos(7, 2, 9)), amigo = strider(h);
		lobo.tame(dono);
		exige(RodaDeFogo.abrir(dono) && !RodaDeFogo.abrir(dono), "não abriu, ou abriu duas vezes");
		exige(RodaDeFogo.faltaFechar(dono) == 100 && RodaDeFogo.faltaEspera(dono) == 500, "tempos errados");
		RodaDeFogo.queima(dono, 100);
		exige(z.isOnFire() && z.getHealth() < z.getMaxHealth(), "não queimou o zumbi");
		for (LivingEntity e : List.of(dono, lobo, aldeao, amigo)) exige(!e.isOnFire() && e.getHealth() == e.getMaxHealth(), "queimou " + e);
		h.succeed();
	}

	/** Alcance de 6 blocos: fere a 5,5; não fere a 7, nem atrás de parede, nem em outro andar. */
	@GameTest(template = VAZIO) public static void rodaAlcance(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Player dono = jogador(h, 2.5, 2, 2.5);
		for (int x = 1; x <= 4; x++) for (int y = 2; y <= 5; y++) h.setBlock(x, y, 5, Blocks.STONE);
		Zombie perto = zumbi(h, 8, 2, 2.5), longe = zumbi(h, 9.5, 2, 2.5), parede = zumbi(h, 2.5, 2, 7), alto = zumbi(h, 5.5, 6, 2.5), degrau = zumbi(h, 5.5, 4, 4);
		exige(dono.hasLineOfSight(longe) && dono.hasLineOfSight(alto), "a prova precisa que os dois estejam à vista");
		RodaDeFogo.queima(dono, 100);
		for (Zombie z : List.of(perto, degrau)) exige(z.isOnFire() && z.getHealth() < z.getMaxHealth(), "não queimou em " + z.position().subtract(dono.position()));
		for (Zombie z : List.of(longe, parede, alto)) exige(!z.isOnFire() && z.getHealth() == z.getMaxHealth(), "queimou em " + z.position().subtract(dono.position()));
		h.succeed();
	}
	private static Zombie zumbi(GameTestHelper h, double x, double y, double z) {
		Zombie b = (Zombie) h.spawn(EntityType.ZOMBIE, BlockPos.containing(x, y, z));
		b.setNoAi(true);
		b.setNoGravity(true);
		b.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.IRON_HELMET));
		b.setPos(em(h, x, y, z));
		return b;
	}

	@GameTest(template = VAZIO, timeoutTicks = 100) public static void rodaDesviaFlecha(GameTestHelper h) {
		chao(h, Blocks.STONE);
		Player dono = jogador(h, 7.5, 2, 10.5);
		ProvasPiglins.veste(dono, new ItemStack(RodaDeFogo.ITEM.get()), "back");
		h.getLevel().addFreshEntity(dono);
		RodaDeFogo.abrir(dono);
		Vec3 de = em(h, 7.5, 3, 4.5);
		Arrow f = new Arrow(h.getLevel(), de.x, de.y, de.z);
		f.setDeltaMovement(0, .05, 1.5);
		h.getLevel().addFreshEntity(f);
		h.runAfterDelay(20, () -> {
			exige(dono.getHealth() == dono.getMaxHealth(), "a flecha acertou");
			exige(!f.isAlive() || f.getZ() < dono.getZ(), "a flecha atravessou");
			dono.discard();
			h.succeed();
		});
	}
}
