package maismutantes;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.stats.Stats;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraftforge.common.ForgeMod;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.ProjectileImpactEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingChangeTargetEvent;
import net.minecraftforge.event.entity.living.LivingEntityUseItemEvent;
import net.minecraftforge.event.entity.living.LivingFallEvent;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.event.entity.living.MobEffectEvent;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.registries.RegistryObject;

/**
 * Gosma de Zumbi: o jogador vira poça por alguns segundos. Nada o acerta, menos o vazio e o /kill; ele desliza, passa por vãos de um bloco, e não ataca nem usa itens.
 * O prazo e a espera são horas do mundo guardadas no jogador: sair no meio não o deixa preso em poça nem zera a espera.
 */
public class GosmaDeZumbi extends Item {
	public static RegistryObject<Item> ITEM;
	private static final String ATE = MaisMutantes.ID + ":gosma_ate", PRONTA = MaisMutantes.ID + ":gosma_pronta";
	private static final UUID DESLIZA = UUID.fromString("1f6f3c84-3b0e-4d6e-8d0b-6a3c1b7e4f02");
	/** Quem está com o corpo de poça agora: serve para desfazer uma vez só. */
	private static final Set<UUID> EM_POCA = new HashSet<>();

	private GosmaDeZumbi() { super(new Properties().durability(80).rarity(Rarity.RARE)); }
	static void registrar() { ITEM = MaisMutantes.item("gosma_de_zumbi", GosmaDeZumbi::new); }

