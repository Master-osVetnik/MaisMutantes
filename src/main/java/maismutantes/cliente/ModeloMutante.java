package maismutantes.cliente;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import maismutantes.Especie;
import maismutantes.Mutante;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;

/** Monta a forma a partir do json gerado por arte/gerar.py e mexe cada peça pelo começo do nome. */
public class ModeloMutante extends HierarchicalModel<Mutante> {
	private record Peca(String nome, ModelPart parte, int ordem, boolean direita) { }

	private final ModelPart raiz;
	private final String nome;
	private final Especie.Modo modo;
	private final List<Peca> pecas = new ArrayList<>();

	/** Recebe nome e modo, e não a Especie, para o teste montar o modelo sem carregar o jogo. */
	public ModeloMutante(String nome, Especie.Modo modo, ModelPart raiz) {
		super(modo == Especie.Modo.AR ? RenderType::entityTranslucent : RenderType::entityCutoutNoCull);
		this.nome = nome;
		this.modo = modo;
		this.raiz = raiz;
		junta(ler(nome).getAsJsonArray("pecas"), raiz);
	}

	static JsonObject ler(String nome) {
		try (var f = ModeloMutante.class.getResourceAsStream("/assets/maismutantes/modelos/" + nome + ".json")) {
			return JsonParser.parseReader(new InputStreamReader(f, StandardCharsets.UTF_8)).getAsJsonObject();
		} catch (IOException x) { throw new UncheckedIOException(x); }
	}

	private void junta(JsonArray lista, ModelPart pai) {
		for (JsonElement x : lista) {
			String n = x.getAsJsonObject().get("n").getAsString();
			ModelPart p = pai.getChild(n);
			String num = n.replaceAll("\\D", "");
			pecas.add(new Peca(n, p, num.isEmpty() ? 0 : Integer.parseInt(num), n.contains("_d")));
			junta(x.getAsJsonObject().getAsJsonArray("f"), p);
		}
	}

	public static LayerDefinition camada(String nome) {
		JsonObject j = ler(nome);
		MeshDefinition malha = new MeshDefinition();
		cria(j.getAsJsonArray("pecas"), malha.getRoot());
		return LayerDefinition.create(malha, j.get("largura").getAsInt(), j.get("altura").getAsInt());
	}

	private static void cria(JsonArray lista, PartDefinition pai) {
		for (JsonElement x : lista) {
			JsonObject o = x.getAsJsonObject();
			CubeListBuilder b = CubeListBuilder.create();
			for (JsonElement c : o.getAsJsonArray("c")) {
				float[] v = numeros(c.getAsJsonArray());
				b.texOffs((int) v[0], (int) v[1]).addBox(v[2], v[3], v[4], v[5], v[6], v[7]);
			}
			float[] p = numeros(o.getAsJsonArray("p")), r = numeros(o.getAsJsonArray("r"));
			cria(o.getAsJsonArray("f"), pai.addOrReplaceChild(o.get("n").getAsString(), b,
				PartPose.offsetAndRotation(p[0], p[1], p[2], r[0] * Mth.DEG_TO_RAD, r[1] * Mth.DEG_TO_RAD, r[2] * Mth.DEG_TO_RAD)));
		}
	}

	private static float[] numeros(JsonArray a) {
		float[] r = new float[a.size()];
		for (int i = 0; i < r.length; i++) r[i] = a.get(i).getAsFloat();
		return r;
	}

	@Override public ModelPart root() { return raiz; }

	@Override public void setupAnim(Mutante m, float passo, float forca, float idade, float giroCabeca, float inclina) {
		anima(passo, Math.min(forca, 1), idade, giroCabeca, inclina, m.acao(), m.tempoAcao(idade - m.tickCount), attackTime);
	}

