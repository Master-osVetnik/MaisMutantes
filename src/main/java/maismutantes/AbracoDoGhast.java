package maismutantes;

import java.util.List;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundSetPassengersPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingFallEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.fml.DistExecutor;
import org.joml.Vector3f;

/**
 * O lugar invisível entre os braços do Ghast: quem é pego "monta" nele. Cada computador calcula o caminho sozinho, pelo relógio do golpe,
 * e por isso o movimento é liso em LAN. Não é o próprio Ghast que carrega o jogador: se fosse, sair do mundo no meio do abraço o levaria junto.
 */
public class AbracoDoGhast extends Entity {
	private static final EntityDataAccessor<Integer> GHAST = SynchedEntityData.defineId(AbracoDoGhast.class, EntityDataSerializers.INT);
	/** De quanto o jogador estava fora do lugar ideal ao ser pego; some enquanto ele é erguido. */
	private static final EntityDataAccessor<Vector3f> DESVIO = SynchedEntityData.defineId(AbracoDoGhast.class, EntityDataSerializers.VECTOR3);
	/** Até quando a próxima queda é amparada (tempo do mundo). Salvo com o jogador: vale também se ele sair no meio do abraço. */
	private static final String AMPARO = MaisMutantes.ID + ":amparo_do_ghast";
	private static final double PASSO = 1.3;

	private Vec3 origem = Vec3.ZERO;
	private int longe;
	private boolean avisou;

	public AbracoDoGhast(EntityType<? extends AbracoDoGhast> t, Level m) { super(t, m); noPhysics = true; }

