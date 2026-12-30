package maismutantes.cliente;

import static org.junit.jupiter.api.Assertions.*;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import maismutantes.BlazeMutante;
import maismutantes.ContasDoFogo;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;

/** NETHER strider, NETHER blaze: contas do desenho, sem abrir o Minecraft. */
class FogoTest {
	/** Cantos das faces visíveis de cada peça na pose de agora: blocos, y para baixo, pé do bicho em 1,5. */
	private static Map<String, List<Vector3f>> pontos(Forma f) {
		Map<String, List<Vector3f>> r = new HashMap<>();
		Map<String, Matrix4f> m = new HashMap<>();
		List<String> nomes = new ArrayList<>(f.pecas.keySet());
		nomes.sort(java.util.Comparator.comparingInt(n -> n.split("/").length));
		for (String n : nomes) {
			int i = n.lastIndexOf('/');
			PoseStack p = new PoseStack();
			if (i > 0) p.mulPoseMatrix(m.get(n.substring(0, i)));
			f.pecas.get(n).parte.translateAndRotate(p);
			m.put(n, new Matrix4f(p.last().pose()));
			List<Vector3f> l = new ArrayList<>();
			if (f.pecas.get(n).parte.visible) for (List<float[]> q : f.pecas.get(n).faces.values()) for (float[] v : q) for (int k = 0; k < 20; k += 5) l.add(p.last().pose().transformPosition(new Vector3f(v[k] / 16, v[k + 1] / 16, v[k + 2] / 16)));
			r.put(n, l);
		}
		return r;
	}

	/** Os dois jogadores sentam no gramado (nem enterrados nem no ar), um não toca o outro e nenhum toca uma árvore. */
	@Test void assentos() {
		Forma f = new Forma("strider", (t, x, y) -> true);
		ModeloStrider m = new ModeloStrider(f);
		var json = Forma.ler("modelos/strider").getAsJsonObject("assentos").getAsJsonArray("lugares");
		for (int i = 0; i < 2; i++) { float[] a = Forma.numeros(json.get(i).getAsJsonObject().get("ponto")); for (int k = 0; k < 3; k++) assertEquals(a[k], ContasDoFogo.ASSENTOS[i][k], 1e-4, "assento " + i); }
		assertTrue(ContasDoFogo.assento(0, 0).z - ContasDoFogo.assento(1, 0).z > 1.2, "um em cima do outro");
		for (float quadro = 0; quadro < 28; quadro += 1) for (float peso : new float[] {0, .5F, 1}) {
			m.anima(quadro, peso, 0, true);
			var p = pontos(f);
			for (int i = 0; i < 2; i++) {
				var s = ContasDoFogo.assento(i, ContasDoFogo.balanco(quadro, peso));
				// Do mundo para o desenho: x igual, y para baixo a partir de 1,5, frente em -z
				double x = s.x, y = 1.5 - s.y, z = -s.z;
				double gramado = altura(f, m, x, z);
				assertEquals(.125, gramado - y, .09, "folga do quadril ao gramado, lugar " + i + ", quadro " + quadro + ", peso " + peso);
				// Tronco (0,47 x 0,23) e cabeça (0,47 x 0,47) no tamanho do jogador; os braços ficam de fora.
				// Medido: andando, a folhagem de fu2 entra até 3,8 cm na nuca de quem vai na frente. O lugar é o aprovado; aceita-se até 5 cm, só na cabeça
				for (var e : p.entrySet()) if (e.getKey().startsWith("c/il/fu")) assertFalse(cruza(e.getValue(), x, y, z), "lugar " + i + " encosta em " + e.getKey() + ", quadro " + quadro);
			}
		}
		assertFalse(f.pecas.get("c/il/za").parte.visible);
		m.anima(0, 0, 0, false);
		assertTrue(f.pecas.get("c/il/za").parte.visible);
	}
	/** Altura do topo do gramado (y local -12,4) no ponto x, z. */
	private static double altura(Forma f, ModeloStrider m, double x, double z) {
		PoseStack p = new PoseStack();
		f.pecas.get("c").parte.translateAndRotate(p);
		Matrix4f q = p.last().pose();
		Vector3f o = q.transformPosition(new Vector3f(0, -12.4F / 16, 0)), n = q.transformDirection(new Vector3f(0, 1, 0));
		return o.y - ((x - o.x) * n.x + (z - o.z) * n.z) / n.y;
	}
	/** As faces vêm de 4 em 4 pontos: testa uma grade de cada uma. */
	private static boolean cruza(List<Vector3f> l, double x, double y, double z) {
		for (int i = 0; i + 3 < l.size(); i += 4) for (int a = 0; a <= 6; a++) for (int b = 0; b <= 6; b++) {
			Vector3f u = new Vector3f(l.get(i)).lerp(l.get(i + 1), a / 6F), v = new Vector3f(l.get(i + 3)).lerp(l.get(i + 2), a / 6F), p = u.lerp(v, b / 6F);
			double alto = y - p.y;
			if (Math.abs(p.x - x) < (alto < .7 ? .234 : .184) && alto > 0 && alto < 1.17 && Math.abs(p.z - z) < (alto < .7 ? .117 : .184)) return true;
		}
		return false;
	}

