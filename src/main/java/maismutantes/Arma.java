package maismutantes;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import java.util.List;
import java.util.Locale;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.common.ToolAction;
import net.minecraftforge.common.ToolActions;
import net.minecraftforge.registries.RegistryObject;

/** As armas que os mutantes do Nether soltam. Aqui só o item; os efeitos estão em Combate, no servidor. */
public class Arma extends SwordItem {
	/** Dano como aparece na descrição, e golpes por segundo. */
	public enum Tipo {
		MEIA_LUA("machadao_meia_lua", 7, 1.0), MARTELAO("martelao", 10, .7), DUPLO("machadao_duplo", 9, 1.0), GANCHO("machadao_gancho", 6, 1.1),
		FACAO("facao", 7, 1.4), PRESA("presa", 5, 1.7);

		public final String id;
		public final double dano, velocidade;
		RegistryObject<Item> registro;
		Tipo(String id, double dano, double velocidade) { this.id = id; this.dano = dano; this.velocidade = velocidade; }
		public Item item() { return registro.get(); }
		boolean machado() { return this == MEIA_LUA || this == MARTELAO || this == DUPLO || this == GANCHO; }
	}

	public final Tipo tipo;

	private Arma(Tipo t) { super(Tiers.GOLD, 0, 0, new Properties().durability(1200).rarity(Rarity.RARE)); tipo = t; }

	static void registrar() { for (Tipo t : Tipo.values()) t.registro = MaisMutantes.item(t.id, () -> new Arma(t)); }

	/** A arma nesta pilha, ou null. */
	public static Tipo de(ItemStack p) { return p.getItem() instanceof Arma a ? a.tipo : null; }

	@Override public Multimap<Attribute, AttributeModifier> getAttributeModifiers(EquipmentSlot onde, ItemStack p) {
		if (onde != EquipmentSlot.MAINHAND) return ImmutableMultimap.of();
		return ImmutableMultimap.of(
			Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_UUID, "Dano da arma", Numeros.dano(tipo) - 1, AttributeModifier.Operation.ADDITION),
			Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_UUID, "Velocidade da arma", tipo.velocidade - 4, AttributeModifier.Operation.ADDITION));
	}
	@Override public float getDamage() { return (float) Numeros.dano(tipo) - 1; }

	/** Sem o golpe de varredura das espadas do jogo: o da Meia-lua é próprio, e as outras acertam um só. */
	@Override public boolean canPerformAction(ItemStack p, ToolAction a) { return a != ToolActions.SWORD_SWEEP && super.canPerformAction(p, a); }
	@Override public boolean canDisableShield(ItemStack p, ItemStack escudo, LivingEntity alvo, LivingEntity quem) { return tipo.machado(); }
	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return b.is(Items.GOLD_INGOT); }

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY));
		String par = getDescriptionId() + ".dica2";
		if (tipo != Tipo.FACAO && tipo != Tipo.PRESA) linhas.add(Component.translatable(par).withStyle(ChatFormatting.GRAY));
	}

	@Override public String toString() { return tipo.name().toLowerCase(Locale.ROOT); }
}
