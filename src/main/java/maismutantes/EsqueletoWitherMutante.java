package maismutantes;

import java.util.EnumSet;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.AbstractSkeleton;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraftforge.event.ForgeEventFactory;

/**
 * Esqueleto Wither Mutante: caveiras de longe; de perto, bate no chão com o pé do cajado e solta uma onda curta com efeito Wither.
 * Com 30% da vida a terceira cabeça começa a nascer e, 8 segundos depois, ele vira o Wither. Até o último instante pode ser morto,
 * e aí não há Wither. Tempos em ticks.
 */
public class EsqueletoWitherMutante extends LutadorNether {
	private static final EntityDataAccessor<Integer> EVOLUCAO = SynchedEntityData.defineId(EsqueletoWitherMutante.class, EntityDataSerializers.INT);
	/** RAJADA: três caveiras em vez de duas, com menos da metade da vida. */
	public static final int CAVEIRAS = 1, RAJADA = 2, BATIDA = 3;
	public static final int AVISO_CAVEIRA = 20, ENTRE_CAVEIRAS = 12, FIM_CAVEIRAS = AVISO_CAVEIRA + 2 * ENTRE_CAVEIRAS, FIM_RAJADA = AVISO_CAVEIRA + 3 * ENTRE_CAVEIRAS, ACERTA = 18, FIM_BATIDA = 35;
	public static final int EVOLUI = 160, NASCE_CABECA = 132;
	static final double RAIO_BATIDA = 3;
	private static final int NAO = -1, DESISTIU = -2;
	/** A conta do servidor, salva com ele. */
	private int evolucao = NAO;
	private int inicioEvolucao;

