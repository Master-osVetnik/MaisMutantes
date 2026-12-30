#!/bin/bash
# Refaz todos os recursos do Nether, na ordem certa. dados.py recomeça os textos do zero; por isso vem primeiro, e os outros acrescentam.
# gerar.py e itens.py (arte da v1) só mudam se a arte da v1 mudar: rode-os à mão antes deste.
set -e; cd "$(dirname "$0")"
for s in dados nether hoglin_zoglin strider_blaze cubo_wither ghast v3 v3_zumbi; do if [ -e $s.py ]; then echo "== $s"; python3 $s.py; fi; done
