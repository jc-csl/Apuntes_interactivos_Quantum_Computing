#!/bin/bash
#SBATCH -p da
#SBATCH -J job_mejor_beneficio       # Job name
#SBATCH -o logs/job_mejor_beneficio.out  # Standard output and error log

#SBATCH -L da:1
#SBATCH --nodes=1                    # Número de nodos
#SBATCH --ntasks=1                   # Número de tareas
#SBATCH --time=00:05:00              # Tiempo máximo
#SBATCH --gres=gpu:nvidia:2          # Solicitar 2 GPUs NVIDIA
#SBATCH --mem=16G                    # Memoria RAM total para el trabajo
#SBATCH --account=<vuestra_cuenta>              # Vuestra account

# which python3
module load pyfjsvda
# which python3
# python3 -m venv $HOME/venvs/dadk-py3_9
source $HOME/venvs/dadk-py3_9/bin/activate
# which python3
# pip install
python3 mejor_beneficio_dav4.py
