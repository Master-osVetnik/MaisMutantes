package maismutantes;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Calmo até apanhar. De dia dorme pendurado no teto; à noite dá voltas. Briga em mergulhos, sempre avisados.
 * De asas abertas ele tem 8,4 blocos: só voa onde elas cabem. Em lugar apertado anda de quatro, e sobe ao teto de asas recolhidas.
 * A caixa que esbarra nos blocos é a do corpo, sempre: as asas nunca o prendem em nada.
 */
public class MorcegoMutante extends LutadorNether {
	/** CHAO: de quatro. VOO: asas abertas. PENDURADO: dormindo no teto. FECHADO: no ar de asas recolhidas (subida curta e mergulho). */
	public static final int CHAO = 0, VOO = 1, PENDURADO = 2, FECHADO = 3;
	private static final EntityDataAccessor<Integer> MODO = SynchedEntityData.defineId(MorcegoMutante.class, EntityDataSerializers.INT);
	/** Golpes. */
	public static final int AVISO = 1, MERGULHO = 2, PATADA = 3, TONTO = 4;
	/** Ticks: aviso no ar (nos últimos 8 a mira já não muda), aviso da patada e tempo tonto depois de errar. */
	public static final int AVISA = 24, TRAVA = 16, ERGUE = 11, TONTEIA = 35;
	/** Do meio à ponta da asa, e a altura do vão de que precisa. */
	static final double ASA = 4.2, VAO = 3.6;
	/** Pendurado: altura do corpo e o que as orelhas ainda descem. */
	public static final float PENDE = 3;
	private static final double ORELHAS = 1.4;

	private int podeVoarEm, buscaEm, mergulhaEm;
	/** Ticks que ainda pode descer de asas recolhidas, ao largar o teto. */
	private int largando;
	/** Alguém dirigiu o voo neste tick. */
	private boolean guiado, barrado;
	private float voo, vooAntes, pende, pendeAntes, fecha, fechaAntes;

	public MorcegoMutante(EntityType<? extends Mutante> tipo, Level mundo) { super(tipo, mundo); }

