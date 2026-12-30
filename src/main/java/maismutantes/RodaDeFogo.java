package maismutantes;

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
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.ProjectileImpactEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;
import net.minecraftforge.registries.RegistryObject;

/** Roda de Fogo, acessório das costas. A tecla só pede; quem decide, conta o tempo, fere e desvia flechas é o servidor. */
public class RodaDeFogo extends Acessorios.Peca {
	public static RegistryObject<Item> ITEM;
	public static final int ABERTA = 100, ESPERA = 400;
	public static final String TECLA = "key.maismutantes.roda_de_fogo";
	/** Blocos para cima e para baixo que o fogo alcança. */
	private static final double ALTURA = 3;
	/** Tiques que o anel leva para chegar à borda. */
	private static final int EXPANDE = 10;
	private static final String ATE = MaisMutantes.ID + ":roda_aberta_ate", PRONTA = MaisMutantes.ID + ":roda_pronta_em";
	private static ForgeConfigSpec.DoubleValue dano, alcance;
	/** O que cada jogador está mostrando: 0 nada, 1 fechada, 2 aberta. */
	private static final Map<UUID, Integer> MOSTRA = new HashMap<>();

	private RodaDeFogo(Properties p) { super(p.fireResistant()); }

	public static boolean usa(Player j) { return Acessorios.usa(j, ITEM.get()); }

