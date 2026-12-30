package maismutantes.mixin;

import maismutantes.cliente.Brilho;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** O bicho que está virando mutante treme e clareia, inclusive a lã da ovelha. Só desenho. Os dois nomes são do desenvolvimento e do jogo instalado. */
@Mixin(LivingEntityRenderer.class)
public abstract class BrilhoMixin {
	@Inject(method = {"getOverlayCoords", "m_115338_"}, at = @At("HEAD"), cancellable = true, remap = false)
	private static void maismutantes$brilha(LivingEntity e, float branco, CallbackInfoReturnable<Integer> r) {
		float f = Brilho.forca(e);
		if (f > branco) r.setReturnValue(OverlayTexture.pack(OverlayTexture.u(f), OverlayTexture.v(false)));
	}

	@Inject(method = {"isShaking", "m_5936_"}, at = @At("HEAD"), cancellable = true, remap = false)
	private void maismutantes$treme(LivingEntity e, CallbackInfoReturnable<Boolean> r) { if (Brilho.treme(e)) r.setReturnValue(true); }
}
