# Mais Mutantes

Mod para Minecraft Forge 1.20.1 com versões mutantes dos bichos do jogo, cada uma com poder e item próprios. Feito por [Master-osVetnik](https://github.com/Master-osVetnik).

Projeto não oficial, sem relação com a Mojang nem com o [Mutant Monsters](https://www.curseforge.com/minecraft/mc-mods/mutant-monsters). Os modelos, as texturas e as animações são nossos.

## Os mutantes

- **Mundo normal:** vaca, galinha, porco, ovelha, Allay, coelho, abelha, cabra, lula, tartaruga, aldeão, aranha, raposa, cavalo, axolote, morcego, zumbi, afogado e múmia.
- **Nether:** Piglin Bárbaro, Piglin, Piglin Zumbi, Hoglin, Zoglin, Strider, Blaze, Cubo de Magma, Esqueleto Wither e Ghast.

Nenhum poder deles quebra blocos.

## Como eles aparecem

Nunca nascem sozinhos no mundo. Há três jeitos:

- **Mutagênico:** no suporte de poções, Poção Estranha com o Coração do Warden. O Coração vem do Warden ou dos baús da Cidade Antiga. Com pólvora, dá para arremessar no bicho comum.
- **Elemento X**, se o Mutant Monsters estiver instalado.
- **Ovo gerador**, no criativo.

## Requisitos

| Mod | Versão testada | |
|---|---|---|
| Forge | 1.20.1-47.4.28 | obrigatório |
| Mutant Monsters | 8.0.8 | opcional |
| Curios | 5.14.1 | opcional: dá espaço próprio aos acessórios |
| JEI | 15.20.0.130 | opcional |

## Compilar

Ponha em `libs/` os jars do JEI (`jei-15.20.0.130.jar`) e do Curios (`curios-5.14.1.jar`), baixados das páginas deles, e rode com Java 17:

```
sh gradlew build
```

O jar sai em `build/libs/`. Este repositório tem só o código e os desenhos, sem jar pronto.

## Desenhos e rascunhos

As pastas `arte*` guardam o processo: propostas, versões recusadas, animações e os scripts em Python que geram modelos e texturas. `arte-futuro` tem bichos que ainda não estão no jogo, como o Esqueleto (com os ícones dos 5 arcos) e o Golem de Ferro. `arte-rascunhos` junta estudos soltos.

**Sobre o Minecraft nos desenhos:** as texturas do mod, em `src/`, são nossas. Já vários estudos, principalmente os de `arte-nether` e parte de `arte-futuro` e `arte-rascunhos`, foram montados com texturas do próprio Minecraft, e outros mostram blocos e bichos do jogo ao lado. Essas texturas são da Mojang, e a licença abaixo não vale para elas. Os scripts leem as texturas de uma cópia instalada do jogo, que não vem aqui. O arquivo `modelos.json`, também tirado do jogo, ficou de fora: `arte-futuro/Extrai.java` o gera.

## Licença

**Use e abuse. Não venda. Dê os créditos.**

- **Pode:** jogar, pôr em modpack gratuito, estudar, modificar e compartilhar, o código e os desenhos.
- **Não pode:** vender nem usar para fins comerciais, do jeito que está ou modificado.
- **Créditos:** ao compartilhar, mantenha o arquivo de licença e o aviso "Copyright 2026 Master-osVetnik (https://github.com/Master-osVetnik/MaisMutantes)".

Este é só o resumo. O que vale é o texto completo da [PolyForm Noncommercial 1.0.0](LICENSE.md).
