package maismutantes;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.ZombifiedPiglin;
import net.minecraft.world.entity.monster.piglin.AbstractPiglin;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.ForgeEventFactory;

/** Piglin Bárbaro, Piglin e Piglin Zumbi mutantes. Têm versões (arma e jeito de lutar) e golpes com aviso. Tudo decidido no servidor. */
public class MutanteNether extends Mutante {
	private static final EntityDataAccessor<Integer> VERSAO = SynchedEntityData.defineId(MutanteNether.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Integer> GOLPE = SynchedEntityData.defineId(MutanteNether.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Boolean> OURO = SynchedEntityData.defineId(MutanteNether.class, EntityDataSerializers.BOOLEAN);

	private int inicioGolpe, proximoOuro, proximoChamado, proximoEspecial;
	private boolean rugiu;
	/** O ouro que o Piglin pegou do chão: cai quando ele morre. */
	private final List<ItemStack> guardado = new ArrayList<>();

	public MutanteNether(EntityType<? extends Mutante> tipo, Level mundo) {
		super(tipo, mundo);
		if (!mundo.isClientSide) versao(random.nextInt(especie().versoes));      // sorteada aqui; se vier do mundo salvo, a salva vale
	}

	@Override protected void defineSynchedData() {
		super.defineSynchedData();
		entityData.define(VERSAO, 0);
		entityData.define(GOLPE, 0);
		entityData.define(OURO, false);
	}

	public int versao() { return entityData.get(VERSAO); }
	public void versao(int v) { entityData.set(VERSAO, Mth.clamp(v, 0, especie().versoes - 1)); }
	public Golpe golpe() { return Golpe.values()[entityData.get(GOLPE)]; }
	private void golpe(Golpe g) { entityData.set(GOLPE, g.ordinal()); }
	/** Ticks desde o começo do golpe, para o desenho. */
	public float tempoGolpe(float parcial) { return Math.max(0, tickCount - inicioGolpe + parcial); }
	public boolean olhandoOuro() { return entityData.get(OURO); }

	@Override public void onSyncedDataUpdated(EntityDataAccessor<?> dado) {
		super.onSyncedDataUpdated(dado);
		if (GOLPE.equals(dado)) inicioGolpe = tickCount;
	}

	@Override public void addAdditionalSaveData(CompoundTag n) {
		super.addAdditionalSaveData(n);
		n.putInt("Versao", versao());
		ListTag l = new ListTag();
		for (ItemStack i : guardado) l.add(i.save(new CompoundTag()));
		n.put("Guardado", l);
	}
	@Override public void readAdditionalSaveData(CompoundTag n) {
		super.readAdditionalSaveData(n);
		if (n.contains("Versao")) versao(n.getInt("Versao"));
		guardado.clear();
		for (Tag t : n.getList("Guardado", Tag.TAG_COMPOUND)) guardado.add(ItemStack.of((CompoundTag) t));
	}

	/** Vida e dano da configuração. Mudou a configuração: a vida acompanha na mesma proporção. */
	@Override public void onAddedToWorld() {
		super.onAddedToWorld();
		if (level().isClientSide) return;
		float parte = getHealth() / getMaxHealth();
		getAttribute(Attributes.MAX_HEALTH).setBaseValue(Numeros.vida(especie()));
		getAttribute(Attributes.ATTACK_DAMAGE).setBaseValue(Numeros.dano(especie()));
		setHealth(parte * getMaxHealth());
	}

	@Override protected void registerGoals() {
		goalSelector.addGoal(0, new FloatGoal(this));
		if (especie() == Especie.PIGLIN) goalSelector.addGoal(1, new PegaOuro());
		goalSelector.addGoal(2, new Luta());
		goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, .7));
		goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10));
		goalSelector.addGoal(7, new RandomLookAroundGoal(this));
		targetSelector.addGoal(1, new HurtByTargetGoal(this, Mutante.class));
		if (especie() == Especie.PIGLIN_BARBARO) targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
		// Como o Piglin do jogo: quem veste ouro só é atacado se bater nele
		if (especie() == Especie.PIGLIN) targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false, e -> !vesteOuro(e)));
	}

	private static boolean vesteOuro(LivingEntity e) {
		for (ItemStack i : e.getArmorSlots()) if (i.makesPiglinsNeutral(e)) return true;
		return false;
	}

	private boolean parente(LivingEntity e) { return especie() == Especie.PIGLIN_ZUMBI ? e instanceof ZombifiedPiglin : e instanceof AbstractPiglin; }

	// ---- golpes ------------------------------------------------------------------------------------------------
	/** O golpe para a distância de agora, ou NENHUM se ainda precisa chegar perto. */
	private Golpe escolhe(LivingEntity alvo) {
		double d = Math.sqrt(distanceToSqr(alvo)) - getBbWidth() / 2 - alvo.getBbWidth() / 2, dy = alvo.getY() - getY();
		if (dy > getBbHeight() + 1 || dy < -3) return Golpe.NENHUM;
		boolean longe = d > 2.5 && d < 9 && onGround() && tickCount >= proximoEspecial;
		return switch (especie()) {
			case PIGLIN_BARBARO -> switch (versao()) {
				case 0 -> d < 2 ? Golpe.MEIA_LUA : Golpe.NENHUM;
				case 1 -> d < 2.4 ? Golpe.MARTELAO : Golpe.NENHUM;
				default -> longe ? Golpe.GANCHO : d < 2 ? Golpe.DUPLO : Golpe.NENHUM;
			};
			case PIGLIN -> versao() == 0 ? longe ? Golpe.SALTO : d < 1.7 ? Golpe.FACAO : Golpe.NENHUM : d < 1.6 ? Golpe.PRESA : Golpe.NENHUM;
			default -> d > 2 ? Golpe.NENHUM : random.nextInt(5) < 2 ? Golpe.BRACAO : Golpe.ESPADA;
		};
	}

	private Vec3 frente() { return Vec3.directionFromRotation(0, yBodyRot); }

	/** Fere quem está no círculo. "leque": só quem está à frente (0 = meia-volta; -1 = em volta toda). */
	private int acerta(Vec3 centro, double raio, double leque, double fator, double empurra, double alto) {
		int n = 0;
		for (LivingEntity e : perto(centro, raio)) {
			if (parente(e) && e != getTarget()) continue;
			Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
			if (d.lengthSqr() > 1 && d.normalize().dot(frente()) < leque || !hasLineOfSight(e)) continue;
			if (!e.hurt(damageSources().mobAttack(this), (float) (getAttributeValue(Attributes.ATTACK_DAMAGE) * fator))) continue;
			Poderes.empurra(e, (d.lengthSqr() < 1e-4 ? frente() : d.normalize()).scale(empurra), alto);
			n++;
		}
		return n;
	}

	private void poeira(Vec3 c, double raio, int n) {
		var chao = level().getBlockState(blockPosition().below());
		ParticleOptions p = new BlockParticleOption(ParticleTypes.BLOCK, chao.isAir() ? Blocks.NETHERRACK.defaultBlockState() : chao);
		for (int i = 0; i < n; i++) { double a = i * Mth.TWO_PI / n; Poderes.particulas(this, p, c.add(Math.sin(a) * raio, .15, Math.cos(a) * raio), 2, .15, .05); }
	}

	/** Onde a pancada forte vai cair: o anel de poeira do aviso aparece ali. */
	private Vec3 pancada() { return position().add(frente().scale(getBbWidth() / 2 + 1.2)); }

	private void acerto(Golpe g, int qual, LivingEntity alvo) {
		Vec3 meio = position().add(0, getBbHeight() * .4, 0);
		switch (g) {
			case MEIA_LUA -> { acerta(meio, 3.4, .1, qual == 2 ? .9 : .7, .25, .1); setDeltaMovement(getDeltaMovement().add(frente().scale(.35))); Poderes.som(this, SoundEvents.PLAYER_ATTACK_SWEEP, 1.5F, .6F + qual * .1F); varre(); }
			case MARTELAO -> { acerta(pancada(), 3.2, -1, 1.4, 1.7, .55); impacto(3.2); }
			case GANCHO -> {
				if (qual == 0) {
					Poderes.som(this, SoundEvents.FISHING_BOBBER_THROW, 2, .5F);
					if (alvo.isAlive() && distanceToSqr(alvo) < 11 * 11 && hasLineOfSight(alvo)) {
						Poderes.linha(this, ParticleTypes.CRIT, meio, alvo.getBoundingBox().getCenter(), 16);
						if (alvo.hurt(damageSources().mobAttack(this), (float) getAttributeValue(Attributes.ATTACK_DAMAGE) * .4F)) {     // o escudo segura o gancho
							alvo.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 2), this);
							Poderes.empurraPara(alvo, position().add(0, .8, 0), Math.min(1.8, .45 + distanceTo(alvo) * .15));
						}
					}
				} else { acerta(meio, 3.2, .2, 1.1, .5, .2); varre(); }
			}
			case DUPLO, FACAO, ESPADA -> { acerta(meio, 3, .3, 1, .5, .2); varre(); }
			case PRESA -> { acerta(meio, 2.7, .3, .6, .15, .05); setDeltaMovement(getDeltaMovement().add(frente().scale(.3))); Poderes.som(this, SoundEvents.PLAYER_ATTACK_SWEEP, 1.2F, 1.1F + qual * .1F); varre(); }
			case SALTO -> { Vec3 d = alvo.position().subtract(position()); setDeltaMovement(d.x * .11, .62, d.z * .11); hasImpulse = true; Poderes.som(this, SoundEvents.PIGLIN_ANGRY, 2, .5F); }
			case BRACAO -> { acerta(pancada(), 3, -1, 1.35, .7, .7); impacto(3); }
			default -> { }
		}
	}
	private void varre() { Vec3 p = position().add(frente().scale(getBbWidth() / 2 + .8)).add(0, getBbHeight() * .45, 0); Poderes.particulas(this, ParticleTypes.SWEEP_ATTACK, p, 1, 0, 0); if (golpe() != Golpe.PRESA && golpe() != Golpe.MEIA_LUA) Poderes.som(this, SoundEvents.PLAYER_ATTACK_SWEEP, 1.5F, .5F); }
	private void impacto(double raio) { poeira(pancada(), raio * .5, 16); poeira(pancada(), raio, 28); Poderes.som(this, SoundEvents.GENERIC_EXPLODE, .9F, .7F); Poderes.som(this, SoundEvents.ANVIL_LAND, .5F, .5F); }

	/** Persegue, avisa e golpeia. Durante o golpe ele não vira mais depressa que o aviso permite: dá para sair da frente. */
	private class Luta extends Goal {
		private Golpe g = Golpe.NENHUM;
		private int t, espera, caminho;
		private LivingEntity alvo;

		Luta() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }
		@Override public boolean canUse() { alvo = getTarget(); return alvo != null && alvo.isAlive(); }
		@Override public boolean canContinueToUse() { return g != Golpe.NENHUM || canUse(); }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public boolean isInterruptable() { return g == Golpe.NENHUM; }
		@Override public void start() { espera = 8; caminho = 0; }
		@Override public void stop() { g = Golpe.NENHUM; golpe(g); getNavigation().stop(); }

		@Override public void tick() {
			if (g == Golpe.NENHUM) {
				if (!canUse()) return;
				getLookControl().setLookAt(alvo, 30, 30);
				if (caminho-- <= 0) { caminho = 6; getNavigation().moveTo(alvo, furioso() ? 1.35 : 1.15); }
				if (espera-- > 0 || !getSensing().hasLineOfSight(alvo)) return;
				g = escolhe(alvo);
				if (g == Golpe.NENHUM) return;
				t = 0;
				golpe(g);
				getNavigation().stop();
				if (g == Golpe.SALTO || g == Golpe.GANCHO) proximoEspecial = tickCount + (furioso() ? 70 : 120);
				playSound(especie().voz, g.forte() ? 3 : 1.8F, g.forte() ? .4F : .6F);
				return;
			}
			t++;
			getNavigation().stop();
			int primeiro = g.acertos.length == 0 ? -1 : g.acertos[0], ultimo = g.acertos.length == 0 ? -1 : g.acertos[g.acertos.length - 1];
			boolean mira = t < primeiro - 5 || t > primeiro && t < ultimo - 3;
			if (mira && alvo.isAlive()) { getLookControl().setLookAt(alvo, 30, 30); Vec3 d = alvo.position().subtract(position()); setYRot(Mth.approachDegrees(getYRot(), (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90, 14)); yBodyRot = getYRot(); }
			if (g.forte() && t < primeiro && t % 4 == 0) {
				if (g == Golpe.MARTELAO || g == Golpe.BRACAO) poeira(pancada(), 3, 14);
				Poderes.particulas(MutanteNether.this, ParticleTypes.CRIT, position().add(0, getBbHeight() + .4, 0), 5, .4, .1);
			}
			for (int i = 0; i < g.acertos.length; i++) if (t == g.acertos[i]) acerto(g, i, alvo);
			boolean acabou = t >= g.fim;
			if (g == Golpe.SALTO && t > primeiro + 4 && (onGround() || isInWater())) { acerta(position(), 2.8, -1, 1.3, .6, .4); poeira(position(), 2.5, 20); Poderes.som(MutanteNether.this, SoundEvents.GENERIC_EXPLODE, .6F, .9F); g = Golpe.POUSO; golpe(g); t = 0; return; }
			if (acabou) { g = Golpe.NENHUM; golpe(g); caminho = 0; espera = furioso() ? 8 : 18; }
		}
	}

	// ---- ouro no chão --------------------------------------------------------------------------------------------
	/** Ouro jogado no chão distrai o Piglin: ele vai até lá, pega um e fica olhando por 6 segundos, ou até apanhar. */
	private class PegaOuro extends Goal {
		private ItemEntity ouro;
		private int t, olhando;

		PegaOuro() { setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }
		@Override public boolean canUse() {
			if (tickCount < proximoOuro || tickCount % 5 != 0) return false;
			ouro = level().getEntitiesOfClass(ItemEntity.class, getBoundingBox().inflate(10, 4, 10), i -> i.isAlive() && i.getItem().is(ItemTags.PIGLIN_LOVED) && hasLineOfSight(i))
				.stream().min(java.util.Comparator.comparingDouble(MutanteNether.this::distanceToSqr)).orElse(null);
			return ouro != null;
		}
		@Override public boolean canContinueToUse() { return olhando > 0 ? tickCount >= proximoOuro : t < 100 && ouro.isAlive() && tickCount >= proximoOuro; }
		@Override public boolean requiresUpdateEveryTick() { return true; }
		@Override public void start() { t = 0; olhando = 0; playSound(SoundEvents.PIGLIN_JEALOUS, 1.6F, .6F); }
		@Override public void stop() { entityData.set(OURO, false); getNavigation().stop(); proximoOuro = Math.max(proximoOuro, tickCount + 200); }
		@Override public void tick() {
			t++;
			if (olhando > 0) { if (--olhando == 0) proximoOuro = tickCount + 200; return; }
			getLookControl().setLookAt(ouro, 30, 30);
			if (distanceToSqr(ouro) > 4) { if (t % 8 == 1) getNavigation().moveTo(ouro, 1.2); return; }
			getNavigation().stop();
			olhando = 120;
			entityData.set(OURO, true);
			Poderes.particulas(MutanteNether.this, new ItemParticleOption(ParticleTypes.ITEM, ouro.getItem().copyWithCount(1)), position().add(0, getBbHeight() * .7, 0).add(frente()), 8, .2, .05);
			if (ForgeEventFactory.getMobGriefingEvent(level(), MutanteNether.this)) {
				ItemStack p = ouro.getItem().copy();
				guardado.add(p.split(1));
				if (p.isEmpty()) ouro.discard(); else ouro.setItem(p);
			}
			playSound(SoundEvents.PIGLIN_ADMIRING_ITEM, 1.6F, .6F);
		}
	}

	// ---- apanhar, enfurecer e chamar ------------------------------------------------------------------------------
	@Override public boolean hurt(DamageSource fonte, float dano) {
		if (!super.hurt(fonte, dano)) return false;
		if (level().isClientSide) return true;
		if (olhandoOuro()) proximoOuro = tickCount + 200;
		if (especie() == Especie.PIGLIN_BARBARO && !rugiu && furioso() && isAlive()) { rugiu = true; Poderes.som(this, SoundEvents.PIGLIN_BRUTE_ANGRY, 3, .4F); Poderes.som(this, SoundEvents.RAVAGER_ROAR, 1.5F, .8F); }
		if (especie() == Especie.PIGLIN_ZUMBI && tickCount >= proximoChamado && fonte.getEntity() instanceof LivingEntity quem && canAttack(quem) && !(quem instanceof Player j && (j.isCreative() || j.isSpectator()))) {
			proximoChamado = tickCount + 200;
			Poderes.som(this, SoundEvents.ZOMBIFIED_PIGLIN_ANGRY, 3, .5F);
			for (ZombifiedPiglin z : level().getEntitiesOfClass(ZombifiedPiglin.class, getBoundingBox().inflate(20, 8, 20))) if (z != quem && z.getTarget() == null) z.setTarget(quem);
		}
		return true;
	}

	@Override public void aiStep() {
		super.aiStep();
		if (level().isClientSide) return;
		if (especie() == Especie.PIGLIN_BARBARO && furioso() && tickCount % 8 == 0) Poderes.particulas(this, ParticleTypes.LAVA, position().add(0, getBbHeight() * .8, 0), 1, .6, 0);
	}

	@Override public MobType getMobType() { return especie() == Especie.PIGLIN_ZUMBI ? MobType.UNDEAD : super.getMobType(); }

	/** Um prêmio só, o da versão. Na Duplo e Gancho, uma das duas armas por sorteio. */
	Item premio() {
		return switch (especie()) {
			case PIGLIN_BARBARO -> (versao() == 0 ? Arma.Tipo.MEIA_LUA : versao() == 1 ? Arma.Tipo.MARTELAO : random.nextBoolean() ? Arma.Tipo.DUPLO : Arma.Tipo.GANCHO).item();
			case PIGLIN -> (versao() == 0 ? Arma.Tipo.FACAO : Arma.Tipo.PRESA).item();
			default -> ManoplaPodre.ITEM.get();
		};
	}

	@Override protected void dropCustomDeathLoot(DamageSource fonte, int saque, boolean porJogador) {
		super.dropCustomDeathLoot(fonte, saque, porJogador);
		guardado.forEach(this::spawnAtLocation);
		guardado.clear();
		if (porJogador) spawnAtLocation(new ItemStack(premio()));
	}
}