	/** Só contas, sem a criatura, para poder ser testado fora do jogo. */
	void anima(float passo, float forca, float idade, float giroCabeca, float inclina, int acao, float t, float golpe) {
		raiz.getAllParts().forEach(ModelPart::resetPose);
		boolean prepara = acao == Mutante.PREPARA, usa = acao == Mutante.USA, voa = modo == Especie.Modo.AR;
		float entra = Mth.clamp(t / 10, 0, 1), bate = Mth.sin(golpe * Mth.PI), respira = Mth.sin(idade * .08F);
		for (Peca q : pecas) {
			ModelPart p = q.parte;
			String n = q.nome();
			float lado = q.direita() ? -1 : 1;
			if (n.equals("corpo")) {
				p.y += voa || modo == Especie.Modo.AGUA ? Mth.sin(idade * .12F) * 1.5F : respira * .25F;
				if (prepara) { p.y += entra * 2; p.x += Mth.sin(t * 2.2F) * .35F; }
				if (usa) switch (nome) {
					case "tartaruga" -> p.yRot += t * .9F;
					case "cavalo" -> p.xRot -= Mth.sin(Mth.clamp(t / 6, 0, 1) * Mth.PI) * .55F;
					case "vaca", "cabra", "porco" -> p.xRot += entra * .12F;
					case "allay", "ovelha" -> p.yRot += Mth.sin(t * .5F) * .2F;
					case "abelha" -> p.xRot -= entra * .5F;
					default -> { }
				}
			} else if (n.startsWith("cabeca") && nome.equals("allay")) {
				cabecaAllay(p, q.ordem, idade, giroCabeca * Mth.DEG_TO_RAD, inclina * Mth.DEG_TO_RAD, bate, prepara ? entra : 0, usa ? entra : 0, t);
			} else if (n.startsWith("cabeca")) {
				p.yRot += giroCabeca * Mth.DEG_TO_RAD * .8F;
				p.xRot += inclina * Mth.DEG_TO_RAD * .8F + bate * .45F + Mth.sin(idade * .07F + q.ordem) * .04F;
				if (prepara || usa && (nome.equals("vaca") || nome.equals("cabra") || nome.equals("porco"))) p.xRot += entra * .5F;
				if (nome.equals("tartaruga") && usa) p.z += entra * 10;
			} else if (n.startsWith("pescoco")) {
				p.xRot += Mth.sin(idade * .09F + q.ordem * 2) * .06F + bate * .5F;
				if (usa && nome.equals("galinha")) p.xRot += Mth.sin(t * 1.4F + q.ordem * 2) * .4F;
			} else if (n.startsWith("mandibula")) {
				p.xRot += bate * .5F + (prepara || usa ? .35F * entra : 0) + Math.max(0, respira) * .04F;
			} else if (voa && n.startsWith("perna")) {      // penduradas: balançam no ar e ficam para trás no voo
				p.xRot += Mth.sin(idade * .09F + q.ordem * 1.7F + (q.direita ? 1.1F : 0)) * .16F + forca * .45F - (usa ? .35F * entra : 0);
				p.zRot += Mth.sin(idade * .07F + q.ordem * 2.1F) * .06F * lado;
			} else if (n.startsWith("perna")) {
				p.xRot += Mth.cos(passo * .55F + (n.charAt(6) == 'a' ? 0 : Mth.PI) + q.ordem * .25F) * .9F * forca;
				if (usa && nome.equals("cavalo") && q.ordem < 2) {      // as quatro da frente sobem com o corpo
					float sobe = Mth.sin(Mth.clamp(t / 6, 0, 1) * Mth.PI);
					p.xRot -= sobe * 1.3F; p.y -= sobe * 7; p.z += sobe * 2;
				}
			} else if (n.startsWith("salto")) {
				p.xRot += Math.max(0, Mth.sin(passo * .5F)) * 1.1F * forca + (usa ? .8F * entra : 0);
			} else if (n.startsWith("pata_")) {
				p.yRot += Mth.cos(passo * .7F + (n.charAt(5) == 'a' ? 0 : Mth.PI)) * .4F * forca;
				p.zRot += Math.abs(Mth.sin(passo * .7F + (n.charAt(5) == 'a' ? 0 : Mth.PI))) * -.3F * forca * lado;
			} else if (n.startsWith("nad_")) {
				p.yRot += Mth.cos(passo * .6F + (q.direita ? 0 : Mth.PI) + q.ordem * Mth.PI) * .6F * forca;
				if (usa) p.xScale = p.yScale = p.zScale = 1 - .75F * entra;
			} else if (n.startsWith("braco")) {
				p.xRot += (voa ? respira * .1F : Mth.cos(passo * .5F + (q.direita ? 0 : Mth.PI) + q.ordem) * .5F * forca) - bate * 1.5F;
				if (nome.equals("allay")) {          // no poder, abre os quatro braços, sem cobrir as cabeças
					if (prepara || usa) { p.xRot -= entra * .35F; p.zRot -= entra * (.75F + Mth.sin(t * .5F + q.ordem) * .15F) * lado; }
				} else if (prepara || usa) p.xRot -= entra * (1.3F + Mth.sin(t * .8F + q.ordem) * .35F);
			} else if (n.startsWith("asa")) {
				if (nome.equals("abelha")) p.zRot += Mth.sin(idade * 2.1F + q.ordem) * .35F * lado;
				else if (voa) p.yRot += Mth.sin(idade * .6F + q.ordem) * .28F * lado;
				else p.zRot -= ((prepara || usa ? 1.1F * entra : 0) + forca * .3F) * lado * (.75F + .25F * Mth.sin(idade * 1.2F));
			} else if (n.startsWith("cauda")) {
				p.yRot += Mth.sin(idade * .1F + q.ordem * 1.3F) * .15F;
				p.xRot += Mth.cos(passo * .5F) * .12F * forca + (prepara ? .3F * entra : 0);
			} else if (n.startsWith("tent") || n.startsWith("ponta")) {
				p.xRot += Mth.sin(idade * .13F + q.ordem * .9F + (n.startsWith("ponta") ? 1 : 0)) * .14F - (usa && nome.equals("lula") ? .35F * entra : 0);
			} else if (n.startsWith("orelha")) p.zRot += Mth.sin(idade * .06F + q.ordem) * .06F * lado;
			else if (n.startsWith("barbatana")) p.zRot += Mth.sin(idade * .15F) * .25F * lado;
			else if (n.startsWith("antena")) p.xRot += Mth.sin(idade * .3F + lado) * .12F;
			else if (n.startsWith("pinca")) p.yRot += (Mth.sin(idade * .3F) * .1F + bate * .4F) * lado;
			else if (n.startsWith("quelicera")) p.xRot += Mth.sin(idade * .25F + lado) * .1F + bate * .6F;
		}
	}

