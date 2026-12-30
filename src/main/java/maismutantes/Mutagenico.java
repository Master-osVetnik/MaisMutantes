package maismutantes;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.Util;
import net.minecraft.core.Position;
import net.minecraft.core.dispenser.AbstractProjectileDispenseBehavior;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.DispenserBlock;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.common.brewing.BrewingRecipeRegistry;
import net.minecraftforge.common.brewing.IBrewingRecipe;
import net.minecraftforge.common.loot.IGlobalLootModifier;
import net.minecraftforge.common.loot.LootModifier;
import net.minecraftforge.registries.RegistryObject;

/**
 * O Mutagênico: itens, receitas do suporte de poções e de onde sai o Coração do Warden. A transformação está em Mutacao.
 * São itens nossos, e não um efeito de poção do jogo: assim não existe flecha com ponta, aldeão nem bruxa com ele, e o frasco comum não tem como ser bebido.
 */
public final class Mutagenico {
	private Mutagenico() { }

	public static final int COR = 0x35E070;
	public static final RegistryObject<Item> CORACAO = MaisMutantes.item("coracao_warden", () -> new ComDica(new Item.Properties().rarity(Rarity.UNCOMMON)));
	/** O frasco comum: um item sem uso nenhum. Só serve para o suporte de poções. */
	public static final RegistryObject<Item> COMUM = MaisMutantes.item("mutagenico", () -> new ComDica(new Item.Properties().stacksTo(1)));
	public static final RegistryObject<Item> ARREMESSAVEL = MaisMutantes.item("mutagenico_arremessavel", () -> new Arremessavel(new Item.Properties().stacksTo(1)));
	public static final RegistryObject<Item> PROLONGADO = MaisMutantes.item("mutagenico_prolongado", () -> new Arremessavel(new Item.Properties().stacksTo(1)));

	public static final RegistryObject<EntityType<FrascoMutagenico>> FRASCO = MaisMutantes.TIPOS.register("mutagenico", () -> EntityType.Builder.<FrascoMutagenico>of(FrascoMutagenico::new, MobCategory.MISC)
		.sized(.25F, .25F).clientTrackingRange(4).updateInterval(10).build("mutagenico"));
	public static final RegistryObject<EntityType<NuvemMutagenica>> NUVEM = MaisMutantes.TIPOS.register("nuvem_mutagenica", () -> EntityType.Builder.<NuvemMutagenica>of(NuvemMutagenica::new, MobCategory.MISC)
		.fireImmune().sized(6, .5F).clientTrackingRange(10).updateInterval(Integer.MAX_VALUE).build("nuvem_mutagenica"));

	/** Chama a classe, para os registros acima acontecerem na hora certa. */
	static void iniciar() { MaisMutantes.SAQUES.register("coracao_warden", () -> Saque.CODEC); }

	// ---- configuração: fica no mundo e o servidor a envia a quem entra, para o JEI mostrar os números certos em LAN ----
	public static final ForgeConfigSpec CONFIG;
	private static final ForgeConfigSpec.DoubleValue CHANCE_WARDEN, CHANCE_BAU;
	static {
		ForgeConfigSpec.Builder c = new ForgeConfigSpec.Builder();
		c.comment("De onde vem o Coração do Warden. Valores em %, de 0 (nunca) a 100 (sempre).").push("coracao_do_warden");
		CHANCE_WARDEN = c.comment("Chance de o Warden morto por um jogador soltar o coração.").defineInRange("chance_warden", 30D, 0D, 100D);
		CHANCE_BAU = c.comment("Chance de cada baú da Cidade Antiga ter um coração.").defineInRange("chance_bau_cidade_antiga", 5D, 0D, 100D);
		c.pop();
		Numeros.monta(c);
		CONFIG = c.build();
	}
	public static double chance(boolean bau) {
		ForgeConfigSpec.DoubleValue v = bau ? CHANCE_BAU : CHANCE_WARDEN;
		return CONFIG.isLoaded() ? v.get() : v.getDefault();
	}

