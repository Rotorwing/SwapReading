#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
	echo "Usage: $0 <file.wav>" >&2
	exit 1
fi

input_file=$1
if [[ ! -f "$input_file" || "$input_file" != *.wav ]]; then
	echo "Input must be an existing .wav file: $input_file" >&2
	exit 1
fi

output_file="${input_file%.wav}.mp3"
ffmpeg -n -i "$input_file" -af "areverse,silenceremove=start_periods=1:start_threshold=-60dB,areverse" -b:a 64K "$output_file"
rm -- "$input_file"
