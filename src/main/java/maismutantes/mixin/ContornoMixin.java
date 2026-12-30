package maismutantes.mixin;

import maismutantes.cliente.SonarCliente;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Sonar: contorno só na tela de quem usou. Os dois nomes são do desenvolvimento e do jogo instalado. */
@Mixin(Minecraft.class)
public abstract class ContornoMixin {
	@Inject(method = {"shouldEntityAppearGlowing", "m_91314_"}, at = @At("HEAD"), cancellable = true, remap = false)
	private void maismutantes$sonar(Entity e, CallbackInfoReturnable<Boolean> r) { if (SonarCliente.mostra(e)) r.setReturnValue(true); }
}
