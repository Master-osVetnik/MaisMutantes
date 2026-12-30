package maismutantes.cliente;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.util.HashMap;
import java.util.Map;
import maismutantes.MaisMutantes;
import maismutantes.RedeZumbi;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.Input;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.MovementInputUpdateEvent;
import net.minecraftforge.client.event.RenderHandEvent;
import net.minecraftforge.client.event.RenderLivingEvent;
import net.minecraftforge.client.event.RenderPlayerEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Quem está enrolado ou em poça, neste computador: o desenho e os comandos do jogador. Quem decide é o servidor. */
@Mod.EventBusSubscriber(modid = MaisMutantes.ID, value = Dist.CLIENT)
public final class EstadosCliente {
	private EstadosCliente() { }
	/** Ticks em que o jogador ainda aparece, afundando na poça. */
	private static final int DERRETE = 5;
	private record Prazo(long de, long ate) { }
	private static final Map<Integer, Prazo> ENROLADOS = new HashMap<>(), POCAS = new HashMap<>();
	private static ClientLevel mundo;
	private static boolean pulava, pose, derretendo;

	private static ModeloDePoses voltas, poca;
	private static RenderType tintaVoltas, tintaPoca;

	public static void marca(int tipo, int id, int ticks) {
		ClientLevel m = Minecraft.getInstance().level;
		if (m == null) return;
		if (m != mundo) { mundo = m; ENROLADOS.clear(); POCAS.clear(); }
		var qual = tipo == RedeZumbi.POCA ? POCAS : ENROLADOS;
		if (ticks <= 0) qual.remove(id); else qual.put(id, new Prazo(m.getGameTime(), m.getGameTime() + ticks));
	}
	/** Se o aviso do fim se perder, o prazo acaba sozinho, com uma folga pequena. */
	private static Prazo prazo(Map<Integer, Prazo> qual, Entity e) {
		if (qual.isEmpty() || e == null || e.level() != mundo) return null;
		Prazo p = qual.get(e.getId());
		if (p != null && mundo.getGameTime() > p.ate + 10) { qual.remove(e.getId()); return null; }
		return p;
	}

	// ---- comandos ----------------------------------------------------------------------------------------------------
	/** Depois de todos: aqui o comando já vem pronto, do teclado ou do controle. Enrolado, ele não anda, e cada aperto de pular conta. */
	@SubscribeEvent(priority = EventPriority.LOWEST) public static void comando(MovementInputUpdateEvent ev) {
		if (!(ev.getEntity() instanceof LocalPlayer j)) return;
		Input c = ev.getInput();
		boolean pula = c.jumping;
		if (prazo(ENROLADOS, j) != null) {
			if (pula && !pulava) RedeZumbi.pulei();
			c.forwardImpulse = c.leftImpulse = 0;
			c.up = c.down = c.left = c.right = c.jumping = c.shiftKeyDown = false;
			j.setSprinting(false);
		} else if (prazo(POCAS, j) != null && j.isMovingSlowly()) {        // o jogo freia quem rasteja; a poça desliza
			float freio = Mth.clamp(.3F + EnchantmentHelper.getSneakingSpeedBonus(j), 0, 1);
			c.forwardImpulse /= freio; c.leftImpulse /= freio;
		}
		pulava = pula;
	}
	@SubscribeEvent public static void tique(TickEvent.ClientTickEvent ev) {
		LocalPlayer j = Minecraft.getInstance().player;
		if (ev.phase != TickEvent.Phase.START) return;
		if (j == null) { pose = false; return; }
		boolean agora = prazo(POCAS, j) != null;
		if (agora && j.getForcedPose() != Pose.SWIMMING) { j.setForcedPose(Pose.SWIMMING); pose = true; }
		else if (!agora && pose) { pose = false; if (j.getForcedPose() == Pose.SWIMMING) j.setForcedPose(null); }
	}
	@SubscribeEvent(priority = EventPriority.HIGHEST) public static void maos(InputEvent.InteractionKeyMappingTriggered ev) {
		if (prazo(POCAS, Minecraft.getInstance().player) == null) return;
		ev.setSwingHand(false);
		ev.setCanceled(true);
	}
	@SubscribeEvent public static void mao(RenderHandEvent ev) { if (prazo(POCAS, Minecraft.getInstance().player) != null) ev.setCanceled(true); }

	// ---- desenho ----------------------------------------------------------------------------------------------------------
	private static float idade(Prazo p, float parcial) { return mundo.getGameTime() - p.de + parcial; }

