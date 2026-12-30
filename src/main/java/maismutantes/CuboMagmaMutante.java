package maismutantes;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.MagmaCube;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.loot.BuiltInLootTables;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import org.joml.Vector3f;

/**
 * Cubo de Magma Mutante: pula e esmaga, soca o chão em onda e, ao morrer, divide-se em 4 menores, que são ele mesmo na metade do tamanho
 * (assim guardam os punhos e os golpes, e nunca se dividem de novo como faria o cubo do jogo). Tempos em ticks, iguais aos da animação.
 */
public class CuboMagmaMutante extends LutadorNether {
	private static final EntityDataAccessor<Boolean> PEQUENO = SynchedEntityData.defineId(CuboMagmaMutante.class, EntityDataSerializers.BOOLEAN);
	public static final int PULO = 1, ESMAGA = 2, SOCO = 3, NASCE = 4;
	/** Aviso do pulo, fim da pancada, aviso e fim do soco, divisão e nascimento. */
	public static final int DECOLA = 17, FIM_ESMAGA = 16, BATE = 20, FIM_SOCO = 42, DIVIDE = 30, FIM_NASCE = 20;
	/** Quando escolhe onde vai cair: daí até a queda dá para sair do círculo. */
	static final int TRAVA = 10;
	/** Ticks que a onda leva para andar 1 bloco. */
	static final double ONDA = 2.4;
	private static final ParticleOptions BRASA = new DustParticleOptions(new Vector3f(1, .42F, .05F), 2);

	private record Salto(double impulso, int ticks, Vec3 ate) { }

