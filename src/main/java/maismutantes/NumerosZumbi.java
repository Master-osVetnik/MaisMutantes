package maismutantes;

import net.minecraftforge.common.ForgeConfigSpec;

/** Números do Zumbi, do Afogado e da Múmia Mutantes e dos itens deles na configuração. Vida e dano em pontos (2 = um coração); tempos em segundos. */
public enum NumerosZumbi {
	ZUMBI_VIDA("zumbi_mutante", "vida", 80, 1, 1024, null),
	ZUMBI_DANO("zumbi_mutante", "dano", 8, 0, 1000, "Dano do tapa."),
	DESABAR("zumbi_mutante", "dano_do_desabar", 14, 0, 1000, null),
	DESABAR_ESPERA("zumbi_mutante", "desabar_espera", 6, 1, 120, null),
	ESPARRAMADO("zumbi_mutante", "esparramado", 3, 0, 30, "Quanto tempo fica no chão quando erra."),
	NACOS("zumbi_mutante", "nacos", 4, 0, 16, "Quantos nacos de cada Zumbi podem existir ao mesmo tempo."),
	NACO_VIDA("zumbi_mutante", "naco_vida", 5, 1, 100, null),
	NACO_CURA("zumbi_mutante", "naco_cura", 5, 0, 1000, "Vida que ele recupera com cada naco que chega."),
	POCA_TEMPO("zumbi_mutante", "poca_tempo", 5, 1, 60, "Última chance: tempo em poça antes de se levantar."),
	POCA_VIDA("zumbi_mutante", "poca_vida", 8, 1, 1024, "Quanto dano a poça aguenta."),
	POCA_VOLTA("zumbi_mutante", "poca_volta", .25, .01, 1, "Com que parte da vida ele se levanta (0.25 = um quarto)."),
	AFOGADO_VIDA("afogado_mutante", "vida", 100, 1, 1024, null),
	AFOGADO_DANO("afogado_mutante", "dano", 10, 0, 1000, "Dano da barrigada."),
	VOMITO("afogado_mutante", "dano_do_vomito", 4, 0, 1000, null),
	VOMITO_ALCANCE("afogado_mutante", "vomito_alcance", 5, 3, 16, "Em blocos."),
	VOMITO_ESPERA("afogado_mutante", "vomito_espera", 6, 1, 120, null),
	VOMITO_EFEITO("afogado_mutante", "vomito_efeito", 5, 0, 60, "Quanto tempo quem foi atingido fica lento e enjoado."),
	VOMITO_POCA("afogado_mutante", "vomito_poca", 6, 0, 60, "Quanto tempo a poça de vômito dura."),
	MUMIA_VIDA("mumia_mutante", "vida", 90, 1, 1024, null),
	MUMIA_DANO("mumia_mutante", "dano", 9, 0, 1000, null),
	MUMIA_FOGO("mumia_mutante", "fogo", 1.5, 1, 10, "Por quanto o dano de fogo é multiplicado."),
	MUMIA_FOME("mumia_mutante", "fome", 10, 0, 120, "Quanto tempo o golpe dá fome."),
	PRENDE("mumia_mutante", "prende", 2, .5, 20, "Quanto tempo as faixas prendem."),
	PRENDE_ESPERA("mumia_mutante", "faixas_espera", 8, 1, 120, "Entre um lançamento de faixas e outro."),
	PULOS("mumia_mutante", "pulos", 5, 1, 50, "Quantos pulos soltam o jogador antes da hora."),
	FOLGA("mumia_mutante", "folga", 5, 0, 120, "Depois de solto, quanto tempo ninguém consegue prender de novo a mesma vítima."),
	GOSMA_TEMPO("gosma_de_zumbi", "segundos", 3, .5, 30, null),
	GOSMA_ESPERA("gosma_de_zumbi", "espera", 30, 0, 3600, "Contada do uso."),
	BUCHO_DANO("bucho_de_afogado", "dano", 6, 0, 1000, null),
	BUCHO_ATRASO("bucho_de_afogado", "atraso", 5, 0, 60, "Quanto tempo o atingido fica lento."),
	BUCHO_ESPERA("bucho_de_afogado", "espera", 8, 0, 3600, null),
	FAIXA_TEMPO("faixa_da_mumia", "segundos", 4, .5, 60, null),
	FAIXA_ESPERA("faixa_da_mumia", "espera", 12, 0, 3600, null);

	private final String grupo, nome, nota;
	private final double padrao, menor, maior;
	private ForgeConfigSpec.DoubleValue valor;
	NumerosZumbi(String grupo, String nome, double padrao, double menor, double maior, String nota) { this.grupo = grupo; this.nome = nome; this.padrao = padrao; this.menor = menor; this.maior = maior; this.nota = nota; }

	static void monta(ForgeConfigSpec.Builder c) {
		String aberto = null;
		for (NumerosZumbi n : values()) {
			if (!n.grupo.equals(aberto)) {
				if (aberto != null) c.pop();
				c.comment("Vida e dano em pontos (2 = um coração); tempos em segundos.").push(aberto = n.grupo);
			}
			if (n.nota != null) c.comment(n.nota);
			n.valor = c.defineInRange(n.nome, n.padrao, n.menor, n.maior);
		}
		c.pop();
	}

	public double v() { return valor == null ? padrao : Mutagenico.CONFIG.isLoaded() ? valor.get() : padrao; }
	/** Segundos em ticks. */
	public int ticks() { return (int) Math.round(v() * 20); }

	static boolean tem(Especie e) { return e == Especie.ZUMBI || e == Especie.AFOGADO || e == Especie.MUMIA; }
	static double vida(Especie e) { return (e == Especie.ZUMBI ? ZUMBI_VIDA : e == Especie.AFOGADO ? AFOGADO_VIDA : MUMIA_VIDA).v(); }
	static double dano(Especie e) { return (e == Especie.ZUMBI ? ZUMBI_DANO : e == Especie.AFOGADO ? AFOGADO_DANO : MUMIA_DANO).v(); }
}
