# export VENV=<venv com numpy>; source ambiente.sh; $PY folhas.py
# PY precisa de um Python com numpy (pode ser um venv provisório; não instalar no sistema). Também usa o "convert" do ImageMagick.
export MCJAR=~/.var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher/libraries/com/mojang/minecraft/1.20.1/minecraft-1.20.1-client.jar
export MODELOS="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../modelos.json" OPENBLAS_NUM_THREADS=1
export PY="nice -n 19 ${VENV:?aponte VENV para um venv com numpy}/bin/python"
