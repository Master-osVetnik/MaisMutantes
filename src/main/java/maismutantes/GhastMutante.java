package maismutantes;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.BodyRotationControl;
import net.minecraft.world.entity.ai.control.LookControl;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.entity.PartEntity;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.registries.RegistryObject;

/**
 * Ghast Mutante: 17 blocos da cabeça à ponta dos tentáculos. A caixa que esbarra nos blocos é só a cabeça; os tentáculos atravessam tudo e
 * podem ser feridos. A posição da entidade é a base da cabeça, uns 11 blocos acima do chão quando os tentáculos o tocam.
 */
public class GhastMutante extends Mutante {
	private static final EntityDataAccessor<Integer> GOLPE = SynchedEntityData.defineId(GhastMutante.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Long> INICIO = SynchedEntityData.defineId(GhastMutante.class, EntityDataSerializers.LONG);

	public static RegistryObject<EntityType<BolaDeGhast>> BOLA;
	public static RegistryObject<EntityType<GhastPequeno>> PEQUENO;
	public static RegistryObject<EntityType<AbracoDoGhast>> ABRACO;

	private final ParteDoGhast[] partes;
	private int inicioGolpe, chamados;
	private float raiva, raivaAntes, danoNoAbraco, tempoAntes;
	private AbracoDoGhast abraco;
	private boolean espremido;
	private float incha, inchaAntes;
	private int proximoRugido;
	/** Para as provas: o próximo golpe, sem esperar a vez. */
	GolpeGhast pedido;
	private Vec3 saida;
	private int proximaSaida;

	public GhastMutante(EntityType<? extends Mutante> tipo, Level mundo) {
		super(tipo, mundo);
		partes = new ParteDoGhast[] {      // as quatro pernas compridas, da metade para baixo, e o cacho do meio
			new ParteDoGhast(this, 1.9F, 9, 5.4, -11.4, .3), new ParteDoGhast(this, 1.9F, 9, -5.4, -11.4, .3),
			new ParteDoGhast(this, 1.9F, 9, 3.4, -11.4, -5.3), new ParteDoGhast(this, 1.9F, 9, -3.4, -11.4, -5.3),
			new ParteDoGhast(this, 3.4F, 4.4F, 0, -4.4, 0)};
		lookControl = new LookControl(this) { @Override protected boolean resetXRotOnTick() { return false; } };       // quem inclina o olhar é a Luta
		setId(ENTITY_COUNTER.getAndAdd(partes.length + 1) + 1);      // as partes têm números seguidos ao do Ghast, iguais nos dois computadores
	}

	// ---- registro -------------------------------------------------------------------------------------------------
	static void registrar() {
		BOLA = MaisMutantes.TIPOS.register("bola_de_ghast", () -> EntityType.Builder.<BolaDeGhast>of(BolaDeGhast::new, MobCategory.MISC).sized(2, 2).fireImmune().noSave().clientTrackingRange(8).updateInterval(10).build("bola_de_ghast"));
		PEQUENO = MaisMutantes.TIPOS.register("ghast_pequeno", () -> EntityType.Builder.<GhastPequeno>of(GhastPequeno::new, MobCategory.MONSTER).sized(2, 2).fireImmune().noSave().clientTrackingRange(8).build("ghast_pequeno"));
		ABRACO = MaisMutantes.TIPOS.register("abraco_do_ghast", () -> EntityType.Builder.<AbracoDoGhast>of(AbracoDoGhast::new, MobCategory.MISC).sized(.1F, .1F).fireImmune().noSave().noSummon().clientTrackingRange(10).updateInterval(2).build("abraco_do_ghast"));
		Tentaculo.registrar();
	}
	static void ligar(IEventBus bus) {
		bus.addListener((EntityAttributeCreationEvent ev) -> ev.put(PEQUENO.get(), GhastPequeno.atributos().build()));
		AbracoDoGhast.ligar();
		Puxao.ligar();
	}

	// ---- partes ---------------------------------------------------------------------------------------------------
	@Override public void setId(int id) { super.setId(id); if (partes != null) for (int i = 0; i < partes.length; i++) partes[i].setId(id + i + 1); }
	@Override public boolean isMultipartEntity() { return true; }
	@Override public PartEntity<?>[] getParts() { return partes; }
	private void arrumaPartes() {
		for (ParteDoGhast p : partes) {
			p.xo = p.xOld = p.getX(); p.yo = p.yOld = p.getY(); p.zo = p.zOld = p.getZ();
			p.setPos(ponto(p.esquerda, p.cima, p.frente));
		}
	}

	public Vec3 frente() { return Vec3.directionFromRotation(0, getYRot()); }
	/** Um ponto do corpo, em blocos a partir da base da cabeça. */
	public Vec3 ponto(double esquerda, double cima, double frente) {
		Vec3 f = frente();
		return position().add(f.x * frente + f.z * esquerda, cima, f.z * frente - f.x * esquerda);
	}
	public Vec3 boca() { return ponto(0, 1.7, 4.4); }
	/** Onde ficam os pés de quem está preso, neste momento do abraço. */
	public Vec3 lugarDoPreso(float t) { return ponto(0, GolpeGhast.presoCima(t), GolpeGhast.presoFrente(t)); }

	// ---- dados ----------------------------------------------------------------------------------------------------
	@Override protected void defineSynchedData() {
		super.defineSynchedData();
		entityData.define(GOLPE, 0);
		entityData.define(INICIO, 0L);
	}
	public GolpeGhast golpe() { return GolpeGhast.values()[entityData.get(GOLPE)]; }
	void golpe(GolpeGhast g) { entityData.set(GOLPE, g.ordinal()); entityData.set(INICIO, level().getGameTime()); }       // nesta ordem: ver tempoAntes
	/** Ticks desde o começo do golpe. */
	public float tempoGolpe(float parcial) { return Math.max(0, tickCount - inicioGolpe + parcial); }
	/** Em que tempo o golpe anterior parou: o desenho volta ao repouso a partir dali. */
	public float tempoAntes() { return tempoAntes; }
	/** 0 calmo, 1 atacando, para o desenho passar de um para o outro sem pulo. */
	public float raiva(float parcial) { return Mth.lerp(parcial, raivaAntes, raiva); }
	/** Quanto ele está inchado para a rajada, de 0 a 1. */
	public float incha(float parcial) { return Mth.lerp(parcial, inchaAntes, incha); }
	/** Vida baixa: a espera entre os golpes encolhe; os avisos não. */
	@Override public boolean furioso() { return getHealth() < getMaxHealth() * NumerosGhast.enfurece(); }

	/** Notou um jogador: um rugido grave, que se ouve a mais de 100 blocos. */
	@Override public void setTarget(LivingEntity e) {
		boolean novo = !(getTarget() instanceof Player);
		super.setTarget(e);
		if (level().isClientSide || !novo || !(getTarget() instanceof Player) || tickCount < proximoRugido) return;
		proximoRugido = tickCount + 600;
		Poderes.som(this, SoundEvents.RAVAGER_ROAR, 8, .32F);
		Poderes.som(this, SoundEvents.ENDER_DRAGON_GROWL, 7, .5F);
	}

	/** O rosto de olhos abertos. */
	public boolean rostoBravo() { return golpe() == GolpeGhast.RAJADA ? GolpeGhast.bocaAberta(tempoGolpe(0)) : golpe() != GolpeGhast.NENHUM && (golpe() != GolpeGhast.ABRACO || tempoGolpe(0) > 8 && tempoGolpe(0) < 138); }

	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		if (GOLPE.equals(dado)) tempoAntes = tempoGolpe(0);
		super.onSyncedDataUpdated(dado);
		if (!GOLPE.equals(dado) && !INICIO.equals(dado)) return;
		// Quem chega perto no meio do golpe o vê no ponto certo; diferença pequena é só demora da rede
		long passou = level().getGameTime() - entityData.get(INICIO);
		inicioGolpe = tickCount - (passou > 5 && passou < 400 ? (int) passou : 0);
	}
	@Override public void addAdditionalSaveData(CompoundTag n) { super.addAdditionalSaveData(n); n.putInt("Chamados", chamados); }
	@Override public void readAdditionalSaveData(CompoundTag n) { super.readAdditionalSaveData(n); chamados = n.getInt("Chamados"); }
	int chamados() { return chamados; }

