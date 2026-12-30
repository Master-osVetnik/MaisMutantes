package maismutantes.cliente;

import java.text.DecimalFormat;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import maismutantes.Arma;
import maismutantes.Especie;
import maismutantes.MaisMutantes;
import maismutantes.Mutagenico;
import maismutantes.MutanteNether;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.constants.RecipeTypes;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.ingredient.IRecipeSlotsView;
import mezz.jei.api.helpers.IGuiHelper;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.recipe.category.IRecipeCategory;
import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeCategoryRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraftforge.common.ForgeSpawnEggItem;

/** Páginas do JEI. Só é carregada quando o JEI está instalado. */
@JeiPlugin
public class Jei implements IModPlugin {
	/** Um bicho comum e o mutante em que vira. */
	public record Mudanca(EntityType<?> de, Especie para) { }
	public static final RecipeType<Mudanca> MUDANCA = RecipeType.create(MaisMutantes.ID, "mutacao", Mudanca.class);

	@Override public ResourceLocation getPluginUid() { return new ResourceLocation(MaisMutantes.ID, "jei"); }

	@Override public void registerCategories(IRecipeCategoryRegistration r) { r.addRecipeCategories(new Pagina(r.getJeiHelpers().getGuiHelper())); }

	@Override public void registerRecipeCatalysts(IRecipeCatalystRegistration r) {
		r.addRecipeCatalyst(new ItemStack(Mutagenico.ARREMESSAVEL.get()), MUDANCA);
		r.addRecipeCatalyst(new ItemStack(Mutagenico.PROLONGADO.get()), MUDANCA);
	}

	@Override public void registerRecipes(IRecipeRegistration r) {
		var fabrica = r.getVanillaRecipeFactory();
		List<Mutagenico.Receita> receitas = Mutagenico.receitas();
		r.addRecipes(RecipeTypes.BREWING, java.util.stream.IntStream.range(0, receitas.size()).mapToObj(i -> {
			var x = receitas.get(i);
			return fabrica.createBrewingRecipe(List.of(new ItemStack(x.ingrediente())), x.exemplo(), new ItemStack(x.saida()), new ResourceLocation(MaisMutantes.ID, "mutagenico_" + i));
		}).toList());
		r.addRecipes(MUDANCA, Especie.ORIGENS.entrySet().stream().map(e -> new Mudanca(e.getKey(), e.getValue())).toList());
		DecimalFormat n = new DecimalFormat("0.##");
		r.addItemStackInfo(new ItemStack(Mutagenico.CORACAO.get()), Component.translatable("jei.maismutantes.coracao", n.format(Mutagenico.chance(false)), n.format(Mutagenico.chance(true))));
		r.addItemStackInfo(new ItemStack(Mutagenico.COMUM.get()), Component.translatable("jei.maismutantes.mutagenico"));
		r.addItemStackInfo(List.of(new ItemStack(Mutagenico.ARREMESSAVEL.get()), new ItemStack(Mutagenico.PROLONGADO.get())), Component.translatable("jei.maismutantes.regras"));
		for (Arma.Tipo a : Arma.Tipo.values()) r.addItemStackInfo(new ItemStack(a.item()), Component.translatable("jei.maismutantes.arma." + a.id));
		for (var i : maismutantes.Acessorios.TODOS.keySet()) r.addItemStackInfo(new ItemStack(i.get()), Component.translatable("jei.maismutantes.acessorio." + i.getId().getPath()));
		for (var i : List.of(maismutantes.HoglinZoglin.ELMO)) r.addItemStackInfo(new ItemStack(i.get()), Component.translatable("jei.maismutantes.item." + i.getId().getPath()));      // NETHER hoglin, zoglin
		r.addItemStackInfo(new ItemStack(maismutantes.BotasDeStrider.COURO.get()), Component.translatable("jei.maismutantes.couro_de_strider"));       // NETHER strider
		r.addItemStackInfo(new ItemStack(maismutantes.BotasDeStrider.BOTAS.get()), Component.translatable("jei.maismutantes.botas_de_strider"));       // NETHER strider
		r.addItemStackInfo(new ItemStack(maismutantes.ItensCuboWither.CAJADO.get()), Component.translatable("jei.maismutantes.cajado_esqueleto_wither"));      // NETHER esqueleto wither
		r.addItemStackInfo(new ItemStack(maismutantes.Tentaculo.ITEM.get()), Component.translatable("jei.maismutantes.arma.tentaculo_de_ghast"));       // NETHER ghast
		r.addItemStackInfo(new ItemStack(maismutantes.Sonar.ITEM.get()), Component.translatable("jei.maismutantes.item.sonar"));
		for (var i : List.of(maismutantes.GosmaDeZumbi.ITEM, maismutantes.BuchoDeAfogado.ITEM, maismutantes.FaixaDaMumia.ITEM)) r.addItemStackInfo(new ItemStack(i.get()), Component.translatable("jei.maismutantes.item." + i.getId().getPath()));
	}

