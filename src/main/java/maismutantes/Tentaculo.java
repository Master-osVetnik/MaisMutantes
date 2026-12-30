package maismutantes;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import java.util.Comparator;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.ToolAction;
import net.minecraftforge.common.ToolActions;
import net.minecraftforge.entity.PartEntity;
import net.minecraftforge.registries.RegistryObject;

/** Tentáculo de Ghast: arma e ferramenta. Botão direito puxa o bicho da mira ou os itens caídos; agachado, joga o bicho para o alto. Funciona nas duas mãos. */
public class Tentaculo extends SwordItem {
	private static final int ESPERA = 20;
	public static RegistryObject<Item> ITEM;

	private Tentaculo() { super(Tiers.DIAMOND, 0, 0, new Properties().durability(1200).rarity(Rarity.RARE)); }
	static void registrar() { ITEM = MaisMutantes.item("tentaculo_de_ghast", Tentaculo::new); }

	@Override public Multimap<Attribute, AttributeModifier> getAttributeModifiers(EquipmentSlot onde, ItemStack p) {
		if (onde != EquipmentSlot.MAINHAND) return ImmutableMultimap.of();
		return ImmutableMultimap.of(
			Attributes.ATTACK_DAMAGE, new AttributeModifier(BASE_ATTACK_DAMAGE_UUID, "Dano da arma", NumerosGhast.bate() - 1, AttributeModifier.Operation.ADDITION),
			Attributes.ATTACK_SPEED, new AttributeModifier(BASE_ATTACK_SPEED_UUID, "Velocidade da arma", 1.4 - 4, AttributeModifier.Operation.ADDITION));
	}
	@Override public float getDamage() { return (float) NumerosGhast.bate() - 1; }
	@Override public boolean canPerformAction(ItemStack p, ToolAction a) { return a != ToolActions.SWORD_SWEEP && super.canPerformAction(p, a); }
	@Override public boolean isValidRepairItem(ItemStack a, ItemStack b) { return b.is(Items.SLIME_BALL); }

	@Override public InteractionResultHolder<ItemStack> use(Level mundo, Player j, InteractionHand mao) {
		ItemStack pilha = j.getItemInHand(mao);
		if (mundo.isClientSide) return InteractionResultHolder.success(pilha);
		double alcance = NumerosGhast.alcance();
		Vec3 olho = j.getEyePosition(), fim = olho.add(j.getLookAngle().scale(alcance));
		Vec3 ate = mundo.clip(new ClipContext(olho, fim, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, j)).getLocation();
		LivingEntity alvo = naMira(j, olho, ate);
		boolean alto = j.isSecondaryUseActive();
		Vec3 ponta;
		if (alvo != null) {
			ponta = alvo.getBoundingBox().getCenter();
			if (NumerosGhast.puxa() > 0) alvo.hurt(j.damageSources().playerAttack(j), (float) NumerosGhast.puxa());
			if (alvo.isAlive()) move(j, alvo, alto);
		} else {
			List<ItemEntity> itens = itens(j, olho, ate);
			if (itens.isEmpty()) return InteractionResultHolder.fail(pilha);       // nada na mira: não gasta nem espera
			ponta = itens.get(0).position();
			for (ItemEntity i : itens) { i.setNoPickUpDelay(); Puxao.comeca(j, i, Puxao.FOLGA_ITEM, 1); }
		}
		Poderes.linha(j, new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(this)), olho.add(0, -.4, 0), ponta, (int) (olho.distanceTo(ponta) * 2.5));
		Poderes.som(j, SoundEvents.FISHING_BOBBER_RETRIEVE, 1.5F, .5F);
		Poderes.som(j, SoundEvents.SLIME_ATTACK, 1, .7F);
		j.getCooldowns().addCooldown(this, ESPERA);
		j.awardStat(Stats.ITEM_USED.get(this));
		pilha.hurtAndBreak(1, j, q -> q.broadcastBreakEvent(mao));
		return InteractionResultHolder.consume(pilha);
	}

	/** O primeiro bicho na linha da mira, com um pouco de folga. */
	private static LivingEntity naMira(Player j, Vec3 olho, Vec3 ate) {
		EntityHitResult r = ProjectileUtil.getEntityHitResult(j.level(), j, olho, ate, new AABB(olho, ate).inflate(1), e -> dono(e) instanceof LivingEntity v && ItemMutante.vale(v, j) && e.isPickable() && v != j.getVehicle(), .5F);
		return r != null && dono(r.getEntity()) instanceof LivingEntity v ? v : null;
	}
	private static Entity dono(Entity e) { return e instanceof PartEntity<?> p ? p.getParent() : e; }

	/** Os itens caídos junto da linha da mira ou de onde ela bate, os mais próximos dela primeiro. */
	private static List<ItemEntity> itens(Player j, Vec3 olho, Vec3 ate) {
		Vec3 linha = ate.subtract(olho);
		return j.level().getEntitiesOfClass(ItemEntity.class, new AABB(olho, ate).inflate(2.5), i -> i.isAlive() && (longeDaLinha(i, olho, linha) < 1.2 * 1.2 || i.distanceToSqr(ate) < 2.5 * 2.5) && j.hasLineOfSight(i))
			.stream().sorted(Comparator.comparingDouble(i -> longeDaLinha(i, olho, linha))).limit(32).toList();
	}
	private static double longeDaLinha(Entity e, Vec3 olho, Vec3 linha) {
		Vec3 d = e.position().add(0, .15, 0).subtract(olho);
		double u = linha.lengthSqr() < 1e-6 ? 0 : Math.max(0, Math.min(1, d.dot(linha) / linha.lengthSqr()));
		return d.subtract(linha.scale(u)).lengthSqr();
	}

	private static void move(Player j, LivingEntity e, boolean alto) {
		if (!e.canChangeDimensions()) return;         // chefões sentem o golpe, mas não saem do lugar
		double cede = 1 - .85 * Math.min(1, e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
		if (!alto) { Puxao.comeca(j, e, Puxao.folga(j.getBbWidth(), e.getBbWidth()), cede); return; }
		Puxao.para(e);
		e.setDeltaMovement(new Vec3(0, 1.05 * cede, 0));
		e.fallDistance = 0;
		e.hasImpulse = true;
		e.hurtMarked = true;
	}

	@Override public void appendHoverText(ItemStack p, Level m, List<Component> linhas, TooltipFlag f) {
		linhas.add(Component.translatable(getDescriptionId() + ".dica").withStyle(ChatFormatting.GRAY));
		linhas.add(Component.translatable(getDescriptionId() + ".dica2").withStyle(ChatFormatting.GRAY));
	}
}
