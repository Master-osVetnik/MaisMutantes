package maismutantes;

import net.minecraft.world.entity.AreaEffectCloud;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.Level;

/** A nuvem do prolongado: dura 30 segundos, encolhe sozinha e encolhe mais a cada bicho transformado, como as do jogo. */
public class NuvemMutagenica extends AreaEffectCloud {
	public NuvemMutagenica(EntityType<? extends NuvemMutagenica> tipo, Level mundo) { super(tipo, mundo); }

	public NuvemMutagenica(Level mundo, double x, double y, double z) {
		this(Mutagenico.NUVEM.get(), mundo);
		setPos(x, y, z);
		setRadius(3);
		setRadiusOnUse(-.5F);
		setWaitTime(10);
		setDuration(600);
		setRadiusPerTick(-getRadius() / getDuration());
		setFixedColor(Mutagenico.COR);
	}

	@Override public void tick() {
		super.tick();
		if (level().isClientSide || isRemoved() || isWaiting() || tickCount % 5 != 0) return;
		for (Mob m : level().getEntitiesOfClass(Mob.class, getBoundingBox())) {
			double x = m.getX() - getX(), z = m.getZ() - getZ();
			if (x * x + z * z > getRadius() * getRadius() || !Mutacao.comecar(m)) continue;
			if (getRadius() + getRadiusOnUse() < .5F) { discard(); return; }
			setRadius(getRadius() + getRadiusOnUse());
		}
	}
}