	/** A cabeça grande do meio (ordem 0) olha o alvo; a da esquerda (2), a da direita (3) e a de cima (4) acompanham menos e abrem espaço quando ela vira. */
	private static void cabecaAllay(ModelPart p, int ordem, float idade, float giro, float inclina, float bate, float avisa, float canta, float t) {
		float vira = Mth.clamp(giro * .5F, -.5F, .5F), abaixa = Mth.clamp(inclina * .6F, -.4F, .4F) + bate * .3F + avisa * .25F - canta * .12F;
		float folgaLado = 6 * (Mth.cos(vira) + Mth.abs(Mth.sin(vira)) - 1), folgaCima = 3 * Mth.abs(Mth.sin(abaixa));
		if (ordem == 0) { p.yRot += vira; p.xRot += abaixa; return; }
		float fase = idade * .07F + ordem * 2.1F;
		p.yRot += vira * .4F + Mth.sin(fase * .8F) * .05F;
		p.xRot += abaixa * .5F + Mth.sin(fase) * .05F + canta * Mth.sin(t * .5F + ordem * 1.6F) * .1F;
		if (ordem == 4) { p.y -= folgaCima + .2F; p.zRot += Mth.sin(fase) * .05F; }
		else {
			float lado = ordem == 2 ? 1 : -1;
			p.x += lado * (folgaLado + .3F);
			p.zRot += lado * (.03F + Math.max(0, Mth.sin(fase)) * .06F + canta * .1F);
		}
	}
}