	static void registrar() { ITEM = Acessorios.item("roda_de_fogo", Acessorios.Onde.COSTAS, RodaDeFogo::new); }
	static void monta(ForgeConfigSpec.Builder c) {
		dano = c.comment("Roda de Fogo: dano a cada meio segundo em quem está perto da roda aberta.").defineInRange("roda_de_fogo", 3D, 0D, 1000D);
		alcance = c.comment("Roda de Fogo: alcance em blocos, a partir do jogador.").defineInRange("roda_de_fogo_alcance", 6D, 2D, 12D);
	}
	private static float dano() { return (float) (double) (Mutagenico.CONFIG.isLoaded() ? dano.get() : dano.getDefault()); }
	private static double alcance() { return Mutagenico.CONFIG.isLoaded() ? alcance.get() : alcance.getDefault(); }

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener((TickEvent.PlayerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && ev.player instanceof ServerPlayer j) tique(j); });
		b.addListener(RodaDeFogo::flecha);
		b.addListener((PlayerEvent.StartTracking ev) -> { if (ev.getTarget() instanceof ServerPlayer j && ev.getEntity() instanceof ServerPlayer quem) REDE.send(PacketDistributor.PLAYER.with(() -> quem), estado(j)); });
		// Esquecer faz o servidor mandar tudo de novo no tique seguinte
		b.addListener((PlayerEvent.PlayerLoggedInEvent ev) -> MOSTRA.remove(ev.getEntity().getUUID()));
		b.addListener((PlayerEvent.PlayerLoggedOutEvent ev) -> MOSTRA.remove(ev.getEntity().getUUID()));
		b.addListener((PlayerEvent.PlayerRespawnEvent ev) -> MOSTRA.remove(ev.getEntity().getUUID()));
		b.addListener((PlayerEvent.PlayerChangedDimensionEvent ev) -> MOSTRA.remove(ev.getEntity().getUUID()));
		b.addListener((ServerStoppedEvent ev) -> MOSTRA.clear());
		REDE.registerMessage(0, Abrir.class, (a, q) -> { }, q -> new Abrir(), Abrir::recebe, java.util.Optional.of(NetworkDirection.PLAY_TO_SERVER));
		REDE.registerMessage(1, Estado.class, Estado::escreve, Estado::new, Estado::recebe, java.util.Optional.of(NetworkDirection.PLAY_TO_CLIENT));
	}

	// ---- tempo -------------------------------------------------------------------------------------------------------
	/** Tiques que faltam. O tempo é o do mundo, guardado no jogador: sair e voltar não zera a espera. */
	private static int falta(Player j, String qual) { long f = j.getPersistentData().getLong(qual) - j.level().getGameTime(); return f > 0 && f <= ABERTA + ESPERA ? (int) f : 0; }
	public static int faltaFechar(Player j) { return falta(j, ATE); }
	/** Até poder abrir de novo, contando os 5 segundos em que ainda está aberta. */
	public static int faltaEspera(Player j) { return falta(j, PRONTA); }

	static boolean abrir(Player j) {
		if (!j.isAlive() || j.isSpectator() || !usa(j)) return false;
		int e = faltaEspera(j);
		if (e > 0) { if (faltaFechar(j) == 0) j.displayClientMessage(Component.translatable("item.maismutantes.roda_de_fogo.espera", (e + 19) / 20), true); return false; }
		long agora = j.level().getGameTime();
		j.getPersistentData().putLong(ATE, agora + ABERTA);
		j.getPersistentData().putLong(PRONTA, agora + ABERTA + ESPERA);
		j.getCooldowns().addCooldown(ITEM.get(), ABERTA + ESPERA);       // a sombra que desce sobre o ícone
		Poderes.som(j, SoundEvents.FIRECHARGE_USE, 1.5F, .7F);
		Poderes.som(j, SoundEvents.BLAZE_SHOOT, 1, .6F);
		return true;
	}

	private static void tique(ServerPlayer j) {
		int aberta = faltaFechar(j), antes = MOSTRA.getOrDefault(j.getUUID(), -1);
		if (aberta > 0 && (!j.isAlive() || !usa(j))) { j.getPersistentData().remove(ATE); aberta = 0; }
		int agora = aberta > 0 ? 2 : antes == 2 || antes < 0 || j.tickCount % 10 == 0 ? usa(j) ? 1 : 0 : antes;
		if (agora != antes) { MOSTRA.put(j.getUUID(), agora); REDE.send(PacketDistributor.TRACKING_ENTITY_AND_SELF.with(() -> j), estado(j)); }
		if (aberta > 0) queima(j, aberta);
	}

	// ---- efeito --------------------------------------------------------------------------------------------------------
	/** Nunca o dono, quem divide a montaria com ele, bicho com dono, aldeão ou golem; outro jogador, só onde um pode ferir o outro. */
	static boolean queimavel(Player j, LivingEntity e) {
		if (e == j || !e.isAlive() || e.getRootVehicle() == j.getRootVehicle()) return false;
		if (e instanceof Player o) return j.canHarmPlayer(o) && !o.isCreative() && !o.isSpectator();
		return ItemMutante.vale(e, j) && !(e instanceof AbstractHorse c && c.isTamed()) && !(e instanceof StriderMutante);
	}

	/** A borda é medida no chão, até o corpo do bicho; em altura, só o mesmo andar; e nunca através de parede. */
	private static boolean alcanca(Player j, LivingEntity e, double raio) {
		double x = e.getX() - j.getX(), z = e.getZ() - j.getZ(), longe = raio + e.getBbWidth() / 2;
		return x * x + z * z < longe * longe && Math.abs(e.getY() - j.getY()) <= ALTURA && j.hasLineOfSight(e);
	}

	/** Um anel de fogo rente ao chão, sem tapar a visão: ao abrir, corre do jogador até a borda; depois, marca onde ela está. */
	private static void mostra(Player j, int idade, double raio) {
		boolean abrindo = idade <= EXPANDE;
		if (!abrindo && idade % 4 != 0) return;
		double r = abrindo ? raio * idade / EXPANDE : raio;
		if (r < 1) return;
		int n = (int) Math.round(r * 3.5);
		for (int i = 0; i < n; i++) {
			double a = (i + idade * .15) * 2 * Math.PI / n;
			Poderes.particulas(j, ParticleTypes.FLAME, j.position().add(Math.sin(a) * r, .3, Math.cos(a) * r), 1, .03, .01);
		}
	}

	static void queima(Player j, int aberta) {
		double raio = alcance();
		mostra(j, ABERTA - aberta, raio);
		if (aberta % 10 != 0) return;
		for (LivingEntity e : j.level().getEntitiesOfClass(LivingEntity.class, j.getBoundingBox().inflate(raio, ALTURA, raio), e -> queimavel(j, e) && alcanca(j, e, raio))) {
			e.setSecondsOnFire(4);
			e.hurt(j.damageSources().playerAttack(j), dano());
		}
	}

	/** A flecha (ou o tridente) que acertaria o dono volta por onde veio, mais fraca, e não passa através dele. */
	private static void flecha(ProjectileImpactEvent ev) {
		if (!(ev.getProjectile() instanceof AbstractArrow f) || f.level().isClientSide || !(ev.getRayTraceResult() instanceof EntityHitResult r) || !(r.getEntity() instanceof Player j) || faltaFechar(j) == 0) return;
		ev.setImpactResult(ProjectileImpactEvent.ImpactResult.SKIP_ENTITY);
		f.setDeltaMovement(f.getDeltaMovement().scale(-.5).add(0, .1, 0));
		f.setYRot(f.getYRot() + 180);
		f.yRotO += 180;
		f.hurtMarked = true;
		Poderes.particulas(j, ParticleTypes.FLAME, r.getLocation(), 8, .2, .04);
		Poderes.som(j, SoundEvents.SHIELD_BLOCK, 1, 1.4F);
	}

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica2", Component.keybind(TECLA)).withStyle(ChatFormatting.GRAY));
		if (!Acessorios.temCurios()) linhas.add(Component.translatable("item.maismutantes.no_inventario").withStyle(ChatFormatting.DARK_GRAY));
	}

	// ---- rede ----------------------------------------------------------------------------------------------------------
	private static final SimpleChannel REDE = NetworkRegistry.newSimpleChannel(new ResourceLocation(MaisMutantes.ID, "roda_de_fogo"), () -> "1", "1"::equals, "1"::equals);

	/** Chamado pela tecla, no computador de quem joga. */
	public static void pedir() { REDE.sendToServer(new Abrir()); }
	private static Estado estado(Player j) { return new Estado(j.getId(), usa(j), faltaFechar(j), faltaEspera(j)); }

	private record Abrir() {
		void recebe(Supplier<NetworkEvent.Context> c) { c.get().enqueueWork(() -> { if (c.get().getSender() != null) abrir(c.get().getSender()); }); c.get().setPacketHandled(true); }
	}
	private record Estado(int id, boolean usa, int aberta, int espera) {
		Estado(FriendlyByteBuf b) { this(b.readVarInt(), b.readBoolean(), b.readVarInt(), b.readVarInt()); }
		void escreve(FriendlyByteBuf b) { b.writeVarInt(id); b.writeBoolean(usa); b.writeVarInt(aberta); b.writeVarInt(espera); }
		void recebe(Supplier<NetworkEvent.Context> c) {
			c.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> maismutantes.cliente.RodaCliente.marcar(id, usa, aberta, espera)));
			c.get().setPacketHandled(true);
		}
	}
}
