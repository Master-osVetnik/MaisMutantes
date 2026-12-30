package maismutantes.mixin;

import maismutantes.cliente.SonarCliente;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Sonar: a cor do contorno, monstro ou calmo. Só existe no computador de quem joga. */
@Mixin(Entity.class)
public abstract class CorDoContornoMixin {
	@Inject(method = {"getTeamColor", "m_19876_"}, at = @At("HEAD"), cancellable = true, remap = false)
	private void maismutantes$cor(CallbackInfoReturnable<Integer> r) {
		Entity e = (Entity) (Object) this;
		if (e.level().isClientSide && SonarCliente.mostra(e)) r.setReturnValue(SonarCliente.cor(e));
	}
}