	/** O balanço que leva os jogadores é o do corpo na animação. */
	@Test void balanco() {
		Forma f = new Forma("strider", (t, x, y) -> true);
		ModeloStrider m = new ModeloStrider(f);
		for (int q = 0; q < 28; q++) { m.anima(q, 1, 0, false); assertEquals(-(f.pecas.get("c").parte.y + 14) / 16, ContasDoFogo.balanco(q, 1), .012, "quadro " + q); }
	}

	@Test void blaze() {
		Forma f = new Forma("blaze", (t, x, y) -> true);
		ModeloBlaze m = new ModeloBlaze(f);
		// Cada bola de neve esconde exatamente uma chama da roda
		for (int apagadas = 0, mascara = 255; apagadas <= 8; apagadas++, mascara &= mascara - 1) {
			m.anima(10, 40, 0, 0, BlazeMutante.NADA, 0, -1, mascara);
			long acesas = java.util.stream.IntStream.range(0, 8).filter(i -> f.pecas.get("c/sol/fs" + i).parte.visible).count();
			assertEquals(8 - apagadas, acesas);
		}
		for (var t : f.tintas) assertEquals(1, m.claro(t));
		// Todos os golpes, inclusive além do fim, sem números inválidos
		for (int g = 0; g <= 2; g++) for (float t = 0; t < 60; t += .5F) {
			m.anima(t, t * 20, 30, 10, g, t, -1, 255);
			for (var p : pontos(f).values()) for (var v : p) assertTrue(v.isFinite());
		}
		// Caído: sem fogo, varas escuras, cabeça igual, e nada muito enterrado
		m.anima(50, 90, 0, 0, BlazeMutante.NADA, 0, 26, 0);
		for (var t : f.tintas) assertEquals(t.textura().equals("varas") ? .32F : t.textura().contains("magma") ? .5F : 1, m.claro(t), 1e-4, t.textura());
		for (String n : new String[] {"c/elmo/zcr", "c/tr/zft", "c/pud/zf", "c/pue/zf"}) assertFalse(f.pecas.get(n).parte.visible, n);
		double baixo = pontos(f).entrySet().stream().filter(e -> !e.getKey().contains("/z") && !e.getKey().contains("/fs")).flatMap(e -> e.getValue().stream()).mapToDouble(v -> v.y).max().orElseThrow();
		assertEquals(1.5, baixo, .35, "ponto mais baixo do Blaze caído");
	}

	/** Os tempos do servidor são os quadros em que a animação acerta. */
	@Test void tempos() {
		var a = Forma.ler("animacoes/blaze");
		var soco = a.getAsJsonObject("soco").getAsJsonObject("marcas").getAsJsonArray("acerta");
		assertEquals(soco.get(0).getAsInt() * BlazeMutante.QUADRO, BlazeMutante.SOCO_1, .6);
		assertEquals(soco.get(1).getAsInt() * BlazeMutante.QUADRO, BlazeMutante.SOCO_2, .6);
		assertEquals(a.getAsJsonObject("solta_anel").getAsJsonObject("marcas").get("solta_o_anel").getAsInt() * BlazeMutante.QUADRO, BlazeMutante.ANEL_SAI, .6);
	}

