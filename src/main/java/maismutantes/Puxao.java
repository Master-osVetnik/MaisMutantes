package maismutantes;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;

/**
 * O puxão do Tentáculo. Um impulso só não serve: o atrito do chão, do ar, do gelo e da água é tão diferente que o mesmo empurrão para no meio do
 * caminho ou passa do jogador. Aqui o puxão continua, tick a tick, freando na chegada, até o bicho ou o item estar no lugar. Só no servidor.
 */
final class Puxao {
	/** Blocos por tick, e por quantos ticks ele puxa no máximo. */
	static final double VELOZ = 1.5;
	static final int LIMITE = 45, ENTALADO = 12;
	/** Os itens param quase nos pés, dentro do 1 bloco em que o jogador os apanha. */
	static final double FOLGA_ITEM = .4;

	private static final Map<Entity, Puxao> EM_CURSO = new HashMap<>();
	private final Player quem;
	private final double folga, cede;
	private int t, batidas;

	private Puxao(Player quem, double folga, double cede) { this.quem = quem; this.folga = folga; this.cede = cede; }

	static void ligar() {
		MinecraftForge.EVENT_BUS.addListener((TickEvent.ServerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.START && !EM_CURSO.isEmpty()) passa(); });
		MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent ev) -> EM_CURSO.clear());
	}

	/** "cede": 1 vem inteiro; menos que isso, bicho pesado, que vem mais devagar e pode não chegar. */
	static void comeca(Player quem, Entity e, double folga, double cede) {
		Puxao p = new Puxao(quem, folga, cede);
		if (p.puxa(e)) EM_CURSO.put(e, p); else EM_CURSO.remove(e);
	}
	static void para(Entity e) { EM_CURSO.remove(e); }

	/** Entre os meios dos dois corpos: sobra quase um bloco de ar. O bicho fica ao alcance da espada, sem entrar no jogador. */
	static double folga(double larguraDoJogador, double larguraDoBicho) { return (larguraDoJogador + larguraDoBicho) / 2 + .9; }

	private static void passa() {
		for (Iterator<Map.Entry<Entity, Puxao>> i = EM_CURSO.entrySet().iterator(); i.hasNext(); ) { var x = i.next(); if (!x.getValue().puxa(x.getKey())) i.remove(); }
	}

	private boolean puxa(Entity e) {
		if (e.isRemoved() || !e.isAlive() || quem.isRemoved() || !quem.isAlive() || e.level() != quem.level()) return false;
		batidas = e.horizontalCollision && t > 0 ? batidas + 1 : 0;
		Vec3 v = batidas > ENTALADO ? null : passo(quem.position().subtract(e.position()), e.getDeltaMovement(), folga, cede, e.isInWater() || e.isInLava(), batidas > 0, t++);
		// Chegou: para de vez. Na água e no gelo, o resto de velocidade o levaria longe
		e.setDeltaMovement(v == null ? new Vec3(0, Math.min(0, e.getDeltaMovement().y), 0) : v);
		e.fallDistance = 0;
		e.hasImpulse = true;
		e.hurtMarked = true;
		return v != null;
	}

	/** A velocidade para o próximo tick, ou null se chegou ou passou do tempo. "d": do puxado até o jogador. Só conta, para poder ser provada fora do jogo. */
	static Vec3 passo(Vec3 d, Vec3 v, double folga, double cede, boolean liquido, boolean bateu, int t) {
		double longe = d.horizontalDistance(), falta = longe - folga;
		if (t >= LIMITE || falta <= .15 && d.y < .6) return null;
		// Cobre 40% do que falta: a velocidade cai junto com a distância, e ele nunca passa do ponto
		double h = Math.max(0, Math.min(VELOZ, falta * .4)) * cede, y = v.y;
		if (t == 0 && !liquido) y = Math.max(y, .28 * cede);             // sai do chão
		if (d.y > .6) y = Math.max(y, Math.min(.9, d.y * .3) * cede);    // o jogador está mais alto
		else if (liquido && d.y < -.6) y = Math.max(-.6, d.y * .3) * cede;
		if (bateu) y = Math.max(y, .42 * cede);                          // um degrau no caminho
		return longe < 1e-3 ? new Vec3(0, y, 0) : new Vec3(d.x / longe * h, y, d.z / longe * h);
	}
}