	// ---- dados --------------------------------------------------------------------------------------------------
	@Override protected void defineSynchedData() { super.defineSynchedData(); entityData.define(MODO, CHAO); }
	public int modo() { return entityData.get(MODO); }
	void modo(int m) {
		if (m == modo()) return;
		entityData.set(MODO, m);
		if (m != CHAO) getNavigation().stop();
		fallDistance = 0;
	}
	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (MODO.equals(dado)) refreshDimensions();
	}
	@Override public EntityDimensions getDimensions(Pose p) { return modo() == PENDURADO ? EntityDimensions.scalable(especie().largura, PENDE) : super.getDimensions(p); }
	@Override public void addAdditionalSaveData(CompoundTag n) {
		super.addAdditionalSaveData(n);
		n.putInt("Modo", modo() == FECHADO ? CHAO : modo());
		n.putInt("Mergulho", Math.max(0, mergulhaEm - tickCount));
	}
	@Override public void readAdditionalSaveData(CompoundTag n) {
		super.readAdditionalSaveData(n);
		modo(Mth.clamp(n.getInt("Modo"), CHAO, PENDURADO));
		mergulhaEm = tickCount + n.getInt("Mergulho");
	}

	@Override boolean parente(LivingEntity e) { return e instanceof Mutante; }
	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new FloatGoal(this) { @Override public boolean canUse() { return modo() == CHAO && super.canUse(); } });
		goalSelector.addGoal(2, new Luta());
		goalSelector.addGoal(3, new Pendura());
		goalSelector.addGoal(5, new Vagueia());
		goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, .7) { @Override public boolean canUse() { return modo() == CHAO && super.canUse(); } });
		goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(8, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
	}

	// ---- espaço -------------------------------------------------------------------------------------------------
	private boolean livre(AABB c) { return level().isLoaded(BlockPos.containing(c.getCenter())) && !level().getBlockCollisions(this, c).iterator().hasNext(); }
	/** Cabe aqui de asas abertas, virado para qualquer lado? "p" é onde ficam os pés. */
	boolean cabe(Vec3 p) { return livre(new AABB(p.x - ASA, p.y + .2, p.z - ASA, p.x + ASA, p.y + VAO, p.z + ASA)); }
	private boolean corpoCabe(Vec3 p) { return livre(new AABB(p.x - .9, p.y + .05, p.z - .9, p.x + .9, p.y + 2.3, p.z + .9)); }
	/** O caminho reto, conferido de bloco em bloco. */
	private boolean rota(Vec3 de, Vec3 ate) {
		int n = Mth.ceil(de.distanceTo(ate) / 1.5);
		for (int i = 1; i <= n; i++) if (!cabe(de.lerp(ate, i / (double) n))) return false;
		return true;
	}
	/** De onde pode abrir as asas, subindo reto no máximo 4 blocos, ou null: aqui não dá para voar. */
	Vec3 decolagem() {
		for (int k = 0; k <= 4; k++) {
			Vec3 p = position().add(0, k, 0);
			if (!corpoCabe(p)) return null;
			if (cabe(p)) return p;
		}
		return null;
	}

	// ---- voo ----------------------------------------------------------------------------------------------------
	private boolean noAr() { return modo() == VOO || modo() == FECHADO; }
	/** Um passo do voo. Primeiro sobe de asas recolhidas até elas caberem. Verdadeiro quando chegou; "barrado" diz que não há passagem. */
	private boolean voaPara(Vec3 destino, double veloz) {
		guiado = true;
		barrado = false;
		if (largando > 0) return false;
		if (!cabe(position())) {
			if (decolagem() == null) { barrado = true; return false; }
			modo(FECHADO);
			setDeltaMovement(getDeltaMovement().multiply(.5, 0, .5).add(0, .32, 0));
			return false;
		}
		modo(VOO);
		Vec3 d = destino.subtract(position());
		double l = d.length();
		if (l < .6) { setDeltaMovement(getDeltaMovement().scale(.6)); return true; }
		Vec3 v = getDeltaMovement().lerp(d.scale(Math.min(veloz, l * .25) / l), .2);
		if (!cabe(position().add(v.scale(3)))) { setDeltaMovement(getDeltaMovement().scale(.4)); barrado = true; return false; }
		setDeltaMovement(v);
		encara(destino, 12);
		return false;
	}
	private void paira() { guiado = true; setDeltaMovement(getDeltaMovement().scale(.7)); }

	/** Altura do chão logo abaixo; NaN se for água, lava ou buraco sem fundo. */
	private double chao(Vec3 p) {
		BlockPos.MutableBlockPos b = BlockPos.containing(p).mutable();
		for (int i = 0; i < 30 && level().isLoaded(b); i++, b.move(0, -1, 0)) {
			BlockState s = level().getBlockState(b);
			if (!s.getFluidState().isEmpty()) return Double.NaN;
			if (s.blocksMotion()) return b.getY() + 1;
		}
		return Double.NaN;
	}
	/** Um lugar no ar por perto, com caminho livre, ou null. */
	private Vec3 passeio(Vec3 de) {
		for (int i = 0; i < 8; i++) {
			double x = de.x + (random.nextDouble() - .5) * 28, z = de.z + (random.nextDouble() - .5) * 28, c = chao(new Vec3(x, de.y, z));
			Vec3 p = new Vec3(x, Double.isNaN(c) ? de.y + random.nextInt(3) : c + 4 + random.nextInt(5), z);
			if (cabe(p) && rota(de, p)) return p;
		}
		return null;
	}

	@Override protected void customServerAiStep() {
		super.customServerAiStep();
		if (largando > 0) larga();
		else if (modo() == VOO && !cabe(position())) { modo(CHAO); podeVoarEm = tickCount + 40; }      // a parede chegou perto: recolhe as asas e desce, sem se ferir
		else if (noAr() && !guiado) pousa();
		guiado = false;
	}
	/** Ninguém dirige o voo: desce até o chão. Sobre água, lava ou vazio, procura terra antes. */
	private Vec3 terra;
	private void pousa() {
		if (modo() == FECHADO || onGround()) { modo(CHAO); terra = null; return; }
		if (Double.isNaN(chao(position()))) {
			if (terra == null || tickCount % 60 == 0) terra = passeio(position());
			if (terra != null && voaPara(terra, .4)) terra = null;
			return;
		}
		terra = null;
		setDeltaMovement(getDeltaMovement().multiply(.8, 0, .8).add(0, -.22, 0));
	}

	@Override public boolean isNoGravity() { return modo() != CHAO || super.isNoGravity(); }
	@Override public void travel(Vec3 v) {
		if (modo() == PENDURADO) { setDeltaMovement(Vec3.ZERO); calculateEntityAnimation(false); return; }
		if (!noAr() || !isControlledByLocalInstance()) { super.travel(v); return; }
		move(MoverType.SELF, getDeltaMovement());
	}
	@Override public boolean isPushable() { return modo() != PENDURADO && super.isPushable(); }
	@Override protected void doPush(Entity e) { if (modo() != PENDURADO) super.doPush(e); }
	@Override public void knockback(double f, double x, double z) { if (modo() == CHAO) super.knockback(f, x, z); }
	@Override protected void playStepSound(BlockPos pos, BlockState bloco) { if (modo() == CHAO) super.playStepSound(pos, bloco); }
	@Override protected net.minecraft.sounds.SoundEvent getAmbientSound() { return modo() == PENDURADO ? null : super.getAmbientSound(); }
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(3.6, 1.8, 3.6); }

	/** Dormindo, qualquer golpe o acorda, mesmo sem saber de quem. */
	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (!super.hurt(fonte, dano)) return false;
		if (!level().isClientSide && modo() == PENDURADO) { solta(); buscaEm = tickCount + 400; }
		return true;
	}
	/** Coladas no teto as asas não cabem: desce um pouco de asas recolhidas e só então as abre. */
	private void solta() { modo(FECHADO); largando = 30; }
	private void larga() {
		if (cabe(position())) { modo(VOO); largando = 0; return; }
		if (--largando == 0 || onGround()) { modo(CHAO); largando = 0; return; }
		modo(FECHADO);
		setDeltaMovement(0, Math.max(-.35, getDeltaMovement().y - .06), 0);
	}

	// ---- dormir no teto ----------------------------------------------------------------------------------------------
	/** O teto que vale: firme embaixo, com o vão de que ele precisa livre. "b" é o bloco de cima. */
	private boolean tetoServe(BlockPos b) {
		if (!level().getBlockState(b).isFaceSturdy(level(), b, Direction.DOWN)) return false;
		AABB c = new AABB(b.getX() - .4, b.getY() - PENDE - ORELHAS, b.getZ() - .4, b.getX() + 1.4, b.getY() - .01, b.getZ() + 1.4);
		return livre(c) && !level().containsAnyLiquid(c);
	}
	/** Onde ficam os pés da caixa quando ele está preso a este bloco. */
	private static Vec3 preso(BlockPos b) { return new Vec3(b.getX() + .5, b.getY() - PENDE, b.getZ() + .5); }

	private class Pendura extends Goal {
		private static final int ANDA = 0, VOA = 1, SOBE = 2, DORME = 3;
		private int fase, t;
		private boolean acabou;
		private BlockPos la;
		private Path caminho;

		Pendura() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean requiresUpdateEveryTick() { return true; }

		@Override public boolean canUse() {
			if (getTarget() != null) return false;
			if (modo() == PENDURADO) {       // o mundo foi carregado com ele dormindo
				la = BlockPos.containing(getX(), getY() + PENDE + .1, getZ());
				fase = DORME;
				return true;
			}
			if (!level().isDay() || tickCount < buscaEm || isInWater()) return false;
			buscaEm = tickCount + 60 + random.nextInt(60);
			return acha();
		}
		/** Primeiro o teto logo acima, depois outros por perto: em linha reta pelo ar, se as asas couberem, ou andando até embaixo dele. */
		private boolean acha() {
			boolean voando = noAr();
			for (int i = 0; i < 16; i++) {
				BlockPos c = blockPosition().offset(i == 0 ? 0 : random.nextInt(25) - 12, 0, i == 0 ? 0 : random.nextInt(25) - 12);
				if (!level().isLoaded(c)) continue;
				BlockPos.MutableBlockPos b = c.mutable();
				if (level().getBlockState(b).blocksMotion()) continue;
				int k = 0;
				while (k < 24 && !level().getBlockState(b).blocksMotion()) { b.move(0, 1, 0); k++; }
				if (k == 24 || !tetoServe(b)) continue;
				la = b.immutable();
				if (i == 0 && colunaLivre()) { fase = SOBE; return true; }
				Vec3 embaixo = preso(la).add(0, -1.5, 0), de = decolagem();
				if (de != null && cabe(embaixo) && rota(de, embaixo)) { fase = VOA; return true; }
				if (voando || preso(la).y - getY() > 12) continue;
				caminho = getNavigation().createPath(c, 0);
				if (caminho != null && caminho.canReach()) { fase = ANDA; return true; }
			}
			return false;
		}
		private boolean colunaLivre() {
			Vec3 p = preso(la);
			if (p.y < getY() - .1 || p.y - getY() > 14) return false;
			return livre(new AABB(p.x - .9, getY() + .1, p.z - .9, p.x + .9, p.y + PENDE - .01, p.z + .9));
		}

		@Override public void start() {
			t = 0;
			acabou = false;
			if (fase == ANDA) getNavigation().moveTo(caminho, .9);
		}
		@Override public boolean canContinueToUse() { return !acabou && getTarget() == null && (fase != DORME || modo() == PENDURADO); }
		@Override public void stop() { if (modo() == PENDURADO) solta(); getNavigation().stop(); }

		@Override public void tick() {
			if (acabou) return;
			t++;
			Vec3 p = preso(la);
			switch (fase) {
				case ANDA -> {
					double x = p.x - getX(), z = p.z - getZ();
					if (x * x + z * z < 1.2 && colunaLivre()) { fase = SOBE; t = 0; getNavigation().stop(); }
					else if (getNavigation().isDone() || t > 300) acabou = true;
				}
				case VOA -> {
					if (voaPara(p.add(0, -1.5, 0), .4)) { fase = SOBE; t = 0; }
					else if (barrado || t > 200) acabou = true;
				}
				case SOBE -> {       // de asas recolhidas: aqui não importa se elas cabem
					guiado = true;
					modo(FECHADO);
					double x = p.x - getX(), y = p.y - getY(), z = p.z - getZ();
					if (Math.abs(y) < .3 && x * x + z * z < .1) {
						setDeltaMovement(Vec3.ZERO);
						setPos(p);
						modo(PENDURADO);
						setPos(p);        // mudar de tamanho pode deslocar um pouco
						fase = DORME;
						Poderes.som(MorcegoMutante.this, SoundEvents.BAT_LOOP, .5F, .5F);
					} else {
						setDeltaMovement(Mth.clamp(x * .3, -.25, .25), Mth.clamp(y * .4, -.3, .3), Mth.clamp(z * .3, -.25, .25));
						if (t > 100) acabou = true;
					}
				}
				default -> {
					if (t % 10 != 0) return;
					if (!level().getBlockState(la).isFaceSturdy(level(), la, Direction.DOWN)) { acabou = true; buscaEm = tickCount + 40; }       // tiraram o teto
					else if (!level().isDay() && random.nextInt(8) == 0) acabou = true;
				}
			}
		}
	}

	// ---- passear ---------------------------------------------------------------------------------------------------------
	private class Vagueia extends Goal {
		private Vec3 destino;
		private int fim;
		Vagueia() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean canUse() {
			if (getTarget() != null || modo() == PENDURADO || tickCount < podeVoarEm || isInWater() || modo() == CHAO && random.nextInt(level().isDay() ? 400 : 100) != 0) return false;
			Vec3 de = decolagem();
			return de != null && (destino = passeio(de)) != null;
		}
		@Override public void start() { fim = tickCount + 200 + random.nextInt(300); }
		@Override public boolean canContinueToUse() { return destino != null && getTarget() == null && tickCount < fim; }
		@Override public void stop() { podeVoarEm = tickCount + 200 + random.nextInt(200); }
		@Override public void tick() { if (destino != null && (voaPara(destino, .38) || barrado)) destino = passeio(position()); }
	}

	// ---- luta ------------------------------------------------------------------------------------------------------------
	/** Para as provas: mergulha já. */
	void prontoParaMergulhar() { mergulhaEm = 0; }

	private class Luta extends Goal {
		private static final int PERSEGUE = 0, SOBE = 1, AVISA_ = 2, DESCE = 3, CAIDO = 4, BATE = 5;
		private LivingEntity alvo;
		private int fase, t, caminho, bateEm;
		private Vec3 alto, mira, rumo;
		private double resta;
		private final Set<Entity> feridos = new HashSet<>();

		Luta() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean canUse() { alvo = getTarget(); return alvo != null && alvo.isAlive(); }
		@Override public boolean canContinueToUse() { return alvo.isAlive() && alvo.level() == level() && (getTarget() == alvo || fase == DESCE); }
		@Override public void start() { fase(PERSEGUE); caminho = 0; if (modo() == PENDURADO) solta(); }
		@Override public void stop() { golpe(NENHUM); getNavigation().stop(); }
		private void fase(int f) {
			fase = f;
			t = 0;
			golpe(switch (f) { case AVISA_ -> AVISO; case DESCE -> MERGULHO; case BATE -> PATADA; case CAIDO -> TONTO; default -> NENHUM; });
		}

		@Override public void tick() {
			if (!alvo.isAlive()) return;
			if (fase != DESCE && fase != CAIDO) getLookControl().setLookAt(alvo, 30, 30);
			switch (fase) {
				case PERSEGUE -> persegue();
				case SOBE -> {
					boolean chegou = voaPara(alto, .6);
					if (chegou && caminhoLivre()) fase(AVISA_);
					else if (chegou || barrado || t > 80) desiste(40);
				}
				case AVISA_ -> avisa();
				case DESCE -> desce();
				case CAIDO -> { getNavigation().stop(); if (t % 8 == 0) Poderes.particulas(MorcegoMutante.this, ParticleTypes.CRIT, position().add(0, 2.4, 0), 6, .5, .1); if (t > TONTEIA) fase(PERSEGUE); }
				case BATE -> bate();
			}
			t++;
		}
		private void desiste(int ticks) { mergulhaEm = tickCount + ticks; fase(PERSEGUE); }

		private void persegue() {
			if (tickCount >= mergulhaEm && !isInWater()) {
				alto = pontoAlto();
				if (alto != null) { getNavigation().stop(); fase(SOBE); return; }
				mergulhaEm = tickCount + 20;       // não cabe agora: luta no chão e confere de novo
			}
			if (modo() != CHAO) return;            // pousa sozinho
			if (tickCount >= bateEm && distanceTo(alvo) - alvo.getBbWidth() / 2 < 2.7 && Math.abs(alvo.getY() - getY()) < 2.5 && hasLineOfSight(alvo)) {
				getNavigation().stop();
				fase(BATE);
				Poderes.som(MorcegoMutante.this, SoundEvents.BAT_HURT, 1.5F, .5F);
			} else if (--caminho <= 0) { caminho = 8; getNavigation().moveTo(alvo, 1.2); }
		}

		/** Um lugar no ar, ao lado e acima do alvo, com espaço para as asas e caminho até lá. */
		private Vec3 pontoAlto() {
			Vec3 de = decolagem();
			if (de == null) return null;
			double base = Mth.atan2(getZ() - alvo.getZ(), getX() - alvo.getX());
			for (double alt : new double[] {6, 4}) for (double g : new double[] {0, .7, -.7, 1.5, -1.5, Math.PI}) {
				Vec3 p = alvo.position().add(Math.cos(base + g) * 7, alt, Math.sin(base + g) * 7);
				if (cabe(p) && rota(de, p) && livreAte(p)) return p;
			}
			return null;
		}
		/** O mergulho é feito de asas recolhidas: precisa só da largura do corpo com folga, até perto do alvo. */
		private boolean livreAte(Vec3 de) {
			Vec3 ate = alvo.position().add(0, .3, 0);
			double l = de.distanceTo(ate);
			for (double d = 1; d < l - 2; d += 1) { Vec3 p = de.lerp(ate, d / l); if (!livre(new AABB(p.x - 1.2, p.y + .1, p.z - 1.2, p.x + 1.2, p.y + 2.3, p.z + 1.2))) return false; }
			return semParede(de.add(0, 1.2, 0), alvo);
		}
		private boolean caminhoLivre() { return livreAte(position()); }

		/** Para no ar, abre bem as asas e guincha. Nos últimos 8 ticks a mira está travada: quem sair dali escapa. */
		private void avisa() {
			paira();
			if (t == 0) { Poderes.som(MorcegoMutante.this, SoundEvents.BAT_DEATH, 3, .45F); Poderes.som(MorcegoMutante.this, SoundEvents.PHANTOM_SWOOP, 2, .6F); }
			if (t <= TRAVA) { encara(alvo.position(), 20); mira = alvo.getBoundingBox().getCenter(); }
			if (t % 4 == 0) Poderes.particulas(MorcegoMutante.this, ParticleTypes.SONIC_BOOM, position().add(0, 1.6, 0).add(frente().scale(1.4)), 1, 0, 0);
			if (t == TRAVA) Poderes.particulas(MorcegoMutante.this, ParticleTypes.CLOUD, new Vec3(mira.x, noChao(mira).y, mira.z), 16, .8, .02);
			if (t < AVISA) return;
			Vec3 d = mira.subtract(getBoundingBox().getCenter());
			resta = d.length() + 2.5;
			rumo = d.normalize();
			feridos.clear();
			modo(FECHADO);
			fase(DESCE);
			Poderes.som(MorcegoMutante.this, SoundEvents.PHANTOM_SWOOP, 3, .8F);
		}

		private void desce() {
			guiado = true;
			modo(FECHADO);
			setDeltaMovement(rumo.scale(1.15));
			hasImpulse = true;
			for (LivingEntity e : vitimas(getBoundingBox().getCenter().add(rumo.scale(.8)), 1.5)) {
				if (!feridos.add(e)) continue;
				if (fere(e, NumerosV3.mergulho() / Math.max(1, NumerosV3.dano(Especie.MORCEGO)))) Poderes.empurra(e, rumo.multiply(1, 0, 1).scale(.9), .4);
				Poderes.som(MorcegoMutante.this, SoundEvents.PLAYER_ATTACK_CRIT, 2, .6F);
			}
			resta -= 1.15;
			boolean acertou = feridos.contains(alvo), bateu = t > 1 && (horizontalCollision || verticalCollision);
			if (!acertou && !bateu && resta > 0) return;
			int espera = NumerosV3.mergulhoEspera() * 20;
			mergulhaEm = tickCount + (furioso() ? espera / 2 : espera);
			setDeltaMovement(acertou ? new Vec3(rumo.x * .2, .35, rumo.z * .2) : Vec3.ZERO);
			modo(CHAO);
			podeVoarEm = tickCount + 40;
			// Errou: cai de cara no chão e fica tonto. É a hora de bater nele
			fase(acertou ? PERSEGUE : CAIDO);
			if (!acertou) { Poderes.som(MorcegoMutante.this, SoundEvents.GENERIC_BIG_FALL, 2, .6F); Poderes.particulas(MorcegoMutante.this, ParticleTypes.POOF, position(), 20, 1, .05); }
		}

		private void bate() {
			getNavigation().stop();
			if (t < ERGUE - 3) encara(alvo.position(), 14);
			if (t == ERGUE) {
				Vec3 f = frente();
				for (LivingEntity e : vitimas(position().add(f.scale(1.6)).add(0, 1, 0), 1.7)) {
					if (!semParede(getBoundingBox().getCenter(), e)) continue;
					if (fere(e, 1)) Poderes.empurra(e, fora(e).scale(.6), .25);
				}
				Poderes.som(MorcegoMutante.this, SoundEvents.PLAYER_ATTACK_SWEEP, 1.5F, .6F);
			}
			if (t > ERGUE + 8) { bateEm = tickCount + 14; fase(PERSEGUE); }
		}
	}

	// ---- desenho -----------------------------------------------------------------------------------------------------
	@Override public void tick() {
		super.tick();
		if (!level().isClientSide) return;
		vooAntes = voo; pendeAntes = pende; fechaAntes = fecha;
		int m = modo();
		voo = Mth.approach(voo, m == VOO || m == FECHADO ? 1 : 0, .14F);
		pende = Mth.approach(pende, m == PENDURADO ? 1 : 0, .14F);
		fecha = Mth.approach(fecha, m == FECHADO ? 1 : 0, .25F);
		if (m == VOO && tickCount % 18 == 0 && !isSilent()) level().playLocalSound(getX(), getY(), getZ(), SoundEvents.ENDER_DRAGON_FLAP, getSoundSource(), .5F, 1.2F, false);
	}
	public float voo(float p) { return Mth.lerp(p, vooAntes, voo); }
	public float pende(float p) { return Mth.lerp(p, pendeAntes, pende); }
	public float fecha(float p) { return Mth.lerp(p, fechaAntes, fecha); }
}
