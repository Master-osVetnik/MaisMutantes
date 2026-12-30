package maismutantes;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.Pose;
import net.minecraftforge.entity.PartEntity;

/** Um tentáculo em que dá para bater. A cabeça fica alta; é por aqui que o jogador a pé alcança o Ghast. Não segura ninguém nem empurra. */
public class ParteDoGhast extends PartEntity<GhastMutante> {
	private final EntityDimensions medida;
	/** Lugar em relação à base da cabeça: esquerda, cima e frente. */
	final double esquerda, cima, frente;

	ParteDoGhast(GhastMutante dono, float largura, float altura, double esquerda, double cima, double frente) {
		super(dono);
		medida = EntityDimensions.scalable(largura, altura);
		this.esquerda = esquerda; this.cima = cima; this.frente = frente;
		refreshDimensions();
	}

	@Override protected void defineSynchedData() { }
	@Override protected void readAdditionalSaveData(CompoundTag n) { }
	@Override protected void addAdditionalSaveData(CompoundTag n) { }
	@Override public boolean isPickable() { return getParent().isAlive(); }
	@Override public boolean hurt(DamageSource fonte, float dano) { return getParent().hurt(fonte, dano); }
	@Override public boolean is(Entity e) { return this == e || getParent() == e; }
	@Override public EntityDimensions getDimensions(Pose p) { return medida; }
	@Override public boolean shouldBeSaved() { return false; }
}