	@SubscribeEvent(priority = EventPriority.LOWEST) public static void antes(RenderPlayerEvent.Pre ev) {
		if (derretendo) return;       // é o desenho pedido logo abaixo
		Prazo p = prazo(POCAS, ev.getEntity());
		if (p == null) return;
		float t = idade(p, ev.getPartialTick()), k = ModeloDePoses.suave(t / DERRETE);
		desenhaPoca(ev.getEntity(), k, ev.getPartialTick(), ev.getPoseStack(), ev.getMultiBufferSource(), ev.getPackedLight());
		ev.setCanceled(true);
		if (t >= DERRETE || !(ev.getEntity() instanceof AbstractClientPlayer j)) return;
		// nos primeiros instantes ele ainda aparece, achatando e afundando no chão
		PoseStack q = ev.getPoseStack();
		q.pushPose();
		q.translate(0, -1.7F * k, 0);
		q.scale(1 + .15F * k, 1 - .2F * k, 1 + .15F * k);
		derretendo = true;
		try { ev.getRenderer().render(j, Mth.lerp(ev.getPartialTick(), j.yRotO, j.getYRot()), ev.getPartialTick(), q, ev.getMultiBufferSource(), ev.getPackedLight()); }
		finally { derretendo = false; q.popPose(); }
	}
	private static void desenhaPoca(LivingEntity e, float k, float parcial, PoseStack p, MultiBufferSource b, int luz) {
		if (poca == null) { poca = new ModeloDePoses("poca_jogador", true); tintaPoca = RenderType.entityCutoutNoCull(DesenhistaZumbis.pele("poca_jogador")); }
		p.pushPose();
		p.mulPose(Axis.YP.rotationDegrees(180 - Mth.rotLerp(parcial, e.yBodyRotO, e.yBodyRot)));
		ModeloDePoses.espaco(p);
		desliza(poca, Mth.clamp((float) e.getDeltaMovement().horizontalDistance() * 9, 0, 1), k, e.tickCount + parcial);
		poca.desenha(p, b.getBuffer(tintaPoca), luz, OverlayTexture.NO_OVERLAY);
		p.popPose();
	}
	/** mexe: 0 parada, 1 deslizando. k: de 0 a 1, enquanto se forma; ela nasce alta e achata. */
	static void desliza(ModeloDePoses m, float mexe, float k, float idade) {
		m.zera();
		m.passa("parado", 1);
		m.passa("desliza", mexe);
		m.pecas.forEach((n, x) -> {
			x.xScale *= .4F + .6F * k; x.zScale *= .4F + .6F * k;
			if (n.equals("pj_monte")) x.yScale *= (1 + 4 * (1 - k)) * (1 + Mth.sin(idade * .3F) * .12F);
			if (n.equals("pj_bolha")) { float s = .8F + .3F * Mth.sin(idade * .23F); x.xScale *= s; x.yScale *= s; x.zScale *= s; }
			if (n.startsWith("pj_gota")) x.visible = mexe > .5F;
		});
	}

	/** Voltas de faixa em volta de quem está preso, no tamanho dele. */
	@SubscribeEvent public static void depois(RenderLivingEvent.Post<?, ?> ev) {
		LivingEntity e = ev.getEntity();
		Prazo q = prazo(ENROLADOS, e);
		if (q == null || e.isInvisible()) return;
		if (voltas == null) { voltas = new ModeloDePoses("voltas", false); tintaVoltas = RenderType.entityCutoutNoCull(DesenhistaZumbis.pele("voltas")); }
		boolean gente = ev.getRenderer().getModel() instanceof HumanoidModel<?>;
		float largo = e.getBbWidth() / .6F, alto = e.getBbHeight() / 1.8F, aperta = 1 + .5F * (1 - ModeloDePoses.suave(idade(q, ev.getPartialTick()) / 5));
		if (e.getBbWidth() > e.getBbHeight() * 1.3F) largo *= .72F;       // aranha: quase toda a largura são as pernas, e as voltas ficavam soltas no ar
		PoseStack p = ev.getPoseStack();
		p.pushPose();
		p.mulPose(Axis.YP.rotationDegrees(180 - Mth.rotLerp(ev.getPartialTick(), e.yBodyRotO, e.yBodyRot)));
		// Bicho de quatro patas não é chato como gente: as voltas ficam redondas. O tamanho vem da caixa dele
		p.scale(largo * (gente ? 1 : .75F) * aperta, alto, largo * (gente ? 1.1F : 2.3F) * aperta);
		ModeloDePoses.espaco(p);
		voltas.zera();
		voltas.desenha(p, ev.getMultiBufferSource().getBuffer(tintaVoltas), ev.getPackedLight(), OverlayTexture.NO_OVERLAY);
		p.popPose();
	}
}
