package maismutantes;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.animal.Fox;
import net.minecraft.world.entity.animal.Pig;
import net.minecraft.world.entity.animal.allay.Allay;
import net.minecraft.world.entity.animal.horse.AbstractChestedHorse;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.minecraft.world.entity.monster.piglin.AbstractPiglin;
import net.minecraft.world.entity.monster.piglin.Piglin;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.event.ForgeEventFactory;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingConversionEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;
import org.joml.Vector3f;

/** A transformação pelo Mutagênico. O bicho treme e brilha por 2 segundos, sem poder ser ferido, e vira o mutante. Tudo decidido no servidor. */
public final class Mutacao {
	private Mutacao() { }

	public static final int DURACAO = 40;
	/** Marca salva com o bicho: se o mundo fechar no meio, a transformação recomeça quando ele voltar. */
	private static final String MARCA = MaisMutantes.ID + ":mutando";
	private static final Map<Mob, Integer> EM_CURSO = new HashMap<>();
	private static final DustParticleOptions VERDE = new DustParticleOptions(new Vector3f(.21F, .88F, .44F), 1.3F);

	static void ligar() {
		MinecraftForge.EVENT_BUS.addListener((TickEvent.ServerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && !EM_CURSO.isEmpty()) passo(); });
		MinecraftForge.EVENT_BUS.addListener((EntityJoinLevelEvent ev) -> {
			if (!ev.getLevel().isClientSide && ev.getEntity() instanceof Mob m && Especie.queVemDe(m.getType()) != null && m.getPersistentData().getBoolean(MARCA)) EM_CURSO.put(m, DURACAO);
		});
		MinecraftForge.EVENT_BUS.addListener((LivingAttackEvent ev) -> {
			if (!ev.getEntity().level().isClientSide && !EM_CURSO.isEmpty() && ev.getEntity() instanceof Mob m && EM_CURSO.containsKey(m) && !ev.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) ev.setCanceled(true);
		});
		// Fora do Nether, o Piglin não vira zumbi no meio da mudança
		MinecraftForge.EVENT_BUS.addListener((LivingConversionEvent.Pre ev) -> { if (ev.getEntity() instanceof Mob m && EM_CURSO.containsKey(m)) { ev.setCanceled(true); ev.setConversionTimer(0); } });
		MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent ev) -> EM_CURSO.clear());
		REDE.registerMessage(0, Aviso.class, Aviso::escreve, Aviso::new, Aviso::recebe, java.util.Optional.of(NetworkDirection.PLAY_TO_CLIENT));
	}

	/** Começa a transformar. Falso se o bicho não tem mutante nosso, é filhote ou já está mudando; nesse caso nada acontece com ele. */
	public static boolean comecar(Mob m) {
		if (m.level().isClientSide || !m.isAlive() || m.isBaby() || Especie.queVemDe(m.getType()) == null || EM_CURSO.containsKey(m)) return false;
		m.getPersistentData().putBoolean(MARCA, true);
		EM_CURSO.put(m, DURACAO);
		m.ejectPassengers();
		m.stopRiding();
		avisa(m, DURACAO);
		return true;
	}

	public static boolean mudando(Mob m) { return EM_CURSO.containsKey(m); }

	private static void passo() {
		for (Mob m : new ArrayList<>(EM_CURSO.keySet())) {
			if (m.isRemoved() || !m.isAlive() || !(m.level() instanceof ServerLevel s)) { EM_CURSO.remove(m); continue; }
			int falta = EM_CURSO.get(m) - 1, t = DURACAO - falta;
			if (falta <= 0) {
				EM_CURSO.remove(m);
				m.getPersistentData().remove(MARCA);
				transformar(s, m, Especie.queVemDe(m.getType()));
				continue;
			}
			EM_CURSO.put(m, falta);
			m.getNavigation().stop();
			m.setDeltaMovement(0, m.getDeltaMovement().y, 0);
			if (m instanceof AbstractVillager v && v.isTrading()) v.setTradingPlayer(null);
			if (t % 10 == 0) avisa(m, falta);          // repete para quem chegou perto agora
			double l = m.getBbWidth() / 2, a = m.getBbHeight() / 2;
			s.sendParticles(VERDE, m.getX(), m.getY() + a, m.getZ(), 1 + t / 8, l, a * .7, l, 0);
			if (t % 4 == 0) s.sendParticles(ParticleTypes.SCULK_CHARGE_POP, m.getX(), m.getY() + a, m.getZ(), 2 + t / 10, l, a * .7, l, .02);
			// O coração do Warden batendo, cada vez mais depressa
			if (t == 1 || t == 14 || t == 24 || t == 31 || t == 36) s.playSound(null, m.getX(), m.getY(), m.getZ(), SoundEvents.WARDEN_HEARTBEAT, SoundSource.NEUTRAL, 2, .9F + t * .015F);
		}
	}

	/** Troca o bicho pelo mutante no mesmo lugar. O antigo só sai depois que o novo entrou no mundo. */
	static Mutante transformar(ServerLevel s, Mob m, Especie e) {
		Mutante novo = e.tipo.get().create(s);
		if (novo == null) return null;
		m.ejectPassengers();
		m.stopRiding();
		novo.moveTo(m.getX(), m.getY(), m.getZ(), m.getYRot(), m.getXRot());
		novo.setYBodyRot(m.yBodyRot);
		novo.setYHeadRot(m.getYHeadRot());
		novo.herda(m);
		cabe(s, m, novo);
		if (m.hasCustomName()) { novo.setCustomName(m.getCustomName()); novo.setCustomNameVisible(m.isCustomNameVisible()); }
		novo.setNoAi(m.isNoAi());
		novo.setSilent(m.isSilent());
		novo.setInvulnerable(m.isInvulnerable());
		if (!s.addFreshEntity(novo)) return null;

		Entity guia = m.getLeashHolder();
		if (guia != null) { m.dropLeash(true, false); novo.setLeashedTo(guia, true); }
		largar(m);
		if (m instanceof Villager v) for (var lugar : java.util.List.of(MemoryModuleType.HOME, MemoryModuleType.JOB_SITE, MemoryModuleType.POTENTIAL_JOB_SITE, MemoryModuleType.MEETING_POINT)) v.releasePoi(lugar);
		m.discard();
		ForgeEventFactory.onLivingConvert(m, novo);

		double l = novo.getBbWidth() / 2, a = novo.getBbHeight() / 2;
		s.sendParticles(VERDE, novo.getX(), novo.getY() + a, novo.getZ(), 60, l, a * .7, l, 0);
		s.sendParticles(ParticleTypes.SCULK_SOUL, novo.getX(), novo.getY() + a, novo.getZ(), 14, l, a * .6, l, .05);
		s.sendParticles(ParticleTypes.POOF, novo.getX(), novo.getY() + a, novo.getZ(), 25, l, a * .6, l, .05);
		s.playSound(null, novo.getX(), novo.getY(), novo.getZ(), SoundEvents.ZOMBIE_VILLAGER_CONVERTED, SoundSource.NEUTRAL, 1, .6F);
		novo.playSound(e.voz, 2.5F, .5F);
		return novo;
	}

	/** O mutante é maior que o bicho: se ficaria dentro da parede, procura o espaço livre mais próximo. */
	private static void cabe(ServerLevel s, Mob m, Mutante novo) {
		if (s.noCollision(novo)) return;
		double l = novo.getBbWidth(), a = novo.getBbHeight(), folga = Math.max(0, l - m.getBbWidth()) + 1e-6, sobe = Math.max(0, a - m.getBbHeight()) + 1e-6;
		Vec3 meio = m.position().add(0, m.getBbHeight() / 2, 0);
		s.findFreePosition(novo, Shapes.create(AABB.ofSize(meio, folga, sobe, folga)), meio, l, a, l).ifPresent(p -> novo.setPos(p.x, p.y - a / 2, p.z));
	}

	/** O que o bicho carregava cai no chão, uma vez só. */
	private static void largar(Mob m) {
		if (m instanceof AbstractHorse h) {
			h.getCapability(ForgeCapabilities.ITEM_HANDLER).ifPresent(inv -> { for (int i = 0; i < inv.getSlots(); i++) solta(m, inv.extractItem(i, 64, false)); });
			if (h instanceof AbstractChestedHorse c && c.hasChest()) { c.setChest(false); solta(m, new ItemStack(Items.CHEST)); }
		} else if (m instanceof AbstractPiglin || m instanceof net.minecraft.world.entity.monster.Zombie      // Zumbi, Afogado, do Deserto e Piglin Zumbi
			|| m instanceof net.minecraft.world.entity.monster.AbstractSkeleton)      // NETHER esqueleto wither: a espada e o que ele pegou
		 {
			if (m instanceof Piglin p) p.getInventory().removeAllItems().forEach(i -> solta(m, i));
			equipamento(m);
		} else if (m instanceof Pig p && p.isSaddled()) solta(m, new ItemStack(Items.SADDLE));
		else if (m instanceof net.minecraft.world.entity.monster.Strider p && p.isSaddled()) solta(m, new ItemStack(Items.SADDLE));       // NETHER strider
		else if (m instanceof Fox || m instanceof Allay) {
			if (m instanceof Allay a) a.getInventory().removeAllItems().forEach(i -> solta(m, i));
			ItemStack naBoca = m.getItemBySlot(EquipmentSlot.MAINHAND);
			m.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
			solta(m, naBoca);
		}
	}
	/** O que ele pegou do chão cai sempre; a arma e a armadura com que nasceu, só com a chance que teriam se ele morresse. */
	private static void equipamento(Mob m) {
		CompoundTag n = m.saveWithoutId(new CompoundTag());
		for (EquipmentSlot s : EquipmentSlot.values()) {
			ItemStack i = m.getItemBySlot(s);
			float chance = n.getList(s.getType() == EquipmentSlot.Type.HAND ? "HandDropChances" : "ArmorDropChances", Tag.TAG_FLOAT).getFloat(s.getIndex());
			m.setItemSlot(s, ItemStack.EMPTY);
			if (m.getRandom().nextFloat() < chance && !EnchantmentHelper.hasVanishingCurse(i)) solta(m, i);
		}
	}
	private static void solta(Mob m, ItemStack i) { if (!i.isEmpty()) m.spawnAtLocation(i); }

	// ---- aviso aos computadores por perto, só para o tremor e o brilho -------------------------------------------
	private static final SimpleChannel REDE = NetworkRegistry.newSimpleChannel(new ResourceLocation(MaisMutantes.ID, "mutacao"), () -> "1", "1"::equals, "1"::equals);

	private static void avisa(Mob m, int falta) { REDE.send(PacketDistributor.TRACKING_ENTITY.with(() -> m), new Aviso(m.getId(), falta)); }

	private record Aviso(int id, int falta) {
		Aviso(FriendlyByteBuf b) { this(b.readVarInt(), b.readVarInt()); }
		void escreve(FriendlyByteBuf b) { b.writeVarInt(id); b.writeVarInt(falta); }
		void recebe(Supplier<NetworkEvent.Context> c) {
			c.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> maismutantes.cliente.Brilho.marcar(id, falta)));
			c.get().setPacketHandled(true);
		}
	}
}
