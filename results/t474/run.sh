export VOYNICH_ANNEAL=/Users/nathan/Source/voynich-log-i16/solver/target/release/anneal VOYNICH_ORDER=5 VOYNICH_NOISE_SET=0.001,3 VOYNICH_NOISE_PARALLEL=1
cd /Users/nathan/Source/voynich-research
nohup nice -n 10 python3.14 -I -B /Users/nathan/Source/voynich-log-i16/scripts/t347_design_sweep.py . /Users/nathan/Source/voynich-log/dl/bible /Users/nathan/Source/voynich-log-i16/scripts /Users/nathan/Source/voynich-log/dl /Users/nathan/Source/voynich-log-i16/results/t474 8 control 16000000 8 ak_word,ak_rest > /Users/nathan/Source/voynich-log-i16/results/t474/run.log 2>&1 &
echo $! > /Users/nathan/Source/voynich-log-i16/results/t474/pid.txt