	static void ligar() {
		MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent ev) -> { if (ev.getEntity().getVehicle() instanceof AbracoDoGhast a) a.solta(); });
		MinecraftForge.EVENT_BUS.addListener(AbracoDoGhast::queda);
	}

	/** Prende a criatura, tirando-a antes da montaria, da cama ou do voo de élitros. Null se algo impedir. */
	static AbracoDoGhast prende(GhastMutante g, LivingEntity e) {
		if (e.isPassenger()) e.stopRiding();
		if (e.isPassenger()) return null;
		if (e.isSleeping()) e.stopSleeping();
		if (e instanceof net.minecraft.world.entity.player.Player j && j.isFallFlying()) j.stopFallFlying();
		AbracoDoGhast a = GhastMutante.ABRACO.get().create(g.level());
		if (a == null) return null;
		a.setPos(e.position());
		a.origem = e.position();
		a.entityData.set(GHAST, g.getId());
		a.entityData.set(DESVIO, e.position().subtract(g.lugarDoPreso(GolpeGhast.PRENDE)).toVector3f());
		if (!g.level().addFreshEntity(a)) return null;
		if (!e.startRiding(a, true)) { a.discard(); return null; }
		ampara(e);
		return a;
	}

	private static void ampara(LivingEntity e) { e.getPersistentData().putLong(AMPARO, e.level().getGameTime() + 400); e.fallDistance = 0; }

	/** A queda depois do abraço dói pouco e nunca mata: ele foi jogado sem poder escolher, e os apertos já feriram. Vale uma vez. */
	private static void queda(LivingFallEvent ev) {
		LivingEntity e = ev.getEntity();
		if (e.level().isClientSide || !e.getPersistentData().contains(AMPARO)) return;
		boolean vale = e.getPersistentData().getLong(AMPARO) >= e.level().getGameTime();
		if (vale && ev.getDistance() <= 3) return;
		e.getPersistentData().remove(AMPARO);
		if (!vale) return;
		double maior = Math.max(0, Math.min(NumerosGhast.queda(), Math.floor(e.getHealth()) - 2));
		ev.setDistance((float) Math.min(ev.getDistance(), 3 + maior));
		ev.setDamageMultiplier(Math.min(1, ev.getDamageMultiplier()));
	}

	private GhastMutante ghast() { return level().getEntity(entityData.get(GHAST)) instanceof GhastMutante g && g.isAlive() ? g : null; }

	@Override public void tick() {
		GhastMutante g = ghast();
		Entity e = getFirstPassenger();
		if (!level().isClientSide) {
			if (e == null || !e.isAlive()) { discard(); return; }
			// O Ghast morreu, sumiu, foi interrompido ou o relógio parou: solta na hora
			if (g == null || g.level() != level() || g.golpe() != GolpeGhast.ABRACO || tickCount > GolpeGhast.SOLTA - GolpeGhast.PRENDE + 10) { solta(); return; }
			e.setShiftKeyDown(false);        // agachar não desce: é preciso bater nele, usar uma pérola ou esperar
			e.fallDistance = 0;
		}
		if (g == null || g.golpe() != GolpeGhast.ABRACO) return;
		float t = Math.max(GolpeGhast.PRENDE, g.tempoGolpe(0));
		Vec3 destino = g.lugarDoPreso(t).add(new Vec3(entityData.get(DESVIO)).scale(GolpeGhast.sobra(t))), d = destino.subtract(position());
		if (d.lengthSqr() > PASSO * PASSO) d = d.normalize().scale(PASSO);
		if (e != null) d = Entity.collideBoundingBox(e, d, e.getDimensions(e.getPose()).makeBoundingBox(position()), level(), List.of());      // para nos blocos, como quem anda
		setPos(position().add(d));
		if (level().isClientSide) {
			if (!avisou && e != null) { avisou = true; int id = e.getId(); DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> maismutantes.cliente.DesenhistaGhast.avisaPreso(id)); }
			return;
		}
		longe = position().distanceToSqr(destino) > 9 ? longe + 1 : 0;
		if (longe > 12) solta();        // há uma parede no caminho: os braços escorregam
	}

	/** Larga onde está. */
	void solta() { larga(null); }

	/** Joga para o alto, uns 12 blocos, de volta para perto de onde o jogador foi pego. */
	void arremessa() {
		Vec3 d = origem.subtract(position()).multiply(.095, 0, .095);
		larga(new Vec3(limita(d.x), 1.5, limita(d.z)));
	}
	private static double limita(double v) { return Math.max(-1, Math.min(1, v)); }

	private void larga(Vec3 impulso) {
		if (level().isClientSide || isRemoved()) return;
		for (Entity e : List.copyOf(getPassengers())) {
			e.stopRiding();
			if (e instanceof LivingEntity v) ampara(v);
			// Avisa já que ele desceu; senão o impulso chegaria antes e se perderia
			if (level() instanceof ServerLevel s) s.getChunkSource().broadcastAndSend(this, new ClientboundSetPassengersPacket(this));
			e.setDeltaMovement(impulso == null ? Vec3.ZERO : impulso);
			e.hurtMarked = true;
			e.hasImpulse = true;
		}
		discard();
	}

	// ---- montaria sem cara de montaria ----------------------------------------------------------------------------
	@Override protected void positionRider(Entity e, MoveFunction f) { if (hasPassenger(e)) f.accept(e, getX(), getY(), getZ()); }
	@Override public Vec3 getDismountLocationForPassenger(LivingEntity e) { return e.position(); }
	@Override public boolean shouldRiderSit() { return false; }
	@Override public boolean canRiderInteract() { return true; }
	@Override protected boolean canAddPassenger(Entity e) { return getPassengers().isEmpty(); }
	/** A posição vem da conta acima; a do servidor só serve enquanto o Ghast não apareceu neste computador. */
	@Override public void lerpTo(double x, double y, double z, float a, float b, int n, boolean t) { if (ghast() == null) setPos(x, y, z); }

	@Override protected void defineSynchedData() { entityData.define(GHAST, 0); entityData.define(DESVIO, new Vector3f()); }
	@Override protected void readAdditionalSaveData(CompoundTag n) { }
	@Override protected void addAdditionalSaveData(CompoundTag n) { }
}
