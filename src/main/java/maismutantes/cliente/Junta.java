package maismutantes.cliente;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;

/** Giros de uma peça sem se perder nos ângulos: o jogo guarda três ângulos, e somá-los só funciona em peças retas. */
final class Junta {
	private Junta() { }

	static Quaternionf graus(float x, float y, float z) { return new Quaternionf().rotationZYX(z * Mth.DEG_TO_RAD, y * Mth.DEG_TO_RAD, x * Mth.DEG_TO_RAD); }
	static Quaternionf de(ModelPart p) { return new Quaternionf().rotationZYX(p.zRot, p.yRot, p.xRot); }
	/** Conta própria: a do JOML 1.10.5 (getEulerAnglesZYX) devolve ângulos errados quando a peça gira em mais de um eixo. */
	static void poe(ModelPart p, Quaternionf q) {
		q.normalize();
		p.setRotation((float) Math.atan2(2 * (q.y * q.z + q.w * q.x), 1 - 2 * (q.x * q.x + q.y * q.y)), (float) Math.asin(Mth.clamp(2 * (q.w * q.y - q.x * q.z), -1, 1)), (float) Math.atan2(2 * (q.x * q.y + q.w * q.z), 1 - 2 * (q.y * q.y + q.z * q.z)));
	}
	/** Gira em volta dos eixos da própria peça. */
	static void dentro(ModelPart p, float x, float y, float z) { poe(p, de(p).rotateZYX(z, y, x)); }
	/** Gira em volta dos eixos de quem a segura. */
	static void fora(ModelPart p, float x, float y, float z) { poe(p, new Quaternionf().rotationZYX(z, y, x).mul(de(p))); }
}