	public EsqueletoWitherMutante(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(EVOLUCAO, NAO); }
	public boolean evoluindo() { return entityData.get(EVOLUCAO) >= 0; }
	/** Quanto já andou a evolução, para o desenho. O servidor confirma o número a cada meio segundo. */
	public float tempoEvolucao(float parcial) { return evoluindo() ? Math.min(EVOLUI, entityData.get(EVOLUCAO) + tickCount - inicioEvolucao + parcial) : 0; }
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (EVOLUCAO.equals(dado)) inicioEvolucao = tickCount;
	}

	@Override public void addAdditionalSaveData(CompoundTag n) { super.addAdditionalSaveData(n); n.putInt("Evolucao", evolucao); }
	@Override public void readAdditionalSaveData(CompoundTag n) {
		super.readAdditionalSaveData(n);
		evolucao = n.contains("Evolucao") ? n.getInt("Evolucao") : NAO;
		entityData.set(EVOLUCAO, evolucao);
	}

	@Override boolean parente(LivingEntity e) { return e instanceof AbstractSkeleton || e instanceof WitherBoss; }
	@Override public MobType getMobType() { return MobType.UNDEAD; }
	@Override public boolean canBeAffected(MobEffectInstance e) { return e.getEffect() != MobEffects.WITHER && super.canBeAffected(e); }

	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new Evolui());
		goalSelector.addGoal(1, new FloatGoal(this));
		goalSelector.addGoal(2, new Luta());
		goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, .7));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 12));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}

	// ---- luta ------------------------------------------------------------------------------------------------------
	/** De onde sai a caveira: a mão esquerda, erguida para a frente. */
	private Vec3 mao() { double a = yBodyRot * Mth.DEG_TO_RAD; return position().add(Math.cos(a) * .6, 1.45, Math.sin(a) * .6).add(frente().scale(.8)); }

	private void lanca(LivingEntity alvo) {
		Vec3 de = mao();
		if (!semParede(getEyePosition(), de)) de = getEyePosition();        // a mão atravessou uma parede
		level().addFreshEntity(new Caveira(level(), this, de, alvo.getBoundingBox().getCenter().subtract(de), (float) danoNormal() * .7F));
		Poderes.som(this, SoundEvents.WITHER_SHOOT, 1.4F, .8F);
	}

	/** Onde o pé do cajado toca o chão. */
	private Vec3 pancada() { return position().add(frente().scale(1.1)); }
	private void anel(ParticleOptions p, double raio, int n) { for (int i = 0; i < n; i++) { double a = i * Mth.TWO_PI / n; Poderes.particulas(this, p, noChao(pancada().add(Math.sin(a) * raio, 0, Math.cos(a) * raio)), 1, 0, 0); } }

	/** A onda curta em volta do cajado. */
	private void bate() {
		Vec3 p = pancada();
		for (LivingEntity e : vitimas(p, RAIO_BATIDA)) {
			if (Math.abs(e.getY() - getY()) > 2 || !semParede(getEyePosition(), e) || !fere(e, 1)) continue;
			e.addEffect(new MobEffectInstance(MobEffects.WITHER, 120, 1), this);
			Poderes.empurra(e, fora(e).scale(.7), .35);
		}
		anel(ParticleTypes.LARGE_SMOKE, RAIO_BATIDA * .5, 12);
		anel(ParticleTypes.SOUL_FIRE_FLAME, RAIO_BATIDA, 24);
		Poderes.particulas(this, ParticleTypes.SOUL, p.add(0, .3, 0), 14, .7, .04);
		Poderes.som(this, SoundEvents.GENERIC_EXPLODE, .7F, 1.1F);
		Poderes.som(this, SoundEvents.BONE_BLOCK_BREAK, 2, .5F);
	}

	private class Luta extends Goal {
		private int t, espera, caminho, proximaCaveira;
		private LivingEntity alvo;

		Luta() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
		@Override public boolean canUse() { alvo = getTarget(); return !evoluindo() && alvo != null && alvo.isAlive(); }
		@Override public boolean canContinueToUse() { return !evoluindo() && (golpe() != NENHUM || canUse()); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public void start() { espera = 10; caminho = 0; }
		@Override public void stop() { golpe(NENHUM); getNavigation().stop(); }

		@Override public void tick() {
			if (golpe() == NENHUM) { persegue(); return; }
			t++;
			getNavigation().stop();
			if (golpe() == BATIDA) {
				if (t < ACERTA - 6) { getLookControl().setLookAt(alvo, 30, 30); encara(alvo.position(), 12); }
				if (t < ACERTA && t % 4 == 0) { anel(ParticleTypes.SMOKE, RAIO_BATIDA, 20); Poderes.particulas(EsqueletoWitherMutante.this, ParticleTypes.SOUL_FIRE_FLAME, position().add(0, getBbHeight() + .5, 0), 5, .25, .02); }
				if (t == ACERTA) bate();
				if (t >= FIM_BATIDA) termina();
				return;
			}
			getLookControl().setLookAt(alvo, 30, 30);
			encara(alvo.position(), 14);
			if (t < AVISO_CAVEIRA && t % 2 == 0) Poderes.particulas(EsqueletoWitherMutante.this, t % 4 == 0 ? ParticleTypes.SMOKE : ParticleTypes.SOUL_FIRE_FLAME, mao(), 3, .12, .01);
			int fim = golpe() == RAJADA ? FIM_RAJADA : FIM_CAVEIRAS, n = t - AVISO_CAVEIRA;
			if (n >= 0 && n % ENTRE_CAVEIRAS == 0 && t < fim && alvo.isAlive()) lanca(alvo);
			if (t >= fim) { proximaCaveira = tickCount + (furioso() ? 45 : 80); termina(); }
		}
		private void termina() { golpe(NENHUM); caminho = 0; espera = furioso() ? 8 : 16; }
		private void comeca(int g) {
			t = 0;
			getNavigation().stop();
			golpe(g);
			playSound(g == BATIDA ? SoundEvents.WITHER_SKELETON_HURT : SoundEvents.WITHER_AMBIENT, g == BATIDA ? 2 : 1, g == BATIDA ? .5F : 1.3F);
		}
		private void persegue() {
			if (!canUse()) return;
			getLookControl().setLookAt(alvo, 30, 30);
			if (caminho-- <= 0) { caminho = 6; getNavigation().moveTo(alvo, 1.15); }
			if (espera-- > 0 || !getSensing().hasLineOfSight(alvo)) return;
			double d = Math.sqrt(distanceToSqr(alvo)) - getBbWidth() / 2 - alvo.getBbWidth() / 2;
			if (d < 2) comeca(BATIDA);
			else if (d > 4 && d < 22 && tickCount >= proximaCaveira) comeca(furioso() ? RAJADA : CAVEIRAS);
		}
	}

	// ---- evolução ----------------------------------------------------------------------------------------------------
	/** Enquanto evolui, fica parado: nenhuma outra tarefa o move. A conta do tempo é de aiStep. */
	private class Evolui extends Goal {
		Evolui() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean canUse() { return evoluindo(); }
		@Override public boolean isInterruptable() { return false; }
		@Override public void start() { getNavigation().stop(); }
	}

	private void evolucao(int t) { evolucao = t; entityData.set(EVOLUCAO, t); }

	@Override public void aiStep() {
		super.aiStep();
		if (!(level() instanceof ServerLevel s) || !isAlive() || isNoAi()) return;
		boolean pode = NumerosCuboWither.evolui() && s.getDifficulty() != Difficulty.PEACEFUL;      // no pacífico o Wither sumiria ao nascer
		if (evolucao == NAO && pode && getHealth() <= getMaxHealth() * .3F) {
			evolucao(0);
			Component aviso = Component.translatable("entity.maismutantes.esqueleto_wither_mutante.evolui").withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD);
			for (Player j : s.players()) if (j.distanceToSqr(this) < 40 * 40) j.displayClientMessage(aviso, true);
		}
		if (evolucao < 0) return;
		if (!pode) { evolucao(NAO); return; }
		evolucao++;
		if (evolucao % 10 == 0) entityData.set(EVOLUCAO, evolucao);
		avisaEvolucao(evolucao);
		if (evolucao >= EVOLUI) vira(s);
	}

	/** Coluna de fumaça e fogo azul que cresce, visível de longe; um anel que se fecha; e um coração cada vez mais rápido. */
	private void avisaEvolucao(int t) {
		double parte = t / (double) EVOLUI, r = 4.5 - 3.8 * parte;
		if (t % 2 == 0) for (int i = 0; i < 4; i++) Poderes.particulas(this, i % 2 == 0 ? ParticleTypes.LARGE_SMOKE : ParticleTypes.SOUL_FIRE_FLAME, position().add(0, random.nextDouble() * (2 + 8 * parte), 0), 1, .25, .01);
		if (t % 4 == 0) for (int i = 0; i < 16; i++) { double a = i * Mth.TWO_PI / 16 + t * .05; Poderes.particulas(this, ParticleTypes.SOUL_FIRE_FLAME, position().add(Math.sin(a) * r, .2, Math.cos(a) * r), 1, 0, 0); }
		if (t % (parte < .4 ? 20 : parte < .75 ? 12 : 7) == 1) Poderes.som(this, SoundEvents.WARDEN_HEARTBEAT, 3, .7F + (float) parte * .6F);
		if (t == 1 || t == 70) Poderes.som(this, SoundEvents.WITHER_AMBIENT, 3, .6F);
		if (t == NASCE_CABECA) { Poderes.som(this, SoundEvents.WITHER_HURT, 3, .6F); Poderes.particulas(this, ParticleTypes.SOUL, position().add(0, 1.8, 0), 40, .5, .1); }
	}

	/** Vira o Wither. O Cajado cai aqui; como ele não morre, o saque da morte não acontece. */
	private void vira(ServerLevel s) {
		WitherBoss w = EntityType.WITHER.create(s);
		if (w != null) {
			w.moveTo(getX(), getY(), getZ(), getYRot(), 0);
			w.setYBodyRot(yBodyRot);
			if (!s.noCollision(w)) {        // é mais alto que o esqueleto, e este não quebra blocos para se soltar
				double l = w.getBbWidth(), a = w.getBbHeight();
				Vec3 meio = position().add(0, getBbHeight() / 2, 0);
				s.findFreePosition(w, Shapes.create(AABB.ofSize(meio, 7, 7, 7)), meio, l, a, l).ifPresent(p -> w.setPos(p.x, p.y - a / 2, p.z));
			}
			WitherDaEvolucao.marca(w);
			w.makeInvulnerable();           // cresce por 11 segundos antes de lutar, como o invocado
			if (hasCustomName()) w.setCustomName(getCustomName());
			w.setSilent(isSilent());
		}
		if (w == null || !s.addFreshEntity(w)) { evolucao(DESISTIU); return; }      // outro mod impediu: ele continua como está
		if (getTarget() != null) w.setTarget(getTarget());
		if (s.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) {
			ItemEntity i = spawnAtLocation(new ItemStack(ItensCuboWither.CAJADO.get()));
			if (i != null) i.setInvulnerable(true);      // o Wither explode ao terminar de crescer, e a explosão apagaria o item
		}
		Poderes.som(this, SoundEvents.WITHER_SPAWN, 3, 1);
		Poderes.particulas(this, ParticleTypes.EXPLOSION, position().add(0, 1.2, 0), 6, .8, 0);
		Poderes.particulas(this, ParticleTypes.FLASH, position().add(0, 1.2, 0), 1, 0, 0);
		ForgeEventFactory.onLivingConvert(this, w);
		discard();
	}

	@Override protected void dropCustomDeathLoot(DamageSource fonte, int saque, boolean porJogador) {
		super.dropCustomDeathLoot(fonte, saque, porJogador);
		if (porJogador) spawnAtLocation(new ItemStack(ItensCuboWither.CAJADO.get()));
	}
}
