package maismutantes.mixin;

import maismutantes.SobreLava;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Lava firme para o Strider Mutante e para as Botas de Strider. Os dois nomes são do desenvolvimento e do jogo instalado. */
@Mixin(LiquidBlock.class)
public abstract class LavaMixin {
	@Inject(method = {"getCollisionShape", "m_5939_"}, at = @At("HEAD"), cancellable = true, remap = false)
	private void maismutantes$firme(BlockState s, BlockGetter mundo, BlockPos p, CollisionContext c, CallbackInfoReturnable<VoxelShape> r) {
		VoxelShape v = SobreLava.chao(s, mundo, p, c);
		if (v != null) r.setReturnValue(v);
	}
}