	public CuboMagmaMutante(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); setMaxUpStep(1.6F); }

	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(PEQUENO, false); }
	public boolean pequeno() { return entityData.get(PEQUENO); }
	void pequeno(boolean p) { entityData.set(PEQUENO, p); xpReward = p ? 4 : 30; setMaxUpStep(p ? 1.1F : 1.6F); refreshDimensions(); }
	private double tamanho() { return pequeno() ? .5 : 1; }

	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (PEQUENO.equals(dado)) refreshDimensions();
	}
	@Override public EntityDimensions getDimensions(Pose p) { return super.getDimensions(p).scale((float) tamanho()); }
	@Override protected float getStandingEyeHeight(Pose p, EntityDimensions d) { return d.height * .8F; }
	/** Os punhos passam muito do corpo: sem isto ele sumiria no canto da tela. */
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(2.6 * tamanho()); }

	@Override public void addAdditionalSaveData(CompoundTag n) { super.addAdditionalSaveData(n); n.putBoolean("Pequeno", pequeno()); }
	@Override public void readAdditionalSaveData(CompoundTag n) { pequeno(n.getBoolean("Pequeno")); super.readAdditionalSaveData(n); }

	@Override double vidaCheia() { return pequeno() ? NumerosCuboWither.vidaMenor() : super.vidaCheia(); }
	@Override double danoNormal() { return pequeno() ? NumerosCuboWither.danoMenor() : super.danoNormal(); }
	@Override boolean parente(LivingEntity e) { return e instanceof MagmaCube; }
	@Override public float getVoicePitch() { return super.getVoicePitch() * (pequeno() ? 1.5F : 1); }

	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new FloatGoal(this));
		goalSelector.addGoal(2, new Luta());
		goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, .7));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 12));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}

	// ---- pulo ------------------------------------------------------------------------------------------------------
	/** O salto mais alto que cabe sob o teto até o ponto pedido (ou até parte do caminho); null se nenhum couber. */
	private Salto planeja(Vec3 alvo) {
		Vec3 d = alvo.subtract(position()), rumo = d.multiply(1, 0, 1).normalize();
		double longe = d.horizontalDistance(), alcance = pequeno() ? 8 : 12;
		for (double parte : new double[] {1, .6}) {
			double dy = parte == 1 && longe <= alcance ? Mth.clamp(d.y, -6, 4) : 0;
			Vec3 ate = position().add(rumo.scale(Math.min(longe, alcance) * parte)).add(0, dy, 0);
			if (!temChao(ate)) continue;
			for (double i : Arco.IMPULSOS) {
				int n = Arco.ticks(i, dy);
				if (n >= 4 && livre(ate, i, n, dy)) return new Salto(i, n, ate);
			}
		}
		return null;
	}
	/** Prova do teto baixo, para os GameTests: a altura do salto escolhido até ali, ou -1 se nenhum couber. */
	double alturaDoSalto(Vec3 alvo) { Salto s = planeja(alvo); return s == null ? -1 : Arco.altura(s.impulso, Arco.topo(s.impulso)); }

	/** O corpo inteiro passa por toda a curva sem encostar em nada; só no fim da queda pode tocar o chão. */
	private boolean livre(Vec3 ate, double impulso, int n, double dy) {
		Vec3 d = ate.subtract(position());
		AABB corpo = getBoundingBox().deflate(.02);
		int topo = Arco.topo(impulso);
		for (int k = 1; k <= n; k++) {
			double y = Arco.altura(impulso, k);
			if (!level().noCollision(this, corpo.move(d.x * k / n, y, d.z * k / n))) return k > topo && y <= dy + 1.3;
		}
		return true;
	}
	/** Nunca pula para o vazio. Lava serve: ele não se queima. */
	private boolean temChao(Vec3 p) {
		BlockPos b = BlockPos.containing(p.x, p.y + .5, p.z);
		for (int i = 0; i < 7; i++) { var s = level().getBlockState(b.below(i)); if (s.blocksMotion() || s.getFluidState().is(FluidTags.LAVA)) return true; }
		return false;
	}

	private double raioEsmaga() { return 4.4 * tamanho(); }
	/** Círculo de brasas: quem está dentro vai ser atingido. */
	private void circulo(Vec3 c) {
		double r = raioEsmaga();
		int n = pequeno() ? 12 : 26;
		for (int i = 0; i < n; i++) { double a = i * Mth.TWO_PI / n; Poderes.particulas(this, BRASA, noChao(c.add(Math.sin(a) * r, 0, Math.cos(a) * r)), 1, 0, 0); }
	}

	private void esmaga() {
		double r = raioEsmaga();
		Vec3 centro = position().add(0, .5, 0);
		for (LivingEntity e : vitimas(position(), r)) {
			if (Math.abs(e.getY() - getY()) > 2.5 || !semParede(centro, e) || !fere(e, 1.3)) continue;
			e.setSecondsOnFire(3);
			Poderes.empurra(e, fora(e).scale(.9), .55);
		}
		circulo(position());
		Poderes.particulas(this, ParticleTypes.LAVA, position().add(0, .3, 0), pequeno() ? 8 : 30, r * .4, 0);
		Poderes.particulas(this, ParticleTypes.LARGE_SMOKE, position().add(0, .2, 0), pequeno() ? 8 : 30, r * .4, .05);
		Poderes.som(this, SoundEvents.GENERIC_EXPLODE, pequeno() ? .5F : 1.3F, pequeno() ? 1.1F : .6F);
		Poderes.som(this, SoundEvents.MAGMA_CUBE_SQUISH, pequeno() ? 1 : 3, pequeno() ? .8F : .4F);
	}

	/** A onda no tick t do soco. Corre pelo chão, então quem pular na hora certa escapa. Cada um só é atingido uma vez. */
	private void onda(int t, Set<Integer> atingidos) {
		double r = getBbWidth() / 2 + (t - BATE) / ONDA;
		for (LivingEntity e : vitimas(position(), r + 1)) {
			double d = e.position().subtract(position()).horizontalDistance() - e.getBbWidth() / 2;
			if (d > r || d < r - 1.5 || !e.onGround() || Math.abs(e.getY() - getY()) > 2.5 || atingidos.contains(e.getId()) || !semParede(position().add(0, 1, 0), e)) continue;
			atingidos.add(e.getId());
			if (fere(e, .8)) Poderes.empurra(e, fora(e).scale(.45), .6);
		}
		if (t % 2 != 0) return;
		int n = (int) (8 + r * 4);
		for (int i = 0; i < n; i++) {
			double a = i * Mth.TWO_PI / n;
			Poderes.particulas(this, i % 3 == 0 ? ParticleTypes.LAVA : BRASA, noChao(position().add(Math.sin(a) * r, 0, Math.cos(a) * r)).add(0, .2, 0), 1, .1, 0);
		}
	}

	private class Luta extends Goal {
		private final Set<Integer> atingidos = new HashSet<>();
		private int t, espera, caminho, parado;
		/** "fixo": o salto é para se soltar de um lugar apertado, e não segue o alvo. */
		private boolean teto, fixo;
		private LivingEntity alvo;
		private Vec3 mira = Vec3.ZERO, antes = Vec3.ZERO;
		private Salto salto;

		Luta() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean canUse() { alvo = getTarget(); return golpe() != NASCE && alvo != null && alvo.isAlive(); }
		@Override public boolean canContinueToUse() { return golpe() != NENHUM || canUse(); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean isInterruptable() { return golpe() == NENHUM; }
		@Override public void start() { espera = 10; caminho = parado = 0; }
		@Override public void stop() { golpe(NENHUM); getNavigation().stop(); }

		private void comeca(int g, Vec3 onde, boolean solta) {
			t = 0; teto = false; salto = null; mira = onde; fixo = solta;
			atingidos.clear();
			getNavigation().stop();
			golpe(g);
			playSound(SoundEvents.MAGMA_CUBE_JUMP, pequeno() ? 1.2F : 3, pequeno() ? .9F : .4F);
		}
		private void termina() { golpe(NENHUM); caminho = 0; espera = furioso() || pequeno() ? 14 : 26; }
		private void cai() { setDeltaMovement(0, getDeltaMovement().y, 0); golpe(ESMAGA); t = 0; esmaga(); }

		@Override public void tick() {
			if (golpe() == NENHUM) { persegue(); return; }
			t++;
			getNavigation().stop();
			switch (golpe()) {
				case PULO -> { if (t <= DECOLA) prepara(); else voa(t - DECOLA + 1); }
				case ESMAGA -> { if (t >= FIM_ESMAGA) termina(); }
				default -> soca();
			}
		}

		private void persegue() {
			if (!canUse()) return;
			getLookControl().setLookAt(alvo, 30, 30);
			if (caminho-- <= 0) { caminho = 8; getNavigation().moveTo(alvo, 1.1); }
			if (position().distanceToSqr(antes) > 1) { antes = position(); parado = 0; } else parado++;
			double d = Math.sqrt(distanceToSqr(alvo)) - getBbWidth() / 2 - alvo.getBbWidth() / 2;
			boolean pisa = onGround() || isInLava() || isInWater();
			// Preso entre paredes ou num buraco: procura para onde um salto caiba, a começar pelo lado do alvo
			if (parado > 60 && d > 3 && pisa) {
				parado = 0;
				double a = Mth.atan2(alvo.getX() - getX(), alvo.getZ() - getZ());
				for (int i = 0; i < 8; i++) {
					double b = a + (i % 2 == 0 ? 1 : -1) * ((i + 1) / 2) * Mth.PI / 4;
					Vec3 p = position().add(Math.sin(b) * 5, 0, Math.cos(b) * 5);
					if (planeja(p) != null) { comeca(PULO, p, true); return; }
				}
			}
			if (espera-- > 0 || !pisa || !getSensing().hasLineOfSight(alvo)) return;
			double soco = 6 * tamanho(), pulo = pequeno() ? 8 : 14;
			if (d < soco && random.nextInt(5) < 3 && onGround()) comeca(SOCO, alvo.position(), false);
			else if (d < pulo && planeja(alvo.position()) != null) comeca(PULO, alvo.position(), false);
			else if (d < soco) comeca(SOCO, alvo.position(), false);        // teto baixo demais até para o salto rasante
			else espera = 10;
		}

		private void prepara() {
			if (!fixo && t < TRAVA && alvo.isAlive()) mira = alvo.position();
			encara(mira, 14);
			if (t % 3 == 0) circulo(mira);
			if (t < DECOLA) return;
			salto = planeja(mira);
			if (salto == null) { cai(); return; }      // algo fechou o caminho: esmaga ali mesmo
			Poderes.som(CuboMagmaMutante.this, SoundEvents.MAGMA_CUBE_JUMP, pequeno() ? 1.2F : 3, pequeno() ? 1.1F : .6F);
			voa(1);
		}

		/** k: ticks no ar. Sobe pela curva planejada; se algo tocar a cabeça, só cai. */
		private void voa(int k) {
			if (salto == null || k > 3 && (onGround() || k > salto.ticks && (isInLava() || isInWater())) || k > 70) { cai(); return; }
			if (k > 1 && verticalCollision && !onGround()) teto = true;
			Vec3 falta = salto.ate.subtract(position());
			int resta = Math.max(1, salto.ticks - k + 1);
			boolean anda = k <= salto.ticks;
			double y = !teto && k <= Arco.topo(salto.impulso) ? Arco.velocidade(salto.impulso, k - 1) : getDeltaMovement().y;
			setDeltaMovement(anda ? falta.x / resta : 0, y, anda ? falta.z / resta : 0);
			hasImpulse = true;
			if (k % 3 == 0) circulo(salto.ate);
		}

		private void soca() {
			if (t < BATE - 6 && alvo.isAlive()) encara(alvo.position(), 12);
			if (t < BATE && t % 4 == 0) {
				Poderes.particulas(CuboMagmaMutante.this, ParticleTypes.FLAME, position().add(0, getBbHeight() * 1.05, 0).add(frente().scale(getBbWidth() * .5)), 10, getBbWidth() * .4, .02);
				circulo(position());
			}
			if (t == BATE) {
				Vec3 p = position().add(frente().scale(getBbWidth() / 2 + .8 * tamanho()));
				for (LivingEntity e : vitimas(p, 2.8 * tamanho())) if (semParede(position().add(0, 1, 0), e)) {
					atingidos.add(e.getId());
					if (fere(e, 1.2)) Poderes.empurra(e, fora(e).scale(.9), .5);
				}
				Poderes.som(CuboMagmaMutante.this, SoundEvents.GENERIC_EXPLODE, pequeno() ? .5F : 1.2F, pequeno() ? 1.2F : .7F);
				Poderes.som(CuboMagmaMutante.this, SoundEvents.MAGMA_CUBE_SQUISH, pequeno() ? 1 : 3, .5F);
			}
			if (t >= BATE && t < BATE + (pequeno() ? 9 : 20)) onda(t, atingidos);
			if (t >= FIM_SOCO) termina();
		}
	}

	// ---- morrer e dividir ------------------------------------------------------------------------------------------
	/** O grande incha e racha por 1,5 s e só então some. O tempo é salvo com ele: se o mundo fechar no meio, termina ao voltar. */
	@Override protected void tickDeath() {
		if (pequeno()) { super.tickDeath(); return; }
		++deathTime;
		if (level().isClientSide || isRemoved()) return;
		if (deathTime % 5 == 0) Poderes.particulas(this, ParticleTypes.LAVA, position().add(0, 1, 0), 10, 1.4, 0);
		if (deathTime == 10 || deathTime == 18 || deathTime == 25) Poderes.som(this, SoundEvents.MAGMA_CUBE_SQUISH, 3, .4F + deathTime * .02F);
		if (deathTime < DIVIDE) return;
		divide();
		level().broadcastEntityEvent(this, (byte) 60);
		remove(Entity.RemovalReason.KILLED);
	}

	private void divide() {
		Poderes.som(this, SoundEvents.SLIME_BLOCK_BREAK, 3, .4F);
		for (int i = 0; i < 4; i++) {
			if (!(especie().tipo.get().create(level()) instanceof CuboMagmaMutante c)) return;
			int x = i % 2 * 2 - 1, z = i / 2 * 2 - 1;
			c.pequeno(true);
			// Cada um nasce num quarto do corpo do grande: lugar que com certeza está livre
			c.moveTo(getX() + x * getBbWidth() / 4, getY() + .05, getZ() + z * getBbWidth() / 4, (float) (Mth.atan2(z, x) * Mth.RAD_TO_DEG) - 90, 0);
			c.setYBodyRot(c.getYRot());
			c.setYHeadRot(c.getYRot());
			c.setDeltaMovement(x * .22, .48, z * .22);
			if (hasCustomName()) { c.setCustomName(getCustomName()); c.setCustomNameVisible(isCustomNameVisible()); }
			c.setNoAi(isNoAi());
			c.setSilent(isSilent());
			c.invulnerableTime = 20;
			c.golpe(NASCE);
			if (getTarget() != null && getTarget().isAlive()) c.setTarget(getTarget());
			level().addFreshEntity(c);
		}
	}

	@Override public void aiStep() {
		super.aiStep();
		if (level().isClientSide) return;
		if (golpe() == NASCE && tickCount >= FIM_NASCE) golpe(NENHUM);
		if (tickCount % 40 == 0 && !isNoAi()) desatola();
	}
	/** Nasceu ou ficou dentro da parede: vai para o espaço livre mais próximo. */
	private void desatola() {
		if (level().noCollision(this, getBoundingBox().deflate(.1))) return;
		double l = getBbWidth(), a = getBbHeight();
		Vec3 meio = position().add(0, a / 2, 0);
		level().findFreePosition(this, Shapes.create(AABB.ofSize(meio, 5, 5, 5)), meio, l, a, l).ifPresent(p -> teleportTo(p.x, p.y - a / 2, p.z));
	}
	@Override public boolean isInvulnerableTo(DamageSource f) { return f.is(DamageTypes.IN_WALL) || super.isInvulnerableTo(f); }

	// ---- saque: só do grande, uma vez --------------------------------------------------------------------------------
	@Override protected ResourceLocation getDefaultLootTable() { return pequeno() ? BuiltInLootTables.EMPTY : super.getDefaultLootTable(); }
	@Override protected void dropCustomDeathLoot(DamageSource fonte, int saque, boolean porJogador) {
		super.dropCustomDeathLoot(fonte, saque, porJogador);
		if (porJogador && !pequeno()) spawnAtLocation(new ItemStack(ItensCuboWither.NUCLEO.get()));
	}
}