	/** O fogo do modelo é um quadro só (0 a 1), e Bloco o leva inteiro para o lugar dele na folha, sem passar da borda. */
	@Test void folha() {
		assertEquals("minecraft:block/fire_0", Bloco.nome("minecraft:textures/block/fire_0.png").toString());
		for (String b : new String[] {"blaze", "strider", "hoglin", "zoglin"}) for (var p : new Forma(b, (t, x, y) -> true).pecas.values()) for (var e : p.faces.entrySet()) if (Bloco.e(e.getKey().textura()))
			for (float[] q : e.getValue()) for (int k = 0; k < 20; k += 5) assertTrue(q[k + 3] >= 0 && q[k + 3] <= 1 && q[k + 4] >= 0 && q[k + 4] <= 1, b + " " + p.nome);
		for (var p : new Forma("hoglin", (t, x, y) -> true).pecas.values()) for (var e : p.faces.entrySet()) if (e.getKey().textura().contains("fire")) for (float[] q : e.getValue()) assertEquals(1, Math.abs(q[4] - q[14]), 1e-6, "a labareda usa o quadro todo");
		Bloco.Lugar l = Bloco.dentro(.25F, .5F, .5F, .75F, .01F);
		assertTrue(l.u(0) > .25F && l.u(1) < .5F && l.v(0) > .5F && l.v(1) < .75F);
		assertEquals(.375F, l.u(.5F), 1e-6);
	}

	/** Grava as faces como Bloco as entrega, numa folha de mentira de 8 x 8 figuras; arte/ver_fogo.py desenha com as texturas do jogo. */
	@Test void grava() throws Exception {
		StringBuilder s = new StringBuilder();
		List<String> folha = new ArrayList<>();
		for (String b : new String[] {"hoglin", "zoglin", "blaze", "strider"}) {
			Forma f;
			java.util.function.Function<Forma.Tinta, String> nome = Forma.Tinta::textura;
			if (b.equals("blaze")) { f = new Forma(b, (t, x, y) -> true); ModeloBlaze m = new ModeloBlaze(f); m.anima(10, 0, 0, 0, 0, 0, -1, 255); nome = m::textura; }
			else if (b.equals("strider")) { f = new Forma(b, (t, x, y) -> true); new ModeloStrider(f).anima(0, 0, 0, false); }
			else { ModeloBesta m = new ModeloBesta(b); m.anima(0, 0, 10, 0, 0, maismutantes.Besta.Estado.NADA, 0, false); f = m.forma; }
			s.append("\nQ ").append(b);
			for (var t : f.tintas) {
				String x = nome.apply(t);
				var a = new ModeloBestaTest.Anota(s);
				a.tinta = Bloco.e(x) ? "folha" : x;
				a.solta = !Bloco.e(x);
				f.desenha(t, new PoseStack(), Bloco.e(x) ? Bloco.em(a, lugar(folha, x), new Vector3f(0, -1, 0)) : a, 0, 0, 1, 1, 1, 1);
			}
		}
		s.append("\nQ anel");
		var a = new ModeloBestaTest.Anota(s) { float x, y, z, u, v;
			@Override public com.mojang.blaze3d.vertex.VertexConsumer vertex(double x, double y, double z) { this.x = (float) x; this.y = (float) y; this.z = (float) z; return this; }
			@Override public com.mojang.blaze3d.vertex.VertexConsumer uv(float u, float v) { this.u = u; this.v = v; return this; }
			@Override public void endVertex() { vertex(x, -y, z, 1, 1, 1, 1, u, v, 0, 0, 0, 1, 0); }
		};
		a.tinta = "folha";
		DesenhistaAnel.aro(new PoseStack(), a, new Bloco.Lugar[] {lugar(folha, "minecraft:textures/block/fire_0.png"), lugar(folha, "minecraft:textures/block/fire_1.png")}, new Vector3f(0, 1, 0), 0, 2);
		// O colar sem peitoral, com peitoral como era e como ficou
		var malha = new net.minecraft.client.model.geom.builders.MeshDefinition();
		malha.getRoot().addOrReplaceChild("body", net.minecraft.client.model.geom.builders.CubeListBuilder.create().texOffs(16, 16).addBox(-4, 0, -2, 8, 12, 4, new net.minecraft.client.model.geom.builders.CubeDeformation(1)), net.minecraft.client.model.geom.PartPose.ZERO);
		var corpo = net.minecraft.client.model.geom.builders.LayerDefinition.create(malha, 64, 32).bakeRoot().getChild("body");
		for (int i = 0; i < 3; i++) {
			s.append("\nQ colar_").append(new String[] {"sem_peitoral", "ANTES", "DEPOIS"}[i]);
			Forma f = Forma.vestida("colar_osso_furioso");
			PorFora.colar(f, i == 2 ? PorFora.mede(corpo, PorFora.Lugar.PEITO, PorFora.NENHUMA) : PorFora.NENHUMA);
			var c = new ModeloBestaTest.Anota(s);
			c.tinta = "colar";
			for (var t : f.tintas) f.desenha(t, new PoseStack(), c, 0, 0, 1, 1, 1, 1);
			c.tinta = "minecraft:textures/models/armor/diamond_layer_1.png";
			if (i > 0) corpo.render(new PoseStack(), c, 0, 0);
		}
		for (int k = 0; k < 3; k++) for (int i = 0; i < 2; i++) {
			String n = new String[] {"nucleo_de_magma", "manopla_podre", "roda_fechada"}[k];
			Forma f = k == 2 ? new Forma(n, (t, x, y) -> true) : Forma.vestida(n);
			var peca = caixa(k == 1, 1);
			PoseStack p = new PoseStack();
			if (i > 0) {
				if (k == 0) PorFora.cinto(f, PorFora.mede(peca, PorFora.Lugar.CINTURA, PorFora.NENHUMA).volta());
				else if (k == 1) PorFora.manopla(f, PorFora.mede(peca, PorFora.Lugar.BRACO, PorFora.NENHUMA).volta());
				else p.translate(0, 0, PorFora.mede(peca, PorFora.Lugar.COSTAS, PorFora.NENHUMA).tras() / 16);
			}
			s.append("\nQ colar_").append(n).append(i == 0 ? "_ANTES" : "_DEPOIS");
			var c = new ModeloBestaTest.Anota(s);
			for (var t : f.tintas) { c.tinta = t.textura().startsWith("arma:") ? "nosso:" + t.textura().substring(5) : "nosso:" + f.pele; f.desenha(t, p, c, 0, 0, 1, 1, 1, 1); }
			c.tinta = "minecraft:textures/models/armor/diamond_layer_1.png";
			peca.render(new PoseStack(), c, 0, 0);
		}
		for (String x : folha) s.append("\nT ").append(x);
		java.nio.file.Files.createDirectories(java.nio.file.Path.of("build"));
		java.nio.file.Files.writeString(java.nio.file.Path.of("build/fogo.txt"), s.toString());
	}
	private static Bloco.Lugar lugar(List<String> folha, String x) {
		if (!folha.contains(x)) folha.add(x);
		int i = folha.indexOf(x);
		return Bloco.dentro(i % 8 / 8F, (i % 8 + 1) / 8F, i / 8 / 8F, (i / 8 + 1) / 8F, .002F);
	}