	@Override public void onAddedToWorld() {
		super.onAddedToWorld();
		arrumaPartes();
		if (level().isClientSide) return;
		float parte = getHealth() / getMaxHealth();
		getAttribute(Attributes.MAX_HEALTH).setBaseValue(Numeros.vida(especie()));
		getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(Numeros.dano(especie()));
		getAttribute(Attributes.FOLLOW_RANGE).setBaseValue(48);
		setHealth(parte * getMaxHealth());
	}

	@Override protected void registerGoals() {
		goalSelector.addGoal(2, new Luta());
		goalSelector.addGoal(5, new Vaga());
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class, GhastPequeno.class));
		targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
	}
	@Override public boolean canAttack(LivingEntity e) { return !(e instanceof GhastPequeno) && super.canAttack(e); }

	// ---- corpo ----------------------------------------------------------------------------------------------------
	/** Ele vira o corpo inteiro: a cabeça é o corpo. */
	@Override protected BodyRotationControl createBodyControl() { return new BodyRotationControl(this) { @Override public void clientTick() { } }; }
	@Override public int getMaxHeadYRot() { return 360; }
	@Override public void tick() {
		super.tick();
		yBodyRot = yHeadRot = getYRot();
		arrumaPartes();
		inchaAntes = incha;
		incha = Mth.clamp(incha + (golpe() == GolpeGhast.RAJADA ? 1F / GolpeGhast.RAJADA_DE : -.12F), 0, 1);
		raivaAntes = raiva;
		raiva = Mth.clamp(raiva + (isAggressive() || golpe() != GolpeGhast.NENHUM ? .08F : -.05F), 0, 1);
	}
	@Override public boolean isPushable() { return false; }
	@Override protected void doPush(Entity e) { }
	@Override public boolean isInWall() { return false; }           // nascido num lugar apertado, não sufoca
	@Override public boolean isPushedByFluid() { return false; }
	@Override public boolean canBreatheUnderwater() { return true; }
	@Override protected void checkFallDamage(double y, boolean chao, BlockState bloco, BlockPos pos) { }
	@Override protected void playStepSound(BlockPos pos, BlockState bloco) { }
	/** Os tentáculos e os braços erguidos passam muito da cabeça: sem isto ele sumiria da tela com a cabeça fora dela. */
	@Override public AABB getBoundingBoxForCulling() { return getBoundingBox().inflate(13, 12, 13); }
	@Override public float getVoicePitch() { return .5F + random.nextFloat() * .1F; }
	@Override protected float getSoundVolume() { return 3; }

	@Override public void travel(Vec3 v) {
		if (!isControlledByLocalInstance()) return;
		noPhysics = espremido;      // preso dentro de blocos, desliza para fora sem quebrar nada
		move(MoverType.SELF, getDeltaMovement());
		noPhysics = false;
		setDeltaMovement(getDeltaMovement().scale(.96));
	}
	/** Voa até lá, acelerando e freando devagar. */
	private void voa(Vec3 destino, double veloz) {
		if (espremido) return;
		Vec3 d = destino.subtract(position());
		double l = d.length();
		setDeltaMovement(getDeltaMovement().lerp(l < .05 ? Vec3.ZERO : d.scale(Math.min(veloz, l * .12) / l), .14));
		hasImpulse = true;
	}
	private void vira(Vec3 para, float graus) {
		Vec3 d = para.subtract(position());
		if (d.horizontalDistanceSqr() > .01) setYRot(Mth.approachDegrees(getYRot(), (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90, graus));
	}

	/** Inclina o rosto para o jogador lá embaixo. */
	private void encara(LivingEntity alvo) {
		Vec3 d = alvo == null ? Vec3.ZERO : alvo.getEyePosition().subtract(boca());
		float graus = alvo == null ? 0 : (float) Mth.clamp(-Mth.atan2(d.y, d.horizontalDistance()) * Mth.RAD_TO_DEG, -10, 18);
		setXRot(Mth.approachDegrees(getXRot(), graus, 2));
	}

	private boolean livre(AABB c) { return !level().getBlockCollisions(this, c).iterator().hasNext(); }

	/** O chão abaixo daqui (até 30 blocos), ou a altura de quem perguntou se não houver. Lava e água contam como chão. */
	private double chao(Vec3 p) {
		BlockPos.MutableBlockPos b = BlockPos.containing(p).mutable();
		if (!level().isLoaded(b)) return p.y;
		for (int i = 0; i < 30; i++, b.move(0, -1, 0)) { BlockState s = level().getBlockState(b); if (s.blocksMotion() || !s.getFluidState().isEmpty()) return b.getY() + 1; }
		return p.y - 11;
	}

	/** O frasco pode transformá-lo num corredor: a cabeça de 6,7 blocos não cabe. Procura o vão mais perto e desliza até lá através dos blocos. */
	private void confereEspaco() {
		if (tickCount % 10 != 1 && !espremido) return;
		espremido = !livre(getBoundingBox().deflate(.1));
		if (!espremido) { saida = null; return; }
		if (saida == null && tickCount >= proximaSaida) {
			proximaSaida = tickCount + 100;
			int teto = level().dimensionType().hasCeiling() ? level().getMinBuildHeight() + level().dimensionType().logicalHeight() : level().getMaxBuildHeight() + 16;
			AABB c = getBoundingBox().deflate(.05);
			busca: for (double r = 1; r <= 22; r += 1.5) for (int i = 0; i < 26; i++) {
				int n = (i + 14) % 27, x = n % 3 - 1, z = n / 3 % 3 - 1, y = n / 9 - 1;
				if (x == 0 && y == 0 && z == 0) continue;
				Vec3 d = new Vec3(x, y, z).normalize().scale(r);
				AABB la = c.move(d);
				if (la.minY < level().getMinBuildHeight() || la.maxY > teto || !level().isLoaded(BlockPos.containing(la.getCenter())) || !livre(la)) continue;
				saida = position().add(d);
				break busca;
			}
		}
		if (saida == null) { setDeltaMovement(Vec3.ZERO); return; }     // sem vão nenhum por perto: fica ali, inteiro, e procura de novo
		Vec3 d = saida.subtract(position());
		setDeltaMovement(d.length() < .3 ? d : d.normalize().scale(.3));
	}

	@Override protected void customServerAiStep() {
		super.customServerAiStep();
		confereEspaco();
	}

	// ---- apanhar --------------------------------------------------------------------------------------------------
	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (fonte.is(DamageTypes.IN_WALL) || fonte.is(DamageTypes.CRAMMING)) return false;
		float antes = getHealth() + getAbsorptionAmount();
		if (!super.hurt(fonte, dano)) return false;
		danoNoAbraco += Math.max(0, antes - getHealth() - getAbsorptionAmount());
		return true;
	}

	/** A bola de fogo que ele jogou voltou: tira sempre a mesma parte da vida, sem contar armadura. */
	void rebateram(BolaDeGhast bola, LivingEntity quem) {
		invulnerableTime = 0;
		hurt(damageSources().indirectMagic(bola, quem), (float) (getMaxHealth() * NumerosGhast.rebatida(bola.golpe())));
		setDeltaMovement(getDeltaMovement().add(position().subtract(quem.position()).normalize().scale(bola.golpe() == GolpeGhast.FOGO ? .35 : .1)));
		Poderes.som(this, SoundEvents.GENERIC_EXPLODE, 3, .8F);
	}

	// ---- golpes ---------------------------------------------------------------------------------------------------
	/** Poções de força e de fraqueza valem também para os danos que têm número próprio. */
	private float dano(double pontos) { double b = getAttributeBaseValue(Attributes.ATTACK_DAMAGE); return (float) (b > 0 ? pontos * getAttributeValue(Attributes.ATTACK_DAMAGE) / b : pontos); }
	private void bate(LivingEntity e, double pontos) { e.hurt(damageSources().mobAttack(this), dano(pontos)); }

	/** Uma da rajada: mira onde o alvo está agora, e não onde vai estar. */
	private void cospe(LivingEntity alvo) {
		Vec3 b = boca();
		if (!livre(AABB.ofSize(b, 1, 1, 1))) return;
		BolaDeGhast.menor(this, GolpeGhast.RAJADA, b, alvo.getBoundingBox().getCenter().subtract(b), dano(NumerosGhast.rajada()), null);
		Poderes.som(this, SoundEvents.GHAST_SHOOT, 3, .8F);
	}
	private Vec3 brasa(int i) { Vec3 b = GolpeGhast.BRASAS[i]; return ponto(b.x, b.y, b.z); }
	/** O leque: uma no alvo e uma de cada lado. A brasa que ficou atrás de uma parede sai pela boca. */
	private void lanca(LivingEntity alvo) {
		Vec3 c = alvo.getBoundingBox().getCenter(), f = c.subtract(position()).multiply(1, 0, 1);
		f = f.lengthSqr() < .01 ? frente() : f.normalize();
		Set<Entity> feridos = new HashSet<>();
		for (int i = 0; i < 3; i++) {
			Vec3 de = brasa(i);
			if (!livre(AABB.ofSize(de, 1, 1, 1)) || level().clip(new ClipContext(position().add(0, 3, 0), de, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS) de = boca();
			if (!livre(AABB.ofSize(de, 1, 1, 1))) continue;
			BolaDeGhast.menor(this, GolpeGhast.LEQUE, de, GolpeGhast.pontaria(i, c, new Vec3(f.z, 0, -f.x)).subtract(de), dano(NumerosGhast.leque()), feridos);
		}
		Poderes.som(this, SoundEvents.GHAST_SHOOT, 4, .45F);
		Poderes.som(this, SoundEvents.BLAZE_SHOOT, 3, .5F);
	}

	private void atira(LivingEntity alvo) {
		Vec3 b = boca(), d = alvo.getBoundingBox().getCenter().subtract(b);
		if (!livre(AABB.ofSize(b, 1, 1, 1))) return;
		BolaDeGhast.atira(this, b, d, .6, 2, (float) getAttributeValue(Attributes.ATTACK_DAMAGE));
		setDeltaMovement(getDeltaMovement().subtract(d.normalize().scale(.15)));
		Poderes.som(this, SoundEvents.GHAST_SHOOT, 4, .55F);
	}

	/** Fere uma vez quem os braços alcançam neste tick. Pular na hora certa evita o golpe. */
	private void varre(int t, Set<Entity> feridos) {
		float de = GolpeGhast.varrida(t - 1), ate = GolpeGhast.varrida(t);
		Vec3 f = frente();
		for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, new AABB(position(), position()).inflate(14, 14, 14), this::canAttack)) {
			Vec3 d = e.position().subtract(position());
			double longe = d.horizontalDistance();
			if (longe < 2 || longe > 13 || d.y > 0 || !e.canBeSeenAsEnemy() || feridos.contains(e)) continue;
			double graus = Mth.atan2(-d.x * f.z + d.z * f.x, d.x * f.x + d.z * f.z) * Mth.RAD_TO_DEG;       // positivo = direita dele
			if (graus > de + 6 || graus < ate - 6) continue;
			if (!e.onGround() && !e.isInWater() && !e.isPassenger() && level().noCollision(e, e.getBoundingBox().move(0, -.6, 0))) continue;
			if (!hasLineOfSight(e)) continue;
			feridos.add(e);
			bate(e, NumerosGhast.varredura());
			Poderes.empurra(e, new Vec3(f.z, 0, -f.x).scale(NumerosGhast.empurrao()).add(f.scale(.4)), .6);
		}
	}
	private void poeira(double y, float graus, int n) {
		double a = graus * Mth.DEG_TO_RAD;
		for (double r : new double[] {5, 8, 11}) {
			Vec3 p = ponto(-Math.sin(a) * r, 0, Math.cos(a) * r);
			Poderes.particulas(this, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.NETHERRACK.defaultBlockState()), new Vec3(p.x, y + .2, p.z), n, .5, .1);
		}
	}

	/** Os braços se cruzaram: prende quem estiver no meio deles. */
	private boolean agarra(LivingEntity alvo) {
		danoNoAbraco = 0;
		Vec3 p = lugarDoPreso(GolpeGhast.PRENDE);
		AABB area = new AABB(p.x - 2.3, p.y - 1.5, p.z - 2.3, p.x + 2.3, getY() - 2.4, p.z + 2.3);
		List<LivingEntity> l = level().getEntitiesOfClass(LivingEntity.class, area, e -> (e instanceof Player || e == alvo) && canAttack(e) && e.canBeSeenAsEnemy() && e.getBbWidth() < 1.5F && e.getBbHeight() < 2.7F && !(e.getVehicle() instanceof AbracoDoGhast) && hasLineOfSight(e));
		if (l.isEmpty()) return false;
		LivingEntity preso = l.contains(alvo) ? alvo : l.get(0);
		abraco = AbracoDoGhast.prende(this, preso);
		return abraco != null;
	}
	/** Quem está preso agora, ou null. */
	public LivingEntity preso() { return abraco != null && !abraco.isRemoved() && abraco.getFirstPassenger() instanceof LivingEntity e && e.isAlive() ? e : null; }

	private int vivos() { return level().getEntitiesOfClass(GhastPequeno.class, getBoundingBox().inflate(64), g -> g.isAlive() && g.dono() == this).size(); }
	private boolean querChamar() { return chamados < 2 && getHealth() < getMaxHealth() * (chamados == 0 ? .4F : .2F) && vivos() < NumerosGhast.pequenos(); }
	private void chama(LivingEntity alvo) {
		chamados++;
		for (int i = 0, n = Math.min(3, NumerosGhast.pequenos() - vivos()); i < n; i++) {
			GhastPequeno g = PEQUENO.get().create(level());
			if (g == null) return;
			for (int k = 0; k < 8; k++) {
				double a = (i * 120 + k * 45) * Mth.DEG_TO_RAD, r = 5.5 + k * .3;
				g.moveTo(getX() + Math.sin(a) * r, getY() + 1 + random.nextDouble() * 3, getZ() + Math.cos(a) * r, getYRot(), 0);
				if (livre(g.getBoundingBox())) break;
				if (k == 7) g.setPos(position().add(0, 2, 0));       // tudo apertado em volta: sai de dentro dele
			}
			g.dono(this, alvo);
			level().addFreshEntity(g);
			Poderes.particulas(g, ParticleTypes.LARGE_SMOKE, g.position().add(0, 1, 0), 15, .8, .02);
		}
	}

	/** De longe, bolas de fogo; depois desce com os tentáculos no chão, varre e abraça. É nessa hora que o jogador a pé o alcança. */
	private class Luta extends Goal {
		private GolpeGhast g = GolpeGhast.NENHUM;
		private int t, espera, naFase, golpes, preso, proximoAbraco;
		private boolean baixo;
		private double lado;
		private LivingEntity alvo;
		private GolpeGhast ultimo = GolpeGhast.NENHUM;
		private int seguidos;
		private final Set<Entity> feridos = new HashSet<>();

		Luta() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
		@Override public boolean canUse() { alvo = getTarget(); return alvo != null && alvo.isAlive(); }
		@Override public boolean canContinueToUse() { return g != GolpeGhast.NENHUM || canUse(); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean isInterruptable() { return g == GolpeGhast.NENHUM; }
		@Override public void start() { fase(false); espera = 25; lado = 0; setAggressive(true); }
		@Override public void stop() { setAggressive(false); setXRot(0); if (g != GolpeGhast.NENHUM) muda(GolpeGhast.NENHUM); }

		private void fase(boolean b) { baixo = b; naFase = 0; golpes = 0; preso = 0; }
		private void muda(GolpeGhast n) { g = n; t = 0; golpe(n); }

		/** O lugar de onde ele quer lutar: longe e alto, ou com o jogador bem na frente dos braços. */
		private Vec3 posto() {
			Vec3 d = position().subtract(alvo.position()).multiply(1, 0, 1);
			d = (d.lengthSqr() < .5 ? frente().scale(-1) : d.normalize()).yRot((float) lado);
			return alvo.position().add(d.scale(baixo ? GolpeGhast.PEGA_FRENTE : 19)).add(0, baixo ? GolpeGhast.PEGA_ABAIXO : 16 + Math.sin(tickCount * .05), 0);
		}

		@Override public void tick() {
			naFase++;
			encara(baixo || g == GolpeGhast.ABRACO || g == GolpeGhast.VARRE || g == GolpeGhast.ERROU ? null : alvo);
			if (g == GolpeGhast.NENHUM) {
				if (!canUse()) return;
				if (pedido != null) { feridos.clear(); muda(pedido); pedido = null; avisa(); return; }
				vira(alvo.position(), 6);
				voa(posto(), baixo ? .42 : .34);
				preso = horizontalCollision ? preso + 1 : Math.max(0, preso - 1);
				if (preso > 25) { preso = 0; lado = random.nextBoolean() ? 1 : -1; } else if (preso == 0) lado *= .97;
				if (espera-- > 0) return;
				if (espremido && (saida != null || baixo)) { if (baixo) fase(false); return; }      // entalado, só atira, e só se a boca estiver livre
				if (naFase > (baixo ? 320 : 400)) { fase(!baixo); return; }
				if (!getSensing().hasLineOfSight(alvo)) return;
				escolhe();
				if (g != GolpeGhast.NENHUM) avisa();
				return;
			}
			t++;
			switch (g) {
				case FOGO -> {
					vira(alvo.position(), 5);
					voa(posto(), .12);
					if (t < GolpeGhast.ATIRA) Poderes.particulas(GhastMutante.this, t % 2 == 0 ? ParticleTypes.FLAME : ParticleTypes.LARGE_SMOKE, boca(), 3, .5, .02);
					if (t == GolpeGhast.ATIRA || t == GolpeGhast.ATIRA_DE_NOVO && furioso()) atira(alvo);
				}
				case RAJADA -> {
					vira(alvo.position(), 6);
					voa(posto(), .1);
					if (t < GolpeGhast.RAJADA_DE) {
						if (t % 6 == 0) Poderes.som(GhastMutante.this, SoundEvents.FIRECHARGE_USE, 3, .5F + t * .02F);
						if (t % 2 == 0) Poderes.particulas(GhastMutante.this, ParticleTypes.FLAME, boca(), 4, .8, .03);
					} else if (!alvo.isAlive() || !canAttack(alvo)) t = GolpeGhast.fimDaRajada(NumerosGhast.bolas(), NumerosGhast.intervalo());
					else if ((t - GolpeGhast.RAJADA_DE) % NumerosGhast.intervalo() == 0 && (t - GolpeGhast.RAJADA_DE) / NumerosGhast.intervalo() < NumerosGhast.bolas()) cospe(alvo);
				}
				case LEQUE -> {
					para();
					if (t < GolpeGhast.LANCA) {
						vira(alvo.position(), 5);
						if (t > 6 && t % 2 == 0) for (int i = 0; i < 3; i++) Poderes.particulas(GhastMutante.this, ParticleTypes.FLAME, brasa(i), 2, .4, .02);
					}
					if (t == GolpeGhast.LANCA && alvo.isAlive() && canAttack(alvo)) lanca(alvo);
				}
				case VARRE -> {
					para();
					if (t < 18) vira(alvo.position(), 3);
					double y = chao(position());
					if (t < GolpeGhast.VARRE_DE && t % 4 == 0) for (int a = -80; a <= 80; a += 20) poeira(y, a, 1);
					if (t == GolpeGhast.VARRE_DE) Poderes.som(GhastMutante.this, SoundEvents.PLAYER_ATTACK_SWEEP, 4, .4F);
					if (t > GolpeGhast.VARRE_DE && t <= GolpeGhast.VARRE_ATE) { poeira(y, GolpeGhast.varrida(t), 8); varre(t, feridos); }
				}
				case CHAMA -> { para(); if (t == GolpeGhast.CHAMOU) chama(alvo); }
				case ABRACO -> abraca();
				default -> para();
			}
			if (t < (g == GolpeGhast.RAJADA ? GolpeGhast.fimDaRajada(NumerosGhast.bolas(), NumerosGhast.intervalo()) : g.fim)) return;
			GolpeGhast era = g;
			muda(GolpeGhast.NENHUM);
			espera = switch (era) { case ABRACO -> 50; case ERROU, RAJADA -> 40; default -> 32; };
			if (furioso()) espera = (int) Math.round(espera * NumerosGhast.pressa());
			if (era != GolpeGhast.CHAMA) golpes++;
			if (golpes >= 3) fase(!baixo);
		}
		private void para() { setDeltaMovement(getDeltaMovement().scale(.75)); }

		private void escolhe() {
			if (querChamar()) { muda(GolpeGhast.CHAMA); return; }
			Vec3 d = alvo.position().subtract(position());
			double longe = d.horizontalDistance();
			if (!baixo) { if (longe > 7 && longe < 46) deLonge(); else if (longe <= 7) fase(true); return; }
			if (d.y > -2.4 || d.y < -GolpeGhast.PEGA_ABAIXO - 1.5) return;        // ainda descendo
			boolean cabe = alvo.getBbWidth() < 1.5F && alvo.getBbHeight() < 2.7F && tickCount >= proximoAbraco;
			if (cabe && longe > 4.5 && longe < 11 && random.nextInt(5) < 3) { proximoAbraco = tickCount + 400; muda(GolpeGhast.ABRACO); }
			else if (longe > 2.5 && longe < 12) { feridos.clear(); muda(GolpeGhast.VARRE); }
		}
		private void deLonge() {
			GolpeGhast n = GolpeGhast.deLonge(ultimo, seguidos, furioso() ? NumerosGhast.pesoRajada() : 1, random.nextDouble());
			seguidos = n == ultimo ? seguidos + 1 : 1;
			ultimo = n;
			muda(n);
		}
		private void avisa() {
			switch (g) {
				case FOGO -> Poderes.som(GhastMutante.this, SoundEvents.FIRECHARGE_USE, 3, .5F);
				case RAJADA -> Poderes.som(GhastMutante.this, SoundEvents.WARDEN_SONIC_CHARGE, 4, .6F);
				case LEQUE -> Poderes.som(GhastMutante.this, SoundEvents.RESPAWN_ANCHOR_CHARGE, 4, .5F);
				case CHAMA -> Poderes.som(GhastMutante.this, SoundEvents.ELDER_GUARDIAN_CURSE, 3, .6F);
				default -> Poderes.som(GhastMutante.this, SoundEvents.RAVAGER_ROAR, 3, .5F);
			}
		}

		private void abraca() {
			if (t < GolpeGhast.FECHA) {        // braços abertos: ainda se ajeita, mais devagar que alguém correndo
				vira(alvo.position(), 3);
				Vec3 falta = alvo.position().subtract(ponto(0, -GolpeGhast.PEGA_ABAIXO, GolpeGhast.PEGA_FRENTE));
				voa(position().add(falta), .2);
				if (t % 5 == 0) Poderes.particulas(GhastMutante.this, ParticleTypes.CRIT, alvo.position().add(0, .2, 0), 8, 1.8, .05);
				return;
			}
			setDeltaMovement(t < GolpeGhast.PRENDE ? getDeltaMovement().scale(.6) : Vec3.ZERO);       // a partir daqui não persegue mais: dá para correr para fora
			if (t == GolpeGhast.FECHA) Poderes.som(GhastMutante.this, SoundEvents.PLAYER_ATTACK_SWEEP, 3, .4F);
			if (t == GolpeGhast.PRENDE) {
				if (!agarra(alvo)) { muda(GolpeGhast.ERROU); return; }
				Poderes.som(GhastMutante.this, SoundEvents.SLIME_ATTACK, 3, .5F);
			}
			if (t < GolpeGhast.PRENDE || t > GolpeGhast.SOLTA) return;
			LivingEntity e = preso();
			if (e == null) { largar(); return; }
			if (danoNoAbraco >= NumerosGhast.solta() || !canAttack(e) || !e.canBeSeenAsEnemy()) { largar(); return; }
			for (int a : GolpeGhast.APERTOS) if (t == a) {
				bate(e, NumerosGhast.aperto());
				Poderes.som(GhastMutante.this, SoundEvents.SLIME_BLOCK_BREAK, 2, .5F);
				Poderes.particulas(e, ParticleTypes.CRIT, e.getBoundingBox().getCenter(), 10, .6, .1);
			}
			if (t == GolpeGhast.SOLTA) { abraco.arremessa(); Poderes.som(GhastMutante.this, SoundEvents.SLIME_JUMP, 3, .5F); }
		}
		private void largar() { if (abraco != null) abraco.solta(); muda(GolpeGhast.ERROU); }
	}

	/** Sem alvo, passeia devagar, com as pontas dos tentáculos perto do chão. */
	private class Vaga extends Goal {
		private Vec3 destino;
		private int ate;
		Vaga() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
		@Override public boolean canUse() { return true; }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public void start() { destino = null; }
		@Override public void tick() {
			if (destino == null || tickCount > ate || horizontalCollision) {
				ate = tickCount + 120 + random.nextInt(120);
				Vec3 p = position().add((random.nextDouble() - .5) * 32, 0, (random.nextDouble() - .5) * 32);
				destino = new Vec3(p.x, chao(p) + 12, p.z);
				if (!level().isLoaded(BlockPos.containing(destino)) || !livre(getBoundingBox().move(destino.subtract(position())))) destino = new Vec3(getX(), chao(position()) + 12, getZ());
			}
			if (destino.subtract(position()).horizontalDistanceSqr() > 4) vira(destino, 2);
			voa(destino, .12);
		}
	}
}
