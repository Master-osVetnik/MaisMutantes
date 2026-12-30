package maismutantes;

import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.monster.ZombifiedPiglin;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;

/** Capacete: correndo, joga para o alto quem estiver no caminho. O efeito fica no servidor. */
public class ElmoDePresas extends ArmorItem {
	private static final ArmorMaterial COURO = new ArmorMaterial() {
		@Override public int getDurabilityForType(ArmorItem.Type t) { return 500; }
		@Override public int getDefenseForType(ArmorItem.Type t) { return 3; }
		@Override public int getEnchantmentValue() { return 15; }
		@Override public SoundEvent getEquipSound() { return SoundEvents.ARMOR_EQUIP_LEATHER; }
		@Override public Ingredient getRepairIngredient() { return Ingredient.of(Items.LEATHER); }
		@Override public String getName() { return MaisMutantes.ID + ":hoglin"; }
		@Override public float getToughness() { return 1; }
		@Override public float getKnockbackResistance() { return .1F; }
	};
	/** O mesmo bicho só é jogado de novo depois de 1,5 s. */
	private static final int DESCANSO = 30;
	private static final double ALTO = .7, MINIMO = .16;

	private static final Map<LivingEntity, Long> JOGADOS = new WeakHashMap<>();
	private static final Map<Player, Vec3> ANTES = new WeakHashMap<>();
	private static boolean batendo;

	ElmoDePresas() { super(COURO, ArmorItem.Type.HELMET, new Properties().rarity(Rarity.RARE)); }

	public static boolean usando(Player j) { return j.isAlive() && !j.isSpectator() && j.getItemBySlot(EquipmentSlot.HEAD).getItem() instanceof ElmoDePresas; }
	/** O dano de agora é o do Elmo, e não o de uma arma. */
	static boolean batendo() { return batendo; }

	static void ligar() {
		MinecraftForge.EVENT_BUS.addListener((TickEvent.PlayerTickEvent ev) -> { if (ev.phase == TickEvent.Phase.END && !ev.player.level().isClientSide) corre(ev.player); });
	}

	static void corre(Player j) {
		if (!usando(j)) { ANTES.remove(j); return; }
		Vec3 antes = ANTES.put(j, j.position());
		if (antes == null || !j.isSprinting() || j.isPassenger() || j.getAbilities().flying || j.isFallFlying() || j.isInWater()) return;
		Vec3 andou = j.position().subtract(antes).multiply(1, 0, 1);
		double n = andou.length();
		if (n < MINIMO || n > 3) return;           // parado contra a parede, ou teleporte
		Vec3 rumo = andou.scale(1 / n);
		long agora = j.level().getGameTime();
		int jogou = 0;
		for (LivingEntity e : j.level().getEntitiesOfClass(LivingEntity.class, j.getBoundingBox().inflate(.35, 0, .35).expandTowards(rumo.scale(.8)), e -> ItemMutante.vale(e, j) && !(e instanceof ZombifiedPiglin z && Combate.aliado(z)))) {
			if (JOGADOS.getOrDefault(e, 0L) > agora || e.position().subtract(j.position()).dot(rumo) < 0 || !j.hasLineOfSight(e)) continue;
			JOGADOS.put(e, agora + DESCANSO);
			// Bicho manso só voa, sem se ferir: correr pelo próprio curral não mata a criação
			if (e instanceof Enemy || e instanceof Mob m && m.getTarget() == j) {
				batendo = true;
				try { e.hurt(j.damageSources().playerAttack(j), (float) HoglinZoglin.elmo()); } finally { batendo = false; }
			}
			Poderes.empurra(e, rumo.scale(.35), ALTO);
			Poderes.particulas(e, ParticleTypes.CRIT, e.getBoundingBox().getCenter(), 10, .4, .2);
			jogou++;
		}
		if (jogou == 0) return;
		Poderes.som(j, SoundEvents.GOAT_RAM_IMPACT, 1.2F, .9F);
		j.getItemBySlot(EquipmentSlot.HEAD).hurtAndBreak(1, j, q -> q.broadcastBreakEvent(EquipmentSlot.HEAD));
	}

	/** O modelo em relevo usa a pele própria; a pintura chata (hoglin_layer_1) fica de reserva para quem ignorar esta escolha. */
	@Override public String getArmorTexture(ItemStack p, Entity e, EquipmentSlot s, String tipo) { return MaisMutantes.ID + ":textures/entity/nether/elmo_de_presas.png"; }
	@Override public void initializeClient(Consumer<IClientItemExtensions> c) { c.accept(maismutantes.cliente.ModeloElmo.extensao()); }

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) { linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY)); }
}
