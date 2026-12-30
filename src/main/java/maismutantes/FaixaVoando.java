package maismutantes;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.registries.RegistryObject;

/** As faixas no ar, da Múmia ou do item. Não machucam: enrolam o primeiro que acertam. */
public class FaixaVoando extends ThrowableProjectile {
	public static RegistryObject<EntityType<FaixaVoando>> TIPO;
	private static final int LIMITE = 14;
	private int prende = 40;

	public FaixaVoando(EntityType<? extends FaixaVoando> t, Level m) { super(t, m); }
	static void registrar() { TIPO = MaisMutantes.TIPOS.register("faixa_voando", () -> EntityType.Builder.<FaixaVoando>of(FaixaVoando::new, MobCategory.MISC).sized(.6F, .6F).noSave().noSummon().clientTrackingRange(5).updateInterval(2).build("faixa_voando")); }

	static FaixaVoando lanca(LivingEntity dono, Vec3 de, Vec3 rumo, int prende) {
		FaixaVoando f = TIPO.get().create(dono.level());
		if (f == null) return null;
		f.setOwner(dono);
		f.prende = prende;
		f.setPos(de);
		f.shoot(rumo.x, rumo.y, rumo.z, 1.1F, 0);
		dono.level().addFreshEntity(f);
		Poderes.som(dono, SoundEvents.FISHING_BOBBER_THROW, 1.5F, .5F);
		return f;
	}
	@Override protected boolean canHitEntity(Entity e) {
		if (!super.canHitEntity(e) || !(e instanceof LivingEntity v) || v instanceof Naco) return false;
		return getOwner() instanceof Player j ? ItemMutante.vale(v, j) : !(v instanceof Mutante);
	}
	@Override protected void onHitEntity(EntityHitResult r) {
		if (level().isClientSide || !(r.getEntity() instanceof LivingEntity e)) return;
		if (Enrolado.prende(e, prende)) return;
		if (getOwner() instanceof LivingEntity d) Poderes.som(d, SoundEvents.WOOL_BREAK, 1, 1.2F);       // chefe, mutante ou quem acabou de se soltar
	}
	@Override protected void onHit(HitResult r) {
		super.onHit(r);
		if (level().isClientSide) return;
		farrapos();
		discard();
	}
	private void farrapos() { if (level() instanceof ServerLevel s) s.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SANDSTONE.defaultBlockState()), getX(), getY() + .3, getZ(), 12, .3, .3, .3, .05); }
	@Override public void tick() {
		super.tick();
		if (!level().isClientSide && !isRemoved() && tickCount > LIMITE) { farrapos(); discard(); }
	}
	@Override protected float getGravity() { return .005F; }
	@Override protected void defineSynchedData() { }
}