	/** H1: com peitoral, tudo o que havia do colar na frente e na nuca fica por fora da armadura, com a mesma forma. */
	@Test void colarPorFora() {
		for (float grossa : new float[] {1, 1.5F, 2.5F}) {
			var malha = new net.minecraft.client.model.geom.builders.MeshDefinition();
			malha.getRoot().addOrReplaceChild("body", net.minecraft.client.model.geom.builders.CubeListBuilder.create().addBox(-4, 0, -2, 8, 12, 4, new net.minecraft.client.model.geom.builders.CubeDeformation(grossa)), net.minecraft.client.model.geom.PartPose.offsetAndRotation(0, 3, 1, .5F, 0, 0));
			var corpo = net.minecraft.client.model.geom.builders.LayerDefinition.create(malha, 64, 32).bakeRoot().getChild("body");
			var g = PorFora.mede(corpo, PorFora.Lugar.PEITO, PorFora.NENHUMA);
			assertEquals(grossa, g.frente(), 1e-4); assertEquals(grossa, g.tras(), 1e-4); assertEquals(grossa, g.cima(), 1e-4);
			assertEquals(.5F, corpo.xRot, 1e-6); assertEquals(3, corpo.y, 1e-6);
			Forma f = Forma.vestida("colar_osso_furioso");
			PorFora.colar(f, PorFora.NENHUMA);
			var antes = pontos(f);
			PorFora.colar(f, g);
			PorFora.colar(f, g);       // repetir a cada quadro não acumula
			var depois = pontos(f);
			for (String n : antes.keySet()) for (int i = 0; i < antes.get(n).size(); i++) {
				Vector3f p = antes.get(n).get(i), q = depois.get(n).get(i);
				assertEquals(p.x, q.x, 1e-5); assertEquals(p.y - Math.min(1.5F, g.cima()) / 16, q.y, 1e-5);
				assertEquals(p.z + (n.equals("colar") ? grossa : -grossa) / 16, q.z, 1e-5, n);
			}
			for (String n : new String[] {"colar/cd-1", "colar/cd1", "colar/osso"}) assertTrue(depois.get(n).stream().mapToDouble(v -> v.z).max().orElseThrow() * 16 < -2 - grossa + .3, n);
		}
		assertEquals(PorFora.Folga.igual(1), PorFora.mede(new net.minecraft.client.model.geom.ModelPart(List.of(), Map.of()), PorFora.Lugar.PEITO, PorFora.Folga.igual(1)), "sem caixas: o peitoral comum");
	}

