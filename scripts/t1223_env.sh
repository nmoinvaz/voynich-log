export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
PY=(nice -n 10 uv run -q --no-project -p 3.14 --with numpy python -I -B)
ARGV=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$HOME/Source/voynich-log/dl")
