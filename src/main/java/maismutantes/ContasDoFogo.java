package maismutantes;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** NETHER strider, NETHER blaze: contas puras, separadas das entidades para o JUnit provar sem abrir o Minecraft. */
public final class ContasDoFogo {
	private ContasDoFogo() { }

	/** Quadril de cada jogador (frente, trás), em pontos do modelo aprovado e no espaço do corpo: "assentos" de modelos/strider.json. O gramado fica em y = -12,4. */
	public static final double[][] ASSENTOS = {{-3, -14.4, -12.6}, {-7.5, -14.4, 11}};
	private static final double INCLINA = Math.toRadians(-3), CORPO = -14;
	/** Quadros da animação de andar. */
	public static final int QUADROS = 28;

	/** Quadril do lugar i, em blocos, com o bicho virado para o sul: x (negativo = direita dele), altura e para a frente. */
	public static Vec3 assento(int i, double balanco) {
		double[] a = ASSENTOS[i];
		double y = CORPO + a[1] * Math.cos(INCLINA) - a[2] * Math.sin(INCLINA), z = a[1] * Math.sin(INCLINA) + a[2] * Math.cos(INCLINA);
		return new Vec3(a[0] / 16, (24 - y) / 16 + balanco, -z / 16);
	}
	/** Quanto o corpo sobe a cada passo, em blocos, igual ao da animação: os jogadores acompanham. */
	public static double balanco(float quadro, float peso) { return peso * (.722 - .856 * Mth.cos(2 * Mth.TWO_PI * quadro / QUADROS)) / 16; }

	/** Anel de fogo: blocos por tique, raio ao nascer (o da roda), quanto cresce por tique e o maior raio. */
	public static final double VELOC = .55, NASCE = 1.5, CRESCE = .035, MAIOR = 3;
	/** Grossura do aro para cada lado. */
	private static final double ARO = .2;

	/** Raio do aro depois de t tiques. */
	public static double raio(float t) { return Math.min(MAIOR, NASCE + t * CRESCE); }

	/** Se o aro, com o ponto de baixo em "pe" e virado para "rumo", encosta no corpo. O miolo não queima. */
	static boolean toca(AABB corpo, Vec3 pe, Vec3 rumo, double raio) {
		Vec3 lado = new Vec3(-rumo.z, 0, rumo.x).normalize();
		AABB c = corpo.inflate(ARO + VELOC / 2, ARO, ARO + VELOC / 2);
		for (int i = 0; i < 48; i++) {
			double a = i * Math.PI / 24;
			if (c.contains(pe.add(lado.scale(Math.sin(a) * raio)).add(0, raio - Math.cos(a) * raio, 0))) return true;
		}
		return false;
	}
}
