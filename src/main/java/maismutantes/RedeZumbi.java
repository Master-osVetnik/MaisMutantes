package maismutantes;

import java.util.Optional;
import java.util.function.Supplier;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

/** Avisos da Gosma e das faixas: o servidor conta quem está em poça ou enrolado; o computador do jogador conta os pulos dele. */
public final class RedeZumbi {
	private RedeZumbi() { }
	public static final int ENROLADO = 0, POCA = 1;
	private static final SimpleChannel REDE = NetworkRegistry.newSimpleChannel(new ResourceLocation(MaisMutantes.ID, "zumbi"), () -> "1", "1"::equals, "1"::equals);

	static void ligar() {
		REDE.registerMessage(0, Marca.class, Marca::escreve, Marca::new, Marca::recebe, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
		REDE.registerMessage(1, Pulo.class, (p, b) -> { }, b -> new Pulo(), Pulo::recebe, Optional.of(NetworkDirection.PLAY_TO_SERVER));
	}
	/** Para quem vê a criatura e, se for jogador, para ele também. Zero ticks: acabou. */
	static void avisa(int tipo, LivingEntity e, int ticks) {
		Marca m = new Marca(tipo, e.getId(), ticks);
		if (e instanceof ServerPlayer j && j.connection == null) REDE.send(PacketDistributor.TRACKING_ENTITY.with(() -> e), m);
		else REDE.send(PacketDistributor.TRACKING_ENTITY_AND_SELF.with(() -> e), m);
	}
	static void conta(ServerPlayer j, int tipo, LivingEntity e, int ticks) { if (j.connection != null) REDE.send(PacketDistributor.PLAYER.with(() -> j), new Marca(tipo, e.getId(), ticks)); }
	public static void pulei() { REDE.sendToServer(new Pulo()); }

	private record Marca(int tipo, int id, int ticks) {
		Marca(FriendlyByteBuf b) { this(b.readByte(), b.readVarInt(), b.readVarInt()); }
		void escreve(FriendlyByteBuf b) { b.writeByte(tipo); b.writeVarInt(id); b.writeVarInt(ticks); }
		void recebe(Supplier<NetworkEvent.Context> c) {
			c.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> maismutantes.cliente.EstadosCliente.marca(tipo, id, ticks)));
			c.get().setPacketHandled(true);
		}
	}
	private record Pulo() {
		void recebe(Supplier<NetworkEvent.Context> c) {
			c.get().enqueueWork(() -> { if (c.get().getSender() != null) Enrolado.pulo(c.get().getSender()); });
			c.get().setPacketHandled(true);
		}
	}
}
