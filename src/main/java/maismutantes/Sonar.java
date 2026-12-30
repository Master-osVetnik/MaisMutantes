package maismutantes;

import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;
import net.minecraftforge.registries.RegistryObject;

/**
 * Sonar: botão direito mostra o contorno dos bichos através das paredes. O servidor escolhe quais e conta só a quem usou;
 * o contorno existe apenas no computador dessa pessoa (cliente/SonarCliente). Não usa o efeito Brilhante, que todos veriam.
 */
public class Sonar extends Item {
	public static RegistryObject<Item> ITEM;
	private static final int REPETE = 20, MAXIMO = 200;
	/** Até quando cada jogador está vendo (tempo do mundo). */
	private static final Map<UUID, Long> ATE = new HashMap<>();

	private Sonar() { super(new Properties().durability(160).rarity(Rarity.RARE)); }
	static void registrar() { ITEM = MaisMutantes.item("sonar", Sonar::new); }

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener((TickEvent.PlayerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && !ATE.isEmpty() && ev.player instanceof ServerPlayer j) tique(j); });
		b.addListener((PlayerEvent.PlayerLoggedOutEvent ev) -> ATE.remove(ev.getEntity().getUUID()));
		b.addListener((PlayerEvent.PlayerChangedDimensionEvent ev) -> ATE.remove(ev.getEntity().getUUID()));
		b.addListener((ServerStoppedEvent ev) -> ATE.clear());
		REDE.registerMessage(0, Eco.class, Eco::escreve, Eco::new, Eco::recebe, java.util.Optional.of(NetworkDirection.PLAY_TO_CLIENT));
	}

	/** Ticks que faltam para este jogador deixar de ver; 0 se não está usando. */
	static int falta(Player j) { long f = ATE.getOrDefault(j.getUUID(), 0L) - j.level().getGameTime(); return (int) Math.max(0, f); }

	/** Repete a cada segundo: quem entra no alcance aparece, quem sai some. */
	private static void tique(ServerPlayer j) {
		if (!ATE.containsKey(j.getUUID())) return;
		int f = falta(j);
		if (f == 0 || !j.isAlive()) ATE.remove(j.getUUID());
		else if (f % REPETE == 0) manda(j, f);
	}

	/** Todos os bichos ao alcance, do mais perto ao mais longe, menos os invisíveis. Jogadores não aparecem. */
	static List<Mob> escuta(Player j) {
		double r = NumerosV3.sonarAlcance();
		return j.level().getEntitiesOfClass(Mob.class, j.getBoundingBox().inflate(r), m -> m.isAlive() && !m.isInvisible() && m.distanceToSqr(j) <= r * r)
			.stream().sorted(Comparator.comparingDouble(j::distanceToSqr)).limit(MAXIMO).toList();
	}
	private static void manda(ServerPlayer j, int dura) {
		List<Mob> l = escuta(j);
		// Positivo: monstro; negativo: calmo. Os números das criaturas começam em 1
		REDE.send(PacketDistributor.PLAYER.with(() -> j), new Eco(dura, l.stream().mapToInt(m -> m instanceof Enemy ? m.getId() : -m.getId()).toArray()));
	}

	@Override public InteractionResultHolder<ItemStack> use(Level mundo, Player j, InteractionHand mao) {
		ItemStack pilha = j.getItemInHand(mao);
		if (!mundo.isClientSide) {
			int dura = NumerosV3.sonarDura() * 20;
			ATE.put(j.getUUID(), mundo.getGameTime() + dura);
			if (j instanceof ServerPlayer s && s.connection != null) manda(s, dura);
			Poderes.som(j, SoundEvents.BAT_AMBIENT, .8F, .6F);
			Poderes.som(j, SoundEvents.SCULK_CLICKING, 1, 1.6F);
			for (int i = 0; i < 24; i++) { double a = i * Math.PI / 12; Poderes.particulas(j, ParticleTypes.GLOW, j.position().add(Math.sin(a) * 1.6, 1.2, Math.cos(a) * 1.6), 1, .02, 0); }
			if (NumerosV3.sonarEspera() > 0) j.getCooldowns().addCooldown(this, NumerosV3.sonarEspera() * 20);
			pilha.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
		}
		j.awardStat(Stats.ITEM_USED.get(this));
		return InteractionResultHolder.sidedSuccess(pilha, mundo.isClientSide);
	}

	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return b.is(Items.PHANTOM_MEMBRANE); }
	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica", NumerosV3.sonarDura()).withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica2").withStyle(ChatFormatting.GRAY));
	}

	// ---- rede ----------------------------------------------------------------------------------------------------------
	private static final SimpleChannel REDE = NetworkRegistry.newSimpleChannel(new ResourceLocation(MaisMutantes.ID, "sonar"), () -> "1", "1"::equals, "1"::equals);

	private record Eco(int dura, int[] quem) {
		Eco(FriendlyByteBuf b) { this(b.readVarInt(), le(b)); }
		private static int[] le(FriendlyByteBuf b) { int[] q = new int[Math.min(b.readVarInt(), MAXIMO)]; for (int i = 0; i < q.length; i++) q[i] = b.readInt(); return q; }
		void escreve(FriendlyByteBuf b) { b.writeVarInt(dura); b.writeVarInt(quem.length); for (int i : quem) b.writeInt(i); }
		void recebe(Supplier<NetworkEvent.Context> c) {
			c.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> maismutantes.cliente.SonarCliente.ouve(dura, quem)));
			c.get().setPacketHandled(true);
		}
	}
}
