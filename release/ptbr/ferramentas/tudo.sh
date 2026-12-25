set -o pipefail
cd /d/Projetos/inazuma-eleven-123-portugues; export PYTHONIOENCODING=utf-8 PYTHONPATH="tools/src;tools;work/shared/levantamento;work/shared/py_libs"
python work/shared/levantamento/monta.py 2>&1 | grep -v "Syntax\|findall" && python work/shared/levantamento/cxi.py work/shared/teste_pt/emu/teste.cxi work/shared/teste_pt/emu/base work/shared/base_3ds/romfs work/shared/base_3ds_update/romfs work/shared/teste_pt/romfs
