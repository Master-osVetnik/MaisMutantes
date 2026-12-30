# source ambiente.sh: caminhos do desenhista
export MCJAR=~/.var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher/libraries/com/mojang/minecraft/1.20.1/minecraft-1.20.1-client.jar
export MODELOS="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/modelos.json" OPENBLAS_NUM_THREADS=1
export PY="nice -n 19 ./venv/bin/python"
