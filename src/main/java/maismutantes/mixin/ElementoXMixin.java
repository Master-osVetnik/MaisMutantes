package maismutantes.mixin;

import maismutantes.Especie;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Quando o Mutant Monsters não tem mutante para o bicho atingido pelo Elemento X, oferece o nosso. O Porco-Aranha continua valendo. Os do Nether só vêm do Mutagênico. */
@Pseudo
@Mixin(targets = "fuzs.mutantmonsters.world.effect.ChemicalXMobEffect", remap = false)
public abstract class ElementoXMixin {
	@Inject(method = "getMutantOf", at = @At("RETURN"), cancellable = true, remap = false)
	private static void maismutantes$oferece(LivingEntity alvo, CallbackInfoReturnable<EntityType<?>> r) {
		if (r.getReturnValue() != null || alvo.isBaby()) return;
		Especie e = Especie.queVemDe(alvo.getType());
		if (e == null || e.nether) return;
		if (alvo instanceof net.minecraft.world.entity.animal.axolotl.Axolotl a) maismutantes.AxoloteMutante.lembra(a);
		r.setReturnValue(e.tipo.get());
	}
}