	private static class Pagina implements IRecipeCategory<Mudanca> {
		private static final int LARGURA = 150, ALTURA = 76, CHAO = 52;
		private final IDrawable icone, seta;
		private final Map<EntityType<?>, LivingEntity> bichos = new HashMap<>();

		Pagina(IGuiHelper g) {
			icone = g.createDrawableItemStack(new ItemStack(Mutagenico.ARREMESSAVEL.get()));
			seta = g.getRecipeArrow();
		}

		@Override public RecipeType<Mudanca> getRecipeType() { return MUDANCA; }
		@Override public Component getTitle() { return Component.translatable("jei.maismutantes.mutacao"); }
		@Override public IDrawable getIcon() { return icone; }
		@Override public int getWidth() { return LARGURA; }
		@Override public int getHeight() { return ALTURA; }
		@Override public ResourceLocation getRegistryName(Mudanca r) { return new ResourceLocation(MaisMutantes.ID, "mutacao/" + EntityType.getKey(r.de).getPath()); }

		@Override public void setRecipe(IRecipeLayoutBuilder b, Mudanca r, IFocusGroup f) {
			b.addSlot(RecipeIngredientRole.INPUT, 21, 58).setStandardSlotBackground().addItemStack(ovo(r.de));
			b.addSlot(RecipeIngredientRole.INPUT, 67, 36).setStandardSlotBackground().addItemStacks(List.of(new ItemStack(Mutagenico.ARREMESSAVEL.get()), new ItemStack(Mutagenico.PROLONGADO.get())));
			b.addSlot(RecipeIngredientRole.OUTPUT, 113, 58).setStandardSlotBackground().addItemStack(ovo(r.para.tipo.get()));
		}

		private static ItemStack ovo(EntityType<?> t) {
			SpawnEggItem o = ForgeSpawnEggItem.fromEntityType(t);
			return o == null ? ItemStack.EMPTY : new ItemStack(o);
		}

		@Override public void draw(Mudanca r, IRecipeSlotsView v, GuiGraphics g, double x, double y) {
			seta.draw(g, 63, 16);
			bicho(g, r.de, 29, x, y);
			bicho(g, r.para.tipo.get(), 121, x, y);
		}

		/** Desenha o bicho de pé, olhando para o mouse, no maior tamanho que couber. */
		private void bicho(GuiGraphics g, EntityType<?> t, int meio, double x, double y) {
			var mundo = Minecraft.getInstance().level;
			if (mundo == null) return;
			LivingEntity e = bichos.get(t);
			if (e == null || e.level() != mundo) {
				if (!(t.create(mundo) instanceof LivingEntity novo)) return;
				bichos.put(t, e = novo);
			}
			if (e instanceof MutanteNether n) n.versao((int) (net.minecraft.Util.getMillis() / 2000 % n.especie().versoes));      // mostra as versões, uma de cada vez
			// Pernas, asas e cauda passam do corpo: sem isto a aranha cobria os botões do JEI
			float larga = e instanceof maismutantes.Mutante m ? switch (m.especie()) { case ARANHA -> 3.3F; case TARTARUGA -> 2.6F; case RAPOSA, ABELHA -> 2.5F; case STRIDER -> 3.3F; case BLAZE -> 4.2F; case CUBO_DE_MAGMA -> 7F; case ESQUELETO_WITHER -> 1.7F; case HOGLIN, ZOGLIN -> 3.4F; case AXOLOTE -> 4.1F; case MORCEGO -> 3.6F; case ZUMBI, AFOGADO -> 2.5F; case MUMIA -> 2.2F; default -> e.getBbWidth(); } : e.getBbWidth();
			int escala = (int) Math.min(22, Math.min(44 / e.getBbHeight(), 46 / larga));
			boolean ghast = e instanceof maismutantes.GhastMutante;       // NETHER ghast: os tentáculos descem 11 blocos abaixo dele
			if (ghast) escala = 2;
			InventoryScreen.renderEntityInInventoryFollowsMouse(g, meio, ghast ? CHAO - 23 : CHAO, escala, (float) (meio - x), (float) (CHAO - 25 - y), e);
		}
	}
}
