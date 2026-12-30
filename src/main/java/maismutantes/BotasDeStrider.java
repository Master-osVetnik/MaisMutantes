package maismutantes;

import java.util.List;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingFallEvent;
import net.minecraftforge.registries.RegistryObject;

/** Botas de Strider: andar sobre a lava (ver SobreLava). Não dão imunidade: cachoeira de lava, mergulho e fogo continuam queimando. */
public class BotasDeStrider extends ArmorItem {
	public static RegistryObject<Item> COURO, BOTAS;

	private static final ArmorMaterial MATERIAL = new ArmorMaterial() {
		@Override public int getDurabilityForType(Type t) { return 400; }
		@Override public int getDefenseForType(Type t) { return 2; }
		@Override public int getEnchantmentValue() { return 12; }
		@Override public SoundEvent getEquipSound() { return SoundEvents.ARMOR_EQUIP_LEATHER; }
		@Override public Ingredient getRepairIngredient() { return Ingredient.of(COURO.get()); }
		@Override public String getName() { return MaisMutantes.ID + ":strider"; }
		@Override public float getToughness() { return 0; }
		@Override public float getKnockbackResistance() { return 0; }
	};

	private BotasDeStrider() { super(MATERIAL, Type.BOOTS, new Properties().rarity(Rarity.RARE).fireResistant()); }

	static void registrar() {
		COURO = MaisMutantes.item("couro_de_strider", () -> new Item(new Properties().rarity(Rarity.UNCOMMON).fireResistant()) {
			@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) { linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY)); }
		});
		BOTAS = MaisMutantes.item("botas_de_strider", BotasDeStrider::new);
	}

	public static boolean calca(LivingEntity e) { return e.getItemBySlot(EquipmentSlot.FEET).getItem() instanceof BotasDeStrider; }

	static void ligar() {
		var b = MinecraftForge.EVENT_BUS;
		b.addListener((TickEvent.PlayerTickEvent ev) -> {
			if (ev.phase != TickEvent.Phase.END || !SobreLava.anda(ev.player)) return;
			SobreLava.sobe(ev.player);
			if (!ev.player.level().isClientSide && raso(ev.player)) ev.player.clearFire();
		});
		b.addListener((LivingAttackEvent ev) -> {
			if (!(ev.getEntity() instanceof Player j) || j.level().isClientSide || !SobreLava.anda(j)) return;
			if (ev.getSource().is(DamageTypes.HOT_FLOOR) || ev.getSource().is(DamageTypes.LAVA) && raso(j)) ev.setCanceled(true);
		});
		// Sem as botas, cair na lava amortece a queda; com elas a superfície é firme, mas continua macia
		b.addListener((LivingFallEvent ev) -> { if (ev.getEntity() instanceof Player j && SobreLava.anda(j) && SobreLava.pisa(j)) ev.setCanceled(true); });
	}

	/** Só os pés na lava: acontece por instantes, quando ela sobe ou escorre até o jogador. */
	private static boolean raso(Player j) { double h = j.getFluidHeight(FluidTags.LAVA); return h > 0 && h <= 1; }

	@Override public String getArmorTexture(ItemStack p, Entity e, EquipmentSlot onde, String tipo) { return MaisMutantes.ID + ":textures/entity/nether/botas_3d.png"; }
	@Override public void initializeClient(Consumer<IClientItemExtensions> c) { c.accept(maismutantes.cliente.ModeloBotas.EXTENSAO); }

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica2").withStyle(ChatFormatting.GRAY));
	}
}
