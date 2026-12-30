package maismutantes;

import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FlowingFluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.EntityCollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A superfície da lava, parada ou corrente, vira chão para o Strider Mutante e para quem calça as Botas de Strider (LavaMixin).
 * O jogo já faz algo assim para o Strider dele, mas só na lava parada e meio bloco abaixo da superfície.
 */
public final class SobreLava {
	private SobreLava() { }

	/** Degrau que se sobe andando: a lava corrente desce um pouco a cada bloco. */
	static final double DEGRAU = .6;

	/** Agachar não muda nada, de propósito: quem se agacha na beirada quer não cair, e afundar ali seria morte certa. Para mergulhar, tira-se a bota. */
	public static boolean anda(Entity e) {
		if (e instanceof StriderMutante) return true;
		return e instanceof Player j && !j.isSpectator() && !j.isPassenger() && !j.getAbilities().flying && BotasDeStrider.calca(j);
	}

	/** O chão deste bloco de lava para quem pergunta, ou null se vale a regra do jogo. */
	public static VoxelShape chao(BlockState s, BlockGetter mundo, BlockPos p, CollisionContext c) {
		if (!(c instanceof EntityCollisionContext x) || x.getEntity() == null) return null;
		FluidState f = s.getFluidState();
		if (!f.is(FluidTags.LAVA) || !anda(x.getEntity())) return null;
		double alto = f.getHeight(mundo, p);
		AABB corpo = x.getEntity().getBoundingBox().deflate(1e-4);
		boolean dentro = corpo.intersects(p.getX(), p.getY(), p.getZ(), p.getX() + 1, p.getY() + alto, p.getZ() + 1);
		return firme(x.getEntity().getY(), p.getY() + alto, dentro) ? Shapes.box(0, 0, 0, 1, alto, 1) : Shapes.empty();
	}

	/** Só é chão para quem está em cima ou a um degrau dela; quem já está dentro não fica preso. */
	static boolean firme(double pes, double topo, boolean dentro) { return !dentro && pes >= topo - DEGRAU; }

	private static boolean caindo(FluidState f) { return f.hasProperty(FlowingFluid.FALLING) && f.getValue(FlowingFluid.FALLING); }

	/** Se foi parar dentro da lava, sobe devagar até a superfície. Só mexe na altura, nunca para os lados; cachoeira de lava não serve de escada. */
	static void sobe(Entity e) {
		if (!anda(e)) return;
		var m = e.level();
		BlockPos p = e.blockPosition();
		FluidState f = m.getFluidState(p);
		if (!f.is(FluidTags.LAVA) || caindo(f)) return;
		for (int i = 0; i < 16; i++) { FluidState g = m.getFluidState(p.above()); if (!g.is(FluidTags.LAVA) || caindo(g)) break; p = p.above(); f = g; }
		double falta = p.getY() + f.getHeight(m, p) - e.getY();
		if (falta < 1e-3) return;
		Vec3 v = e.getDeltaMovement();
		e.setDeltaMovement(v.x, Math.max(v.y, Math.min(.14, falta + .01)), v.z);
		e.fallDistance = 0;
	}

	/** Se há lava logo abaixo dos pés ou na altura deles. */
	static boolean pisa(Entity e) {
		return e.level().getFluidState(BlockPos.containing(e.getX(), e.getY() - .2, e.getZ())).is(FluidTags.LAVA) || e.level().getFluidState(e.blockPosition()).is(FluidTags.LAVA);
	}
}
