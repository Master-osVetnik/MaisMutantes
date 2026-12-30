package maismutantes;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.CombatRules;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.entity.projectile.WitherSkull;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.ForgeEventFactory;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Provas do Cubo de Magma, do Esqueleto Wither, do Núcleo e do Cajado num servidor de verdade. Só no desenvolvimento: não vão para o jar. */
@GameTestHolder(MaisMutantes.ID)
@PrefixGameTestTemplate(false)
public class ProvasCuboWither {
	private static final String VAZIO = "vazio", LOTE = "cubo_wither", LOTE_WITHER = "cubo_wither_evolucao";
	private static final BlockPos MEIO = new BlockPos(7, 2, 7);

	private static void exige(boolean ok, String erro) { if (!ok) throw new GameTestAssertException(erro); }
	private static void diz(String s) { System.out.println("PROVA " + s); }
	private static AABB arena(GameTestHelper h) { return new AABB(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(15, 12, 15))); }
	private static <T extends Entity> List<T> todos(GameTestHelper h, Class<T> c) { return h.getLevel().getEntitiesOfClass(c, arena(h).inflate(1)); }
	private static int soma(GameTestHelper h, Item i) { return todos(h, ItemEntity.class).stream().map(ItemEntity::getItem).filter(p -> p.is(i)).mapToInt(ItemStack::getCount).sum(); }
	/** Chão e muro de vidro, o bloco mais frágil, para notar qualquer estrago. */
	private static void sala(GameTestHelper h) {
		for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) {
			h.setBlock(x, 1, z, Blocks.GLASS);
			if (x == 0 || z == 0 || x == 14 || z == 14) for (int y = 2; y < 6; y++) h.setBlock(x, y, z, Blocks.GLASS);
		}
	}
	private static Map<BlockPos, BlockState> blocos(GameTestHelper h) {
		Map<BlockPos, BlockState> m = new HashMap<>();
		for (BlockPos p : BlockPos.betweenClosed(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(14, 11, 14)))) m.put(p.immutable(), h.getLevel().getBlockState(p));
		return m;
	}
	private static void intactos(GameTestHelper h, Map<BlockPos, BlockState> antes) { antes.forEach((p, b) -> exige(h.getLevel().getBlockState(p) == b, "mudou o bloco em " + p + ": " + b)); }

	/** Alvo que aguenta tudo e não sai do lugar, mas pisa no chão de verdade (sem IA, o jogo não o faria pisar). */
	private static Mob alvo(GameTestHelper h, BlockPos p) {
		Mob m = h.spawn(EntityType.COW, p);
		m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1000);
		m.setHealth(1000);
		m.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0);
		return m;
	}
	@SuppressWarnings("unchecked") private static <T extends Mutante> T bicho(GameTestHelper h, Especie e, BlockPos p) { return (T) h.spawn(e.tipo.get(), p); }
	private static void mata(GameTestHelper h, LivingEntity e) { e.invulnerableTime = 0; e.hurt(h.getLevel().damageSources().playerAttack(h.makeMockSurvivalPlayer()), 100000); }
	private static Entity salvaEVolta(GameTestHelper h, Entity e) {
		CompoundTag n = new CompoundTag();
		exige(e.save(n), "não salvou");
		e.remove(Entity.RemovalReason.UNLOADED_TO_CHUNK);
		Entity volta = EntityType.loadEntityRecursive(n, h.getLevel(), x -> x);
		exige(volta != null && h.getLevel().addFreshEntity(volta), "não voltou");
		return volta;
	}

	/**
	 * Todo dano ao alvo tem de vir de um golpe já avisado, e cada dano é julgado pela origem:
	 * do corpo do bicho, vale o golpe em curso; de uma caveira, o golpe em curso quando ela saiu, porque pode chegar depois de ele acabar;
	 * queda, fogo e efeito Wither são consequência, e só valem depois de um golpe avisado. Qualquer outra origem reprova.
	 */
	public static class Vigia {
		private final LutadorNether bicho;
		private final Mob alvo;
		/** Golpe -> aviso mínimo em ticks. */
		private final Map<Integer, Integer> doCorpo, dasCaveiras;
		private final Map<Entity, int[]> saidas = new HashMap<>();
		private final List<String> erros = new ArrayList<>();
		/** Golpe -> quantas vezes feriu. */
		final Map<Integer, Integer> feriu = new HashMap<>();
		private int golpe, tempo;
		private float vida, contado;

		private Vigia(GameTestHelper h, LutadorNether bicho, Mob alvo, int ticks, Map<Integer, Integer> doCorpo, Map<Integer, Integer> dasCaveiras) {
			this.bicho = bicho; this.alvo = alvo; this.doCorpo = doCorpo; this.dasCaveiras = dasCaveiras;
			vida = alvo.getHealth();
			MinecraftForge.EVENT_BUS.register(this);
			h.onEachTick(() -> {
				if (h.getTick() > ticks) { MinecraftForge.EVENT_BUS.unregister(this); return; }
				confere(h.getTick());
				if (!erros.isEmpty()) { MinecraftForge.EVENT_BUS.unregister(this); exige(false, String.join("; ", erros)); }
			});
		}

		/** Roda depois dos bichos: o que eles fizerem no próximo tick é julgado pelo relógio daqui. */
		private void confere(long tick) {
			if (bicho.golpe() != golpe) { golpe = bicho.golpe(); tempo = 0; } else tempo++;
			if (alvo.getHealth() < vida - contado - .01F) erros.add("perdeu " + (vida - alvo.getHealth()) + " de vida, mas só " + contado + " em danos conhecidos");
			vida = alvo.getHealth();
			contado = 0;
			if (tick % 40 == 0) { alvo.clearFire(); alvo.removeAllEffects(); }
			alvo.invulnerableTime = 0;
		}

		private void julga(int g, int t, Map<Integer, Integer> avisos, String quem) {
			Integer aviso = avisos.get(g);
			if (aviso == null || t < aviso) erros.add(quem + " feriu sem aviso: golpe " + g + ", tick " + t);
			else feriu.merge(g, 1, Integer::sum);
		}

		@SubscribeEvent public void saiu(EntityJoinLevelEvent e) { if (e.getEntity() instanceof Caveira c && c.getOwner() == bicho) saidas.put(c, new int[] {golpe, tempo}); }

		@SubscribeEvent(priority = EventPriority.LOWEST) public void dano(LivingDamageEvent e) {
			if (e.getEntity() != alvo) return;
			contado += e.getAmount();
			DamageSource f = e.getSource();
			Entity direto = f.getDirectEntity();
			int[] saida = saidas.get(direto);
			if (direto == bicho) julga(golpe, tempo, doCorpo, "o corpo");
			else if (saida != null) julga(saida[0], saida[1], dasCaveiras, "a caveira");
			else if (direto != null || !f.is(DamageTypes.FALL) && !f.is(DamageTypes.WITHER) && !f.is(DamageTypes.ON_FIRE)) erros.add("dano de origem inesperada: " + f + ", " + direto);
			else if (feriu.isEmpty()) erros.add("dano de " + f.getMsgId() + " antes de qualquer golpe avisado");
		}
	}

	// ---- cubo ----------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE, timeoutTicks = 700) public static void cuboLutaComAviso(GameTestHelper h) {
		sala(h);
		var antes = blocos(h);
		CuboMagmaMutante c = bicho(h, Especie.CUBO_DE_MAGMA, new BlockPos(4, 2, 7));
		Mob a = alvo(h, new BlockPos(11, 2, 7));
		c.setTarget(a);
		// O esmagão fere no tick em que o salto acaba: o aviso dele é o do pulo
		var vigia = new Vigia(h, c, a, 600, Map.of(CuboMagmaMutante.PULO, CuboMagmaMutante.DECOLA - 3, CuboMagmaMutante.SOCO, CuboMagmaMutante.BATE - 3), Map.of());
		h.runAfterDelay(610, () -> {
			diz("cubo: golpes que feriram " + vigia.feriu);
			exige(!vigia.feriu.isEmpty(), "não feriu");
			intactos(h, antes);
			h.succeed();
		});
	}

	@GameTest(template = VAZIO, batch = LOTE) public static void cuboSobTetoBaixo(GameTestHelper h) {
		for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.setBlock(x, 1, z, Blocks.NETHERRACK);
		CuboMagmaMutante c = bicho(h, Especie.CUBO_DE_MAGMA, new BlockPos(3, 2, 7));
		c.setNoAi(true);
		Vec3 ate = Vec3.atBottomCenterOf(h.absolutePos(new BlockPos(10, 2, 7)));
		double livre = c.alturaDoSalto(ate);
		// O corpo tem 4,7 blocos: com o teto no 5º bloco sobra 0,3; no 7º, sobram 2,3
		for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.setBlock(x, 9, z, Blocks.NETHERRACK);
		double meio = c.alturaDoSalto(ate);
		for (int x = 0; x < 15; x++) for (int z = 0; z < 15; z++) h.setBlock(x, 7, z, Blocks.NETHERRACK);
		double rente = c.alturaDoSalto(ate);
		diz("cubo: salto livre " + livre + ", teto a 7 blocos " + meio + ", teto a 5 blocos " + rente);
		exige(livre > 4, "salto livre: " + livre);
		exige(meio > .5 && meio < 2.3, "teto a 7 blocos: " + meio);
		exige(rente == -1, "pulou onde não cabe: " + rente);
		h.succeed();
	}

	private static List<CuboMagmaMutante> cubos(GameTestHelper h) { return todos(h, CuboMagmaMutante.class).stream().filter(LivingEntity::isAlive).toList(); }

	@GameTest(template = VAZIO, batch = LOTE, timeoutTicks = 200) public static void cuboDivideUmaVez(GameTestHelper h) {
		sala(h);
		CuboMagmaMutante c = bicho(h, Especie.CUBO_DE_MAGMA, MEIO);
		mata(h, c);
		exige(soma(h, ItensCuboWither.NUCLEO.get()) == 1, "o grande devia soltar um núcleo");
		h.runAfterDelay(45, () -> {
			var l = cubos(h);
			exige(l.size() == 4 && l.stream().allMatch(CuboMagmaMutante::pequeno), "menores: " + l.size());
			for (var m : l) { exige(m.getMaxHealth() == NumerosCuboWither.vidaMenor() && m.getBbHeight() < 2.4F, "tamanho ou vida errados"); exige(h.getLevel().noCollision(m), "nasceu na parede"); }
			int creme = soma(h, Items.MAGMA_CREAM);
			l.forEach(m -> mata(h, m));
			h.runAfterDelay(50, () -> {
				exige(cubos(h).isEmpty(), "dividiu de novo");
				exige(soma(h, ItensCuboWither.NUCLEO.get()) == 1 && soma(h, Items.MAGMA_CREAM) == creme, "os menores soltaram saque");
				h.succeed();
			});
		});
	}

	@GameTest(template = VAZIO, batch = LOTE, timeoutTicks = 200) public static void cuboDivideDepoisDeSalvar(GameTestHelper h) {
		sala(h);
		CuboMagmaMutante c = bicho(h, Especie.CUBO_DE_MAGMA, MEIO);
		mata(h, c);
		h.runAfterDelay(12, () -> {
			salvaEVolta(h, c);
			h.runAfterDelay(40, () -> {
				var l = cubos(h);
				exige(l.size() == 4, "menores: " + l.size());
				exige(soma(h, ItensCuboWither.NUCLEO.get()) == 1, "núcleos: " + soma(h, ItensCuboWither.NUCLEO.get()));
				CuboMagmaMutante v = (CuboMagmaMutante) salvaEVolta(h, l.get(0));
				exige(v.pequeno() && v.getBbHeight() < 2.4F, "o menor voltou grande");
				h.succeed();
			});
		});
	}

	// ---- esqueleto wither -------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE, timeoutTicks = 700) public static void esqueletoLutaComAviso(GameTestHelper h) {
		sala(h);
		var antes = blocos(h);
		EsqueletoWitherMutante e = bicho(h, Especie.ESQUELETO_WITHER, new BlockPos(2, 2, 7));
		Mob a = alvo(h, new BlockPos(12, 2, 7));
		e.setTarget(a);
		boolean[] viu = new boolean[3];
		int daCaveira = EsqueletoWitherMutante.AVISO_CAVEIRA - 3;
		var vigia = new Vigia(h, e, a, 500, Map.of(EsqueletoWitherMutante.BATIDA, EsqueletoWitherMutante.ACERTA - 3),
			Map.of(EsqueletoWitherMutante.CAVEIRAS, daCaveira, EsqueletoWitherMutante.RAJADA, daCaveira));
		h.onEachTick(() -> {
			viu[0] |= !todos(h, Caveira.class).isEmpty();
			viu[1] |= a.hasEffect(MobEffects.WITHER);
			viu[2] |= e.golpe() == EsqueletoWitherMutante.BATIDA;
		});
		h.runAfterDelay(510, () -> {
			diz("esqueleto: golpes que feriram " + vigia.feriu);
			exige(vigia.feriu.containsKey(EsqueletoWitherMutante.BATIDA) && vigia.feriu.containsKey(EsqueletoWitherMutante.CAVEIRAS), "só feriram os golpes " + vigia.feriu);
			exige(viu[0] && viu[1] && viu[2], "caveira " + viu[0] + ", efeito " + viu[1] + ", cajado " + viu[2]);
			exige(e.getHealth() == e.getMaxHealth(), "feriu-se");
			intactos(h, antes);
			h.succeed();
		});
	}

	private static void enfraquece(EsqueletoWitherMutante e) { e.setHealth(e.getMaxHealth() * .25F); }
	private static List<WitherBoss> withers(GameTestHelper h) { return todos(h, WitherBoss.class); }

	@GameTest(template = VAZIO, batch = LOTE_WITHER, timeoutTicks = 300) public static void esqueletoEvolui(GameTestHelper h) {
		sala(h);
		EsqueletoWitherMutante e = bicho(h, Especie.ESQUELETO_WITHER, MEIO);
		enfraquece(e);
		h.runAfterDelay(EsqueletoWitherMutante.EVOLUI - 15, () -> exige(e.isAlive() && e.evoluindo() && withers(h).isEmpty(), "não deu o tempo do aviso"));
		h.runAfterDelay(EsqueletoWitherMutante.EVOLUI + 10, () -> {
			var l = withers(h);
			int cajados = soma(h, ItensCuboWither.CAJADO.get()), ossos = soma(h, Items.BONE);
			boolean marcado = l.size() == 1 && WitherDaEvolucao.marcado(l.get(0)) && l.get(0).getInvulnerableTicks() > 150;
			boolean barrado = l.size() == 1 && !ForgeEventFactory.getMobGriefingEvent(h.getLevel(), l.get(0));
			l.forEach(Entity::discard);
			exige(e.isRemoved() && marcado, "Withers: " + l.size());
			exige(barrado, "o Wither da evolução pode quebrar blocos");
			exige(cajados == 1 && ossos == 0, "cajados " + cajados + ", ossos " + ossos);
			h.succeed();
		});
	}

	@GameTest(template = VAZIO, batch = LOTE_WITHER, timeoutTicks = 300) public static void esqueletoMortoNaoEvolui(GameTestHelper h) {
		sala(h);
		EsqueletoWitherMutante e = bicho(h, Especie.ESQUELETO_WITHER, MEIO);
		enfraquece(e);
		h.runAfterDelay(100, () -> { exige(e.evoluindo(), "não começou a evoluir"); mata(h, e); });
		h.runAfterDelay(200, () -> {
			int n = withers(h).size();
			withers(h).forEach(Entity::discard);
			exige(n == 0, "virou Wither depois de morto");
			exige(soma(h, ItensCuboWither.CAJADO.get()) == 1, "cajados: " + soma(h, ItensCuboWither.CAJADO.get()));
			h.succeed();
		});
	}

	@GameTest(template = VAZIO, batch = LOTE_WITHER, timeoutTicks = 300) public static void esqueletoContinuaDepoisDeSalvar(GameTestHelper h) {
		sala(h);
		EsqueletoWitherMutante e = bicho(h, Especie.ESQUELETO_WITHER, MEIO);
		enfraquece(e);
		h.runAfterDelay(80, () -> {
			EsqueletoWitherMutante v = (EsqueletoWitherMutante) salvaEVolta(h, e);
			exige(v.evoluindo() && v.tempoEvolucao(0) > 60, "recomeçou do zero: " + v.tempoEvolucao(0));
		});
		h.runAfterDelay(200, () -> {
			int n = withers(h).size();
			withers(h).forEach(Entity::discard);
			exige(n == 1 && soma(h, ItensCuboWither.CAJADO.get()) == 1, "Withers " + n + ", cajados " + soma(h, ItensCuboWither.CAJADO.get()));
			h.succeed();
		});
	}

	/** O da evolução termina de crescer, apanha e atira sem quebrar vidro. O invocado continua como no jogo (só perguntado, para não estragar as provas vizinhas). */
	@GameTest(template = VAZIO, batch = LOTE_WITHER, timeoutTicks = 200) public static void witherDaEvolucaoNaoQuebra(GameTestHelper h) {
		sala(h);
		var antes = blocos(h);
		WitherBoss comum = EntityType.WITHER.create(h.getLevel());
		exige(ForgeEventFactory.getMobGriefingEvent(h.getLevel(), comum), "mexeu no Wither invocado, ou a regra mobGriefing está desligada");
		WitherBoss w = EntityType.WITHER.create(h.getLevel());
		w.moveTo(Vec3.atBottomCenterOf(h.absolutePos(MEIO)));
		WitherDaEvolucao.marca(w);
		w.setInvulnerableTicks(5);
		h.getLevel().addFreshEntity(w);
		h.runAfterDelay(10, () -> {
			w.setNoAi(true);
			WitherSkull c = new WitherSkull(h.getLevel(), w, 0, -1, 0);
			c.setPos(w.getX() + 3, w.getY() + 3, w.getZ());
			c.setDangerous(true);
			h.getLevel().addFreshEntity(c);
			exige(WitherDaEvolucao.marcado(c), "a caveira não levou a marca");
			w.setNoAi(false);
			w.hurt(h.getLevel().damageSources().magic(), 1);
		});
		h.runAfterDelay(70, () -> { w.discard(); todos(h, WitherSkull.class).forEach(Entity::discard); intactos(h, antes); h.succeed(); });
	}

	// ---- cajado ------------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE, timeoutTicks = 120) public static void cajado(GameTestHelper h) {
		sala(h);
		var antes = blocos(h);
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(Vec3.atBottomCenterOf(h.absolutePos(new BlockPos(2, 2, 7))));
		Mob aldeao = h.spawn(EntityType.VILLAGER, new BlockPos(5, 2, 7)), porco = h.spawn(EntityType.PIG, new BlockPos(10, 2, 7));
		aldeao.setNoAi(true);
		porco.setNoAi(true);
		Vec3 d = porco.getBoundingBox().getCenter().subtract(j.getEyePosition());
		j.setYRot((float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90);
		j.setXRot((float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance())));
		ItemStack p = new ItemStack(ItensCuboWither.CAJADO.get());
		j.setItemInHand(InteractionHand.OFF_HAND, p);
		p.use(h.getLevel(), j, InteractionHand.OFF_HAND);
		exige(todos(h, Caveira.class).size() == 1 && j.getCooldowns().isOnCooldown(p.getItem()) && p.getDamageValue() == 1, "não atirou, ou sem espera ou desgaste");
		h.runAfterDelay(60, () -> {
			exige(porco.getHealth() < porco.getMaxHealth() || !porco.isAlive(), "não feriu o porco");
			exige(aldeao.getHealth() == aldeao.getMaxHealth(), "feriu o aldeão");
			// À queima-roupa, no chão: nem o dono nem o vidro sofrem
			j.setXRot(90);
			p.use(h.getLevel(), j, InteractionHand.OFF_HAND);
		});
		h.runAfterDelay(90, () -> { exige(j.getHealth() == j.getMaxHealth() && !j.hasEffect(MobEffects.WITHER), "feriu o dono"); intactos(h, antes); h.succeed(); });
	}

	/** Até a metade da vida o Wither tem o escudo que barra flechas: a caveira do Cajado passa e fere o triplo. Acima dela, o dano normal; nascendo, nada. */
	@GameTest(template = VAZIO, batch = "cajado_wither", timeoutTicks = 400) public static void cajadoContraWither(GameTestHelper h) {
		sala(h);
		var antes = blocos(h);
		WitherBoss w = h.spawn(EntityType.WITHER, new BlockPos(10, 2, 7));
		w.setNoAi(true);      // também não recupera vida nem termina de nascer
		Player j = h.makeMockSurvivalPlayer();
		j.setPos(Vec3.atBottomCenterOf(h.absolutePos(new BlockPos(2, 2, 7))));
		Vec3 d = w.getBoundingBox().getCenter().subtract(j.getEyePosition());
		j.setYRot((float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90);
		j.setXRot((float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance())));
		ItemStack p = new ItemStack(ItensCuboWither.CAJADO.get());
		j.setItemInHand(InteractionHand.MAIN_HAND, p);
		Runnable cajado = () -> p.use(h.getLevel(), j, InteractionHand.MAIN_HAND);
		Runnable flecha = () -> {
			Arrow f = new Arrow(h.getLevel(), j);
			f.setPos(w.getX() - 4, w.getY() + 1.7, w.getZ());
			f.shoot(1, 0, 0, 2, 0);
			h.getLevel().addFreshEntity(f);
		};
		Vec3 meio = w.getBoundingBox().getCenter();
		Runnable semDono = () -> h.getLevel().addFreshEntity(new Caveira(h.getLevel(), null, meio.add(-4, 0, 0), new Vec3(1, 0, 0), (float) NumerosCuboWither.danoCajado()));
		// Cai no chão ao lado dele: só o estouro o alcança
		Runnable aoLado = () -> h.getLevel().addFreshEntity(new Caveira(h.getLevel(), j, w.position().add(-1.3, 1.5, 0), new Vec3(0, -1, 0), (float) NumerosCuboWither.danoCajado()));
		float cheia = w.getMaxHealth(), dano = (float) NumerosCuboWither.danoCajado(), triplo = (float) (dano * NumerosCuboWither.cajadoNoEscudo());
		exige(triplo == dano * 3, "a prova espera a configuração de fábrica");
		tiro(h, w, 0, "cajado acima da metade", cheia * .55F, 0, cajado, dano);
		tiro(h, w, 1, "flecha acima da metade", cheia * .55F, 0, flecha, -1);
		tiro(h, w, 2, "cajado no escudo", cheia * .45F, 0, cajado, triplo);
		tiro(h, w, 3, "flecha no escudo", cheia * .45F, 0, flecha, 0);
		tiro(h, w, 4, "caveira sem jogador no escudo", cheia * .45F, 0, semDono, dano);
		tiro(h, w, 5, "estouro ao lado no escudo", cheia * .45F, 0, aoLado, dano * .5F);
		tiro(h, w, 6, "cajado no nascimento", cheia * .45F, 100, cajado, 0);
		h.runAfterDelay(7 * 40 + 5, () -> { w.discard(); intactos(h, antes); h.succeed(); });
	}
	/** Um tiro a cada 40 ticks. O dano esperado é antes da armadura dele; -1: qualquer dano. */
	private static void tiro(GameTestHelper h, WitherBoss w, int vez, String nome, float vida, int nascendo, Runnable atira, float esperado) {
		h.runAfterDelay(vez * 40 + 1, () -> {
			w.setHealth(vida);
			w.setInvulnerableTicks(nascendo);
			w.invulnerableTime = 0;
			atira.run();
		});
		h.runAfterDelay(vez * 40 + 38, () -> {
			todos(h, Arrow.class).forEach(Entity::discard);
			float perdeu = vida - w.getHealth(), certo = esperado <= 0 ? 0 : CombatRules.getDamageAfterAbsorb(esperado, w.getArmorValue(), (float) w.getAttributeValue(Attributes.ARMOR_TOUGHNESS));
			diz("wither, " + nome + ": perdeu " + perdeu);
			exige(todos(h, Caveira.class).isEmpty(), nome + ": a caveira não chegou");
			exige(esperado < 0 ? perdeu > 0 : Math.abs(perdeu - certo) < .02F, nome + ": perdeu " + perdeu + ", esperado " + certo);
			exige(!w.hasEffect(MobEffects.WITHER), nome + ": pegou o efeito Wither");
		});
	}

	// ---- núcleo ------------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE) public static void nucleo(GameTestHelper h) {
		var fontes = h.getLevel().damageSources();
		Player sem = h.makeMockSurvivalPlayer(), j = h.makeMockSurvivalPlayer();
		sem.hurt(fontes.lava(), 4);
		exige(sem.getHealth() < sem.getMaxHealth(), "sem o núcleo devia queimar");
		ProvasPiglins.veste(j, new ItemStack(ItensCuboWither.NUCLEO.get()), "belt");
		j.hurt(fontes.hotFloor(), 1);
		exige(!j.hasEffect(MobEffects.FIRE_RESISTANCE), "gastou no bloco de magma");
		j.setHealth(j.getMaxHealth());
		j.invulnerableTime = 0;
		j.setSecondsOnFire(5);
		j.hurt(fontes.lava(), 4);
		var e = j.getEffect(MobEffects.FIRE_RESISTANCE);
		exige(j.getHealth() == j.getMaxHealth() && e != null && e.getDuration() == NumerosCuboWither.duraNucleo() * 20 && !j.isOnFire(), "não ligou");
		exige(NucleoDeMagma.falta(j) == NumerosCuboWither.esperaNucleo() * 20L && j.getCooldowns().isOnCooldown(ItensCuboWither.NUCLEO.get()), "espera errada");
		j.removeAllEffects();
		j.invulnerableTime = 0;
		j.hurt(fontes.lava(), 4);
		exige(j.getHealth() < j.getMaxHealth() && !j.hasEffect(MobEffects.FIRE_RESISTANCE), "ligou de novo antes da espera");
		h.succeed();
	}

	// ---- de onde vêm ---------------------------------------------------------------------------------------------------------
	@GameTest(template = VAZIO, batch = LOTE, timeoutTicks = 120) public static void mutagenicoNosDois(GameTestHelper h) {
		sala(h);
		Mob cubo = h.spawn(EntityType.MAGMA_CUBE, new BlockPos(4, 2, 7)), esqueleto = h.spawn(EntityType.WITHER_SKELETON, new BlockPos(11, 2, 7));
		cubo.setNoAi(true);
		esqueleto.setNoAi(true);
		exige(Mutacao.comecar(cubo) && Mutacao.comecar(esqueleto), "não começou");
		h.runAfterDelay(60, () -> {
			exige(cubos(h).size() == 1 && !cubos(h).get(0).pequeno() && todos(h, EsqueletoWitherMutante.class).size() == 1, "não viraram");
			for (Mutante m : todos(h, Mutante.class)) exige(m.getMaxHealth() == Numeros.vida(m.especie()), "vida fora da configuração");
			h.succeed();
		});
	}
}
