package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.nio.file.Files;
import java.nio.file.Path;
import maismutantes.Besta.Estado;
import org.junit.jupiter.api.Test;

/** Monta e mexe os modelos fora do jogo, e grava as faces em build/bestas.txt; arte/ver_hoglin_zoglin.py as desenha. */
class ModeloBestaTest {
	static class Anota implements VertexConsumer {
		final StringBuilder s; int n; String tinta; boolean solta;       // solta: a pele pode repetir além da borda (a do Strider repete)
		Anota(StringBuilder s) { this.s = s; }
		@Override public void vertex(float x, float y, float z, float r, float g, float b, float a, float u, float v, int marca, int luz, float nx, float ny, float nz) {
			for (float q : new float[] {x, y, z, u, v}) assertTrue(Float.isFinite(q));
			assertTrue(solta || u > -.001 && u < 1.001 && v > -.001 && v < 1.001, tinta + " fora da textura: " + u + " " + v);
			if (n++ % 4 == 0) s.append("\nF ").append(tinta);
			s.append(' ').append(x).append(' ').append(y).append(' ').append(z).append(' ').append(u).append(' ').append(v);
		}
		@Override public VertexConsumer vertex(double x, double y, double z) { return this; }
		@Override public VertexConsumer color(int r, int g, int b, int a) { return this; }
		@Override public VertexConsumer uv(float u, float v) { return this; }
		@Override public VertexConsumer overlayCoords(int u, int v) { return this; }
		@Override public VertexConsumer uv2(int u, int v) { return this; }
		@Override public VertexConsumer normal(float x, float y, float z) { return this; }
		@Override public void endVertex() { }
		@Override public void defaultColor(int r, int g, int b, int a) { }
		@Override public void unsetDefaultColor() { }
	}
	private static void grava(StringBuilder s, String nome, Forma f) {
		s.append("\nQ ").append(nome);
		for (Forma.Tinta t : f.tintas) { Anota a = new Anota(s); a.tinta = t.textura(); f.desenha(t, new PoseStack(), a, 0, 0, 1, 1, 1, 1); assertTrue(a.n > 0 && a.n % 4 == 0); }
	}

	@Test void poses() throws Exception {
		StringBuilder s = new StringBuilder();
		Object[][] casos = {
			{"hoglin", Estado.NADA, 0F}, {"hoglin", Estado.NADA, -1F}, {"hoglin", Estado.CABECADA, 8F}, {"hoglin", Estado.CABECADA, 12F}, {"hoglin", Estado.AVISO, 30F}, {"hoglin", Estado.AVISO, 46F},
			{"hoglin", Estado.CORRIDA, 4F}, {"hoglin", Estado.ARREMESSO, 5F}, {"hoglin", Estado.BATIDA, 3F}, {"hoglin", Estado.TONTO, 15F},
			{"zoglin", Estado.NADA, 0F}, {"zoglin", Estado.NADA, -1F}, {"zoglin", Estado.ATAQUE, 11F}, {"zoglin", Estado.ATAQUE, 16F}, {"zoglin", Estado.ATAQUE, 28F},
			{"zoglin", Estado.CAIDO, 12F}, {"zoglin", Estado.CAIDO, 45F}, {"zoglin", Estado.LEVANTA, 20F}, {"zoglin", Estado.LEVANTA, 36F}, {"zoglin", Estado.LEVANTA, 55F}};
		for (Object[] c : casos) {
			ModeloBesta m = new ModeloBesta((String) c[0]);
			float t = (float) c[2];
			m.anima(t < 0 ? 5 : 0, t < 0 ? .8F : 0, 10, 0, 0, (Estado) c[1], Math.max(0, t), c[1] == Estado.LEVANTA);
			grava(s, c[0] + "_" + c[1] + "_" + (int) t, m.forma);
		}
		grava(s, "elmo_de_presas", new Forma("elmo_de_presas", (t, x, y) -> false));
		grava(s, "colar_osso_furioso", Forma.vestida("colar_osso_furioso"));
		// Nenhum instante pode dar pose quebrada
		for (String b : new String[] {"hoglin", "zoglin"}) for (Estado e : Estado.values()) {
			boolean dele = e == Estado.NADA || (e.ordinal() < Estado.ATAQUE.ordinal()) == b.equals("hoglin");
			if (!dele) continue;
			ModeloBesta m = new ModeloBesta(b);
			for (float t = 0; t < 70; t += .25F) { m.anima(t, 1, t, 90, -60, e, t, true); grava(new StringBuilder(), "x", m.forma); }
		}
		Files.createDirectories(Path.of("build"));
		Files.writeString(Path.of("build/bestas.txt"), s.toString());
	}

	@Test void compasso() {
		assertEquals(15, Filme.liga(16, 0, 0, 16, 15, 28, 22, 40, 30), 1e-4);
		assertEquals(22, Filme.liga(28, 0, 0, 16, 15, 28, 22, 40, 30), 1e-4);
		assertEquals(30, Filme.liga(99, 0, 0, 16, 15, 28, 22, 40, 30), 1e-4);
	}
}