	// ---- suporte de poções -------------------------------------------------------------------------------------
	/** Uma receita do suporte. "estranha": o frasco de entrada precisa ser a Poção Estranha. */
	public record Receita(Item entrada, boolean estranha, Item ingrediente, Item saida) implements IBrewingRecipe {
		@Override public boolean isInput(ItemStack p) { return p.is(entrada) && (!estranha || PotionUtils.getPotion(p) == Potions.AWKWARD && PotionUtils.getCustomEffects(p).isEmpty()); }
		@Override public boolean isIngredient(ItemStack p) { return p.is(ingrediente); }
		@Override public ItemStack getOutput(ItemStack p, ItemStack i) { return isInput(p) && isIngredient(i) ? new ItemStack(saida) : ItemStack.EMPTY; }
		public ItemStack exemplo() { return estranha ? PotionUtils.setPotion(new ItemStack(entrada), Potions.AWKWARD) : new ItemStack(entrada); }
	}

	/** Iguais às das poções comuns: o coração age na Poção Estranha em qualquer frasco; a pólvora, no comum; o bafo, no de arremessar. */
	public static List<Receita> receitas() {
		return List.of(
			new Receita(Items.POTION, true, CORACAO.get(), COMUM.get()),
			new Receita(COMUM.get(), false, Items.GUNPOWDER, ARREMESSAVEL.get()),
			new Receita(ARREMESSAVEL.get(), false, Items.DRAGON_BREATH, PROLONGADO.get()),
			new Receita(Items.SPLASH_POTION, true, CORACAO.get(), ARREMESSAVEL.get()),
			new Receita(Items.LINGERING_POTION, true, CORACAO.get(), PROLONGADO.get()));
	}

	/** Receitas e ejetor. O frasco comum fica de fora do ejetor: ele só o deixa cair, como item. */
	static void preparar() {
		receitas().forEach(BrewingRecipeRegistry::addRecipe);
		for (Item i : List.of(ARREMESSAVEL.get(), PROLONGADO.get())) DispenserBlock.registerBehavior(i, new AbstractProjectileDispenseBehavior() {
			@Override protected Projectile getProjectile(Level m, Position p, ItemStack pilha) {
				return Util.make(new FrascoMutagenico(m, p.x(), p.y(), p.z()), f -> f.setItem(pilha));
			}
			@Override protected float getUncertainty() { return super.getUncertainty() * .5F; }
			@Override protected float getPower() { return super.getPower() * 1.25F; }
		});
	}

	// ---- itens -------------------------------------------------------------------------------------------------
	private static class ComDica extends Item {
		ComDica(Properties p) { super(p); }
		@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) { linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY)); }
	}

	private static class Arremessavel extends ComDica {
		Arremessavel(Properties p) { super(p); }
		@Override public InteractionResultHolder<ItemStack> use(Level m, Player j, InteractionHand mao) {
			ItemStack pilha = j.getItemInHand(mao);
			boolean nuvem = this == PROLONGADO.get();
			m.playSound(null, j.getX(), j.getY(), j.getZ(), nuvem ? SoundEvents.LINGERING_POTION_THROW : SoundEvents.SPLASH_POTION_THROW, nuvem ? SoundSource.NEUTRAL : SoundSource.PLAYERS, .5F, .4F / (m.getRandom().nextFloat() * .4F + .8F));
			if (!m.isClientSide) {
				FrascoMutagenico f = new FrascoMutagenico(m, j);
				f.setItem(pilha);
				f.shootFromRotation(j, j.getXRot(), j.getYRot(), -20, .5F, 1);
				m.addFreshEntity(f);
			}
			j.awardStat(Stats.ITEM_USED.get(this));
			if (!j.getAbilities().instabuild) pilha.shrink(1);
			return InteractionResultHolder.sidedSuccess(pilha, m.isClientSide);
		}
	}

	// ---- saque -------------------------------------------------------------------------------------------------
	/** Acrescenta o coração ao saque sem trocar a tabela do jogo. As condições (qual tabela, morto por jogador) estão nos arquivos de data/maismutantes/loot_modifiers. */
	public static class Saque extends LootModifier {
		static final Codec<Saque> CODEC = RecordCodecBuilder.create(i -> codecStart(i).and(Codec.BOOL.fieldOf("bau").forGetter(s -> s.bau)).apply(i, Saque::new));
		private final boolean bau;
		public Saque(LootItemCondition[] condicoes, boolean bau) { super(condicoes); this.bau = bau; }
		@Override protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> saque, LootContext c) {
			if (c.getRandom().nextDouble() * 100 < chance(bau)) saque.add(new ItemStack(CORACAO.get()));
			return saque;
		}
		@Override public Codec<? extends IGlobalLootModifier> codec() { return CODEC; }
	}
}
