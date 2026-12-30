package maismutantes;

import net.minecraft.world.phys.Vec3;

/** A conta do arco do vômito: a mesma no servidor, que decide quem é molhado, e no desenho das gotas. */
public final class ArcoVomito {
	private ArcoVomito() { }
	private static final double GRAVIDADE = .05;
	/** Onde está uma gota depois de "t" ticks no ar. */
	public static Vec3 onde(Vec3 rumo, double t) { return new Vec3(rumo.x * t, rumo.y * t - GRAVIDADE * t * t / 2, rumo.z * t); }
	/** O rumo que faz a gota sair de um ponto e cair no outro. */
	public static Vec3 mira(Vec3 de, Vec3 ate) {
		Vec3 d = ate.subtract(de);
		double t = 8 + d.horizontalDistance() * 1.3;
		return new Vec3(d.x / t, d.y / t + GRAVIDADE * t / 2, d.z / t);
	}
}
