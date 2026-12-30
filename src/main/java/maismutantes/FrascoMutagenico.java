package maismutantes;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;

/** O frasco no ar. Não fere ninguém: ao quebrar, transforma os bichos em volta (arremessável) ou deixa a nuvem (prolongado). */
public class FrascoMutagenico extends ThrowableItemProjectile {
	public FrascoMutagenico(EntityType<? extends FrascoMutagenico> tipo, Level mundo) { super(tipo, mundo); }
	public FrascoMutagenico(Level mundo, LivingEntity dono) { super(Mutagenico.FRASCO.get(), dono, mundo); }
	public FrascoMutagenico(Level mundo, double x, double y, double z) { super(Mutagenico.FRASCO.get(), x, y, z, mundo); }

	@Override protected Item getDefaultItem() { return Mutagenico.ARREMESSAVEL.get(); }
	@Override protected float getGravity() { return .05F; }

	@Override protected void onHit(HitResult r) {
		super.onHit(r);
		if (!(level() instanceof ServerLevel s) || isRemoved()) return;
		Entity atingido = r instanceof EntityHitResult e ? e.getEntity() : null;
		if (getItem().is(Mutagenico.PROLONGADO.get())) {
			// Acertando um bicho em cheio, a nuvem nasce nos pés dele: na altura do frasco ela passaria por cima
			NuvemMutagenica n = new NuvemMutagenica(s, getX(), atingido == null ? getY() : atingido.getY(), getZ());
			if (getOwner() instanceof LivingEntity dono) n.setOwner(dono);
			s.addFreshEntity(n);
		} else {
			// O mesmo alcance das poções de arremessar do jogo: 4 blocos
			int quantos = 0;
			for (Mob m : s.getEntitiesOfClass(Mob.class, getBoundingBox().inflate(4, 2, 4), m -> m == atingido || m.distanceToSqr(this) < 16)) if (Mutacao.comecar(m)) quantos++;
			// Acertou em cheio quem não tem mutante e não mudou ninguém: o frasco não quebra, cai no chão e pode ser usado de novo
			if (quantos == 0 && atingido != null) {
				if (!(getOwner() instanceof Player j && j.getAbilities().instabuild)) spawnAtLocation(getItem().copyWithCount(1));
				s.playSound(null, getX(), getY(), getZ(), SoundEvents.GLASS_HIT, SoundSource.NEUTRAL, 1, 1.2F);
				discard();
				return;
			}
		}
		s.levelEvent(2002, blockPosition(), Mutagenico.COR);       // cacos, som e respingos das poções do jogo, na nossa cor
		discard();
	}
}