	/** Ticks que faltam. Maior que o prazo: o relógio do mundo foi trocado, e não vale. */
	static int falta(Player j) { return resta(j, ATE, NumerosZumbi.GOSMA_TEMPO.ticks()); }
	static int espera(Player j) { return resta(j, PRONTA, NumerosZumbi.GOSMA_ESPERA.ticks()); }
	private static int resta(Player j, String qual, int maximo) { long f = j.getPersistentData().getLong(qual) - j.level().getGameTime(); return f > maximo || f < 0 ? 0 : (int) f; }
	/** Só no servidor. */
	static boolean poca(Player j) { return !j.level().isClientSide && falta(j) > 0; }

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener((TickEvent.PlayerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && !ev.player.level().isClientSide) tique(ev.player); });
		b.addListener((PlayerEvent.PlayerLoggedInEvent ev) -> mostra(ev.getEntity()));
		b.addListener((PlayerEvent.PlayerRespawnEvent ev) -> mostra(ev.getEntity()));
		b.addListener((PlayerEvent.PlayerLoggedOutEvent ev) -> EM_POCA.remove(ev.getEntity().getUUID()));       // ao voltar, tique refaz o corpo se ainda houver prazo
		b.addListener((PlayerEvent.PlayerChangedDimensionEvent ev) -> { if (EM_POCA.contains(ev.getEntity().getUUID())) RedeZumbi.avisa(RedeZumbi.POCA, ev.getEntity(), falta(ev.getEntity())); });       // conta de novo no mundo novo
		b.addListener((PlayerEvent.Clone ev) -> {
			ev.getEntity().getPersistentData().putLong(PRONTA, ev.getOriginal().getPersistentData().getLong(PRONTA));
			EM_POCA.remove(ev.getEntity().getUUID());
		});
		b.addListener((PlayerEvent.StartTracking ev) -> { if (ev.getEntity() instanceof ServerPlayer j && ev.getTarget() instanceof Player p && poca(p)) RedeZumbi.conta(j, RedeZumbi.POCA, p, falta(p)); });
		b.addListener((ServerStoppedEvent ev) -> EM_POCA.clear());
		// nada o acerta
		b.addListener(EventPriority.HIGHEST, (LivingAttackEvent ev) -> { if (ev.getEntity() instanceof Player j && poca(j) && !ev.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) ev.setCanceled(true); });
		b.addListener((LivingFallEvent ev) -> { if (ev.getEntity() instanceof Player j && poca(j)) ev.setCanceled(true); });
		b.addListener((LivingKnockBackEvent ev) -> { if (ev.getEntity() instanceof Player j && poca(j)) ev.setCanceled(true); });
		b.addListener((ProjectileImpactEvent ev) -> { if (ev.getRayTraceResult() instanceof EntityHitResult r && r.getEntity() instanceof Player j && poca(j)) ev.setImpactResult(ProjectileImpactEvent.ImpactResult.SKIP_ENTITY); });
		b.addListener((MobEffectEvent.Applicable ev) -> { if (ev.getEntity() instanceof Player j && poca(j) && ev.getEffectInstance().getEffect().getCategory() == MobEffectCategory.HARMFUL) ev.setResult(Event.Result.DENY); });
		b.addListener((LivingChangeTargetEvent ev) -> { if (ev.getNewTarget() instanceof Player j && poca(j)) ev.setCanceled(true); });
		// e ele não ataca nem usa nada
		b.addListener(EventPriority.HIGHEST, (AttackEntityEvent ev) -> { if (poca(ev.getEntity())) ev.setCanceled(true); });
		b.addListener(EventPriority.HIGHEST, (PlayerInteractEvent.RightClickItem ev) -> barra(ev));
		b.addListener(EventPriority.HIGHEST, (PlayerInteractEvent.RightClickBlock ev) -> barra(ev));
		b.addListener(EventPriority.HIGHEST, (PlayerInteractEvent.LeftClickBlock ev) -> barra(ev));
		b.addListener(EventPriority.HIGHEST, (PlayerInteractEvent.EntityInteract ev) -> barra(ev));
		b.addListener(EventPriority.HIGHEST, (PlayerInteractEvent.EntityInteractSpecific ev) -> barra(ev));
		b.addListener(EventPriority.HIGHEST, (LivingEntityUseItemEvent.Start ev) -> { if (ev.getEntity() instanceof Player j && poca(j)) ev.setCanceled(true); });
		b.addListener(EventPriority.HIGHEST, (BlockEvent.BreakEvent ev) -> { if (poca(ev.getPlayer())) ev.setCanceled(true); });
	}
	private static void barra(PlayerInteractEvent ev) { if (poca(ev.getEntity())) ev.setCanceled(true); }
	private static void mostra(Player j) { int f = espera(j); if (f > 0) j.getCooldowns().addCooldown(ITEM.get(), f); }

	/** Entra e sai da poça conforme o prazo: vale também para quem voltou ao mundo no meio. */
	static void tique(Player j) {
		int f = j.isAlive() ? falta(j) : 0;
		if (f > 0) {
			if (EM_POCA.add(j.getUUID())) vira(j, f);
			if (j.tickCount % 3 == 0) respinga(j, 2);
		} else if (EM_POCA.remove(j.getUUID())) desvira(j);
	}
	private static void vira(Player j, int f) {
		j.setForcedPose(Pose.SWIMMING);       // cabe num vão de um bloco; se acabar lá dentro, o jogo o deixa rastejando, como sempre
		poe(j, Attributes.MOVEMENT_SPEED, .6, AttributeModifier.Operation.MULTIPLY_BASE);
		poe(j, ForgeMod.STEP_HEIGHT_ADDITION.get(), .5, AttributeModifier.Operation.ADDITION);
		RedeZumbi.avisa(RedeZumbi.POCA, j, f);
	}
	private static void desvira(Player j) {
		j.getPersistentData().remove(ATE);
		j.setForcedPose(null);
		poe(j, Attributes.MOVEMENT_SPEED, 0, AttributeModifier.Operation.MULTIPLY_BASE);
		poe(j, ForgeMod.STEP_HEIGHT_ADDITION.get(), 0, AttributeModifier.Operation.ADDITION);
		RedeZumbi.avisa(RedeZumbi.POCA, j, 0);
		if (!j.isAlive()) return;
		respinga(j, 20);
		Poderes.som(j, SoundEvents.SLIME_JUMP, 1.5F, .7F);
	}
	private static void poe(Player j, Attribute qual, double valor, AttributeModifier.Operation como) {
		var a = j.getAttribute(qual);
		if (a == null) return;
		a.removeModifier(DESLIZA);
		if (valor != 0) a.addTransientModifier(new AttributeModifier(DESLIZA, "Mais Mutantes: gosma", valor, como));
	}
	private static void respinga(Player j, int n) { Poderes.particulas(j, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SLIME_BLOCK.defaultBlockState()), j.position().add(0, .2, 0), n, .35, .02); }

	@Override public InteractionResultHolder<ItemStack> use(Level mundo, Player j, InteractionHand mao) {
		ItemStack pilha = j.getItemInHand(mao);
		if (!mundo.isClientSide) {
			Enrolado.solta(j);       // escorre por entre as faixas
			if (j.isPassenger()) j.stopRiding();
			if (j.isFallFlying()) j.stopFallFlying();
			j.stopUsingItem();
			j.clearFire();
			long agora = mundo.getGameTime();
			int espera = NumerosZumbi.GOSMA_ESPERA.ticks();
			j.getPersistentData().putLong(ATE, agora + NumerosZumbi.GOSMA_TEMPO.ticks());
			j.getPersistentData().putLong(PRONTA, agora + espera);
			if (espera > 0) j.getCooldowns().addCooldown(this, espera);
			pilha.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
			tique(j);
			for (Mob m : mundo.getEntitiesOfClass(Mob.class, j.getBoundingBox().inflate(32), m -> m.getTarget() == j)) m.setTarget(null);
			respinga(j, 30);
			Poderes.som(j, SoundEvents.HONEY_BLOCK_BREAK, 2, .6F);
		}
		j.awardStat(Stats.ITEM_USED.get(this));
		return InteractionResultHolder.sidedSuccess(pilha, mundo.isClientSide);
	}
	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return b.is(Items.SLIME_BALL); }
	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) { dicas(this, linhas, NumerosZumbi.GOSMA_TEMPO); }
	/** As duas linhas de descrição, a primeira com os segundos da configuração. */
	static void dicas(Item i, List<Component> linhas, NumerosZumbi tempo) {
		linhas.add((tempo == null ? Component.translatable(i.getDescriptionId() + ".dica") : Component.translatable(i.getDescriptionId() + ".dica", new java.text.DecimalFormat("0.#").format(tempo.v()))).withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(i.getDescriptionId() + ".dica2").withStyle(ChatFormatting.GRAY));
	}
}