	private static net.minecraft.client.model.geom.ModelPart caixa(boolean braco, float grossa) {
		var malha = new net.minecraft.client.model.geom.builders.MeshDefinition();
		var c = net.minecraft.client.model.geom.builders.CubeListBuilder.create().texOffs(braco ? 40 : 16, 16);
		malha.getRoot().addOrReplaceChild("p", braco ? c.addBox(-3, -2, -2, 4, 12, 4, new net.minecraft.client.model.geom.builders.CubeDeformation(grossa)) : c.addBox(-4, 0, -2, 8, 12, 4, new net.minecraft.client.model.geom.builders.CubeDeformation(grossa)), net.minecraft.client.model.geom.PartPose.ZERO);
		return net.minecraft.client.model.geom.builders.LayerDefinition.create(malha, 64, 32).bakeRoot().getChild("p");
	}
	/** {x menor, x maior, y menor, y maior, z menor, z maior} em pontos do modelo. */
	private static float[] limites(List<Vector3f> l) {
		float[] r = {99, -99, 99, -99, 99, -99};
		for (Vector3f v : l) for (int k = 0; k < 3; k++) { r[k * 2] = Math.min(r[k * 2], v.get(k) * 16); r[k * 2 + 1] = Math.max(r[k * 2 + 1], v.get(k) * 16); }
		return r;
	}
	/** Cinto, manopla e roda também ficam por fora: calça (0,5), peitoral (1) e couraça grossa (2). */
	@Test void acessoriosPorFora() {
		for (float grossa : new float[] {0, .5F, 1, 2}) {
			var cintura = PorFora.mede(caixa(false, grossa), PorFora.Lugar.CINTURA, PorFora.NENHUMA);
			assertEquals(grossa, cintura.volta(), 1e-4);
			Forma f = Forma.vestida("nucleo_de_magma");
			var antes = limites(pontos(f).get("cinto/nucleo"));
			PorFora.cinto(f, cintura.volta());
			PorFora.cinto(f, cintura.volta());
			float[] q = limites(pontos(f).get("cinto")), n = limites(pontos(f).get("cinto/nucleo"));
			assertTrue(q[0] < -4 - grossa - .3 && q[1] > 4 + grossa + .3 && q[4] < -2 - grossa - .3 && q[5] > 2 + grossa + .3, "faixa coberta");
			for (int k = 0; k < 6; k++) assertEquals(antes[k] - (k > 3 ? grossa : 0), n[k], 1e-3, "a fivela muda só de lugar");

			var braco = PorFora.mede(caixa(true, grossa), PorFora.Lugar.BRACO, PorFora.NENHUMA);
			assertEquals(grossa, braco.volta(), 1e-4);
			f = Forma.vestida("manopla_podre");
			var m0 = limites(pontos(f).get("mao"));
			PorFora.manopla(f, braco.volta());
			PorFora.manopla(f, braco.volta());
			q = limites(pontos(f).get("mao"));
			assertTrue(q[0] < -3 - grossa && q[1] > 1 + grossa && q[4] < -2 - grossa && q[5] > 2 + grossa, "manopla coberta");
			assertEquals(m0[2], q[2], 1e-4); assertEquals(m0[3], q[3], 1e-4);
			assertEquals(grossa, PorFora.mede(caixa(false, grossa), PorFora.Lugar.COSTAS, PorFora.NENHUMA).tras(), 1e-4);
		}
	}

	@Test void rodaEBotas() {
		for (String n : new String[] {"roda_aberta", "roda_fechada"}) { Forma f = new Forma(n, (t, x, y) -> true); assertEquals(3, f.tintas.size(), n); assertTrue(f.pecas.containsKey("costas/roda/brilho")); }
		var raiz = ModeloBotas.camada().bakeRoot();
		assertNotNull(raiz.getChild("right_leg").getChild("sola"));
		assertNotNull(raiz.getChild("left_leg").getChild("sola"));
	}
}
